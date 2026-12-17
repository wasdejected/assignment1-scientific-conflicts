from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag_pipeline import (
    chunk_segments,
    make_retrieval_query,
    paper_records,
    validate_project,
    validate_rag_answer,
)


def _paper():
    _, pairs = validate_project()
    return paper_records(pairs)[0]


def test_section_aware_chunks_do_not_cross_section_boundaries():
    segments = [
        {"page": 1, "section": "I. INTRODUCTION", "text": "introword " * 120},
        {"page": 2, "section": "II. METHODS", "text": "methodword " * 120},
    ]
    chunks = chunk_segments(segments, _paper(), "section_aware", chunk_words=50, overlap=10)
    assert chunks
    assert all(not chunk["section"].startswith("Multiple sections") for chunk in chunks)
    assert {chunk["section"] for chunk in chunks} == {"I. INTRODUCTION", "II. METHODS"}


def test_fixed_chunks_can_cross_a_section_boundary_and_keep_metadata():
    segments = [
        {"page": 1, "section": "I. INTRODUCTION", "text": "introword " * 40},
        {"page": 2, "section": "II. METHODS", "text": "methodword " * 40},
    ]
    chunks = chunk_segments(segments, _paper(), "fixed", chunk_words=60, overlap=10)
    assert any(chunk["section"].startswith("Multiple sections") for chunk in chunks)
    assert all(chunk["page_start"] <= chunk["page_end"] for chunk in chunks)


def test_retrieval_query_does_not_use_gold_evidence():
    _, pairs = validate_project()
    paper = paper_records(pairs)[0]
    query = make_retrieval_query(pairs[0], paper)
    assert pairs[0]["research_question"] in query
    assert "evidence_a" not in query.lower()
    assert "evidence_b" not in query.lower()


def test_citation_validator_accepts_references_from_retrieval():
    refs = {"A1": "Paper A, Section I. INTRODUCTION, p. 1", "B1": "Paper B, Section 2. METHODS, p. 2"}
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "Paper A uses one study design [A1]. "
            "Paper B uses a different evaluation setup [B1]. "
            "The study designs make direct comparison limited [A1][B1]."
        ),
    }
    validated = validate_rag_answer(answer, refs, "test")
    assert "[Paper A, Section I. INTRODUCTION, p. 1]" in validated["explanation"]
    assert "[Paper B, Section 2. METHODS, p. 2]" in validated["explanation"]


def test_citation_validator_rejects_uncited_sentence():
    refs = {
        "A1": "Paper A, Section I. INTRODUCTION, p. 1",
        "B1": "Paper B, Section 2. METHODS, p. 2",
    }
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "Paper A uses one study design [A1]. "
            "The second paper has a different result. "
            "Paper B reports another evaluation [B1]."
        ),
    }
    with pytest.raises(ValueError, match="every explanation sentence"):
        validate_rag_answer(answer, refs, "test")


def test_citation_after_sentence_punctuation_is_attached_to_previous_sentence():
    refs = {
        "A1": "Paper A, Section I. INTRODUCTION, p. 1",
        "B1": "Paper B, Section 2. METHODS, p. 2",
    }
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "Paper A uses one study design. [A1] "
            "Paper B uses a different evaluation setup. [B1] "
            "The study designs make direct comparison limited [A1][B1]."
        ),
    }
    validated = validate_rag_answer(answer, refs, "test")
    assert "[Paper A, Section I. INTRODUCTION, p. 1]." in validated["explanation"]
    assert "[Paper B, Section 2. METHODS, p. 2]." in validated["explanation"]


def test_citation_may_appear_before_or_after_punctuation():
    refs = {
        "A1": "Paper A, Section I. INTRODUCTION, p. 1",
        "B1": "Paper B, Section 2. METHODS, p. 2",
    }
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "Paper A uses one study design [A1]. "
            "Paper B uses a different evaluation setup. [B1] "
            "The study designs make direct comparison limited [A1][B1]."
        ),
    }
    validated = validate_rag_answer(answer, refs, "test")
    assert validated["explanation"].count("[Paper ") == 4


def test_citation_validator_accepts_numbered_sentences_without_false_list_fragments():
    refs = {
        "A1": "Paper A, Section I. INTRODUCTION, p. 1",
        "B1": "Paper B, Section 2. METHODS, p. 2",
    }
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "1. Paper A studies one setting [A1].\n"
            "2. Paper B studies another setting [B1].\n"
            "The study settings limit direct comparison [A1][B1]."
        ),
    }
    validated = validate_rag_answer(answer, refs, "test")
    assert "[Paper A, Section I. INTRODUCTION, p. 1]" in validated["explanation"]
    assert "[Paper B, Section 2. METHODS, p. 2]" in validated["explanation"]


def test_citation_validator_accepts_bulleted_sentences_without_weakening_citation_check():
    refs = {
        "A1": "Paper A, Section I. INTRODUCTION, p. 1",
        "B1": "Paper B, Section 2. METHODS, p. 2",
    }
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "- Paper A studies one setting [A1].\n"
            "- Paper B studies another setting [B1].\n"
            "The study settings limit direct comparison [A1][B1]."
        ),
    }
    validated = validate_rag_answer(answer, refs, "test")
    assert "[Paper A, Section I. INTRODUCTION, p. 1]" in validated["explanation"]
    assert "[Paper B, Section 2. METHODS, p. 2]" in validated["explanation"]


def test_final_comparative_sentence_must_cite_both_papers():
    refs = {
        "A1": "Paper A, Section I. INTRODUCTION, p. 1",
        "B1": "Paper B, Section 2. METHODS, p. 2",
    }
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "Paper A uses one study design [A1]. "
            "Paper B uses a different evaluation setup [B1]. "
            "The findings are not directly comparable [A1]."
        ),
    }
    with pytest.raises(ValueError, match="final comparative sentence must cite at least one passage from both"):
        validate_rag_answer(answer, refs, "test")


def test_final_comparative_sentence_accepts_both_paper_citations():
    refs = {
        "A1": "Paper A, Section I. INTRODUCTION, p. 1",
        "B1": "Paper B, Section 2. METHODS, p. 2",
    }
    answer = {
        "conflicting_claim": "The studies use different settings.",
        "conflict_type": "methodological_disagreement",
        "explanation": (
            "Paper A uses one study design [A1]. "
            "Paper B uses a different evaluation setup [B1]. "
            "The findings are not directly comparable [A1][B1]."
        ),
    }
    validated = validate_rag_answer(answer, refs, "test")
    assert "[Paper A, Section I. INTRODUCTION, p. 1]" in validated["explanation"]
    assert "[Paper B, Section 2. METHODS, p. 2]" in validated["explanation"]


def test_rag_prompt_requires_citations_on_comparative_sentence():
    prompt = (Path(__file__).resolve().parents[1] / "prompts" / "rag_zero_shot.txt").read_text(encoding="utf-8")
    assert "exactly 3 complete prose sentences" in prompt
    assert "at least one Paper A passage AND at least one Paper B passage" in prompt


def test_pair1_focused_query_targets_hawk_own_evaluation_without_gold_text():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_b = next(record for record in records if record["paper_id"] == "pair1_B")
    query = make_retrieval_query(pairs[0], paper_b, "pair1_focused").lower()
    assert "hawk's own empirical evaluation" in query
    assert "accuracy" in query and "recall" in query
    assert "related works" in query
    assert "evidence_b" not in query


def test_pair1_focused_query_is_paper_specific():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_a = next(record for record in records if record["paper_id"] == "pair1_A")
    paper_b = next(record for record in records if record["paper_id"] == "pair1_B")
    query_a = make_retrieval_query(pairs[0], paper_a, "pair1_focused")
    query_b = make_retrieval_query(pairs[0], paper_b, "pair1_focused")
    assert "CS2CD dataset construction" in query_a
    assert "HAWK's own empirical evaluation" in query_b
    assert query_a != query_b


def test_pair1_focused_profile_rejects_other_pairs():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_pair2 = next(record for record in records if record["paper_id"] == "pair2_B")
    with pytest.raises(ValueError, match="cannot be used for other pairs"):
        make_retrieval_query(pairs[1], paper_pair2, "pair1_focused")


def test_pair2_focused_query_targets_cross_model_calibration_without_gold_text():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_b = next(record for record in records if record["paper_id"] == "pair2_B")
    query = make_retrieval_query(pairs[1], paper_b, "pair2_focused").lower()
    assert "cross-model transferability" in query
    assert "threshold-recalibration" in query
    assert "aggregated-pool" in query
    assert "related works" in query
    assert "evidence_b" not in query


def test_pair2_focused_query_is_paper_specific():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_a = next(record for record in records if record["paper_id"] == "pair2_A")
    paper_b = next(record for record in records if record["paper_id"] == "pair2_B")
    query_a = make_retrieval_query(pairs[1], paper_a, "pair2_focused")
    query_b = make_retrieval_query(pairs[1], paper_b, "pair2_focused")
    assert "GPT-4o-generated phishing emails" in query_a
    assert "cross-model transferability evaluation" in query_b
    assert query_a != query_b


def test_pair2_focused_profile_rejects_other_pairs():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_pair1 = next(record for record in records if record["paper_id"] == "pair1_B")
    with pytest.raises(ValueError, match="cannot be used for other pairs"):
        make_retrieval_query(pairs[0], paper_pair1, "pair2_focused")


def test_pair3_focused_query_targets_each_papers_own_productivity_measure_without_gold_text():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_a = next(record for record in records if record["paper_id"] == "pair3_A")
    paper_b = next(record for record in records if record["paper_id"] == "pair3_B")
    query_a = make_retrieval_query(pairs[2], paper_a, "pair3_focused").lower()
    query_b = make_retrieval_query(pairs[2], paper_b, "pair3_focused").lower()
    assert "experienced open-source developers" in query_a
    assert "task-completion time" in query_a
    assert "predefined tasks" in query_a
    assert "three randomized field experiments" in query_b
    assert "weekly completed tasks" in query_b
    assert "standard error" in query_b
    assert "evidence_a" not in query_a and "evidence_b" not in query_a
    assert "evidence_a" not in query_b and "evidence_b" not in query_b
    assert query_a != query_b


def test_pair3_focused_profile_rejects_other_pairs():
    _, pairs = validate_project()
    records = paper_records(pairs)
    paper_pair2 = next(record for record in records if record["paper_id"] == "pair2_B")
    with pytest.raises(ValueError, match="cannot be used for other pairs"):
        make_retrieval_query(pairs[1], paper_pair2, "pair3_focused")


def test_pair3_focused_profile_is_available_only_for_pair3_run():
    source = (Path(__file__).resolve().parents[1] / "rag_pipeline.py").read_text(encoding="utf-8")
    assert '"pair3_focused"' in source
    assert 'choices=["generic", "pair1_focused", "pair2_focused", "pair3_focused"]' in source
