import hmac
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener


@dataclass(frozen=True)
class WhatsAppConfig:
    api_version: str
    phone_number_id: str
    access_token: str = field(repr=False)
    recipient: str

    def __post_init__(self):
        if not re.fullmatch(r"v[0-9]+\.[0-9]+", self.api_version):
            raise ValueError("Invalid API version")
        if not re.fullmatch(r"[0-9]{1,32}", self.phone_number_id):
            raise ValueError("Invalid phone number ID")
        if not re.fullmatch(r"[!-~]+", self.access_token):
            raise ValueError("Invalid access token")
        if not re.fullmatch(r"[1-9][0-9]{5,14}", self.recipient):
            raise ValueError("Expected a recipient number in international format without +")


@dataclass(frozen=True)
class Accepted:
    message_id: str


@dataclass(frozen=True)
class Rejected:
    status: int


@dataclass(frozen=True)
class Ambiguous:
    pass


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = build_opener(_NoRedirect())
_MAX_RESPONSE_BYTES = 65536


def send_template(
    config: WhatsAppConfig,
    *,
    name: str,
    language: str,
    body: Sequence[str] = (),
    url_suffixes: Mapping[int, str] | None = None,
) -> Accepted | Rejected | Ambiguous:
    if not re.fullmatch(r"[a-z0-9_]+", name):
        raise ValueError("Invalid template name")
    if not re.fullmatch(r"[a-z]{2,3}(?:_[A-Z]{2})?", language):
        raise ValueError("Invalid template language")
    if isinstance(body, (str, bytes)) or any(not isinstance(text, str) for text in body):
        raise ValueError("Template body expects a sequence of strings")

    components = []
    if body:
        components.append({
            "type": "body",
            "parameters": [{"type": "text", "text": text} for text in body],
        })

    for index, suffix in (url_suffixes or {}).items():
        if type(index) is not int or index < 0:
            raise ValueError("Invalid URL button index")
        if not re.fullmatch(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*", suffix):
            raise ValueError("Invalid URL button suffix")
        components.append({
            "type": "button",
            "sub_type": "url",
            "index": str(index),
            "parameters": [{"type": "text", "text": suffix}],
        })

    template = {"name": name, "language": {"code": language}}
    if components:
        template["components"] = components

    request = Request(
        f"https://graph.facebook.com/{config.api_version}/{config.phone_number_id}/messages",
        method="POST",
        headers={
            "Authorization": f"Bearer {config.access_token}",
            "Content-Type": "application/json",
        },
        data=json.dumps({
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": config.recipient,
            "type": "template",
            "template": template,
        }).encode("utf-8"),
    )

    try:
        with _OPENER.open(request, timeout=15) as response:
            raw = response.read(_MAX_RESPONSE_BYTES + 1)
    except HTTPError as error:
        error.close()
        if 400 <= error.code < 500 and error.code != 408:
            return Rejected(error.code)
        return Ambiguous()
    except (OSError, HTTPException):
        return Ambiguous()

    if len(raw) > _MAX_RESPONSE_BYTES:
        return Ambiguous()
    try:
        response_id = json.loads(raw)["messages"][0]["id"]
    except (ValueError, TypeError, KeyError, IndexError):
        return Ambiguous()
    if isinstance(response_id, str) and re.fullmatch(r"wamid\.[A-Za-z0-9_+/=-]{1,512}", response_id):
        return Accepted(response_id)
    return Ambiguous()


def delivery_status(
    config: WhatsAppConfig,
    receipt: Accepted,
    raw_body: bytes,
    *,
    signature: str,
    app_secret: bytes,
) -> str | None:
    if not app_secret or not re.fullmatch(r"sha256=[0-9a-f]{64}", signature):
        raise ValueError("Invalid webhook signature")

    expected = "sha256=" + hmac.digest(app_secret, raw_body, "sha256").hex()
    if not hmac.compare_digest(signature, expected):
        raise ValueError("Invalid webhook signature")

    try:
        payload = json.loads(raw_body)
        if payload["object"] != "whatsapp_business_account":
            return None
        entries = payload["entry"]
        if not isinstance(entries, list):
            raise TypeError
        observed = set()
        for entry in entries:
            for change in entry["changes"]:
                if change["field"] != "messages":
                    continue
                value = change["value"]
                if value["metadata"]["phone_number_id"] != config.phone_number_id:
                    continue
                for status in value.get("statuses", ()):
                    if (
                        status.get("id") == receipt.message_id
                        and status.get("recipient_id") == config.recipient
                        and isinstance(status.get("status"), str)
                    ):
                        observed.add(status["status"])
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        raise ValueError("Invalid WhatsApp webhook body") from None

    return next(
        (status for status in ("read", "delivered", "failed", "sent") if status in observed),
        None,
    )
