import hashlib
import hmac
import io
import json
import unittest
from unittest.mock import patch

from adapters.whatsapp import (
    Accepted,
    WhatsAppConfig,
    delivery_status,
    send_template,
)


class ReceiptTests(unittest.TestCase):
    config = WhatsAppConfig("v25.0", "100000000000", "test-token", "15550100100")
    secret = b"fixture app secret"
    receipt = Accepted("wamid.TEST")

    def body(self, *statuses, sender=None):
        return json.dumps({
            "object": "whatsapp_business_account",
            "entry": [{"changes": [{"field": "messages", "value": {
                "metadata": {"phone_number_id": sender or self.config.phone_number_id},
                "statuses": list(statuses),
            }}]}],
        }).encode()

    def status(self, status, **fields):
        return {
            "id": self.receipt.message_id,
            "recipient_id": self.config.recipient,
            "status": status,
            **fields,
        }

    def read(self, body, signature=None):
        signed = "sha256=" + hmac.digest(self.secret, body, hashlib.sha256).hex()
        return delivery_status(
            self.config, self.receipt, body,
            signature=signed if signature is None else signature,
            app_secret=self.secret,
        )

    def test_signal_and_summary_templates_correlate_to_own_delivery(self):
        for purpose in ("signal", "research_summary"):
            with self.subTest(purpose=purpose), patch(
                "adapters.whatsapp._OPENER.open",
                return_value=io.BytesIO(b'{"messages":[{"id":"wamid.TEST"}]}'),
            ) as transport:
                accepted = send_template(
                    self.config, name=purpose, language="en_US",
                    body=("Example text",), url_suffixes={0: "items/example"},
                )
                self.assertEqual(accepted, self.receipt)
                self.assertEqual(json.loads(transport.call_args.args[0].data)["template"]["name"], purpose)
                self.assertEqual(self.read(self.body(self.status("sent"))), "sent")
                self.assertEqual(self.read(self.body(self.status("delivered"))), "delivered")
                transport.assert_called_once()

    def test_unrelated_statuses_cannot_confirm_delivery(self):
        statuses = self.body(
            self.status("delivered", id="wamid.OTHER"),
            self.status("read", recipient_id="15550100099"),
        )
        self.assertIsNone(self.read(statuses))
        self.assertIsNone(self.read(self.body(self.status("read"), sender="777")))

    def test_progress_is_monotonic_within_a_batch(self):
        self.assertEqual(self.read(self.body(
            self.status("read"), self.status("sent"), self.status("read")
        )), "read")
        self.assertEqual(self.read(self.body(self.status("failed"))), "failed")

    def test_invalid_signature_and_payload_are_rejected(self):
        body = self.body(self.status("delivered"))
        with self.assertRaisesRegex(ValueError, "signature"):
            self.read(body, signature="sha256=" + "0" * 64)
        for invalid in (b"{", b"[]", b'{"object":"whatsapp_business_account","entry":{}}'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.read(invalid)
