from __future__ import annotations

FINAL_SUBMIT_MARKERS = (
    "submit application",
    "final submit",
    "complete application",
    "certify and submit",
    "i certify",
    "e-sign",
    "signature",
    "attestation",
)


def contains_final_submit_intent(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in FINAL_SUBMIT_MARKERS)
