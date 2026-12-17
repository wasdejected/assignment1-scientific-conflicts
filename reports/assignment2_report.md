# Assignment 2: Grounding Conflict Detection with RAG

Engineering with Generative AI | Winter Semester 2026/27  
Erfan Asadi Gholami

## 1. RAG pipeline and experimental design

We reused the three paper pairs, gold labels and repository from Assignment 1. PyMuPDF extracted text from all six full-text PDFs while retaining page and detected-section metadata. The fixed baseline used 220-word chunks with 40-word overlap and produced 476 chunks. The section-aware condition used the same target size and overlap while keeping chunks within detected sections. Chunks were embedded with `sentence-transformers/all-MiniLM-L6-v2` and stored in ChromaDB using cosine similarity.

Paper A and Paper B were queried separately; the default was four passages per paper. Groq `openai/gpt-oss-120b` generated answers using an adapted Assignment 1 zero-shot prompt.

The controlled chunking comparison kept the embedding model, vector database, top-k, generic query profile, generation model and prompt constant; only chunking changed. We also ran separate paper-specific focused-query experiments and a Top-8 retrieval ablation for Pair 1.

## 2. Conflict-type and evidence-retrieval results

| Pair | Gold label | A1 zero-shot | A1 structured | Fixed Top-4 | Section-aware Top-4 | Focused query | Gold evidence A/B (fixed → section-aware) |
|---|---|---|---|---|---|---|---|
| 1. Anti-cheat | `methodological_disagreement` | × def./scope | × def./scope | × def./scope | × def./scope | ✓ methodological | ✓/✗ → ✓/✓ |
| 2. Phishing | `definition_scope_mismatch` | ✓ def./scope | ✓ def./scope | × methodological | ✓ def./scope | × methodological | ✓/✗ → ✓/✗ |
| 3. AI coding | `methodological_disagreement` | × contradictory | × contradictory | × def./scope | × def./scope | × def./scope | ✓/✓ → ✓/✓ |

*Legend:* ✓ = correct classification or complete gold evidence retrieved; × = incorrect classification or incomplete evidence. `def./scope` abbreviates `definition_scope_mismatch`. Evidence shows Paper A/Paper B, respectively. The evidence column compares the primary fixed and section-aware Top-4 runs.

Assignment 1 achieved 1/3 correct conflict-type predictions for each prompt strategy (2/6 responses overall). Zero-shot had the higher manually assessed mean explanation score (4.00/5 versus 3.67/5 for structured comparison), so it was selected as the RAG starting prompt. Fixed generic Top-4 achieved 0/3; section-aware generic Top-4 achieved 1/3; the separate focused-query runs also achieved 1/3. No single RAG configuration correctly classified all three pairs.

The separate Top-8 Pair 1 run did not change its predicted category and added irrelevant related-work/reference material.

## 3. Evidence retrieval and citation audit

**Pair 1 - Anti-cheat.** Section-aware retrieval recovered HAWK's gold-label dataset evidence: 2,979 aimbots, 2,971 wallhacks, 56,041 players, and reported maxima of 84% recall and 80% accuracy [Paper B, Section A. Server-Side and Client-Side Anti-Cheat, p. 2]. The fixed Top-4 run retrieved only a qualitative description of HAWK's high recall and acceptable accuracy. Counts of matches and players are different units and must not be presented as a like-for-like dataset-size comparison [Paper A, Section A. Data collection, p. 1; Paper B, Section A. Server-Side and Client-Side Anti-Cheat, p. 2].

**Pair 2 - Phishing.** The studies do not use identical target labels: Paper A's stylometric task distinguishes AI-generated phishing from AI-generated legitimate email, whereas Paper B distinguishes human-written phishing from LLM-generated phishing within the phishing category [Paper A, Section 4.1.2, p. 7; Paper B, Section 1 Introduction, pp. 2-3].

Focused retrieval surfaced Paper B's 28-percentage-point default-threshold F1 gap, its reduction to 4 points after recalibration, and pooled F1 of 0.997 [Paper B, Section 5.2, p. 15]. However, the generated focused-query answer did not explain these mitigations and still selected the wrong category.

**Pair 3 - AI coding productivity.** Paper A reports 19% more time to complete predefined tasks for experienced open-source developers, while Paper B reports a 26.08% increase in weekly completed tasks across three company field experiments [Paper A, Section 1 Introduction, pp. 1-2; Paper B, Section Abstract, p. 1]. Time per predefined task and weekly task output are different outcome measures; the percentages are not directly comparable.

The model repeatedly noticed different populations and work contexts but continued to choose the wrong category [Paper A, Section 4 Discussion, pp. 10-11; Paper B, Section 6 Conclusion, pp. 19-20].

All six primary fixed/section-aware responses passed automated citation-ID/source-membership validation. We manually checked 24 citation references against retrieved text and the cited source-paper sections; 22/24 (91.7%) supported the attached claim as written. **The two 3/4 cases** were section-aware Pair 1 and section-aware Pair 3; the other four primary responses were 4/4. The Pair 1 qualification concerns comparing player and match counts as if they were equivalent.

The Pair 3 qualification concerns wording that calls tasks "self-selected" when the source supports familiar repositories and real tasks, but not that specific claim. A valid citation ID does not guarantee that the cited passage entails the statement.

## 4. Improvement, examples and limitations

The main improvement was section-aware chunking. In the controlled generic Top-4 comparison, it increased conflict-type accuracy from 0/3 to 1/3 and improved Pair 1 evidence coverage, but it did not solve all pairs. Focused queries were a separate retrieval-query experiment: they correctly classified Pair 1 and surfaced Pair 2 calibration evidence, although the Pair 2 generator did not use that evidence correctly; Pair 3 remained misclassified.

Retrieval helped when section-aware chunking surfaced HAWK's own quantitative evidence that generic retrieval missed (Pair 1). It did not help when relevant passages were retrieved but the LLM still confused task definitions, outcomes or conflict categories (Pairs 2 and 3).

Retrieval can make an answer worse when similarity ranking selects related work instead of the decisive results table, increasing top-k adds noisy passages, chunking hides context, or the model treats an incomplete passage as the whole study. The citation validator checks format and source membership, not semantic entailment.

## AI and tool-use disclosure

ChatGPT assisted with planning, coding, debugging, test development, output review and report preparation. PDF extraction used PyMuPDF; embeddings used `sentence-transformers/all-MiniLM-L6-v2`; vector search used ChromaDB. RAG answers were generated separately through Groq using `openai/gpt-oss-120b`. API credentials are not included.
