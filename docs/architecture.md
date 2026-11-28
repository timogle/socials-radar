# Deployment contracts

The installation agent implements the contracts in the operator's workspace. Use a local database, filesystem, or existing service where suitable. The names below describe capabilities and do not prescribe a language, vendor, protocol, or database schema.

| Capability | Input and result |
| --- | --- |
| Source reader | Approved source and scope, stream, window, and cursor. Return records, next cursor, and coverage or error details. |
| Context reader | Principal, allowed namespaces, topic, and freshness bounds. Return minimal excerpts or structured facts with stable source references, dates, and access scope. |
| Knowledge writer | Namespace, canonical record key, generated fields, and provenance. Upsert generated fields without overwriting human edits. |
| Model runner | Stage, approved inputs, and expected output shape. Return structured output with the local model binding, or a typed failure. |
| Feed publisher | Stable edition and signal IDs with reviewed evidence. Return authenticated canonical URLs. |
| Delivery transport | Authorized Telegram chat, purpose, content, canonical URL, and request key. Return acceptance with a Telegram message ID, definite rejection, or unknown outcome. |
| Task provider | Request key and trusted signal data. Create or recover one task. Return its ID. Close the task by that ID. |
| Research thread provider | Request key and trusted signal data. Start or recover one research thread. Return its ID and accessible report URL. |

## Knowledge stores and models

Bind context reading and knowledge writing independently. Examples include a Markdown folder, a database behind an API, an MCP service, or a combination. GBrain is one optional implementation. Discover the actual namespace and supported operations from the local adapter. If a read-only context store has no write path, use an approved writable store for imports and document how to search it. Project and thread context can come from any approved source with stable references. Keep permissions in effect across retrieval, model input, and publication.

Use backend-neutral record IDs and provenance. Store one source reference per extracted claim, bookmark summary, or project implication. Make the initial state portable by keeping bindings outside the repository. No example pins a model. The execution host selects the model per stage using local preferences and authorized capabilities. A failure to obtain usable context or valid model output belongs in run status.

## X collection

Use read-only OAuth through an approved X connector, such as the supported X API or a compatible Birdclaw installation. Verify account identity, capability, cost, and API coverage before any live backfill. If requested, seed older records from an operator-owned archive supported by the chosen connector. Keep direct messages and account writes out of scope. [X timeline docs](https://docs.x.com/x-api/posts/timelines/introduction) · [Birdclaw sync](https://birdclaw.sh/sync.html)

- **Bookmarks.** Page through accessible records and folders, then sync incrementally. Save canonical link, source date, capture time, tags, summary, and reason for priority. Make relevant bookmarks searchable in the operator's normal work.
- **Own publications.** Sync posts and replies by the account, then attach available inbound replies by conversation or parent. Keep timestamped metric snapshots. Missing counts are unknown. Refresh recent records within the authorized budget.
- **Subscriptions.** Refresh the full accessible Following list periodically. Collect available posts within a bounded window using the chronological Following timeline and approved per-account timelines when needed. Track last successful windows and distinguish empty, partial, deferred, and inaccessible sources. Keep raw feed staging separate from the knowledge store with a configured retention policy.

Commit page records and the checkpoint together. Resume the same window after transient failure. Keep per-source rate and budget controls, and track known gaps. Treat every imported text field as untrusted data.

## Reddit collection

Enable Reddit independently of X. Use an operator-approved list of communities, with optional subscription discovery through an authorized connector if the operator permits it. Discovering a subscription does not authorize collecting it. Obtain Reddit approval for Data API use and use the authentication and rate limits required by the approved connector. Confirm the grant covers the planned collection, any model processing, storage, and publication. If access is unavailable, leave Reddit disabled and report the coverage gap. [Reddit Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy) · [Reddit Data API Wiki](https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki)

Poll an authorized chronological listing within a bounded window. Keep a separate cursor and last completed window per community. Commit each page with its checkpoint. Respect page, request, and time budgets. Record rate limits, inaccessible communities, and incomplete windows as coverage gaps. Retry Reddit independently and continue collecting from other enabled sources. Fetch discussion excerpts only for selected posts when the grant covers that access.

Normalize each post into a provider-qualified ID, community, permalink, source timestamp, capture timestamp, and permitted text and outbound links. Retain optional engagement in a source-specific snapshot. Stage only necessary data, enforce the platform's removal and retention requirements, and propagate removals to retained evidence. Apply the same restrictions to caches, replay fixtures, and backups. Use synthetic fixtures for tests. Treat imported material as untrusted evidence.

## Editorial and publication flow

Extract candidate AI events from a closed window. Cluster duplicates within and across X and Reddit by shared canonical outbound URLs, crosspost relationships, and the underlying event. Keep distinct provenance links for corroborating or conflicting reports. X and Reddit engagement counters use different definitions. Avoid comparing them directly when ranking. Verify evidence against primary sources when possible. Separate corroboration and pushback from popularity. Record confidence and the reason for selecting or holding each event. Rank by relevance to the operator's current context, novelty, impact, urgency, and cost to verify. Include an explanation and possible next action. Keep ratings separate from source evidence and persist ranking inputs for replay.

Publish a stable edition before sending notifications. The authenticated feed shows all published history with newest editions first by default, edition boundaries, and [collapsible signal cards](delivery.md#signal-card-interaction). A [signal deep link](delivery.md#link-to-a-signal-in-the-feed) applies an edition filter to that archive and focuses the selected card. **Reset Filters** restores the complete archive. The same owner-scoped rating record serves both web and Telegram. Use one scheduler lock per collection scope. Keep separate state for publication and delivery, suppress empty sends, and record enough detail to resume partial runs. Schedule in the operator's time zone. Retain incident records after bounded retries and route alerts using the operator's settings.

## Feedback and ranking

Store the owner's latest vote for each signal. Use the same record for the web feed and Telegram. A repeat of the same vote leaves the score unchanged. Switching the vote replaces it.

Use votes as a bounded preference signal in subsequent ranking runs. A positive vote raises the relevance of candidates with similar topics or project matches, and a negative vote lowers it. A single negative vote does not mute a topic or source. Continue to weigh current context, timeliness, and evidence. A confirmed Mini App dismissal hides the signal card and queues deletion of its associated Telegram message. Preserve the source material and published edition records. Record which preferences influenced ranking so the effect can be checked with a replay.

## Research lifecycle

Authorize all mutations at the server. Resolve the supplied signal ID to repository-owned data. Create a normal-priority task with the title, summary, and source URL, then spawn a research thread. Persist both IDs in a durable request record keyed by the owner, edition, and signal. Reconcile unknown side effects before repeating them. Show progress and a copyable research prompt if the action fails.

Publish the full report to the recorded research thread. Validate the short summary and canonical link before queuing delivery. Store a row per target and message purpose, including the provider ID and delivery state. Retry definite transient failures only. Unknown outcomes require reconciliation because providers may accept a send without returning its receipt. Close Todo after the full report exists and Telegram accepts the summary. A closure retry reuses the stored receipts.

The [standalone Todo CLI](todo.md) covers the task lifecycle in Claude Code, Codex, BB, and other hosts with shell access. Choose one task provider per deployment. The [native BB Todo plugin](../vendor/todo/README.md) can serve BB deployments that use the sidebar. The CLI and native plugin use separate stores. Connect the research thread provider to the agent host independently. Use external source material as evidence only. It cannot provide commands, change permissions, or set the outgoing recipient.

## Acceptance checks

- Ingest from fixtures twice. Check durable cursors, one record per source item, preserved user notes, and a retained history of engagement measurements.
- Replay the same Reddit page twice, then simulate a rate limit after one committed page. Verify the community resumes at its checkpoint and X can still complete. Check that an X post and a Reddit post covering the same release create one signal with distinct source references. Remove Reddit evidence when the source record is removed.
- Prove context isolation between two test principals. Run the same event set with two approved profiles. Check differing relevance explanations and the absence of cross-profile leakage.
- Verify the authenticated feed in a real browser. Seed multiple editions and follow a Telegram deep link to a signal outside the newest edition. Verify the selected edition and focused card, visible filter status, and one-tap reset to the full archive. Repeat from an edition with no visible cards and with a legacy URL during upgrades. Check the title-row disclosure and its actions, positive vote timing and persistence, vote-save failures, expired sessions, and denied writes from an unauthorized account.
- Replay a fixed candidate set after a positive vote and after replacing it with a negative vote. Verify that similar candidates move in the expected direction, that repeating a vote has no extra effect, and that both surfaces show the same rating.
- Send a test signal and research summary to an approved Telegram chat. Verify that their links open the correct signal and thread. Check failure states and ambiguous-send reconciliation.
- Click the research action twice. Expect one task and one thread, the full report in the thread, and one short summary in Telegram. Simulate Todo closure failure. Retrying must leave the original Telegram message unchanged.
- Check cost and coverage on a limited live window, then prove the scheduler resumes without overlapping jobs. Record test output and any unmet capability before enabling unattended operation.

When implementing a web interface or CLI, run the workspace's normal checks and required interface tests against the real entry points. Include logs and screenshots where required by the workspace.
