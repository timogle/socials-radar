# Context Radar

**Your 24/7 personal radar for X and Reddit.**

Context Radar finds early AI signals in the accounts and communities you choose, then ranks them against your projects, research, and interests. Get a private feed and Telegram alerts that explain what happened, why it matters to you, and what you could do next.

**Any model. Any topic. Any context.** Start with AI releases, research, and developer tools. Change the topic whenever your interests change. Use your preferred model and the context you approve, whether it lives in project files, agent threads, a Markdown vault, or a knowledge base.

## Quick start

Send this to an agent with access to your workspace and this repository.

> Set up Context Radar for me from https://github.com/con8ntent-jpg/context-radar. Read PROMPT.md first. Start with AI and use my approved projects, notes, and interests to rank signals. Ask me which X and Reddit sources to connect, what context you may use, and where to deliver results in Telegram. Use the model available in this workspace. Show me a sample signal and verify the first delivery before enabling 24/7 monitoring.

Start in Claude Code, Codex, BB, or another coding agent that can read the repo, edit your workspace, and run setup commands. The [installation prompt](PROMPT.md) guides the agent through configuring or implementing the collector, ranking pipeline, scheduler, and private feed in your environment.

Your agent should first show you a **sample signal** with a source link, a reason it matches your context, and a possible next step. After you approve a limited live run, verify that a message reaches your Telegram chat and opens the correct card. Then enable the schedule. The [acceptance checks](docs/architecture.md#acceptance-checks) cover retries and delivery.

## What a signal looks like

> **A new AI SDK adds resumable agent jobs.**
>
> **Why it matters to you** · Your research worker currently restarts long jobs after a crash.
>
> **What to try** · Run one existing job with a forced restart and check whether it resumes without repeating completed work.

An actual signal includes links to its evidence. This example is illustrative.

## How the radar works

1. **Monitor X and Reddit around the clock.** Collect available posts from your X follows and approved Reddit communities. Once scheduled, the radar checks for updates at the cadence you set, even when you are offline.
2. **Filter the noise.** Group posts about the same event across sources and keep the evidence links. Rank candidates by relevance to your current work and interests, novelty, impact, and what it would take to verify them.
3. **Read what matters to you.** Browse the private feed anytime and get selected signals in Telegram. Telegram opens the selected signal's edition. Use **Reset Filters** to return to the full archive. Rate signals to inform later rankings or dismiss a signal from the Mini App.
4. **Go deeper on demand.** Ask your agent to check the primary source and community reaction and propose concrete ways to use the finding. The action creates a Todo task and starts research through your configured agent. It sends a Telegram summary with a link to the full report and closes the task after Telegram accepts the summary.

The setup can also sync your X bookmarks, posts, available replies, and engagement snapshots to your knowledge store for later search.

## Configuration

- **Topics.** Use AI as a starting point or define another topic in plain language. Choose which sources and themes belong in the radar.
- **Context.** Approve the projects, threads, notes, or knowledge sources the radar can read. The context reader and knowledge writer can use different stores.
- **Models.** Use a compatible local or hosted model from your agent environment. Choose models per stage without changing the source or delivery adapters.
- **Access.** Configure authorized read access for the sources you enable, your Telegram bot and private chat, and an execution host for scheduled runs. Collection follows source permissions, available history, and rate limits. Keep credentials in your workspace's secrets manager. The example configuration leaves scheduling and delivery off until setup.

## Repository guide

- [PROMPT.md](PROMPT.md) is the agent's installation entry point.
- [config.example.toml](config.example.toml) lists the settings your agent fills in for your deployment.
- [Architecture](docs/architecture.md) defines source, context, model, and delivery contracts.
- [Telegram setup](docs/delivery.md) explains the `/start` welcome message, signal actions, Mini App links, and delivery verification.
- [Todo setup](docs/todo.md) explains how Claude Code, Codex, and BB can run the same Todo CLI. BB can also use its native sidebar plugin.

## Contributing and license

Run `make check` from the repository root. See [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [SECURITY.md](SECURITY.md). Context Radar is [MIT-licensed](LICENSE). The bundled Todo plugin retains its [upstream MIT license](vendor/todo/LICENSE).
