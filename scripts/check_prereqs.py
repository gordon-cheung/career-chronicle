"""Pre-ingestion prerequisites check (read-only)."""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import yaml

from scripts.paths import config_dir, repo_root, state_dir

Severity = Literal["ok", "warn", "fail"]


@dataclass
class CheckResult:
    name: str
    severity: Severity
    message: str


@dataclass
class PrereqReport:
    results: list[CheckResult] = field(default_factory=list)

    @property
    def hard_fail(self) -> bool:
        return any(r.severity == "fail" for r in self.results)

def _run(cmd: list[str], timeout: int = 30) -> tuple[int, str, str]:
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except FileNotFoundError:
        return 127, "", "command not found"
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def check_git_clean(root: Path) -> CheckResult:
    code, out, err = _run(["git", "-C", str(root), "status", "--porcelain"])
    if code == 128 or "not a git repository" in err:
        return CheckResult("git:clean", "warn", "Not a git repo (initialize with git init)")
    if code != 0:
        return CheckResult("git:clean", "fail", err or out or "git status failed")
    if out.strip():
        return CheckResult("git:clean", "warn", "Working tree has uncommitted changes")
    return CheckResult("git:clean", "ok", "Clean working tree")


def load_sources_config(root: Path) -> tuple[dict | None, CheckResult | None]:
    path = config_dir(root) / "sources.yaml"
    if not path.exists():
        return None, CheckResult("config:sources", "fail", f"Missing {path}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        return None, CheckResult("config:sources", "fail", f"Invalid YAML: {e}")
    identities = data.get("identities") or {}
    missing = [k for k in ("github_login",) if not identities.get(k)]
    if missing:
        return data, CheckResult(
            "config:identities",
            "fail",
            f"identities missing: {', '.join(missing)}",
        )
    return data, None


def check_sync_state(root: Path) -> CheckResult:
    path = state_dir(root) / "sync_state.json"
    if not path.exists():
        return CheckResult("state:sync", "warn", "No sync_state.json yet (will be created on first run)")
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return CheckResult("state:sync", "fail", f"Invalid sync_state.json: {e}")
    return CheckResult("state:sync", "ok", "sync_state.json valid JSON")


def check_pending_patch(root: Path) -> CheckResult:
    pending = state_dir(root) / "pending" / "sync_state.patch.json"
    if pending.exists():
        return CheckResult(
            "state:pending",
            "fail",
            "Stale pending cursor patch — previous run may not have finished (commit_state or discard)",
        )
    return CheckResult("state:pending", "ok", "No stale pending patch")


def check_mcp_identities(root: Path) -> CheckResult:
    """MCP is the primary transport. The script cannot call MCP, so it only checks the ids the skill needs.
    The skill itself verifies that each MCP is authenticated (see /cc-check-prereqs)."""
    cfg, _ = load_sources_config(root)
    ids = (cfg or {}).get("identities") or {}
    missing = [k for k in ("atlassian_cloud_id", "slack_user_id") if not ids.get(k)]
    if missing:
        return CheckResult("mcp:identities", "warn", f"identities not set for MCP queries: {', '.join(missing)}")
    return CheckResult("mcp:identities", "ok", "cloud id and Slack user id configured")


def check_volume_baseline(root: Path) -> CheckResult:
    """Warn if last brief health showed low counts (placeholder if no history)."""
    deltas = state_dir(root) / "deltas"
    if not deltas.exists():
        return CheckResult("baseline:volume", "ok", "No prior deltas")
    briefs = sorted(deltas.glob("*.brief.json"), reverse=True)
    if not briefs:
        return CheckResult("baseline:volume", "ok", "No prior briefs")
    try:
        last = json.loads(briefs[0].read_text(encoding="utf-8"))
        health = last.get("health") or {}
        warns = [k for k, v in health.items() if not v.startswith("ok")]
        if warns:
            return CheckResult(
                "baseline:volume",
                "warn",
                f"Last run had source issues: {', '.join(warns)}",
            )
    except (json.JSONDecodeError, OSError):
        pass
    return CheckResult("baseline:volume", "ok", "Last brief readable")


def run_checks(root: Path | None = None) -> PrereqReport:
    root = root or repo_root()
    report = PrereqReport()
    report.results.append(check_git_clean(root))
    _, cfg_err = load_sources_config(root)
    if cfg_err:
        report.results.append(cfg_err)
    else:
        report.results.append(CheckResult("config:sources", "ok", "sources.yaml OK"))
        report.results.append(CheckResult("config:identities", "ok", "identities present"))
    report.results.append(check_sync_state(root))
    report.results.append(check_pending_patch(root))
    report.results.append(check_mcp_identities(root))
    report.results.append(check_volume_baseline(root))
    return report


def print_report(report: PrereqReport) -> int:
    for r in report.results:
        tag = r.severity.upper()
        print(f"[{tag}] {r.name}: {r.message}")
    if report.hard_fail:
        print("\nHard failure — ingestion must not start.")
        return 1
    print("\nPrerequisites OK (warnings may appear in brief health).")
    return 0


def main() -> None:
    root = repo_root()
    code = print_report(run_checks(root))
    sys.exit(code)


if __name__ == "__main__":
    main()