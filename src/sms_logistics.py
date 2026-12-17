"""Approved logistics SMS templates and the small Infrai transport boundary."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status


@dataclass(frozen=True)
class ShipmentEvent:
    tracking_number: str
    event: str
    city: str
    proof_of_delivery_file: str | None = None
    exception_note: str | None = None


@dataclass(frozen=True)
class ApprovedSms:
    name: str
    signature: str
    body: str


def choose_sms(event: ShipmentEvent) -> ApprovedSms:
    """Apply the approval rule: exceptions take priority over routine updates."""
    if event.exception_note:
        body = f"Shipment {event.tracking_number} needs attention: {event.exception_note}."
        return ApprovedSms("shipment-exception", "Northstar Logistics", body)
    if event.proof_of_delivery_file:
        body = f"Shipment {event.tracking_number} was delivered in {event.city}."
        return ApprovedSms("proof-of-delivery", "Northstar Logistics", body)
    body = f"Shipment {event.tracking_number}: {event.event} in {event.city}."
    return ApprovedSms("shipment-update", "Northstar Logistics", body)


class InfraiSmsClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc") -> None:
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def send_approved(self, phone: str, message: ApprovedSms, request_id: str) -> dict[str, Any]:
        payload = {
            "messages": [{"to": phone, "message": f"[{message.signature}] {message.body}"}]
        }
        return self._request("/v1/sms/batch/send", payload, request_id)

    def _request(self, path: str, payload: dict[str, Any], request_id: str) -> dict[str, Any]:
        for attempt in range(4):
            request = urllib.request.Request(
                self.base_url + path,
                data=json.dumps(payload).encode("utf-8"),
                method="POST",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "Idempotency-Key": request_id,
                },
            )
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    status = response.status
                    raw = response.read().decode("utf-8")
                    retry_after = response.headers.get("Retry-After")
            except urllib.error.HTTPError as error:
                status = error.code
                raw = error.read().decode("utf-8")
                retry_after = error.headers.get("Retry-After")
            except urllib.error.URLError as error:
                if attempt == 3:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            envelope = json.loads(raw)
            if status == 429:
                delay = float(retry_after) if retry_after else 2**attempt
                time.sleep(delay)
                continue
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, status)
            return envelope
        raise RuntimeError("request retry limit reached")
