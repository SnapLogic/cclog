# cclog

Browse and stream Claude Code conversation logs.

Finds JSONL conversation log files for the current project under
`~/.claude/projects/`, lists them, and lets you stream, view, or
dump their contents with optional syntax highlighting.

## Install

```bash
# Install directly from GitHub
uv tool install git+https://github.com/SnapLogic/cclog.git

# Or for development
uv pip install -e .
```

## Usage

```
cclog              # Stream the most recent log (last 10 entries + follow)
cclog -n 50        # Show last 50 entries then follow
cclog -a           # Dump entire log as plain JSON (no color, no follow)
cclog -a | head    # Pipe-friendly — no broken-pipe errors
cclog -l           # List all log files with sizes and dates
cclog -s 3         # Stream the 3rd log from the list
cclog -s 2 -a      # Dump the 2nd log as plain JSON
cclog -v           # View the most recent log in a pager with highlighting
cclog -p           # Show all user prompts from the most recent log
cclog -p | grep -i auth  # Search user prompts for a keyword
cclog -p -s 2      # Show user prompts from the 2nd log
```

## Options

| Flag                    | Description                                           |
|-------------------------|-------------------------------------------------------|
| `-l, --list`            | List log files instead of streaming                   |
| `-n NUM`                | Number of recent entries before streaming (default 10) |
| `-f, --follow`          | Follow mode — stream new entries as they arrive       |
| `-a, --all`             | Show entire log as plain JSON, don't follow           |
| `-p, --prompts`         | Show all user prompts as plain text                   |
| `-v, --view`            | View entire log in a pager with syntax highlighting   |
| `-s, --session NUM`     | Select a log by its number from `cclog -l`            |
| `-h, --help`            | Show help                                             |

## License

MIT
