"""A tiny, deterministic checker for claims in AI answers."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "does",
    "for", "from", "has", "have", "in", "is", "it", "of", "on", "or",
    "our", "the", "their", "this", "to", "under", "we", "will", "with",
}
NEGATION_WORDS = {"not", "no", "never", "cannot", "can't", "won't", "isn't", "aren't", "without"}


@dataclass(frozen=True)
class Verdict:
    claim: str
    label: str
    coverage: float
    matched_terms: list[str]
    missing_terms: list[str]


def _tokens(text: str) -> set[str]:
    """Return simple content words; intentionally no stemming or embeddings."""
    return {
        word for word in re.findall(r"[a-z0-9]+", text.lower())
        if word not in STOP_WORDS and len(word) > 1
    }


def split_claims(answer: str) -> list[str]:
    """Split an answer into sentence-like claims, preserving useful text."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", answer.strip()) if part.strip()]


def check_answer(reference: str, answer: str) -> list[Verdict]:
    """Classify each answer sentence by reference-term coverage.

    This is a lexical heuristic, not a semantic entailment model. Coverage is
    the fraction of the claim's content words that occur somewhere in the
    reference. Thresholds are deliberately visible and easy to change.
    """
    reference_terms = _tokens(reference)
    reference_sentences = split_claims(reference)
    verdicts = []
    for claim in split_claims(answer):
        claim_terms = _tokens(claim)
        matched = sorted(claim_terms & reference_terms)
        missing = sorted(claim_terms - reference_terms)
        coverage = len(matched) / len(claim_terms) if claim_terms else 0.0
        # If a claim closely matches one reference sentence but flips its
        # explicit negation, flag that conflict instead of rewarding overlap.
        claim_negated = bool(set(re.findall(r"[a-z']+", claim.lower())) & NEGATION_WORDS)
        polarity_conflict = any(
            len(claim_terms & _tokens(sentence)) >= 2
            and len(claim_terms & _tokens(sentence)) / len(claim_terms) >= 0.5
            and claim_negated != bool(set(re.findall(r"[a-z']+", sentence.lower())) & NEGATION_WORDS)
            for sentence in reference_sentences
        )
        if polarity_conflict:
            label = "CONTRADICTED"
        elif coverage >= 0.80:
            label = "SUPPORTED"
        elif coverage >= 0.35:
            label = "PARTIALLY_SUPPORTED"
        else:
            label = "NOT_SUPPORTED"
        verdicts.append(Verdict(claim, label, round(coverage, 2), matched, missing))
    return verdicts


def _read_text(inline: str | None, file_name: str | None, label: str) -> str:
    if inline is not None:
        return inline
    if file_name:
        return Path(file_name).read_text(encoding="utf-8")
    raise ValueError(f"provide {label} text or a {label} file")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference text.")
    parser.add_argument("--reference", help="reference text")
    parser.add_argument("--reference-file", help="UTF-8 file containing the reference")
    parser.add_argument("--answer", help="answer text to check")
    parser.add_argument("--answer-file", help="UTF-8 file containing the answer")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args(argv)
    try:
        reference = _read_text(args.reference, args.reference_file, "reference")
        answer = _read_text(args.answer, args.answer_file, "answer")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    results = [asdict(item) for item in check_answer(reference, answer)]
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            print(f"[{item['label']}] ({item['coverage']:.0%} term coverage) {item['claim']}")
            if item["missing_terms"]:
                print("  Terms not found in reference: " + ", ".join(item["missing_terms"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
