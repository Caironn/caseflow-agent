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
        "evidence_gaps": [
            {
                "item": "Delivery photo or recipient name",
                "reason": "Neither is present in the synthetic delivery scan.",
                "evidence_ids": ["TX-1042-B"],
            }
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
        "evidence_gaps": [
            {
                "item": "Payment-provider reference or bank statement",
                "reason": "The intake does not include either record.",
                "evidence_ids": ["CASE-2097"],
            }
        ],
        "policy": {
            "id": "POLICY-BILLING",
            "source": "Fictional demo policy note",
            "details": "For a billing inquiry, compare the order ledger with the payment-provider record and ask for the relevant transaction dates if records are incomplete.",
        },
    },
    "CF-3186": {
        "case": {
            "id": "CF-3186",
            "customer_label": "Sample Customer C",
            "category": "Refund inquiry",
            "opened": "2025-04-08",
            "status": "Review in progress",
            "reported_issue": "The customer reports that a refund for a returned item has not appeared.",
        },
        "case_evidence": {
            "id": "CASE-3186",
            "source": "Fictional case intake",
            "details": "Customer report received 2025-04-08. The intake does not include a payment-provider posting date.",
        },
        "transactions": [
            {
                "id": "TX-3186-A",
                "date": "2025-04-04",
                "type": "Return received",
                "detail": "The synthetic order ledger records the returned item as received.",
            },
            {
                "id": "TX-3186-B",
                "date": "2025-04-05",
                "type": "Refund initiated",
                "detail": "A refund for 18.00 demo credits is marked initiated; no provider posting reference is present.",
            },
        ],
        "evidence_gaps": [
            {
                "item": "Payment-provider posting date or reference",
                "reason": "The refund entry is marked initiated, but has no provider posting details.",
                "evidence_ids": ["TX-3186-B"],
            }
        ],
        "policy": {
            "id": "POLICY-REFUND",
            "source": "Fictional demo policy note",
            "details": "For a refund inquiry, compare the return record with the refund ledger and payment-provider posting details when available.",
        },
    },
    "CF-4275": {
        "case": {
            "id": "CF-4275",
            "customer_label": "Sample Customer D",
            "category": "Account access",
            "opened": "2025-05-12",
            "status": "Review in progress",
            "reported_issue": "The customer reports being unable to sign in after changing their phone.",
        },
        "case_evidence": {
            "id": "CASE-4275",
            "source": "Fictional case intake",
            "details": "Customer report received 2025-05-12. No identity-verification result is included in the intake.",
        },
        "transactions": [
            {
                "id": "TX-4275-A",
                "date": "2025-05-11",
                "type": "Sign-in attempt",
                "detail": "A synthetic sign-in attempt was recorded as unsuccessful.",
            },
            {
                "id": "TX-4275-B",
                "date": "2025-05-12",
                "type": "Recovery request",
                "detail": "An account recovery request is recorded; its verification status is not included.",
            },
        ],
        "evidence_gaps": [
            {
                "item": "Account recovery verification status",
                "reason": "The recovery request has no verification result in this synthetic record.",
                "evidence_ids": ["TX-4275-B"],
            }
        ],
        "policy": {
            "id": "POLICY-ACCOUNT-ACCESS",
            "source": "Fictional demo policy note",
            "details": "For an account-access inquiry, review the sign-in and recovery events and confirm the documented verification status through the approved human process.",
        },
    },
}
