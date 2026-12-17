#!/usr/bin/env python3
"""Compare Assignment 2 RAG outputs with Assignment 1 and collect manual audits."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

from rag_pipeline import ROOT, load_json, validate_project

METHODS = ("fixed", "section_aware")
PAIR_NAMES = {
    "pair1": "Video-game anti-cheat",
    "pair2": "AI-generated phishing",
    "pair3": "AI coding productivity",
}


def create_review_template(path: Path) -> None:
    reviews = []
    for method in METHODS:
        for pair in ("pair1", "pair2", "pair3"):
            reviews.append({
                "pair": pair,
                "chunking_method": method,
                "evidence_a_retrieved": None,
                "evidence_b_retrieved": None,
                "citation_correct_count": None,
                "citation_total_count": None,
                "retrieval_helped": None,
                "review_notes": "",
            })
    document = {
        "instructions": (
            "Complete this file after inspecting retrieved_passages.json, response.json, and the original PDFs. "
            "Set evidence_a_retrieved/evidence_b_retrieved to true only when the retrieved passages contain "
            "the gold-label evidence (or a substantively equivalent passage). Count semantically correct citations, "
            "not merely citations with valid formatting."
        ),
        "reviews": reviews,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Created manual-review template: {path}")


def bool_or_none(value: Any, label: str) -> bool | None:
    if value is None or value == "":
        return None
    if not isinstance(value, bool):
        raise ValueError(f"{label} must be true, false, or null")
    return value


def count_or_none(value: Any, label: str) -> int | None:
    if value is None or value == "":
        return None
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(f"{label} must be a non-negative integer or null")
    return value


def load_reviews(path: Path | None) -> dict[tuple[str, str], dict[str, Any]]:
    if path is None or not path.exists():
        return {}
    document = load_json(path)
    if not isinstance(document, dict) or not isinstance(document.get("reviews"), list):
        raise ValueError("Manual review file must contain a 'reviews' array")
    reviews = {}
    for item in document["reviews"]:
        key = (item.get("pair"), item.get("chunking_method"))
        if key[0] not in PAIR_NAMES or key[1] not in METHODS:
            raise ValueError(f"Unexpected manual-review entry: {key}")
        if key in reviews:
            raise ValueError(f"Duplicate manual-review entry: {key}")
        item["evidence_a_retrieved"] = bool_or_none(item.get("evidence_a_retrieved"), f"{key} evidence_a_retrieved")
        item["evidence_b_retrieved"] = bool_or_none(item.get("evidence_b_retrieved"), f"{key} evidence_b_retrieved")
        item["retrieval_helped"] = bool_or_none(item.get("retrieval_helped"), f"{key} retrieval_helped")
        item["citation_correct_count"] = count_or_none(item.get("citation_correct_count"), f"{key} citation_correct_count")
        item["citation_total_count"] = count_or_none(item.get("citation_total_count"), f"{key} citation_total_count")
        if item["citation_correct_count"] is not None and item["citation_total_count"] is not None:
            if item["citation_correct_count"] > item["citation_total_count"]:
                raise ValueError(f"{key}: correct citation count cannot exceed total")
        reviews[key] = item
    return reviews


def read_response(method: str, pair_short: str) -> dict[str, Any]:
    path = ROOT / "outputs" / f"assignment2_{method}" / pair_short / "response.json"
    if not path.exists():
        raise RuntimeError(f"Missing RAG response: {path}. Run the {method} RAG experiment first.")
    return load_json(path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--create-review-template", action="store_true", help="Create a blank six-row manual audit JSON file")
    ap.add_argument("--review", default="evaluation/assignment2_manual_review.json", help="Completed manual review JSON")
    ap.add_argument("--csv", default="evaluation/assignment2_results_comparison.csv", help="Output CSV path")
    args = ap.parse_args()

    try:
        if args.create_review_template:
            create_review_template(ROOT / args.review)
            return 0

        _, pairs = validate_project()
        review_path = ROOT / args.review
        if not review_path.exists():
            create_review_template(review_path)
            print("The template is blank. Complete it and rerun this evaluator to include the manual audits.")
        reviews = load_reviews(review_path)

        a1_csv = ROOT / "evaluation" / "groq_run_submitted_pairs_results.csv"
        a1_rows = {}
        with a1_csv.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                a1_rows[(row["pair"], row["strategy"])] = row

        rows = []
        for index, pair in enumerate(pairs, start=1):
            short = f"pair{index}"
            gold = load_json(ROOT / "gold_labels" / f"{short}.json")
            zero = a1_rows[(short, "zero_shot")]
            structured = a1_rows[(short, "structured_comparison")]
            row: dict[str, Any] = {
                "pair": short,
                "topic": PAIR_NAMES[short],
                "gold_conflict_type": gold["conflict_type"],
                "assignment1_zero_shot_type_correct": zero["conflict_type_correct"],
                "assignment1_structured_type_correct": structured["conflict_type_correct"],
            }
            for method in METHODS:
                response = read_response(method, short)
                model_type = response.get("conflict_type")
                if model_type not in {
                    "contradictory_results", "methodological_disagreement", "replication_failure",
                    "definition_scope_mismatch", "effect_size_disagreement", "outdated_information",
                }:
                    raise ValueError(f"{method}/{short}: missing or invalid conflict_type")
                manual = reviews.get((short, method), {})
                citation_matches = re.findall(r"\[(Paper [AB], [^\]]+)\]", response.get("explanation", ""))
                row.update({
                    f"rag_{method}_conflict_type": model_type,
                    f"rag_{method}_type_correct": "Yes" if model_type == gold["conflict_type"] else "No",
                    f"rag_{method}_evidence_a_retrieved": (
                        "Yes" if manual.get("evidence_a_retrieved") is True else
                        "No" if manual.get("evidence_a_retrieved") is False else "Not reviewed"
                    ),
                    f"rag_{method}_evidence_b_retrieved": (
                        "Yes" if manual.get("evidence_b_retrieved") is True else
                        "No" if manual.get("evidence_b_retrieved") is False else "Not reviewed"
                    ),
                    f"rag_{method}_citations_correct": (
                        manual.get("citation_correct_count") if manual.get("citation_correct_count") is not None else "Not reviewed"
                    ),
                    f"rag_{method}_citations_total": (
                        manual.get("citation_total_count") if manual.get("citation_total_count") is not None else len(citation_matches)
                    ),
                    f"rag_{method}_retrieval_helped": (
                        "Yes" if manual.get("retrieval_helped") is True else
                        "No" if manual.get("retrieval_helped") is False else "Not reviewed"
                    ),
                    f"rag_{method}_manual_notes": manual.get("review_notes", ""),
                })
            rows.append(row)

        csv_path = ROOT / args.csv
        if not csv_path.is_absolute():
            csv_path = ROOT / args.csv
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

        print(f"Saved comparison table: {csv_path}")
        for method in METHODS:
            correct = sum(row[f"rag_{method}_type_correct"] == "Yes" for row in rows)
            print(f"{method}: {correct}/3 conflict types match the gold labels")
        print("Citation support and retrieved evidence remain manual checks; see the review columns in the CSV.")
        return 0
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
