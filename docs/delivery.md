# Delivery adapters

Enable Telegram, WhatsApp, or both. The deployer binds recipients in private configuration. The feed and research worker publish channel-neutral messages to a durable outbox. They never select a destination from post content. Keep tokens, signed session data, template configuration, and recipient IDs out of the repository.

## Telegram

Create or select an operator-owned bot. Confirm the operator has started a private chat and bind the verified chat ID. Use one poller or a verified webhook. Send a separate message per signal. Buttons can submit positive or negative feedback and open the Mini App on the signal card. The backend validates signed Mini App init data, checks its age and the owner account, and validates the signal before authorizing an action. For ordinary browser access, use the deployment's identity provider or a one-time bot-assisted login.

Research summaries include an HTTPS link to the authenticated full report. Record Telegram's successful send response with its message ID. Treat it as provider acceptance. [Bot API](https://core.telegram.org/bots/api) · [Mini Apps](https://core.telegram.org/bots/webapps)

## WhatsApp

Use the official WhatsApp Business Platform Cloud API. Set up a WhatsApp Business Account, a sender phone number ID, an access token with messaging access, and a recipient that has opted in. Check current platform limits, pricing, and templates before sending. Store the access token in a secrets manager. Choose a supported Graph API version in deployment configuration.

Scheduled signals and summaries can arrive outside the 24-hour customer service window. Prepare approved templates for both message purposes and configure each exact template name, language, ordered body parameters, and URL button position. Use a public HTTPS origin with application authentication. Configure the URL button's static prefix in Meta and pass only its approved dynamic suffix. Template limits can require a summary shorter than 300 words. Keep the full report in BB and link to it through the authenticated site if the template requires a fixed link prefix. Use that site for ratings and research actions. It is also the fallback when interactive capabilities are unavailable.

The reference Python transport submits approved templates and returns the send outcome. The caller owns template mapping, consent, state, and scheduling. API acceptance assigns a message ID but does not prove delivery. For the default WhatsApp completion policy, subscribe to message status events, validate the webhook signature over the raw body, bind events to the configured sender and recipient, deduplicate them, and wait for the matching delivered or read status. Failed and unknown deliveries stay visible and keep required tasks open. Keep alternate channels independent.

Start with Meta's test number and a permitted recipient. Verify receipt of each template, authenticated link navigation, and status handling before enabling production sends. [WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview)

### Reference transport interface

Import `WhatsAppConfig` and `send_template` from `adapters.whatsapp`. Bind the API version, business phone number ID, access token, and approved recipient once per destination. Call `send_template` with the approved name, language, positional body fields, and a map from zero-based URL button indices to relative path suffixes. Consume `Accepted(message_id)`, `Rejected(status)`, or `Ambiguous()`. The transport does not retry. Persist its result against the outbox item and correlate the message ID with later delivery events. Use path-safe opaque IDs for template URLs.

Use `delivery_status` to correlate a signed WhatsApp callback with an accepted message. Pass the original request bytes, the `X-Hub-Signature-256` header, and the Meta app secret. Invalid signatures or malformed payloads raise `ValueError`. Unrelated events return `None`. The helper matches the sender phone number ID, recipient number, and accepted message ID. Persist state monotonically across callbacks. A delayed sent or failed event must not undo delivered or read. The host handles HTTP subscription verification, request size limits, durable callback ingestion, and callbacks that arrive before the send receipt is persisted. [Meta status callback reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status/)

### Verify a deployment

Run `make check` for the offline send and signed callback scenarios. With Meta's test sender and a verified test recipient, send `hello_world` as a connectivity check. Confirm the message reaches the intended device. For complete verification, send one test signal and one research summary using the deployment's approved templates. Match their API message IDs to delivered or read callbacks, open both links, and confirm the task completes only after the summary receipt. API acceptance alone is not a delivery check.
