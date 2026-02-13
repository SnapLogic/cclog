import argparse
import sys

from cclog.display import dump_log, list_logs, show_prompts, stream_log, view_log
from cclog.logs import discover_logs, get_log_by_index


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="cclog",
        description="Browse and stream Claude Code conversation logs.",
    )
    parser.add_argument(
        "-l", "--list",
        action="store_true",
        dest="list_mode",
        help="list log files instead of streaming",
    )
    parser.add_argument(
        "-n",
        type=int,
        default=10,
        metavar="NUM",
        help="number of recent entries to show before streaming (default: 10)",
    )
    parser.add_argument(
        "-f", "--follow",
        action="store_true",
        default=False,
        help="follow mode — stream new entries as they arrive (default)",
    )
    parser.add_argument(
        "-a", "--all",
        action="store_true",
        dest="show_all",
        help="show entire log as plain JSON, don't follow",
    )
    parser.add_argument(
        "-p", "--prompts",
        action="store_true",
        help="show all user prompts from the log as plain text",
    )
    parser.add_argument(
        "-v", "--view",
        action="store_true",
        help="view entire log in a pager with syntax highlighting",
    )
    parser.add_argument(
        "-s", "--session",
        type=int,
        default=None,
        metavar="NUM",
        help="select a specific log by its number from cclog -l",
    )

    args = parser.parse_args(argv)

    logs = discover_logs()

    if args.list_mode:
        list_logs(logs)
        return

    if not logs:
        print("Error: No Claude Code log files found in ~/.claude/", file=sys.stderr)
        sys.exit(1)

    if args.session is not None:
        log = get_log_by_index(logs, args.session)
    else:
        log = logs[0]

    if args.prompts:
        show_prompts(log.path)
    elif args.view:
        view_log(log.path)
    elif args.show_all:
        dump_log(log.path)
    else:
        use_color = sys.stdout.isatty()
        stream_log(log.path, args.n, use_color)
