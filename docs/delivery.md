# Telegram delivery

The feed and research worker queue messages in a durable outbox. Bind the recipient chat in private deployment configuration. Keep tokens, signed session data, and chat IDs out of the repository.

Create or select an operator-owned bot. Confirm the operator has started a private chat and bind the verified chat ID. Use one poller or a verified webhook. Send a separate message per signal. Add the signal buttons listed below. The backend validates signed Mini App init data, checks its age and the owner account, and validates the signal before authorizing an action. For ordinary browser access, use the deployment's identity provider or a one-time bot-assisted login.

Research summaries include an HTTPS link to the authenticated full report. Record Telegram's successful send response with its message ID. Treat it as provider acceptance. [Bot API](https://core.telegram.org/bots/api) · [Mini Apps](https://core.telegram.org/bots/webapps)

## Start command

Register the `start` command in Telegram's slash menu with the description `Learn how Context Radar works`. Use the bot's command registration method and preserve any other commands for that scope. Handle bare `/start` in the authorized private chat by sending the plain-text [welcome message](../templates/telegram-start.txt). Read it from `delivery.telegram.start_message_file`, relative to the installation kit root when the path is relative. Report a missing or empty template during setup. Keep existing `/start <payload>` handlers for login or other deep links. A bare `/start` only shows the introduction. [Telegram commands](https://core.telegram.org/bots/features#commands) · [Deep linking](https://core.telegram.org/bots/features#deep-linking)

## Interface labels

Use English for labels, accessibility names, prompts, status messages, and errors in the web feed and bot. Use these labels consistently in the interface and welcome message.

| Surface | Label | Behavior |
| --- | --- | --- |
| Telegram and web | `+` (accessible name `Helpful`) | Record a positive vote. |
| Telegram and web | `−` (accessible name `Not helpful`) | Record a negative vote. In the Mini App, offer **Undo** before dismissing the card and syncing the dismissal to Telegram. |
| Telegram signal | `Open Feed` | Open the signal's edition and focus the selected card. |
| Web | `Filters` | Change the date range or sort order. |
| Web | `Reset Filters` | Clear the edition and date filters and restore the full archive with newest editions first. |
| Mini App | `Undo` | Cancel a pending negative vote and dismissal within three seconds. |
| Web | `Show Details` / `Hide Details` | Expand or collapse the signal's evidence and relevance explanation. |
| Web | `View Source` | Open the original post or supporting material. |
| Web | `Research` | Create or recover a Todo task and start a deeper investigation. |
| Telegram research summary | `View Full Report` | Open the full research report. |
| Web research fallback | `Copy Research Prompt` | Copy the prompt if the research action fails. |

Telegram inline vote buttons display only the symbols. Explain their meaning in the welcome message. In the web feed, expose both the accessible name and selected state. Use the shared [feedback rules](architecture.md#feedback-and-ranking).

## Link to a signal in the feed

Send a link to the authenticated archive with a stable signal locator, such as `/feed?edition=<edition-id>&signal=<signal-id>` under the deployment's HTTPS origin. Use the edition and signal IDs to find the target card and bring it into view. Use the normal archive view with an initial filter for the selected edition. Show **Filters**, a visible status naming the active edition, and **Reset Filters** above the cards. Keep the reset visible when the selected card is dismissed or the edition has no visible cards. Reset in place to all dates and editions with newest first. Offer newest and oldest sort orders and date ranges in the configured time zone. If the archive is paginated, load the selected edition and keep pagination available after reset. A direct visit without a signal link defaults to the full archive.

Preserve links already posted in Telegram when upgrading a deployment. Legacy edition or single-signal routes can render the same archive directly or redirect to its focused URL while preserving the target. If legacy links use a fragment, preserve it in the destination or resolve it in the browser. Keep the target across any authentication step.

## Sync a Mini App dismissal to Telegram

After the owner taps `−` in the Mini App, allow three seconds for **Undo**. During that window, keep the vote and deletion uncommitted. On expiry, save the vote through the authenticated backend. After confirmation, collapse the card with a short transition or hide it immediately if reduced motion is enabled. If the save fails, keep the card visible and report the error.

Record the bot, chat, message ID, edition, and signal when Telegram accepts the original send. Process confirmed Mini App dismissals against that association with the same bot. Queue deletion once per matching message, recheck that the dismissal is current before dispatch, and persist the outcome across retries. If Telegram confirms deletion or the message is already absent, record completion. Record permanent failures separately and keep the web dismissal intact. Telegram limits ordinary message deletion to messages sent less than 48 hours ago. The Telegram client controls any animation in the chat. [Telegram deleteMessage](https://core.telegram.org/bots/api#deletemessage)

## Verify delivery

Confirm `/start` appears in the Telegram slash menu and sends the English introduction in the authorized chat. If login uses a payload, verify that its existing route still works. Send a test signal and a research summary to the authorized chat. Open a link to an older signal. Verify the selected edition and card, the active-filter status, and one-tap reset to all editions, including from an empty edition. Repeat with a legacy link if the deployment has one. Dismiss a test card and tap **Undo** within three seconds. Verify no vote or deletion was committed. Dismiss it again and let the timer expire. Verify that the card disappears only after the save and that only its associated test message is deleted. Verify a failed or expired deletion leaves the web dismissal in place. Open the summary link and verify it leads to the expected research thread. Confirm that the recorded summary message ID gates Todo completion. Simulate a task closure failure and retry closure without sending another summary.
