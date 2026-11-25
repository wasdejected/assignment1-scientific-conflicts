#!/usr/bin/env python3
"""Run two prompting strategies on the three selected paper pairs using Groq."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from groq import Groq
except ImportError:
    Groq = None  # type: ignore[assignment]

ROOT = Path(__file__).resolve().parent
ALLOWED_TYPES = {
    "contradictory_results", "methodological_disagreement", "replication_failure",
    "definition_scope_mismatch", "effect_size_disagreement", "outdated_information",
}
EXPECTED_OUTPUT_KEYS = {"conflicting_claim", "conflict_type", "explanation"}
EXPECTED_GOLD_KEYS = {
    "pair_id", "domain", "paper_a", "paper_b", "conflicting_claim",
    "conflict_type", "evidence_a", "evidence_b", "explanation",
}
STRATEGIES = ("zero_shot", "structured_comparison")
DEFAULT_MODEL = "openai/gpt-oss-120b"
DEFAULT_OUTPUT_DIR = "outputs/groq_run_submitted_pairs"

JSON_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "scientific_conflict_analysis",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "conflicting_claim": {"type": "string"},
                "conflict_type": {"type": "string", "enum": sorted(ALLOWED_TYPES)},
                "explanation": {"type": "string"},
            },
            "required": ["conflicting_claim", "conflict_type", "explanation"],
            "additionalProperties": False,
        },
    },
}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"Required file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in {path}: {exc}") from exc


def sentence_count(text: str) -> int:
    cleaned = re.sub(r"\b(?:e\.g|i\.e|et al|Dr|Prof|vs)\.", "", text, flags=re.I)
    return len([s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", cleaned.strip()) if s.strip()])


def validate_model_output(data: Any, label: str) -> dict[str, str]:
    if not isinstance(data, dict) or set(data) != EXPECTED_OUTPUT_KEYS:
        raise ValueError(f"{label}: expected exactly these JSON keys: {sorted(EXPECTED_OUTPUT_KEYS)}")
    for key in EXPECTED_OUTPUT_KEYS:
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(f"{label}: '{key}' must be non-empty text")
    if data["conflict_type"] not in ALLOWED_TYPES:
        raise ValueError(f"{label}: invalid conflict_type {data['conflict_type']!r}")
    count = sentence_count(data["explanation"])
    if not 2 <= count <= 4:
        raise ValueError(f"{label}: explanation must have 2-4 sentences (found about {count})")
    return data


def validate_project_files() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Check that all three fixed inputs correspond to their gold labels."""
    data_path = ROOT / "data" / "pairs.json"
    data = load_json(data_path)
    pairs = data.get("pairs")
    if not isinstance(pairs, list) or len(pairs) != 3:
        raise ValueError("data/pairs.json must contain exactly three paper pairs")
    seen = set()
    for index, pair in enumerate(pairs, start=1):
        short = f"pair{index}"
        expected_id = f"asadi-{short}"
        if pair.get("pair_id") != expected_id:
            raise ValueError(f"{short}: expected pair_id {expected_id!r}, got {pair.get('pair_id')!r}")
        if pair["pair_id"] in seen:
            raise ValueError(f"Duplicate pair_id: {pair['pair_id']}")
        seen.add(pair["pair_id"])
        if not pair.get("domain") or not pair.get("research_question") or not pair.get("pair_review_note"):
            raise ValueError(f"{short}: domain, research_question, and pair_review_note are required")
        for paper_key in ("paper_a", "paper_b"):
            paper = pair.get(paper_key, {})
            for field in ("title", "authors", "year", "doi_or_url", "abstract_text", "full_text_pdf"):
                if not paper.get(field):
                    raise ValueError(f"{short}/{paper_key}: missing required field {field!r}")
            if not isinstance(paper["abstract_text"], str) or len(paper["abstract_text"].split()) < 50:
                raise ValueError(f"{short}/{paper_key}: abstract_text is missing or unexpectedly short")
            if not isinstance(paper["full_text_pdf"], str) or not paper["full_text_pdf"].startswith("https://"):
                raise ValueError(f"{short}/{paper_key}: full_text_pdf must be a public HTTPS PDF URL")
        gold = load_json(ROOT / "gold_labels" / f"{short}.json")
        if not isinstance(gold, dict) or set(gold) != EXPECTED_GOLD_KEYS:
            raise ValueError(f"gold_labels/{short}.json must contain exactly {sorted(EXPECTED_GOLD_KEYS)}")
        if gold["pair_id"] != pair["pair_id"]:
            raise ValueError(f"{short}: gold-label pair_id does not match data/pairs.json")
        if gold.get("domain") != pair["domain"]:
            raise ValueError(f"{short}: gold-label domain differs from data/pairs.json")
        if gold["conflict_type"] not in ALLOWED_TYPES:
            raise ValueError(f"{short}: invalid gold conflict_type {gold['conflict_type']!r}")
        for paper_key in ("paper_a", "paper_b"):
            for field in ("title", "authors", "year", "doi_or_url"):
                if gold[paper_key].get(field) != pair[paper_key][field]:
                    raise ValueError(f"{short}: {paper_key}.{field} differs between input and gold label")
        for field in ("conflicting_claim", "evidence_a", "evidence_b", "explanation"):
            if not isinstance(gold[field], str) or not gold[field].strip():
                raise ValueError(f"{short}: gold label field {field!r} is empty")
    return data, pairs


def validate_cached() -> None:
    data, pairs = validate_project_files()
    print(f"Validated {len(pairs)} paper pairs and matching provisional gold labels.")
    print("No Groq request was made. TA approval is still a separate checkpoint.")


def render(template: str, a: dict[str, Any], b: dict[str, Any]) -> str:
    return template.format(
        paper_a_title=a["title"], paper_a_text=a["abstract_text"],
        paper_b_title=b["title"], paper_b_text=b["abstract_text"],
    )


def check_connection(client: Any, model: str) -> None:
    try:
        models = client.models.list()
    except Exception as exc:
        raise RuntimeError(f"Could not list Groq models: {type(exc).__name__}: {exc}") from exc
    available = {item.id for item in getattr(models, "data", [])}
    if model not in available:
        alternatives = [m for m in ("openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b") if m in available]
        extra = f" Models visible to your key include: {', '.join(alternatives)}." if alternatives else ""
        raise RuntimeError(
            f"Model '{model}' was not returned by the Groq model list for this account.{extra} "
            "Check access or set GROQ_MODEL to a model listed for your account."
        )
    print(f"Groq connection OK. Configured model is listed: {model}")


def call_groq(client: Any, model: str, prompt: str, label: str) -> dict[str, str]:
    system_text = (
        "You are conducting a careful scientific-paper comparison for a university assignment. "
        "Use only the supplied paper summaries. Do not invent evidence or force a direct contradiction "
        "when the summaries support only a methodological or scope difference. Return the requested JSON object."
    )
    last_error: Exception | None = None
    for attempt in range(1, 4):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_text},
                    {"role": "user", "content": prompt},
                ],
                response_format=JSON_SCHEMA,
                temperature=0,
                reasoning_effort="low",
                max_completion_tokens=1400,
            )
            choice = response.choices[0]
            content = choice.message.content or ""
            if not content.strip():
                raise RuntimeError(f"{label}: Groq returned an empty response (finish_reason={choice.finish_reason}).")
            return validate_model_output(json.loads(content), label)
        except Exception as exc:
            last_error = exc
            if attempt < 3:
                wait = 2 * attempt
                print(f"  Attempt {attempt} failed ({type(exc).__name__}); retrying in {wait}s...")
                time.sleep(wait)
    assert last_error is not None
    raise RuntimeError(f"{label}: Groq call failed after 3 attempts: {type(last_error).__name__}: {last_error}") from last_error


def run(output_dir: Path, selected: str | None, model: str) -> None:
    data, all_pairs = validate_project_files()
    pairs = all_pairs
    if selected:
        pairs = [p for p in all_pairs if p["pair_id"].endswith(selected)]
        if not pairs:
            raise RuntimeError("Unknown pair. Choose pair1, pair2, or pair3.")

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError('GROQ_API_KEY is not set. In Windows CMD run: set "GROQ_API_KEY=YOUR_PRIVATE_GROQ_KEY"')
    if Groq is None:
        raise RuntimeError("Groq SDK missing. Run: python -m pip install -r requirements.txt")

    data_bytes = (ROOT / "data" / "pairs.json").read_bytes()
    data_hash = hashlib.sha256(data_bytes).hexdigest()
    prompt_hashes = {
        strategy: hashlib.sha256((ROOT / "prompts" / f"{strategy}.txt").read_bytes()).hexdigest()
        for strategy in STRATEGIES
    }
    old_metadata_path = output_dir / "run_metadata.json"
    if old_metadata_path.exists():
        old_meta = load_json(old_metadata_path)
        old_hash = old_meta.get("input_data_sha256")
        old_prompt_hashes = old_meta.get("prompt_sha256")
        if old_hash != data_hash or old_prompt_hashes != prompt_hashes:
            raise RuntimeError(
                f"Output folder {output_dir} contains results from a different paper-pair input or prompt version. "
                "Choose a new --output-dir or move the old output folder; results will not be mixed."
            )

    client = Groq(api_key=api_key, max_retries=2, timeout=90)
    check_connection(client, model)
    output_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for pair in pairs:
        short = pair["pair_id"].split("-")[-1]
        for strategy in STRATEGIES:
            template_path = ROOT / "prompts" / f"{strategy}.txt"
            prompt = render(template_path.read_text(encoding="utf-8"), pair["paper_a"], pair["paper_b"])
            print(f"Running {short}/{strategy} with Groq model {model} ...")
            parsed = call_groq(client, model, prompt, f"{short}/{strategy}")
            dest = output_dir / short / f"{strategy}.json"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(parsed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            total += 1
            print(f"Saved {dest}")

    metadata = {
        "provider": "Groq",
        "generation_method": "Groq Chat Completions API via groq Python SDK",
        "model_id": model,
        "run_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "strategies": list(STRATEGIES),
        "pair_count": len(pairs),
        "output_count": total,
        "input_data_sha256": data_hash,
        "prompt_sha256": prompt_hashes,
        "paper_pairs": [
            {"pair_id": p["pair_id"], "paper_a": p["paper_a"]["title"], "paper_b": p["paper_b"]["title"]}
            for p in pairs
        ],
        "selection_status": data.get("selection_status", "not specified"),
        "note": "Fresh Groq API outputs. Compare against provisional gold labels and manually review claim and explanation quality before using in the report.",
    }
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Completed {total} Groq model calls. Outputs: {output_dir}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-cached", action="store_true", help="Validate the three input pairs and gold labels without an API call.")
    parser.add_argument("--check-only", action="store_true", help="Check Groq credentials/model access without generating responses.")
    parser.add_argument("--pair", choices=["pair1", "pair2", "pair3"], help="Run one paper pair; default runs all three.")
    parser.add_argument("--model", default=os.getenv("GROQ_MODEL", DEFAULT_MODEL), help=f"Groq model ID (default: {DEFAULT_MODEL}).")
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR, help=f"Fresh output folder (default: {DEFAULT_OUTPUT_DIR}).")
    args = parser.parse_args()
    try:
        if args.validate_cached:
            validate_cached()
        elif args.check_only:
            key = os.getenv("GROQ_API_KEY", "").strip()
            if not key:
                raise RuntimeError("GROQ_API_KEY is not set. Set it in the current terminal session.")
            if Groq is None:
                raise RuntimeError("Groq SDK missing. Run: python -m pip install -r requirements.txt")
            check_connection(Groq(api_key=key, max_retries=2, timeout=60), args.model)
        else:
            run((ROOT / args.output_dir).resolve(), args.pair, args.model)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
