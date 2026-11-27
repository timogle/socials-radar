# Telegram delivery

The feed and research worker queue messages in a durable outbox. Bind the recipient chat in private deployment configuration. Keep tokens, signed session data, and chat IDs out of the repository.

Create or select an operator-owned bot. Confirm the operator has started a private chat and bind the verified chat ID. Use one poller or a verified webhook. Send a separate message per signal. Buttons can submit positive or negative feedback and open the Mini App on the signal card. The backend validates signed Mini App init data, checks its age and the owner account, and validates the signal before authorizing an action. For ordinary browser access, use the deployment's identity provider or a one-time bot-assisted login.

Research summaries include an HTTPS link to the authenticated full report. Record Telegram's successful send response with its message ID. Treat it as provider acceptance. [Bot API](https://core.telegram.org/bots/api) · [Mini Apps](https://core.telegram.org/bots/webapps)

## Verify delivery

Send a test signal and a research summary to the authorized chat. Open both links and verify they lead to the expected signal card and research thread. Confirm that the recorded summary message ID gates Todo completion. Simulate a task closure failure and retry closure without sending another summary.
