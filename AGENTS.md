# Context Radar contributor instructions

Use English for documentation, source comments in vendored code, and interface strings. Run `make check` before committing. Keep first-party source free of comments. Keep account data, credentials, exports, live traces, and local bindings outside the repository. Preserve third-party attribution and scope changes to vendor/todo to localization and compatibility. The repository contains an installation kit. Runtime deployments belong in the operator's own environment.

## Publish verified changes

After `make check` and all other required checks pass, commit the task's changes and push the current task branch to its configured upstream on GitHub. If there is no upstream, push the branch to `origin` under the same name. Skip the push when the user asks to keep the work local. Use a normal push and verify the remote commit matches the local commit.
