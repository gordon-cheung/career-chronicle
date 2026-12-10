from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class FetchContext:
    root: Path
    config: dict[str, Any]
    since: datetime
    until: datetime
