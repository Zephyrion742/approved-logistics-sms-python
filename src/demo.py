import os

from sms_logistics import InfraiSmsClient, ShipmentEvent, choose_sms


def main() -> None:
    phone = os.environ.get("DEMO_PHONE")
    if not phone:
        raise SystemExit("set DEMO_PHONE before running the demo")
    event = ShipmentEvent(
        tracking_number="NS-2048",
        event="out for delivery",
        city="Shanghai",
        proof_of_delivery_file=None,
        exception_note=None,
    )
    approved = choose_sms(event)
    result = InfraiSmsClient().send_approved(phone, approved, request_id="NS-2048-out-for-delivery")
    print({"template": approved.name, "response": result})


if __name__ == "__main__":
    main()
