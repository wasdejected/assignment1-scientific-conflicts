#!/usr/bin/env python3
"""Compare fresh Groq outputs with the current provisional gold labels."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

from run_experiments import (
    ALLOWED_TYPES,
    EXPECTED_OUTPUT_KEYS,
    STRATEGIES,
    load_json,
    validate_model_output,
    validate_project_files,
)

ROOT = Path(__file__).resolve().parent


def validate_manual_review(review: dict) -> dict[tuple[str, str], dict]:
    if not isinstance(review, dict) or not isinstance(review.get("ratings"), list):
        raise ValueError("Manual review JSON must contain a 'ratings' list")
    expected = {(f"pair{i}", strategy) for i in (1, 2, 3) for strategy in STRATEGIES}
    ratings = {}
    for item in review["ratings"]:
        if not isinstance(item, dict):
            raise ValueError("Each manual-review rating must be a JSON object")
        key = (item.get("pair"), item.get("strategy"))
        if key not in expected:
            raise ValueError(f"Unexpected manual-review key: {key}")
        if key in ratings:
            raise ValueError(f"Duplicate manual-review entry: {key}")
        claim = item.get("claim_match")
        score = item.get("explanation_score")
        if claim not in (True, False, None):
            raise ValueError(f"{key}: claim_match must be true, false, or null")
        if score is not None and (not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 5):
            raise ValueError(f"{key}: explanation_score must be an integer from 1 to 5 or null")
        note = item.get("review_note", "")
        if not isinstance(note, str):
            raise ValueError(f"{key}: review_note must be text")
        ratings[key] = item
    return ratings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--outputs-dir", default="outputs/groq_run_submitted_pairs", help="Folder containing pair1/pair2/pair3 subfolders.")
    ap.add_argument("--csv", default="evaluation/groq_run_submitted_pairs_results.csv", help="Where to write the evaluation table.")
    ap.add_argument("--manual-review", default=None, help="Optional JSON file with manual claim/explanation ratings.")
    args = ap.parse_args()
    try:
        data, pairs = validate_project_files()
        outdir = (ROOT / args.outputs_dir).resolve()
        csvpath = (ROOT / args.csv).resolve()
        review_path = (ROOT / args.manual_review).resolve() if args.manual_review else None
        metadata_path = outdir / "run_metadata.json"
        metadata = load_json(metadata_path)

        expected_data_hash = hashlib.sha256((ROOT / "data" / "pairs.json").read_bytes()).hexdigest()
        expected_prompt_hashes = {
            strategy: hashlib.sha256((ROOT / "prompts" / f"{strategy}.txt").read_bytes()).hexdigest()
            for strategy in STRATEGIES
        }
        if metadata.get("input_data_sha256") != expected_data_hash:
            raise RuntimeError("These outputs were generated from a different data/pairs.json. Do not evaluate stale outputs; rerun with the current paper pairs.")
        if metadata.get("prompt_sha256") != expected_prompt_hashes:
            raise RuntimeError("These outputs were generated with different prompt templates. Rerun with the current prompts before evaluating.")
        if metadata.get("pair_count") != 3 or metadata.get("output_count") != 6:
            raise RuntimeError("The output folder does not contain a completed six-call run for all three pairs. Run python run_experiments.py without --pair.")
        expected_pairs = [
            {"pair_id": p["pair_id"], "paper_a": p["paper_a"]["title"], "paper_b": p["paper_b"]["title"]}
            for p in pairs
        ]
        if metadata.get("paper_pairs") != expected_pairs:
            raise RuntimeError("The paper titles recorded in run_metadata.json do not match the current project inputs.")

        review = load_json(review_path) if review_path else {"ratings": []}
        ratings = validate_manual_review(review)
        pair_names = {
            "pair1": "Video-game anti-cheat",
            "pair2": "AI-generated phishing",
            "pair3": "AI coding productivity",
        }
        rows = []
        for index, pair in enumerate(pairs, start=1):
            pair_short = f"pair{index}"
            gold = load_json(ROOT / "gold_labels" / f"{pair_short}.json")
            for strategy in STRATEGIES:
                model = validate_model_output(
                    load_json(outdir / pair_short / f"{strategy}.json"),
                    f"{pair_short}/{strategy}",
                )
                manual = ratings.get((pair_short, strategy), {})
                claim = manual.get("claim_match")
                score = manual.get("explanation_score")
                rows.append({
                    "pair": pair_short,
                    "pair_topic": pair_names[pair_short],
                    "strategy": strategy,
                    "gold_conflict_type": gold["conflict_type"],
                    "model_conflict_type": model["conflict_type"],
                    "conflict_type_correct": "Yes" if model["conflict_type"] == gold["conflict_type"] else "No",
                    "main_claim_identified": "Yes" if claim is True else ("No" if claim is False else "Not manually rated"),
                    "explanation_score_1_to_5": str(score) if score is not None else "Not rated",
                    "manual_note": manual.get("review_note", "Review this output against the provisional gold label."),
                })

        csvpath.parent.mkdir(parents=True, exist_ok=True)
        with csvpath.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

        type_ok = sum(row["conflict_type_correct"] == "Yes" for row in rows)
        claim_reviews = [row for row in rows if row["main_claim_identified"] in {"Yes", "No"}]
        claim_ok = sum(row["main_claim_identified"] == "Yes" for row in claim_reviews)
        scores = [int(row["explanation_score_1_to_5"]) for row in rows if row["explanation_score_1_to_5"].isdigit()]
        print(f"Saved: {csvpath}")
        print(f"Conflict type correct: {type_ok}/6 (automatic comparison with provisional gold labels)")
        print(f"Main claim identified: {claim_ok}/{len(claim_reviews)} manually rated")
        if scores:
            print(f"Mean explanation score: {sum(scores) / len(scores):.2f}/5 ({len(scores)}/6 rated)")
        else:
            print("Explanation quality: not manually rated yet")
        if len(claim_reviews) < 6 or len(scores) < 6:
            print("Next: complete the manual review for all six Groq responses.")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
