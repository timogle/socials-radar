# Context Radar

Context Radar is an agent installation kit for a personal AI research feed. Give the kit to an agent in your workspace. It builds a deployment around your approved X and Reddit sources, work context, and chosen delivery channels.

The kit includes the installation prompt, adapter contracts, an English-language BB Todo plugin, and a Python reference transport for WhatsApp Cloud API. Your agent implements and deploys the collector, analysis pipeline, and web app in your environment.

## What it sets up

- Import X bookmarks into your knowledge store with summaries, priorities, and links to relevant work.
- Archive your X posts and available replies with timestamped engagement snapshots.
- Turn available posts from your X subscriptions and approved Reddit communities into deduplicated AI signals. Enable either source independently. Rank them using your approved projects, threads, notes, and feedback.
- Publish a private feed. Deliver signals and research summaries through Telegram, WhatsApp, or both. Both channels can link to the same authenticated feed.
- From a signal, queue a normal-priority Todo and start a research thread. Get a delivery summary of up to 300 words. Read the full analysis in the thread. Close Todo after the required delivery confirmation.

## Start here

1. Clone or download this repository into a workspace your agent can read.
2. In BB or another agent host, open the project where you want to run Context Radar.
3. Send the agent: “Read PROMPT.md and install Context Radar in this workspace. Start with discovery.”
4. Connect only the accounts and sources you want to use. Supply credentials through your host's secure input or secrets manager. Start with a synthetic run and a limited live pilot before enabling the schedule.

The [installation prompt](PROMPT.md) is the entry point. See [architecture](docs/architecture.md) for adapter contracts, [delivery](docs/delivery.md) for Telegram and WhatsApp setup, and [example bindings](config.example.toml) for the decisions your agent records. GBrain, a Markdown vault, and an internal API are examples of knowledge stores. A backend can be used if it can meet the selected capability contract.

## Development

Run `make check` with Python 3.11 or later. For Todo, see the [vendored plugin notes](vendor/todo/README.md). See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [LICENSE](LICENSE).

The Context Radar files are MIT-licensed. The localized Todo plugin retains its [upstream MIT license](vendor/todo/LICENSE).
