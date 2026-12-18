"""Fictional records used by the Caseflow demo."""

from typing import Any


CASES: dict[str, dict[str, Any]] = {
    "CF-1042": {
        "case": {
            "id": "CF-1042",
            "customer_label": "Sample Customer A",
            "category": "Delivery inquiry",
            "opened": "2025-02-14",
            "status": "Review in progress",
            "reported_issue": "The package was marked delivered, but the customer says it was not received.",
        },
        "case_evidence": {
            "id": "CASE-1042",
            "source": "Fictional case intake",
            "details": "Customer report received 2025-02-14. No delivery location details were included in the intake.",
        },
        "transactions": [
            {
                "id": "TX-1042-A",
                "date": "2025-02-12",
                "type": "Shipment status",
                "detail": "Carrier status changed to delivered at 16:42.",
            },
            {
                "id": "TX-1042-B",
                "date": "2025-02-12",
                "type": "Delivery scan",
                "detail": "Delivery scan recorded; no photo or recipient name is present in this synthetic record.",
            },
        ],
        "policy": {
            "id": "POLICY-DELIVERY",
            "source": "Fictional demo policy note",
            "details": "For a delivery inquiry, verify the carrier's available delivery evidence and confirm the customer's preferred contact method before proposing a next step.",
        },
    },
    "CF-2097": {
        "case": {
            "id": "CF-2097",
            "customer_label": "Sample Customer B",
            "category": "Billing inquiry",
            "opened": "2025-03-03",
            "status": "Review in progress",
            "reported_issue": "The customer reports seeing two charges for one order.",
        },
        "case_evidence": {
            "id": "CASE-2097",
            "source": "Fictional case intake",
            "details": "Customer report received 2025-03-03. The intake does not include a bank statement or payment-provider reference.",
        },
        "transactions": [
            {
                "id": "TX-2097-A",
                "date": "2025-03-01",
                "type": "Authorization",
                "detail": "One authorization for 42.00 demo credits.",
            },
            {
                "id": "TX-2097-B",
                "date": "2025-03-02",
                "type": "Capture",
                "detail": "One capture for 42.00 demo credits against the authorization.",
            },
        ],
        "policy": {
            "id": "POLICY-BILLING",
            "source": "Fictional demo policy note",
            "details": "For a billing inquiry, compare the order ledger with the payment-provider record and ask for the relevant transaction dates if records are incomplete.",
        },
    },
}
