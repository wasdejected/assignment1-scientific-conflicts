# Assignment 2: Grounding Conflict Detection with RAG

Engineering with Generative AI | Winter Semester 2026/27  
Erfan Asadi Gholami

## 1. RAG pipeline and experimental design

We reused the three paper pairs, gold labels and repository from Assignment 1. PyMuPDF extracted text from all six full-text PDFs with page and detected-section metadata. Fixed chunks used 220 words with 40-word overlap and produced 476 chunks. The section-aware condition used the same target size and overlap while keeping chunks within detected sections. Chunks were embedded with `sentence-transformers/all-MiniLM-L6-v2` and stored in ChromaDB using cosine similarity. Paper A and Paper B were queried separately; the default was four passages per paper. Groq `openai/gpt-oss-120b` generated answers using the adapted Assignment 1 zero-shot prompt.

The controlled chunking comparison kept the embedding model, vector database, top-k, generic query profile, generation model and prompt constant; only chunking changed. We also ran separate paper-specific focused-query experiments and a Top-8 retrieval ablation for Pair 1.

## 2. Conflict-type and evidence-retrieval results

| Pair | Gold label | A1 zero-shot | A1 structured | Fixed Top-4 | Section-aware Top-4 | Focused query | Gold evidence A/B: fixed; focused; section-aware |
|---|---|---|---|---|---|---|---|
| 1. Anti-cheat | Methodological | × def./scope | × def./scope | × def./scope | × def./scope | ✓ methodological | ✓/×; n/a; ✓/✓ |
| 2. Phishing | Scope mismatch | ✓ scope | ✓ scope | × methodological | ✓ scope | × methodological | ✓/×; n/a; ✓/× |
| 3. AI coding | Methodological | × contradictory | × contradictory | × def./scope | × def./scope | × def./scope | ✓/✓; n/a; ✓/✓ |

Classification columns: ✓ = exact gold conflict type; × = incorrect type. Gold-label abbreviations: Methodological = `methodological_disagreement`; Scope mismatch = `definition_scope_mismatch`. Evidence shows Paper A/Paper B completeness. For evidence, ✓ = complete gold evidence retrieved and × = incomplete; focused-query completeness was not included in the six-response manual evidence audit (n/a).

Assignment 1 achieved 1/3 correct conflict-type predictions for each prompt strategy (2/6 overall). Zero-shot had the higher manually assessed mean explanation score (4.00/5 versus 3.67/5 for structured comparison), so it was selected as the RAG starting prompt. Fixed generic Top-4 achieved 0/3; section-aware generic Top-4 achieved 1/3; the focused-query runs also achieved 1/3. **RAG did not beat prompting alone:** the best RAG conditions matched, but did not exceed, Assignment 1's 1/3 accuracy. The Top-8 Pair 1 ablation did not change its predicted category and added irrelevant related-work/reference material.

Each condition was run once on only three pairs. The observed 0/3-to-1/3 change is descriptive and suggestive, not robust evidence of general improvement; repeated runs and more pairs are needed.

## 3. Evidence retrieval and citation audit

**Pair 1 - Anti-cheat.** Section-aware retrieval recovered HAWK's dataset evidence: 2,979 aimbots, 2,971 wallhacks, 56,041 players, and reported maxima of 84% recall and 80% accuracy [Paper B, p. 2]. The fixed Top-4 run retrieved only a qualitative description of HAWK's high recall and acceptable accuracy. Counts of matches and players are different units and must not be presented as a like-for-like dataset-size comparison [Paper A, Section A, p. 1; Paper B, p. 2].

**Pair 2 - Phishing.** The studies do not use identical target labels: Paper A's stylometric task distinguishes AI-generated phishing from AI-generated legitimate email, whereas Paper B distinguishes human-written phishing from LLM-generated phishing within the phishing category [Paper A, Section 4.1.2, p. 7; Paper B, Section 1, pp. 2-3]. Focused retrieval surfaced Paper B's 28-percentage-point default-threshold F1 gap, its reduction to 4 points after recalibration, and pooled F1 of 0.997 [Paper B, p. 15]. However, the generated focused-query answer did not explain these mitigations and still selected the wrong category.

**Pair 3 - AI coding productivity.** Paper A reports 19% more time to complete predefined tasks for experienced open-source developers, while Paper B reports a 26.08% increase in weekly completed tasks across three company field experiments [Paper A, Section 1, pp. 1-2; Paper B, Abstract, p. 1]. Time per predefined task and weekly task output are different outcome measures; the percentages are not directly comparable.

All six primary fixed/section-aware responses passed automated citation-ID/source-membership validation. A stricter manual review found that 20/24 citation references (83.3%) supported their attached claims as written. The four 3/4 cases were fixed Pair 1 ("distinct data-collection pipelines" is an inference), fixed Pair 2 ("does not generalize" is stronger than the retrieved passages establish), section-aware Pair 1 (player and match counts are different units), and section-aware Pair 3 ("self-selected issues" is unsupported). Fixed Pair 3 and section-aware Pair 2 were 4/4. A valid citation ID does not guarantee semantic entailment.

The section detector is heuristic, and the saved outputs contain some incomplete or composite section labels. Page numbers are more reliable; the report uses page-only citations where a section label could not be verified. The parser also uses PyMuPDF's sorted text extraction, which can interleave text in some two-column layouts. The historical experiments were not re-run with a column-aware parser, so this is a limitation of the recorded retrieval results.

## 4. Improvement, examples and limitations

The main improvement was section-aware chunking. In the controlled generic Top-4 comparison, it increased conflict-type accuracy from 0/3 to 1/3 and improved Pair 1 evidence coverage, but it did not solve all pairs. Focused queries were a separate retrieval-query experiment: they correctly classified Pair 1 and surfaced Pair 2 calibration evidence, although the Pair 2 generator did not use that evidence correctly; Pair 3 remained misclassified. The section-aware chunk total was not preserved in the experiment log and is not estimated here; the preparation command prints it when the index is rebuilt.

Retrieval helped when section-aware chunking surfaced HAWK's quantitative evidence that generic retrieval missed (Pair 1). It did not help when relevant passages were retrieved but the LLM still confused task definitions, outcomes or conflict categories (Pairs 2 and 3). Retrieval can also make answers worse when similarity ranking selects related work instead of decisive results, top-k adds noisy passages, chunking hides context, or the model overstates what a retrieved passage supports.

## AI and tool-use disclosure

ChatGPT assisted with planning, coding, debugging, test development, output review and report preparation. PDF extraction used PyMuPDF; embeddings used `sentence-transformers/all-MiniLM-L6-v2`; vector search used ChromaDB. RAG answers were generated separately through Groq using `openai/gpt-oss-120b`. API credentials are not included.
