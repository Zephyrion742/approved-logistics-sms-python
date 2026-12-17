import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from sms_logistics import ShipmentEvent, choose_sms


def test_exception_has_priority_over_proof_of_delivery() -> None:
    event = ShipmentEvent(
        tracking_number="NS-2048",
        event="delivery attempt",
        city="Shanghai",
        proof_of_delivery_file="pod-2048.pdf",
        exception_note="recipient unavailable",
    )

    approved = choose_sms(event)

    assert approved.name == "shipment-exception"
    assert approved.signature == "Northstar Logistics"
    assert "recipient unavailable" in approved.body
