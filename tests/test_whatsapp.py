import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from adapters.whatsapp import (
    Accepted,
    Ambiguous,
    Rejected,
    WhatsAppConfig,
    send_template,
)


class SendTemplateTests(unittest.TestCase):
    def setUp(self):
        self.config = WhatsAppConfig(
            api_version="v25.0",
            phone_number_id="100000000000",
            access_token="test-token",
            recipient="15550100100",
        )
        self.transport = self.enterContext(patch("adapters.whatsapp._OPENER.open"))

    def send(self):
        return send_template(
            self.config,
            name="new_report",
            language="en_US",
            body=("Example report",),
            url_suffixes={1: "reports/example"},
        )

    def test_sends_template_and_extracts_message_id(self):
        self.transport.return_value = io.BytesIO(
            b'{"messages":[{"id":"wamid.TEST"}]}'
        )
        self.assertEqual(self.send(), Accepted("wamid.TEST"))
        request = self.transport.call_args.args[0]
        self.assertEqual(
            request.full_url, "https://graph.facebook.com/v25.0/100000000000/messages"
        )
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertEqual(json.loads(request.data), {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": "15550100100",
            "type": "template",
            "template": {
                "name": "new_report",
                "language": {"code": "en_US"},
                "components": [
                    {"type": "body", "parameters": [
                        {"type": "text", "text": "Example report"},
                    ]},
                    {"type": "button", "sub_type": "url", "index": "1",
                     "parameters": [{"type": "text", "text": "reports/example"}]},
                ],
            },
        })

    def test_treats_rate_limit_as_rejection_without_exposing_response(self):
        self.transport.side_effect = HTTPError(
            "https://graph.facebook.com", 429, "secret", {}, io.BytesIO(b"secret")
        )
        self.assertEqual(self.send(), Rejected(429))
        self.transport.assert_called_once()

    def test_reports_uncertain_sends_without_retrying(self):
        for failure in (
            TimeoutError("secret"),
            URLError("secret"),
            HTTPError("https://graph.facebook.com", 503, "secret", {}, io.BytesIO()),
        ):
            with self.subTest(kind=type(failure).__name__):
                self.transport.reset_mock()
                self.transport.side_effect = failure
                self.assertIsInstance(self.send(), Ambiguous)
                self.transport.assert_called_once()

    def test_malformed_success_remains_ambiguous(self):
        for raw in (b"", b"[]", b'{"messages":[{"id":42}]}'):
            with self.subTest(raw=raw):
                self.transport.return_value = io.BytesIO(raw)
                self.assertIsInstance(self.send(), Ambiguous)

    def test_rejects_invalid_api_version_and_hides_token_from_repr(self):
        with self.assertRaisesRegex(ValueError, "Invalid API version"):
            WhatsAppConfig("../private", "100000000000", "test-token", "15550100100")
        self.assertNotIn("test-token", repr(self.config))

    def test_rejects_unsafe_button_value_before_sending(self):
        with self.assertRaisesRegex(ValueError, "Invalid URL button suffix"):
            send_template(
                self.config, name="new_report", language="en_US",
                url_suffixes={0: "//other.example/path"},
            )
        self.transport.assert_not_called()
