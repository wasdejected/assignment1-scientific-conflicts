#!/usr/bin/env python3
"""Prepare, index, retrieve, and evaluate evidence from the six Assignment 1 papers."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent
PAPER_DIR = ROOT / "sources" / "pdfs"
VECTOR_DIR = ROOT / "vector_store"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_MODEL = "openai/gpt-oss-120b"
DEFAULT_TOP_K = 4
CHUNK_WORDS = 220
CHUNK_OVERLAP = 40
ALLOWED_TYPES = {
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
}
OUTPUT_KEYS = {"conflicting_claim", "conflict_type", "explanation"}

JSON_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "grounded_scientific_conflict_analysis",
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

HEADING_PATTERNS = [
    re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+|[IVXLCDM]{1,7}\.\s+|[A-Z]\.\s+)[A-Z][A-Za-z0-9][A-Za-z0-9 ,:;()&/–—\-]{1,95}$"),
    re.compile(r"^(?:ABSTRACT|INTRODUCTION|BACKGROUND|RELATED WORK|METHODS?|METHODOLOGY|EXPERIMENTS?|RESULTS?|DISCUSSION|CONCLUSION|CONCLUSIONS|LIMITATIONS|REFERENCES|ACKNOWLEDGMENTS?|ACKNOWLEDGEMENTS?|APPENDIX(?: [A-Z])?)$", re.I),
]


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"Required file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in {path}: {exc}") from exc


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_project() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Validate the existing Assignment 1 pairs and their matching gold labels."""
    data = load_json(ROOT / "data" / "pairs.json")
    pairs = data.get("pairs")
    if not isinstance(pairs, list) or len(pairs) != 3:
        raise ValueError("data/pairs.json must contain exactly three paper pairs")
    for i, pair in enumerate(pairs, start=1):
        pair_short = f"pair{i}"
        if pair.get("pair_id") != f"asadi-{pair_short}":
            raise ValueError(f"{pair_short}: unexpected pair_id")
        for side in ("paper_a", "paper_b"):
            paper = pair.get(side, {})
            for field in ("title", "authors", "year", "doi_or_url", "abstract_text", "full_text_pdf"):
                if not paper.get(field):
                    raise ValueError(f"{pair_short}/{side}: missing {field}")
            if not paper["full_text_pdf"].startswith("https://"):
                raise ValueError(f"{pair_short}/{side}: full_text_pdf must be HTTPS")
        gold = load_json(ROOT / "gold_labels" / f"{pair_short}.json")
        if gold.get("pair_id") != pair["pair_id"]:
            raise ValueError(f"{pair_short}: gold-label pair_id mismatch")
        if gold.get("conflict_type") not in ALLOWED_TYPES:
            raise ValueError(f"{pair_short}: invalid gold conflict type")
        for side in ("paper_a", "paper_b"):
            for field in ("title", "authors", "year", "doi_or_url"):
                if gold[side].get(field) != pair[side].get(field):
                    raise ValueError(f"{pair_short}: {side}.{field} differs from gold label")
        for field in ("conflicting_claim", "evidence_a", "evidence_b", "explanation"):
            if not isinstance(gold.get(field), str) or not gold[field].strip():
                raise ValueError(f"{pair_short}: gold label field {field} is empty")
    return data, pairs


def paper_records(pairs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    records = []
    for pair_index, pair in enumerate(pairs, start=1):
        short = f"pair{pair_index}"
        for side, key in (("A", "paper_a"), ("B", "paper_b")):
            paper = pair[key]
            records.append({
                "paper_id": f"{short}_{side}",
                "pair_short": short,
                "pair_id": pair["pair_id"],
                "side": side,
                "paper_key": key,
                "domain": pair["domain"],
                "research_question": pair["research_question"],
                "title": paper["title"],
                "authors": paper["authors"],
                "year": paper["year"],
                "doi_or_url": paper["doi_or_url"],
                "pdf_url": paper["full_text_pdf"],
                "local_pdf": PAPER_DIR / f"{short}_{side}.pdf",
            })
    return records


def download_papers(records: list[dict[str, Any]]) -> None:
    try:
        import requests
    except ImportError as exc:
        raise RuntimeError("The requests package is missing. Run: python -m pip install -r requirements.txt") from exc

    PAPER_DIR.mkdir(parents=True, exist_ok=True)
    for index, paper in enumerate(records, start=1):
        target: Path = paper["local_pdf"]
        if target.exists() and target.stat().st_size > 2_000:
            with target.open("rb") as handle:
                if handle.read(5) == b"%PDF-":
                    print(f"[{index}/6] Already downloaded: {target.name}")
                    continue
            target.unlink()

        temporary = target.with_suffix(".pdf.part")
        print(f"[{index}/6] Downloading {paper['title']} ...")
        try:
            with requests.get(
                paper["pdf_url"],
                headers={"User-Agent": "Assignment2-RAG-StudentProject/1.0 (academic use)"},
                stream=True,
                timeout=(20, 180),
            ) as response:
                response.raise_for_status()
                first = True
                with temporary.open("wb") as handle:
                    for block in response.iter_content(chunk_size=1024 * 256):
                        if not block:
                            continue
                        if first:
                            first = False
                            if not block.startswith(b"%PDF-"):
                                raise RuntimeError(
                                    f"The URL did not return a PDF (content-type: {response.headers.get('Content-Type', 'unknown')}). "
                                    "Check the source URL or download the PDF manually into sources/pdfs/."
                                )
                        handle.write(block)
            temporary.replace(target)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise
    print(f"All six PDFs are present in: {PAPER_DIR}")


def normalize_page_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def is_heading(line: str) -> bool:
    candidate = re.sub(r"\s+", " ", line).strip(" \t\r\n")
    if not candidate or len(candidate) > 110:
        return False
    if candidate.endswith((".", ",", ";", ":")):
        return False
    if sum(ch.isalpha() for ch in candidate) < 3:
        return False
    return any(pattern.match(candidate) for pattern in HEADING_PATTERNS)


def extract_pdf_segments(pdf_path: Path) -> list[dict[str, Any]]:
    """Extract page text and retain the current section label for each segment."""
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("PyMuPDF is missing. Run: python -m pip install -r requirements.txt") from exc

    segments: list[dict[str, Any]] = []
    current_section = "Unsectioned text"
    with fitz.open(pdf_path) as document:
        if document.page_count == 0:
            raise RuntimeError(f"PDF has no pages: {pdf_path}")
        for page_index, page in enumerate(document, start=1):
            raw = normalize_page_text(page.get_text("text", sort=True))
            if not raw:
                continue
            lines = [line.strip() for line in raw.splitlines() if line.strip()]
            buffer: list[str] = []

            def flush() -> None:
                joined = " ".join(buffer).strip()
                if len(joined.split()) >= 3:
                    segments.append({"page": page_index, "section": current_section, "text": joined})
                buffer.clear()

            for line in lines:
                line = re.sub(r"\s+", " ", line).strip()
                if is_heading(line):
                    flush()
                    current_section = line
                    buffer.append(line)
                else:
                    # Remove isolated page-number lines, which otherwise pollute retrieval.
                    if re.fullmatch(r"(?:Page\s+)?\d+", line, re.I):
                        continue
                    buffer.append(line)
            flush()

    if not segments:
        raise RuntimeError(
            f"No extractable text found in {pdf_path.name}. The PDF may be scanned; OCR is not enabled in this project."
        )
    return segments


def _atoms_from_segments(segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    atoms: list[dict[str, Any]] = []
    for segment in segments:
        for word in segment["text"].split():
            atoms.append({"word": word, "page": int(segment["page"]), "section": str(segment["section"])})
    return atoms


def _make_chunk(atoms: list[dict[str, Any]], paper: dict[str, Any], method: str, index: int) -> dict[str, Any]:
    pages = [atom["page"] for atom in atoms]
    sections = list(OrderedDict.fromkeys(atom["section"] for atom in atoms))
    section_label = sections[0] if len(sections) == 1 else "Multiple sections: " + " | ".join(sections[:4])
    first_page, last_page = min(pages), max(pages)
    page_label = f"p. {first_page}" if first_page == last_page else f"pp. {first_page}–{last_page}"
    source_ref = f"Paper {paper['side']}, Section {section_label}, {page_label}"
    text = " ".join(atom["word"] for atom in atoms).strip()
    raw_id = f"{paper['paper_id']}|{method}|{index}|{text}"
    chunk_id = hashlib.sha1(raw_id.encode("utf-8")).hexdigest()
    return {
        "id": chunk_id,
        "text": text,
        "paper_id": paper["paper_id"],
        "pair_short": paper["pair_short"],
        "pair_id": paper["pair_id"],
        "side": paper["side"],
        "title": paper["title"],
        "section": section_label,
        "page_start": first_page,
        "page_end": last_page,
        "page_label": page_label,
        "source_ref": source_ref,
        "chunking_method": method,
        "chunk_index": index,
        "word_count": len(atoms),
    }


def chunk_segments(
    segments: list[dict[str, Any]],
    paper: dict[str, Any],
    method: str,
    chunk_words: int = CHUNK_WORDS,
    overlap: int = CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    """Create fixed windows or section-bounded windows with identical sizes/overlap."""
    if method not in {"fixed", "section_aware"}:
        raise ValueError("chunking method must be 'fixed' or 'section_aware'")
    if chunk_words <= overlap or overlap < 0:
        raise ValueError("chunk_words must be greater than overlap, and overlap cannot be negative")

    atoms = _atoms_from_segments(segments)
    groups: list[list[dict[str, Any]]]
    if method == "fixed":
        groups = [atoms]
    else:
        grouped: OrderedDict[str, list[dict[str, Any]]] = OrderedDict()
        for atom in atoms:
            grouped.setdefault(atom["section"], []).append(atom)
        groups = list(grouped.values())

    chunks: list[dict[str, Any]] = []
    chunk_index = 0
    step = chunk_words - overlap
    for group in groups:
        if not group:
            continue
        for start in range(0, len(group), step):
            window = group[start:start + chunk_words]
            if not window:
                break
            # Avoid a very small duplicate tail if the previous chunk already covers it.
            if len(window) < 35 and chunks and start > 0:
                break
            chunk_index += 1
            chunks.append(_make_chunk(window, paper, method, chunk_index))
            if start + chunk_words >= len(group):
                break
    return chunks


def build_index(records: list[dict[str, Any]], method: str) -> dict[str, Any]:
    try:
        import chromadb
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "RAG indexing dependencies are missing. Run: python -m pip install -r requirements.txt"
        ) from exc

    all_chunks: list[dict[str, Any]] = []
    document_summaries = []
    for paper in records:
        pdf_path: Path = paper["local_pdf"]
        if not pdf_path.exists():
            raise RuntimeError(f"Missing {pdf_path.name}. Run: python rag_pipeline.py download")
        segments = extract_pdf_segments(pdf_path)
        chunks = chunk_segments(segments, paper, method)
        if not chunks:
            raise RuntimeError(f"No chunks created for {pdf_path.name}")
        all_chunks.extend(chunks)
        document_summaries.append({
            "paper_id": paper["paper_id"],
            "title": paper["title"],
            "pages": max(segment["page"] for segment in segments),
            "segments": len(segments),
            "chunks": len(chunks),
            "pdf_sha256": sha256_file(pdf_path),
        })
        print(f"{paper['paper_id']}: {len(chunks)} chunks from {document_summaries[-1]['pages']} pages")

    VECTOR_DIR.mkdir(parents=True, exist_ok=True)
    db = chromadb.PersistentClient(path=str(VECTOR_DIR))
    collection_name = f"scientific_conflicts_{method}"
    try:
        db.delete_collection(collection_name)
    except Exception:
        pass
    collection = db.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine", "chunking_method": method},
    )

    model = SentenceTransformer(EMBEDDING_MODEL, device="cpu")
    batch_size = 48
    for start in range(0, len(all_chunks), batch_size):
        batch = all_chunks[start:start + batch_size]
        embeddings = model.encode(
            [chunk["text"] for chunk in batch],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        metadatas = []
        for chunk in batch:
            metadatas.append({
                key: chunk[key]
                for key in (
                    "paper_id", "pair_short", "pair_id", "side", "title", "section",
                    "page_start", "page_end", "page_label", "source_ref", "chunking_method",
                    "chunk_index", "word_count",
                )
            })
        collection.add(
            ids=[chunk["id"] for chunk in batch],
            documents=[chunk["text"] for chunk in batch],
            metadatas=metadatas,
            embeddings=embeddings.tolist(),
        )
        print(f"Indexed {min(start + len(batch), len(all_chunks))}/{len(all_chunks)} chunks")

    metadata = {
        "collection_name": collection_name,
        "chunking_method": method,
        "chunk_words": CHUNK_WORDS,
        "overlap_words": CHUNK_OVERLAP,
        "embedding_model": EMBEDDING_MODEL,
        "vector_database": "ChromaDB (cosine similarity)",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_chunks": len(all_chunks),
        "documents": document_summaries,
    }
    metadata_path = VECTOR_DIR / f"{collection_name}_metadata.json"
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Index ready: {collection_name} ({len(all_chunks)} chunks)")
    return metadata


def make_retrieval_query(
    pair: dict[str, Any], paper: dict[str, Any], retrieval_profile: str = "generic"
) -> str:
    """Build a paper-specific query without reading or injecting gold-label evidence.

    ``pair1_focused`` and ``pair2_focused`` are isolated query-improvement
    experiments. Each profile uses paper-specific retrieval instructions and avoids
    injecting the gold-label evidence into the query.
    """
    base = (
        f"Research question: {pair['research_question']}\n"
        f"Paper: {paper['title']}\n"
    )
    if retrieval_profile == "generic":
        return base + (
            "Find the paper's relevant research design, methods, dataset or participants, "
            "experimental conditions, evaluation procedure, quantitative results, metrics, "
            "definitions of outcomes, limitations, and discussion bearing on this question. "
            "Prioritize passages that explain what was tested, how it was measured, and under which conditions."
        )

    if retrieval_profile == "pair1_focused" and pair.get("pair_id") != "asadi-pair1":
        raise ValueError("The pair1_focused profile can only be used for an isolated Pair 1 experiment; it cannot be used for other pairs.")

    if retrieval_profile == "pair1_focused" and pair.get("pair_id") == "asadi-pair1":
        if paper.get("side") == "A":
            return base + (
                "Focus on AntiCheatPT's own study: CS2CD dataset construction, data collection, "
                "match and context-window counts, labelling procedure, train/test setup, transformer "
                "evaluation, test metrics (accuracy, AUC, precision, recall, confusion matrix), and "
                "limitations. Prioritize the paper's own Methods, Dataset, Experiments, Results, "
                "and Conclusion passages. Distinguish the authors' results from numbers reported "
                "about earlier studies."
            )
        return base + (
            "Focus on HAWK's own empirical evaluation in Counter-Strike: Global Offensive (CS:GO). "
            "Retrieve the paper's experimental setup, real-world evaluation dataset, dataset composition, "
            "sample counts, player and match counts, categories of cheaters or cheat types, train/test "
            "or evaluation protocol, and HAWK's measured detection performance. Search especially for "
            "the authors' own accuracy, recall, precision, F1-score, false-positive rate, confusion matrix, "
            "and comparisons with baseline anti-cheat methods. Prefer the paper's Experiment, Dataset, "
            "Evaluation, Results, and tables/figures that report HAWK's own measurements. Do not select "
            "Related Works or References passages unless they directly report this paper's own results; "
            "do not confuse metrics from cited prior studies with HAWK's results."
        )

    if retrieval_profile == "pair2_focused" and pair.get("pair_id") != "asadi-pair2":
        raise ValueError("The pair2_focused profile can only be used for an isolated Pair 2 experiment; it cannot be used for other pairs.")

    if retrieval_profile == "pair2_focused" and pair.get("pair_id") == "asadi-pair2":
        if paper.get("side") == "A":
            return base + (
                "Focus on this paper's own single-generator study of stylometric detection for "
                "GPT-4o-generated phishing emails. Retrieve the dataset construction, phishing "
                "and legitimate-email sample design, stylometric feature extraction, experimental "
                "split or validation procedure, the four classifiers evaluated, and the paper's "
                "own performance results for accuracy, precision, recall, F1 and AUC. Include the "
                "XGBoost results and relevant confusion-matrix or ablation evidence when available. "
                "Distinguish the paper's phishing-versus-legitimate classification task from the "
                "separate task of identifying whether text was AI-generated. Prefer the authors' "
                "own Methods, Dataset, Results and tables; do not substitute metrics from cited studies."
            )
        return base + (
            "Focus on this paper's own empirical cross-model transferability evaluation of "
            "stylometric phishing detectors across different LLM generators. Retrieve the "
            "generator-by-generator training/test matrix, the default decision-threshold "
            "results, the threshold-recalibration experiment and its effect on transferability, "
            "the cross-dataset evaluation, ROC-AUC results, and the aggregated-pool training "
            "condition. Identify which results are measured by the authors in this study and "
            "which are only comparisons with earlier papers. Prefer the paper's own Methods, "
            "Experimental Setup, Results, tables and figures. Do not select Related Works or "
            "References passages unless they directly explain the authors' own experiment; "
            "do not confuse prior-study scores with this paper's measured results."
        )

    if retrieval_profile == "pair3_focused" and pair.get("pair_id") != "asadi-pair3":
        raise ValueError("The pair3_focused profile can only be used for an isolated Pair 3 experiment; it cannot be used for other pairs.")

    if retrieval_profile == "pair3_focused" and pair.get("pair_id") == "asadi-pair3":
        if paper.get("side") == "A":
            return base + (
                "Focus on this paper's own randomized trial of AI coding assistance for experienced open-source developers. "
                "Retrieve the participant and repository characteristics, number of developers and predefined tasks, "
                "task assignment procedure, AI tools available to participants, and the precise productivity outcome. "
                "Prioritize the authors' measured task-completion time and reported percentage change, along with "
                "confidence intervals, uncertainty, limitations, and analyses of possible explanations for the result. "
                "Distinguish time per predefined task from counts of tasks, commits, or code volume. Prefer this paper's "
                "own Abstract, Experimental Design, Participants, Results, and relevant tables or figures."
            )
        return base + (
            "Focus on this paper's own three randomized field experiments evaluating GitHub Copilot in company settings. "
            "Retrieve the participating organizations, number of developers, experiment duration, treatment assignment, "
            "actual usage or compliance estimation, and the exact definition of the primary productivity outcome. "
            "Prioritize the authors' combined estimate for weekly completed tasks, its standard error or confidence interval, "
            "and the organization-level or subgroup results that qualify the overall estimate. Also retrieve secondary "
            "outcomes such as commits and code compilations when useful. Distinguish weekly task counts from time required "
            "to finish a predefined task, and distinguish the authors' own estimates from background claims or prior studies. "
            "Prefer this paper's own Abstract, Experimental Setting, Data, Results, and tables; do not rely on related-work "
            "summaries or references when describing its measured results."
        )

    raise ValueError(f"Unknown retrieval profile: {retrieval_profile}")


def retrieve_for_paper(
    collection: Any,
    embedder: Any,
    paper: dict[str, Any],
    query: str,
    top_k: int,
) -> list[dict[str, Any]]:
    query_vector = embedder.encode(query, convert_to_numpy=True, normalize_embeddings=True).tolist()
    result = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k,
        where={"paper_id": paper["paper_id"]},
        include=["documents", "metadatas", "distances"],
    )
    documents = (result.get("documents") or [[]])[0]
    metadatas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]
    passages = []
    for rank, (document, metadata, distance) in enumerate(zip(documents, metadatas, distances), start=1):
        passages.append({
            "rank": rank,
            "source_ref": metadata["source_ref"],
            "section": metadata["section"],
            "page_start": metadata["page_start"],
            "page_end": metadata["page_end"],
            "distance": float(distance),
            "similarity": float(1.0 - distance),
            "text": document,
        })
    return passages


def render_passages(paper_side: str, passages: list[dict[str, Any]]) -> str:
    """Render passages with short, stable citation IDs to prevent LLM citation drift."""
    blocks = []
    for passage in passages:
        citation_id = passage.get("citation_id", f"{paper_side}{passage['rank']}")
        blocks.append(
            f"PASSAGE {citation_id}\n"
            f"CITATION ID: [{citation_id}]\n"
            f"SOURCE DETAILS (for your understanding; do not copy this as the citation): {passage['source_ref']}\n"
            f"TEXT: {passage['text']}"
        )
    return "\n\n".join(blocks)


def build_prompt(template: str, pair: dict[str, Any], paper_a: dict[str, Any], paper_b: dict[str, Any],
                 passages_a: list[dict[str, Any]], passages_b: list[dict[str, Any]]) -> str:
    return template.replace("{{PAIR_DOMAIN}}", pair["domain"]) \
        .replace("{{RESEARCH_QUESTION}}", pair["research_question"]) \
        .replace("{{PAPER_A_TITLE}}", paper_a["title"]) \
        .replace("{{PAPER_B_TITLE}}", paper_b["title"]) \
        .replace("{{PAPER_A_PASSAGES}}", render_passages("A", passages_a)) \
        .replace("{{PAPER_B_PASSAGES}}", render_passages("B", passages_b))


def normalize_citation_placement(text: str) -> str:
    """Move a short citation ID after sentence punctuation to before it."""
    # "Claim. [A1] Next" -> "Claim [A1]. Next".
    return re.sub(r"([.!?])\s*(\[(?:[AB]\d+)\])", r" \2\1", text)


def split_explanation_sentences(text: str) -> list[str]:
    """Split prose into sentences without mistaking list numbers for sentences.

    The LLM occasionally formats the explanation as a numbered or bulleted list.
    A naïve sentence splitter treats the period in ``1.`` as a sentence ending,
    creating a false uncited fragment. Strip list markers first, protect citation
    IDs, then split on actual sentence-ending punctuation.
    """
    normalized = normalize_citation_placement(text).replace("\r\n", "\n").replace("\r", "\n")
    citation_tokens: list[str] = []

    def protect_citation(match: re.Match[str]) -> str:
        citation_tokens.append(match.group(0))
        return f" CITATIONTOKEN{len(citation_tokens) - 1} "

    protected = re.sub(r"\[[^\]]+\]", protect_citation, normalized)
    protected = re.sub(r"\b(?:e\.g|i\.e|et al|Dr|Prof|vs|p|pp)\.", "", protected, flags=re.I)

    # Remove Markdown bullets and ordered-list prefixes at line starts. This
    # prevents e.g. "1. Paper A ... [A1]" from producing an uncited "1.".
    cleaned_lines = []
    for line in protected.splitlines():
        line = re.sub(r"^\s*(?:(?:[-*•])\s+|(?:\d{1,2})[.)]\s+)", "", line)
        if line.strip():
            cleaned_lines.append(line.strip())
    cleaned = " ".join(cleaned_lines)

    # A paragraph may contain several sentences; newline/list formatting has
    # already been flattened, so this only splits on punctuation boundaries.
    parts = [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+(?=(?:[A-Z0-9\"'“‘(]))", cleaned)
        if part.strip()
    ]
    return parts


def count_sentences(text: str) -> int:
    return len(split_explanation_sentences(text))


def validate_rag_answer(answer: Any, citation_refs: dict[str, str], label: str) -> dict[str, str]:
    """Validate short citation IDs, then expand them to human-readable paper references."""
    if not isinstance(answer, dict) or set(answer) != OUTPUT_KEYS:
        raise ValueError(f"{label}: expected exactly {sorted(OUTPUT_KEYS)}")
    for key in OUTPUT_KEYS:
        if not isinstance(answer[key], str) or not answer[key].strip():
            raise ValueError(f"{label}: {key} must be non-empty text")
    if answer["conflict_type"] not in ALLOWED_TYPES:
        raise ValueError(f"{label}: invalid conflict_type {answer['conflict_type']!r}")
    # Normalize both forms accepted from the LLM so the saved answer follows
    # the usual academic style: the citation immediately precedes punctuation.
    explanation = normalize_citation_placement(answer["explanation"])
    if not 2 <= count_sentences(explanation) <= 4:
        raise ValueError(f"{label}: explanation must have 2-4 sentences")

    # IDs such as [A1] and [B3] are deliberately short so the model does not
    # have to reproduce long section titles, punctuation, or Unicode hyphens.
    citations = re.findall(r"\[([AB]\d+)\]", explanation)
    if not citations:
        raise ValueError(f"{label}: no valid citation IDs were found; use IDs such as [A1] and [B1]")
    unknown = sorted(set(citations) - set(citation_refs))
    if unknown:
        raise ValueError(f"{label}: citation IDs were not present in the retrieved passages: {unknown}")
    cited_sides = {citation_id[0] for citation_id in citations}
    if cited_sides != {"A", "B"}:
        raise ValueError(f"{label}: the explanation must cite evidence from both Paper A and Paper B")
    sentences = split_explanation_sentences(explanation)
    uncovered = [s for s in sentences if not re.search(r"CITATIONTOKEN\d+", s)]
    if uncovered:
        preview = " | ".join(uncovered[:3])
        raise ValueError(
            f"{label}: every explanation sentence must contain at least one source citation; "
            f"uncited segment(s): {preview}"
        )
    # Sentence splitting replaces citation strings with indexed tokens. Map the
    # tokens in the final sentence back to the original short citation IDs.
    citation_ids_in_order = re.findall(r"\[([AB]\d+)\]", explanation)
    final_token_indexes = [
        int(index) for index in re.findall(r"CITATIONTOKEN(\d+)", sentences[-1])
    ]
    final_sentence_ids = [
        citation_ids_in_order[index]
        for index in final_token_indexes
        if index < len(citation_ids_in_order)
    ]
    final_sentence_sides = {citation_id[0] for citation_id in final_sentence_ids}
    if final_sentence_sides != {"A", "B"}:
        raise ValueError(
            f"{label}: the final comparative sentence must cite at least one passage from both Paper A and Paper B"
        )

    # Expand compact IDs deterministically into the full source references required
    # for the assignment report, e.g. [A1] -> [Paper A, Section I. INTRODUCTION, p. 2].
    answer = dict(answer)
    answer["explanation"] = re.sub(
        r"\[([AB]\d+)\]",
        lambda match: f"[{citation_refs[match.group(1)]}]",
        explanation,
    )
    return answer


def call_groq(prompt: str, model_id: str, label: str, citation_refs: dict[str, str],
              debug_path: Path | None = None) -> dict[str, str]:
    try:
        from groq import Groq
    except ImportError as exc:
        raise RuntimeError("Groq SDK is missing. Run: python -m pip install -r requirements.txt") from exc
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError('GROQ_API_KEY is not set. In Windows CMD run: set "GROQ_API_KEY=YOUR_PRIVATE_GROQ_KEY"')
    client = Groq(api_key=api_key, max_retries=2, timeout=120)
    system = (
        "You are a careful scientific-paper analyst. Use only the retrieved passages. "
        "Do not infer missing details or use outside knowledge. Cite passages ONLY with their short citation IDs, "
        "such as [A1] or [B2], exactly as shown after CITATION ID. Never reproduce or rewrite the long source details. "
        "The explanation must be exactly three complete sentences: sentence 1 describes Paper A and cites Paper A; "
        "sentence 2 describes Paper B and cites Paper B; sentence 3 states the comparison and cites at least one ID "
        "from Paper A AND at least one ID from Paper B. EVERY sentence must contain a valid citation ID, including "
        "all inferential, comparative, concluding, and transition sentences. Place each citation immediately before "
        "the sentence-ending punctuation. Do not add any uncited sentence after the comparison. "
        "Do not cite a passage unless it supports that sentence. Return only the required JSON object."
    )
    last_error: Exception | None = None
    for attempt in range(1, 4):
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                response_format=JSON_SCHEMA,
                temperature=0,
                reasoning_effort="low",
                max_completion_tokens=1800,
            )
            content = response.choices[0].message.content or ""
            if debug_path is not None:
                # Preserve the exact model output even when local validation fails,
                # so formatting issues can be diagnosed without guessing.
                debug_path.write_text(content, encoding="utf-8")
            if not content.strip():
                raise RuntimeError("The model returned an empty response")
            answer = validate_rag_answer(json.loads(content), citation_refs, label)
            return answer
        except Exception as exc:
            # Do not spend additional API calls repeating a deterministic local
            # validation failure (for example, an invented citation ID).
            if isinstance(exc, ValueError):
                raise RuntimeError(f"{label}: model response failed local validation (not retried): {exc}") from exc
            last_error = exc
            if attempt < 3:
                print(f"{label}: attempt {attempt} failed ({type(exc).__name__}); retrying")
                time.sleep(2 * attempt)
    assert last_error is not None
    raise RuntimeError(f"{label}: model request failed after 3 attempts: {type(last_error).__name__}: {last_error}") from last_error


def ensure_index(method: str) -> tuple[Any, Any]:
    try:
        import chromadb
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError("RAG dependencies are missing. Run: python -m pip install -r requirements.txt") from exc
    collection_name = f"scientific_conflicts_{method}"
    metadata_path = VECTOR_DIR / f"{collection_name}_metadata.json"
    if not metadata_path.exists():
        raise RuntimeError(f"No {method} index found. Run: python rag_pipeline.py prepare --chunking {method}")
    db = chromadb.PersistentClient(path=str(VECTOR_DIR))
    try:
        collection = db.get_collection(collection_name)
    except Exception as exc:
        raise RuntimeError(f"Vector collection {collection_name} is missing. Rebuild it with the prepare command.") from exc
    embedder = SentenceTransformer(EMBEDDING_MODEL, device="cpu")
    return collection, embedder


def run_rag(pairs: list[dict[str, Any]], method: str, top_k: int, selected_pair: str | None,
            model_id: str, output_dir: Path, retrieval_profile: str = "generic",
            retrieve_only: bool = False) -> None:
    if top_k < 1 or top_k > 12:
        raise ValueError("top_k must be between 1 and 12 passages per paper")
    if retrieval_profile not in {"generic", "pair1_focused", "pair2_focused", "pair3_focused"}:
        raise ValueError(f"Unknown retrieval profile: {retrieval_profile}")
    if retrieval_profile == "pair1_focused" and selected_pair != "pair1":
        raise ValueError("The pair1_focused profile is an isolated Pair 1 experiment; use --pair pair1.")
    if retrieval_profile == "pair2_focused" and selected_pair != "pair2":
        raise ValueError("The pair2_focused profile is an isolated Pair 2 experiment; use --pair pair2.")
    if retrieval_profile == "pair3_focused" and selected_pair != "pair3":
        raise ValueError("The pair3_focused profile is an isolated Pair 3 experiment; use --pair pair3.")

    template_path = ROOT / "prompts" / "rag_zero_shot.txt"
    template = template_path.read_text(encoding="utf-8")
    prompt_hash = sha256_file(template_path)

    # Check experiment compatibility BEFORE retrieval or API calls. The earlier
    # implementation checked this after saving answers, which could spend API
    # credits and then report a configuration error.
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = output_dir / "run_metadata.json"
    prior = load_json(metadata_path) if metadata_path.exists() else {}
    if prior:
        expected = {
            "chunking_method": method,
            "top_k_per_paper": top_k,
            "retrieval_profile": retrieval_profile,
            "model_id": model_id,
            "prompt_sha256": prompt_hash,
        }
        for field, current in expected.items():
            previous_value = prior.get(field, "generic" if field == "retrieval_profile" else None)
            if previous_value != current:
                raise RuntimeError(
                    f"Existing outputs in {output_dir} use a different {field}. "
                    "Use a fresh --output-dir for a different experiment configuration."
                )

    collection, embedder = ensure_index(method)
    records = paper_records(pairs)
    record_by_key = {(record["pair_short"], record["side"]): record for record in records}
    selected = [
        (i, pair) for i, pair in enumerate(pairs, start=1)
        if selected_pair is None or f"pair{i}" == selected_pair
    ]
    if not selected:
        raise ValueError("Unknown pair selection. Choose pair1, pair2, or pair3.")

    output_dir.mkdir(parents=True, exist_ok=True)
    all_refs: dict[str, list[str]] = {}
    retrieved_pairs: set[str] = set()
    generated_pairs: set[str] = set()
    for pair_index, pair in selected:
        pair_short = f"pair{pair_index}"
        paper_a = record_by_key[(pair_short, "A")]
        paper_b = record_by_key[(pair_short, "B")]
        query_a = make_retrieval_query(pair, paper_a, retrieval_profile)
        query_b = make_retrieval_query(pair, paper_b, retrieval_profile)
        passages_a = retrieve_for_paper(collection, embedder, paper_a, query_a, top_k)
        passages_b = retrieve_for_paper(collection, embedder, paper_b, query_b, top_k)
        if not passages_a or not passages_b:
            raise RuntimeError(f"{pair_short}: retrieval returned no passages for Paper A or Paper B")

        # Assign compact citations deterministically within each pair. The model
        # returns [A1]/[B1]; this map expands them to full source references later.
        for passage in passages_a:
            passage["citation_id"] = f"A{passage['rank']}"
        for passage in passages_b:
            passage["citation_id"] = f"B{passage['rank']}"
        citation_refs = {
            passage["citation_id"]: passage["source_ref"]
            for passage in passages_a + passages_b
        }
        all_refs[pair_short] = [f"[{key}] -> [{value}]" for key, value in sorted(citation_refs.items())]
        current_dir = output_dir / pair_short
        current_dir.mkdir(parents=True, exist_ok=True)
        retrieval_data = {
            "pair_short": pair_short,
            "pair_id": pair["pair_id"],
            "domain": pair["domain"],
            "research_question": pair["research_question"],
            "chunking_method": method,
            "top_k_per_paper": top_k,
            "retrieval_profile": retrieval_profile,
            "retrieval_queries": {"A": query_a, "B": query_b},
            "passages": {"A": passages_a, "B": passages_b},
        }
        (current_dir / "retrieved_passages.json").write_text(
            json.dumps(retrieval_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        prompt = build_prompt(template, pair, paper_a, paper_b, passages_a, passages_b)
        (current_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
        retrieved_pairs.add(pair_short)
        if retrieve_only:
            print(f"Retrieved {method}/{pair_short}: {len(passages_a)} passages from Paper A and {len(passages_b)} from Paper B (LLM call skipped)")
            continue
        answer = call_groq(
            prompt, model_id, f"{method}/{pair_short}", citation_refs,
            debug_path=current_dir / "model_raw_response.txt",
        )
        result = {
            **answer,
            "pair_short": pair_short,
            "pair_id": pair["pair_id"],
            "chunking_method": method,
            "top_k_per_paper": top_k,
            "retrieval_profile": retrieval_profile,
            "model_id": model_id,
            "citation_validation": {
                "passed": True,
                "available_citation_ids": sorted(citation_refs),
                "citation_id_to_source_reference": citation_refs,
                "citations_in_explanation": re.findall(r"\[(Paper [AB], [^\]]+)\]", answer["explanation"]),
                "note": "Citation IDs were validated and expanded deterministically to source references; semantic support still requires hand review.",
            },
        }
        (current_dir / "response.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Saved {method}/{pair_short}: {answer['conflict_type']}")
        generated_pairs.add(pair_short)

    completed = set(prior.get("completed_pairs", [])) | generated_pairs
    retrieved = set(prior.get("retrieved_pairs", [])) | retrieved_pairs
    combined_refs = dict(prior.get("source_references_by_pair", {}))
    combined_refs.update(all_refs)
    metadata = {
        "assignment": "Assignment 2 - Grounding Conflict Detection with RAG",
        "chunking_method": method,
        "chunk_words": CHUNK_WORDS,
        "overlap_words": CHUNK_OVERLAP,
        "top_k_per_paper": top_k,
        "retrieval_profile": retrieval_profile,
        "embedding_model": EMBEDDING_MODEL,
        "vector_database": "ChromaDB (cosine similarity)",
        "parser": "PyMuPDF text extraction",
        "prompt_file": "prompts/rag_zero_shot.txt (best Assignment 1 prompt by mean manual explanation score)",
        "prompt_sha256": prompt_hash,
        "model_provider": "Groq",
        "model_id": model_id,
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "retrieved_pairs": sorted(retrieved),
        "completed_pairs": sorted(completed),
        "completed_output_count": len(completed),
        "source_references_by_pair": combined_refs,
        "note": "Citation-format/source-reference checks are automatic; semantic support must be checked manually.",
    }
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Run metadata updated: {metadata_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    validate_cmd = sub.add_parser("validate", help="Validate Assignment 1 inputs and Assignment 2 prompt without downloading or API calls")

    download_cmd = sub.add_parser("download", help="Download the six full-text PDFs from the exact URLs in data/pairs.json")

    prepare_cmd = sub.add_parser("prepare", help="Download, extract, chunk, embed, and index all six papers")
    prepare_cmd.add_argument("--chunking", choices=["fixed", "section_aware"], default="fixed")

    run_cmd = sub.add_parser("run", help="Retrieve passages from both papers in each pair and ask Groq to explain the conflict")
    run_cmd.add_argument("--chunking", choices=["fixed", "section_aware"], default="fixed")
    run_cmd.add_argument("--top-k", type=int, default=DEFAULT_TOP_K, help="Passages retrieved separately from each paper (default: 4)")
    run_cmd.add_argument("--pair", choices=["pair1", "pair2", "pair3"], help="Optional: run one pair only")
    run_cmd.add_argument("--model", default=os.getenv("GROQ_MODEL", DEFAULT_MODEL))
    run_cmd.add_argument("--output-dir", default=None, help="Optional output folder; default depends on chunking method")
    run_cmd.add_argument(
        "--retrieval-profile", choices=["generic", "pair1_focused", "pair2_focused", "pair3_focused"], default="generic",
        help="Query design: generic baseline or paper-specific focused queries for Pairs 1, 2, and 3",
    )
    run_cmd.add_argument(
        "--retrieve-only", action="store_true",
        help="Save retrieved passages and prompt without making a Groq API call",
    )

    args = parser.parse_args()
    try:
        data, pairs = validate_project()
        records = paper_records(pairs)
        if args.command == "validate":
            prompt_path = ROOT / "prompts" / "rag_zero_shot.txt"
            if not prompt_path.exists():
                raise RuntimeError("Missing prompts/rag_zero_shot.txt")
            print("Validated the three Assignment 1 pairs, six paper records, and matching gold labels.")
            print("RAG prompt exists. No files were downloaded and no API call was made.")
        elif args.command == "download":
            download_papers(records)
        elif args.command == "prepare":
            download_papers(records)
            build_index(records, args.chunking)
        elif args.command == "run":
            default_dir = f"outputs/assignment2_{args.chunking}"
            output_dir = Path(args.output_dir) if args.output_dir else ROOT / default_dir
            if not output_dir.is_absolute():
                output_dir = ROOT / output_dir
            run_rag(
                pairs, args.chunking, args.top_k, args.pair, args.model, output_dir,
                retrieval_profile=args.retrieval_profile,
                retrieve_only=args.retrieve_only,
            )
        return 0
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
