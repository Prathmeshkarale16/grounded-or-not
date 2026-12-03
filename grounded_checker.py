#!/usr/bin/env python3
"""A small, deterministic claim checker for policy-grounded answers."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


STOP_WORDS = set(
    "a an the and or but if then of in on at to for from by with as is are was were "
    "be been being it its this that these those we you your our they their he she "
    "i me my can could may might must should will would do does did has have had "
    "yes there here than when where who what which while after before during "
    "per each any all more most less very also only about into up out".split()
)


@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    coverage: float
    matched_terms: list[str]
    missing_terms: list[str]


def tokenize(text: str) -> list[str]:
    """Return lowercase word tokens, excluding common function words."""
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP_WORDS]


def split_claims(answer: str) -> list[str]:
    """Split simple prose and bullets into sentence-like claims."""
    parts = re.split(r"(?:\n+|(?<=[.!?])\s+|;\s*)", answer.strip())
    return [part.strip(" -*\t") for part in parts if tokenize(part)]


def check_claim(reference: str, claim: str) -> ClaimVerdict:
    claim_terms = list(dict.fromkeys(tokenize(claim)))
    reference_terms = set(tokenize(reference))
    matched = [term for term in claim_terms if term in reference_terms]
    missing = [term for term in claim_terms if term not in reference_terms]
    coverage = len(matched) / len(claim_terms) if claim_terms else 0.0

    # Thresholds intentionally favor flagging uncertain claims for human review.
    if coverage >= 0.80:
        verdict = "supported"
    elif coverage >= 0.40:
        verdict = "partial"
    else:
        verdict = "unsupported"

    return ClaimVerdict(claim, verdict, round(coverage, 2), matched, missing)


def check_answer(reference: str, answer: str) -> list[ClaimVerdict]:
    """Return one verdict for each claim in an answer."""
    return [check_claim(reference, claim) for claim in split_claims(answer)]


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path, help="Path to reference text")
    parser.add_argument("--answer", help="Answer text; if omitted, read it from stdin")
    args = parser.parse_args(argv)

    try:
        reference = args.reference.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(f"could not read reference: {exc}")
    answer = args.answer if args.answer is not None else sys.stdin.read()
    results = check_answer(reference, answer)
    print(json.dumps([asdict(result) for result in results], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
