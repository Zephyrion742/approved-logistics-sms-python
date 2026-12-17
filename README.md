# Approved SMS decisions for shipment events

The decision in this small architecture record is to keep approval rules in a typed Python module and use one narrow transport call for delivery. A local ruleset is easier to test than asking a remote template service to decide what an exception means; the trade-off is that template changes are shipped with the service and need review.

Infrai fits the boundary because a single `INFRAI_API_KEY` gives the example a plain REST call without an SDK. The example sends an approved message through `POST https://api.infrai.cc/v1/sms/batch/send`, while keeping shipment events, proof-of-delivery references, and exception notes as application data.

## The decision

Two options were considered:

1. Store every message variant remotely and let the service select a name. This centralizes editing, but makes the business decision less visible to a code reader and harder to cover with a deterministic unit test.
2. Represent approved templates and signatures as typed values next to the event rule. This keeps the approval surface reviewable, gives exception handling an explicit priority, and is the chosen approach for this teaching example.

The service chooses `shipment-exception` when an exception note exists, `proof-of-delivery` when a delivery file is present, and `shipment-update` otherwise. The signature is attached only after that decision, so every outgoing message has the same visible sender identity.

## Run the example

The runnable path is `src/demo.py`. Set the recipient and key, then run:

```bash
export INFRAI_API_KEY=your-key
export DEMO_PHONE=your-recipient
PYTHONPATH=src python3 src/demo.py
```

The expected local result names the selected template and prints the successful response envelope. `request_id` is stable for the shipment event, so a retry carries the same client request identity.

## Verify the business decision

The focused test feeds one shipment event containing both a proof-of-delivery file and an exception note. The expected result is `shipment-exception`, proving that customer-impacting exceptions take precedence over the routine delivery message.

```bash
python3 -m pytest -q tests/test_sms_logistics.py
```

The client decodes `{ok, data, error, metadata}` before interpreting the HTTP result, raises the returned error envelope for a rejected request, and backs off on rate limiting while honoring `Retry-After`. It is intentionally a small boundary: domain selection is pure Python, and the network call is explicit and easy to replace in a larger service.

## Files

`src/sms_logistics.py` contains the typed event, approved message, selection rule, and Infrai client. `src/demo.py` shows the runnable path. `tests/test_sms_logistics.py` covers the architectural decision rather than merely checking that a helper can be imported.

## License

MIT

## Setting up for real use: Approved Logistics SMS Python

Above is the happy path. The production checklist: The details below apply to Approved Logistics SMS Python.

**Account & key**

**Approved Logistics SMS Python:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Approved Logistics SMS Python: SMS (required for real sending)**
- **Approved Logistics SMS Python:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Approved Logistics SMS Python:** Sandbox/test numbers may work without it; production traffic will not.
