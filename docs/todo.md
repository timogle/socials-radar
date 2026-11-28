# Run Todo from any coding agent

The Todo CLI runs in Claude Code, Codex, BB, or any agent that can execute Python commands. It uses Python's SQLite support and stores tasks in a local database.

## Set up Todo

Choose an absolute database path in a private deployment directory outside the checkout. The directory must already exist and be writable by the agent. The CLI creates the database on first use. Use the same path in each agent session that should share the task list.

From the Context Radar repository root, add a test task and list the project's open tasks. Replace the example database path with your deployment path.

```sh
python3 scripts/todo.py --db /path/to/private/state/todo.sqlite3 add "Review the release notes" --project Radar --priority high
python3 scripts/todo.py --db /path/to/private/state/todo.sqlite3 list --project Radar
```

The add command returns a task object. The list command returns an array of task objects. Copy the task's integer ID from the result. Replace `1` below with that ID.

```sh
python3 scripts/todo.py --db /path/to/private/state/todo.sqlite3 done 1
python3 scripts/todo.py --db /path/to/private/state/todo.sqlite3 list --project Radar --all
```

The completed task appears in the second result. Use `undo ID` to reopen it. Run `scripts/todo.py` through Python with `--help` for command usage.

## Connect a Context Radar deployment

Record the absolute paths to the CLI and the database in the deployment settings. Invoke the CLI with an argument array. Pass task data as separate argument values.

- Use `add TITLE` with `--project`, `--priority`, and `--notes` to create a task. The default project is `Inbox`. Priorities are `high`, `normal`, and `low`, with `normal` as the default.
- Pass `--request-id` with a stable key for each research request. Replaying the same key with the original inputs returns the same task. Reusing the key with different inputs exits with an error.
- Use `list` for open tasks. Add `--project` to filter by project and `--all` to include completed tasks.
- Use `edit ID` to change the title, project, priority, or notes. Pass only the fields to change.
- Store the returned task ID with the research request. Run `done ID` after Telegram accepts the report summary.

Each task object contains `id`, `title`, `project`, `priority`, `notes`, and the boolean `done`. Check the exit code before reading stdout as JSON. Errors go to stderr and exit with a nonzero status.

Todo tracks tasks. The research thread and report link come from the configured agent host. For BB deployments that use the sidebar, choose the [native BB Todo plugin](../vendor/todo/README.md) as the task provider. It uses a separate database.
