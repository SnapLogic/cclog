import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class LogFile:
    path: Path
    mtime: float
    size: int

    @property
    def modified(self) -> datetime:
        return datetime.fromtimestamp(self.mtime)

    @property
    def first_prompt(self) -> str:
        """Extract the first user prompt from the log, or empty string."""
        try:
            with open(self.path) as f:
                for line in f:
                    try:
                        obj = json.loads(line)
                    except (json.JSONDecodeError, ValueError):
                        continue
                    if obj.get("type") != "user":
                        continue
                    content = obj.get("message", {}).get("content", "")
                    if isinstance(content, str) and content:
                        return content
        except OSError:
            pass
        return ""

    @property
    def human_size(self) -> str:
        size = self.size
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024:
                if unit == "B":
                    return f"{size}{unit}"
                return f"{size:.1f}{unit}"
            size /= 1024
        return f"{size:.1f}TB"


def _project_dir() -> Path | None:
    """Return the Claude Code project log directory for the current working directory."""
    cwd = Path.cwd()
    # Claude Code encodes the project path by replacing "/" with "-"
    project_name = str(cwd).replace("/", "-")
    project_dir = Path.home() / ".claude" / "projects" / project_name
    if project_dir.is_dir():
        return project_dir
    return None


def discover_logs() -> list[LogFile]:
    """Find JSONL log files for the current project, sorted by mtime descending."""
    project_dir = _project_dir()
    if project_dir is None:
        return []

    logs = []
    for path in project_dir.rglob("*.jsonl"):
        if path.is_file():
            stat = path.stat()
            logs.append(LogFile(path=path, mtime=stat.st_mtime, size=stat.st_size))

    logs.sort(key=lambda l: l.mtime, reverse=True)
    return logs


def get_log_by_index(logs: list[LogFile], n: int) -> LogFile:
    """Return a log by 1-based index. Raises SystemExit on invalid index."""
    if n < 1 or n > len(logs):
        raise SystemExit(
            f"Error: log number {n} out of range (1-{len(logs)})"
        )
    return logs[n - 1]
