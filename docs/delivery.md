# Telegram delivery

The feed and research worker queue messages in a durable outbox. Bind the recipient chat in private deployment configuration. Keep tokens, signed session data, and chat IDs out of the repository.

Create or select an operator-owned bot. Confirm the operator has started a private chat and bind the verified chat ID. Use one poller or a verified webhook. Send a separate message per signal. Buttons can submit positive or negative feedback and open the Mini App on the signal card. The backend validates signed Mini App init data, checks its age and the owner account, and validates the signal before authorizing an action. For ordinary browser access, use the deployment's identity provider or a one-time bot-assisted login.

Research summaries include an HTTPS link to the authenticated full report. Record Telegram's successful send response with its message ID. Treat it as provider acceptance. [Bot API](https://core.telegram.org/bots/api) · [Mini Apps](https://core.telegram.org/bots/webapps)

## Link to a signal in the feed

Send a link to the authenticated archive with a stable signal locator, such as `/feed?edition=<edition-id>&signal=<signal-id>` under the deployment's HTTPS origin. Use the edition and signal IDs to find the target card and bring it into view. Render the same archive as a normal visit, with all published history available and newest editions first by default. When the archive is paginated, locate and load the target even if it is outside the first page. Clear or bypass a saved date filter when needed to reveal the target.

Preserve links already posted in Telegram when upgrading a deployment. Legacy edition or single-signal routes can render the same archive directly or redirect to its focused URL while preserving the target. If legacy links use a fragment, preserve it in the destination or resolve it in the browser. Keep the target across any authentication step.

## Verify delivery

Send a test signal and a research summary to the authorized chat. Open a link to an older signal and verify that the correct card is in view, with editions before and after it still reachable. Repeat with a legacy Telegram link if the deployment has one. Open the summary link and verify it leads to the expected research thread. Confirm that the recorded summary message ID gates Todo completion. Simulate a task closure failure and retry closure without sending another summary.
