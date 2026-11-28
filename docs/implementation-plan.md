# Installation kit plan

1. Establish the portable installation prompt, context adapter contracts, example bindings, and contribution and disclosure policies.
2. Localize the vendored Todo plugin and document scheduled collection from X and Reddit.
3. Document Telegram delivery and confirm that the example configuration leaves scheduling and external delivery disabled until setup.

## Standalone Todo

- Use a Python CLI with a workspace-owned SQLite file. Keep the optional BB provider and its storage separate. A shared service would introduce hosting and authentication requirements for an otherwise local task list.
- Implement the JSON task lifecycle and idempotent add, then verify it through subprocess tests and the terminal interface. Document direct invocation from any agent host in parallel.

## English interface and Telegram introduction

- Audit tracked files and localized UI, including locale-specific date formatting.
- Define the shared English action labels and configurable Telegram welcome text. Verify template loading and document the deployment checks for the command and ranking feedback.

## Signal card interaction

- Use a title-row chevron for disclosure. Keep the evidence, source, and research actions in the expanded panel.
- Verify the positive vote delay, saved state after reload, and recovery on failure. Run the browser checks after the card and voting changes.

## Mini App interaction update

- Update the install prompt, feed contract, and welcome message together. Preserve legacy links and test the selected edition, filter reset, and synchronized dismissal during deployment.

## English date fields

- Keep date range entry and validation in English in web and Mini App clients. Verify the hint, range, and reset in a non-English browser locale.
