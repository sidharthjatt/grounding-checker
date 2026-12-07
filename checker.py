"""A small, explainable reference-to-answer claim checker."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


# Coverage is the fraction of non-stopword claim tokens found in the best
# matching reference sentence. Keep the cutoffs visible and easy to tune.
SUPPORTED_THRESHOLD = 0.80
PARTIAL_THRESHOLD = 0.35

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "twenty-one": 21, "twenty-two": 22,
    "twenty-three": 23, "twenty-four": 24, "twenty-five": 25,
    "twenty-six": 26, "twenty-seven": 27, "twenty-eight": 28,
    "twenty-nine": 29, "thirty": 30, "forty": 40, "sixty": 60,
    "ninety": 90,
}

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but",
    "by", "can", "could", "did", "do", "does", "for", "from", "had",
    "has", "have", "he", "her", "hers", "him", "his", "i", "if", "in",
    "into", "is", "it", "its", "may", "might", "must", "of", "on", "or",
    "our", "ours", "she", "should", "that", "the", "their", "theirs",
    "them", "there", "these", "they", "this", "those", "to", "was", "we",
    "were", "what", "when", "where", "which", "who", "will", "with", "would",
    "you", "your", "yours",
}
NEGATIONS = {"not", "no", "never", "n't", "cannot", "without"}


def split_sentences(text: str) -> list[str]:
    """Split on common sentence-ending punctuation and discard blank pieces."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|[\r\n]+", text) if part.strip()]


def content_words(text: str) -> list[str]:
    """Return lowercased word and number tokens except common stopwords."""
    normalized = _normalize_numbers(text.lower())
    words = re.findall(r"[a-z]+(?:n't)?|\d+(?:\.\d+)?", normalized)
    return [_singularize(word) for word in words if word not in STOPWORDS]


def _normalize_numbers(text: str) -> str:
    """Replace supported English number words with digit strings."""
    pattern = r"\b(?:" + "|".join(sorted((re.escape(word) for word in NUMBER_WORDS), key=len, reverse=True)) + r")\b"
    return re.sub(pattern, lambda match: str(NUMBER_WORDS[match.group(0)]), text)


def _singularize(word: str) -> str:
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def coverage(claim: str, sentence: str) -> float:
    """Share of claim content words that occur in a reference sentence."""
    words = content_words(claim)
    if not words:
        return 0.0
    reference_words = set(content_words(sentence))
    return sum(word in reference_words for word in words) / len(words)


def _numbers(text: str) -> set[str]:
    normalized = _normalize_numbers(text.lower())
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", normalized))


def _negated(text: str) -> bool:
    tokens = re.findall(r"[a-z]+(?:n't)?", text.lower())
    return any(token in NEGATIONS or token.endswith("n't") for token in tokens)


def check_claim(claim: str, reference: str) -> dict[str, object]:
    """Score one claim against its best matching reference sentence."""
    sentences = split_sentences(reference)
    if not sentences:
        return {"claim": claim, "verdict": "unsupported", "coverage": 0.0, "evidence": ""}

    evidence = max(sentences, key=lambda sentence: coverage(claim, sentence))
    score = coverage(claim, evidence)

    # Explicit factual conflicts take priority over the lexical coverage label.
    claim_numbers = _numbers(claim)
    evidence_numbers = _numbers(evidence)
    missing_numbers = claim_numbers - evidence_numbers
    if missing_numbers and evidence_numbers:
        verdict = "contradicted"
    elif missing_numbers:
        verdict = "partial" if score >= PARTIAL_THRESHOLD else "unsupported"
    elif score >= PARTIAL_THRESHOLD and _negated(claim) != _negated(evidence):
        verdict = "contradicted"
    elif score >= SUPPORTED_THRESHOLD:
        verdict = "supported"
    elif score >= PARTIAL_THRESHOLD:
        verdict = "partial"
    else:
        verdict = "unsupported"

    return {"claim": claim, "verdict": verdict, "coverage": round(score, 3), "evidence": evidence}


def check_answer(reference: str, answer: str) -> list[dict[str, object]]:
    """Return a verdict and selected reference sentence for each answer claim."""
    return [check_claim(claim, reference) for claim in split_sentences(answer)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a policy text file.")
    parser.add_argument("reference", type=Path, help="path to reference/policy text")
    parser.add_argument("answer", type=Path, help="path to answer text")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()
    results = check_answer(args.reference.read_text(encoding="utf-8"), args.answer.read_text(encoding="utf-8"))
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for index, result in enumerate(results, start=1):
            print(f"{str(result['verdict']).upper()} — Claim {index}: {result['claim']}")
            print(f"  Evidence: {result['evidence']}")
            print(f"  Coverage: {result['coverage']:.3f}")


if __name__ == "__main__":
    main()
