import json
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from pygments import highlight
from pygments.formatters import Terminal256Formatter
from pygments.lexers import JsonLexer

from cclog.logs import LogFile

_lexer = JsonLexer()
_formatter = Terminal256Formatter(style="tango")


def _colorize(line: str) -> str:
    """Syntax-highlight a JSON line."""
    try:
        obj = json.loads(line)
        pretty = json.dumps(obj, indent=2)
    except (json.JSONDecodeError, ValueError):
        return line
    return highlight(pretty, _lexer, _formatter).rstrip("\n")


def _print_header(path: Path) -> None:
    print(f"Streaming: {path}")
    print("\u2501" * 60)
    print()


def list_logs(logs: list[LogFile]) -> None:
    """Print a numbered list of log files with first user prompt."""
    if not logs:
        print("No Claude Code log files found in ~/.claude/")
        return

    print("Recent Claude Code log files:")
    print()
    width = len(str(len(logs)))
    for i, log in enumerate(logs, 1):
        date = log.modified.strftime("%b %d %H:%M")
        print(f"{i:>{width}}. {log.path} ({log.human_size}, {date})")
        prompt = log.first_prompt
        if prompt:
            indent = " " * (width + 2)
            lines = prompt.split("\n")[:3]
            for line in lines:
                if len(line) > 76:
                    line = line[:73] + "..."
                print(f"{indent}{line}")
        if i < len(logs):
            print()


def dump_log(path: Path) -> None:
    """Print every line as pretty-printed plain JSON (no color)."""
    _install_sigpipe_handler()
    _print_header(path)
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    print(json.dumps(obj, indent=2))
                except (json.JSONDecodeError, ValueError):
                    print(line)
    except BrokenPipeError:
        _quiet_exit()


def view_log(path: Path) -> None:
    """Pretty-print the entire log with syntax highlighting into a pager."""
    pager = shutil.which("less")
    if pager is None:
        # Fallback: just dump with color to stdout
        dump_log(path)
        return

    proc = subprocess.Popen(
        [pager, "-R"],
        stdin=subprocess.PIPE,
        encoding="utf-8",
    )
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                proc.stdin.write(_colorize(line) + "\n")
    except BrokenPipeError:
        pass
    finally:
        try:
            proc.stdin.close()
        except BrokenPipeError:
            pass
        proc.wait()


def show_prompts(path: Path) -> None:
    """Extract and display all user prompts from the log as plain text."""
    _install_sigpipe_handler()
    separator = "\n" + "\u2501" * 60 + "\n"
    first = True
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except (json.JSONDecodeError, ValueError):
                    continue
                if obj.get("type") != "user":
                    continue
                content = obj.get("message", {}).get("content", "")
                if not isinstance(content, str) or not content:
                    continue
                if not first:
                    print(separator)
                first = False
                print(content)
        if first:
            print("No user prompts found in this log.", file=sys.stderr)
    except BrokenPipeError:
        _quiet_exit()


def stream_log(path: Path, num_lines: int, use_color: bool) -> None:
    """Show the last num_lines entries then follow for new ones."""
    _install_sigpipe_handler()
    _print_header(path)

    try:
        lines = _tail(path, num_lines)
        for line in lines:
            _print_entry(line, use_color)

        # Follow mode: poll for new lines
        with open(path) as f:
            f.seek(0, 2)  # seek to end
            while True:
                line = f.readline()
                if line:
                    _print_entry(line, use_color)
                else:
                    time.sleep(0.2)
    except BrokenPipeError:
        _quiet_exit()
    except KeyboardInterrupt:
        print()


def _print_entry(line: str, use_color: bool) -> None:
    line = line.strip()
    if not line:
        return
    if use_color:
        print(_colorize(line))
    else:
        try:
            obj = json.loads(line)
            print(json.dumps(obj, indent=2))
        except (json.JSONDecodeError, ValueError):
            print(line)


def _tail(path: Path, n: int) -> list[str]:
    """Read the last n non-empty lines of a file."""
    with open(path) as f:
        all_lines = f.readlines()
    lines = [l for l in all_lines if l.strip()]
    return lines[-n:] if n < len(lines) else lines


def _install_sigpipe_handler() -> None:
    """Allow clean exit when piped to head, etc."""
    try:
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    except (AttributeError, OSError):
        pass  # SIGPIPE not available on Windows


def _quiet_exit() -> None:
    """Exit without traceback on broken pipe."""
    try:
        sys.stdout.close()
    except BrokenPipeError:
        pass
    try:
        sys.stderr.close()
    except BrokenPipeError:
        pass
    sys.exit(0)
