"""Pre-ingestion prerequisites check (read-only)."""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import yaml

from scripts.common.paths import config_dir, repo_root, state_dir
from scripts.memory.patch import load_patch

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
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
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
    missing = [k for k in ("github_login",) if not (data.get("identities") or {}).get(k)]
    if missing:
        return data, CheckResult("config:identities", "fail", f"identities missing: {', '.join(missing)}")
    return data, None


def check_sync_state(root: Path) -> CheckResult:
    path = state_dir(root) / "sync_state.json"
    if not path.exists():
        return CheckResult("state:sync", "warn", "No sync_state.json yet (created on first commit-state)")
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return CheckResult("state:sync", "fail", f"Invalid sync_state.json: {e}")
    return CheckResult("state:sync", "ok", "sync_state.json valid JSON")


def check_pending_patch(root: Path) -> CheckResult:
    pending = state_dir(root) / "pending"
    stale = [n for n in ("sync_state.patch.json", "memory.patch.json") if (pending / n).exists()]
    if not stale:
        return CheckResult("state:pending", "ok", "No stale pending patch")
    patch = load_patch(root)
    if patch is not None:
        cmd = "/cc-daily-sync" if patch["created_by"] == "synthesize" else "/cc-resolve-gaps"
        return CheckResult("state:pending", "fail",
                           f"{patch['date']} awaits review ({patch['review_path']}): run {cmd} to approve, revise "
                           "or reject it.")
    return CheckResult("state:pending", "fail",
                       f"Stale pending patch ({', '.join(stale)}): the previous run did not finish. "
                       "Run commit-state to apply it or discard-pending to drop it.")


def check_criteria(root: Path) -> CheckResult:
    from scripts.criteria.load import load_criteria

    crit, errors, warnings = load_criteria(root)
    if errors:
        return CheckResult("criteria", "fail", f"criteria/criteria.md: {'; '.join(errors[:3])}")
    if warnings:
        return CheckResult("criteria", "warn", f"{len(crit.competencies)} competencies; {'; '.join(warnings[:3])}")
    return CheckResult("criteria", "ok", f"criteria/criteria.md OK ({len(crit.competencies)} competencies)")


def check_mcp_identities(root: Path) -> CheckResult:
    """The script cannot call MCP. It checks the ids the queries need; the skill checks authentication."""
    cfg, _ = load_sources_config(root)
    ids = (cfg or {}).get("identities") or {}
    missing = [k for k in ("atlassian_cloud_id", "slack_user_id") if not ids.get(k)]
    if missing:
        return CheckResult("mcp:identities", "warn", f"identities not set for MCP queries: {', '.join(missing)}")
    return CheckResult("mcp:identities", "ok", "cloud id and Slack user id configured")


def check_agent_chat_roots(root: Path) -> CheckResult:
    cfg, _ = load_sources_config(root)
    chats = (cfg or {}).get("agent_chats") or {}
    if chats.get("enabled") is False:
        return CheckResult("local:agent-chats", "ok", "agent_chats disabled in config")
    cursor = Path(chats.get("cursor_projects_dir") or "~/.cursor/projects").expanduser()
    claude = Path(chats.get("claude_projects_dir") or "~/.claude/projects").expanduser()
    missing = [name for name, path in (("cursor", cursor), ("claude", claude)) if not path.is_dir()]
    if len(missing) == 2:
        return CheckResult(
            "local:agent-chats",
            "warn",
            "Neither agent_chats root exists; cursor and claude sources will be absent",
        )
    if missing:
        return CheckResult("local:agent-chats", "warn", f"agent_chats root missing: {', '.join(missing)}")
    return CheckResult("local:agent-chats", "ok", "agent_chats roots present")


def check_last_read(root: Path) -> CheckResult:
    """Warn when the most recent read manifest shows a source that was not ok."""
    manifests = sorted((state_dir(root) / "deltas").glob("*.read.json"), reverse=True)
    if not manifests:
        return CheckResult("state:last-read", "ok", "No previous read manifest")
    try:
        sources = json.loads(manifests[0].read_text(encoding="utf-8")).get("sources") or {}
    except (json.JSONDecodeError, OSError):
        return CheckResult("state:last-read", "warn", f"{manifests[0].name} unreadable")
    optional_local = frozenset({"meeting", "self", "cursor", "claude"})

    def _bad(key: str, health: str) -> bool:
        h = health or ""
        if h == "absent" and key in optional_local:
            return False
        return not h.startswith("ok")

    bad = [k for k, v in sources.items() if _bad(k, v.get("health", ""))]
    if bad:
        return CheckResult("state:last-read", "warn", f"{manifests[0].name}: sources not ok: {', '.join(bad)}")
    return CheckResult("state:last-read", "ok", f"{manifests[0].name}: all sources ok")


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
    report.results.append(check_criteria(root))
    report.results.append(check_mcp_identities(root))
    report.results.append(check_agent_chat_roots(root))
    report.results.append(check_last_read(root))
    return report


def print_report(report: PrereqReport) -> int:
    for r in report.results:
        print(f"[{r.severity.upper()}] {r.name}: {r.message}")
    if report.hard_fail:
        print("\nHard failure: ingestion must not start.")
        return 1
    print("\nPrerequisites OK.")
    return 0


def main() -> None:
    sys.exit(print_report(run_checks()))


if __name__ == "__main__":
    main()
