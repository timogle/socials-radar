# BB Todo

Todo adds a project-based task list to the BB sidebar, the `todo_add` and
`todo_list` agent tools, and the `bb todo` command. A task has a title,
priority, optional notes, and a source thread when available. The project
defaults to the calling thread's project or to `Inbox`.

## Install

Use a compatible Todo plugin if your BB already has one. Otherwise, run the
following commands from this directory on your BB host. Check the BB and SDK
requirements in [package.json](package.json).

```sh
npm ci
bb plugin build .
bb plugin install .
bb todo list
```

Use the [Todo skill](skills/todo/SKILL.md) for the agent commands.

## Upstream

This copy is based on [Eugene Bisovka's Todo plugin at revision 8a9f9a6](https://github.com/bisovka-labs/bb-plugins/tree/8a9f9a6c039bf7cff1cd06b5faa6f909d45c9f21/todo).
Context Radar translates the interface, messages, and instructions into English.
The [upstream MIT license](LICENSE) applies to this copy.
