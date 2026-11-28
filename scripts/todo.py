import argparse
import hashlib
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path


FIELDS = ("title", "project", "priority", "notes")
PRIORITIES = ("high", "normal", "low")
SELECT_TASK = "SELECT id, title, project, priority, notes, done FROM tasks"


def nonempty(value):
    value = value.strip()
    if not value:
        raise argparse.ArgumentTypeError("expected a nonempty value")
    return value


def task_id(value):
    identifier = int(value)
    if not 0 < identifier < 2**63:
        raise argparse.ArgumentTypeError("expected a positive SQLite task ID")
    return identifier


def task_fields(parser, *, editing):
    if editing:
        parser.add_argument("--title", type=nonempty)
    else:
        parser.add_argument("title", type=nonempty)
    parser.add_argument("--project", type=nonempty, default=None if editing else "Inbox")
    parser.add_argument("--priority", choices=PRIORITIES, default=None if editing else "normal")
    parser.add_argument("--notes", default=None if editing else "")


def parse_args():
    parser = argparse.ArgumentParser(description="Manage a local Todo list and print JSON.")
    parser.add_argument("--db", required=True, type=Path, help="path to the task database")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="add a task or recover a previously added task")
    task_fields(add, editing=False)
    add.add_argument("--request-id", type=nonempty)
    listing = commands.add_parser("list", help="list open tasks")
    listing.add_argument("--project", type=nonempty)
    listing.add_argument("--all", action="store_true", help="include completed tasks")
    for name in ("done", "undo", "edit"):
        command = commands.add_parser(name)
        command.add_argument("id", type=task_id)
        if name == "edit":
            task_fields(command, editing=True)
    args = parser.parse_args()
    if args.command == "edit" and all(getattr(args, field) is None for field in FIELDS):
        parser.error("edit requires at least one field")
    return args


def task_json(row):
    task = dict(row)
    task["done"] = bool(task["done"])
    return task


def read_task(database, identifier):
    row = database.execute(SELECT_TASK + " WHERE id = ?", (identifier,)).fetchone()
    if row is None:
        raise ValueError("task not found")
    return task_json(row)


def add_task(database, args):
    fields = tuple(getattr(args, field) for field in FIELDS)
    fingerprint = hashlib.sha256(json.dumps(fields).encode()).hexdigest()
    database.execute(
        """
        INSERT INTO tasks (title, project, priority, notes, request_id, request_fingerprint)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT (request_id) DO NOTHING
        """,
        (*fields, args.request_id, fingerprint),
    )
    if args.request_id is None:
        identifier = database.execute("SELECT last_insert_rowid()").fetchone()[0]
    else:
        request = database.execute(
            "SELECT id, request_fingerprint FROM tasks WHERE request_id = ?",
            (args.request_id,),
        ).fetchone()
        if request["request_fingerprint"] != fingerprint:
            raise ValueError("request ID already used with different task details")
        identifier = request["id"]
    return read_task(database, identifier)


def execute(database, args):
    if args.command == "list":
        rows = database.execute(
            SELECT_TASK + """
            WHERE (? OR NOT done) AND (? IS NULL OR project = ?)
            ORDER BY id
            """,
            (args.all, args.project, args.project),
        )
        return [task_json(row) for row in rows]
    if args.command == "add":
        return add_task(database, args)
    if args.command == "edit":
        database.execute(
            """
            UPDATE tasks SET title = coalesce(?, title), project = coalesce(?, project),
            priority = coalesce(?, priority), notes = coalesce(?, notes) WHERE id = ?
            """,
            (*(getattr(args, field) for field in FIELDS), args.id),
        )
    else:
        database.execute("UPDATE tasks SET done = ? WHERE id = ?", (args.command == "done", args.id))
    return read_task(database, args.id)


def main():
    args = parse_args()
    os.umask(0o077)
    try:
        with closing(sqlite3.connect(args.db, timeout=10)) as database, database:
            database.row_factory = sqlite3.Row
            database.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    project TEXT NOT NULL,
                    priority TEXT NOT NULL CHECK (priority IN ('high', 'normal', 'low')),
                    notes TEXT NOT NULL,
                    done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),
                    request_id TEXT UNIQUE,
                    request_fingerprint TEXT NOT NULL
                )
                """
            )
            result = execute(database, args)
    except ValueError as error:
        raise SystemExit(str(error)) from None
    except sqlite3.Error:
        raise SystemExit("could not read or write the task database") from None
    print(json.dumps(result))


if __name__ == "__main__":
    main()
