# Engineering with Generative AI - Assignments 1 and 2

Course: Engineering with Generative AI, Winter Semester 2026/27  
Student: Erfan Asadi Gholami  
Repository: `wasdejected/assignment1-scientific-conflicts`

This repository continues Assignment 1 and contains the RAG implementation and recorded experiments for Assignment 2. The same three paper pairs, gold labels, and repository are reused.

## 1. Paper pairs and reference labels

| Pair | Topic | Paper A | Paper B | Gold conflict type |
|---|---|---|---|---|
| 1 | Video-game anti-cheat | Loo et al. (2025), AntiCheatPT | Zhang et al. (2026), HAWK | `methodological_disagreement` |
| 2 | AI-generated phishing | Opara et al. (2025) | Gutierrez et al. (2026) | `definition_scope_mismatch` |
| 3 | AI coding productivity | Becker et al. (2025) | Cui et al. (2025 working-paper version) | `methodological_disagreement` |

Full citations and public PDF URLs are recorded in [`PAPER_SOURCES.md`](PAPER_SOURCES.md). The working-paper version of Cui et al. (2025) is retained because it is the version used in the original Assignment 1 pair and gold label.

The Pair 2 papers also differ in the target classification task: Opara et al. classify AI-generated phishing emails against AI-generated legitimate emails, whereas Gutierrez et al. distinguish human-written phishing from LLM-generated phishing within the phishing category. This distinction is relevant when interpreting their reported scores.

## 2. Assignment 1 baseline

Assignment 1 compared `prompts/zero_shot.txt` and `prompts/structured_comparison.txt` using the same abstract text for both papers in each pair. The saved Groq run used `openai/gpt-oss-120b`.

The recorded automatic conflict-type accuracy was 1/3 for zero-shot and 1/3 for structured comparison (2/6 responses overall). The two prompt strategies are retained as separate result columns in `evaluation/assignment2_results_comparison.csv` and in the final report. The manually assessed mean explanation score was 4.00/5 for zero-shot and 3.67/5 for structured comparison. Zero-shot was therefore used as the starting prompt for Assignment 2.

The original responses, results CSV, manual review, and Assignment 1 report remain in the repository.

## 3. Assignment 2 RAG pipeline

The implementation is in `rag_pipeline.py`:

1. Download the six full-text PDFs using the exact URLs in `data/pairs.json` / `PAPER_SOURCES.md`.
2. Extract text and page/section metadata with PyMuPDF.
3. Split extracted text into chunks and preserve the source paper, section, and page range.
4. Embed chunks with `sentence-transformers/all-MiniLM-L6-v2`.
5. Store embeddings and metadata in ChromaDB using cosine similarity.
6. Retrieve passages separately from Paper A and Paper B, then pass them to Groq with the adapted Assignment 1 zero-shot prompt.
7. Validate citation IDs and expand them into paper/section/page references. This is a structural check only; semantic citation support is reviewed manually.

### Configuration

| Component | Setting |
|---|---|
| PDF extraction | PyMuPDF (`fitz`) |
| Fixed baseline chunking | 220 words; 40-word overlap |
| Section-aware improvement | 220-word target; 40-word overlap; chunks are kept within detected sections |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector database | ChromaDB, cosine similarity |
| Retrieval | Separate query per paper; top 4 passages per paper (unless explicitly stated otherwise) |
| Generation model | Groq `openai/gpt-oss-120b` |
| Generation prompt | `prompts/rag_zero_shot.txt`, adapted from the Assignment 1 zero-shot prompt |

The fixed-chunk preparation run reported 476 chunks: pair1_A 19, pair1_B 111, pair2_A 75, pair2_B 67, pair3_A 126, and pair3_B 78. The section-aware preparation output's total chunk count was not captured in the experiment log shared for this report, so no section-aware total is claimed. When rebuilding the section-aware index, record the final `Index ready: scientific_conflicts_section_aware (N chunks)` line printed by the program; it reports the actual total rather than an estimate.

### Extraction and citation-metadata limitations

The current parser uses PyMuPDF's sorted text extraction (`page.get_text("text", sort=True)`). This does not guarantee correct reading order for every two-column layout and may interleave text from adjacent columns. The original experiments were not re-run with a column-aware parser, so the recorded retrieval results should be interpreted with this limitation in mind. The heading detector is also heuristic: some stored section labels can contain sentence fragments or multiple headings. Page numbers are therefore the more reliable citation locator, and section labels should be manually checked before use. The report uses page-only citations where a section label could not be verified.

## 4. Setup and reproducibility on Windows

Use Python 3.10 or newer. Open a Command Prompt in the repository folder, then run:

```bat
py --version
py -m pip install -r requirements.txt
py -m pytest -q
py rag_pipeline.py validate
```

Set the Groq key in the current Command Prompt session. Do not write it into a project file, upload it, or commit it:

```bat
set "GROQ_API_KEY=YOUR_PRIVATE_GROQ_KEY"
set "GROQ_MODEL=openai/gpt-oss-120b"
```

Download and index all six papers for the fixed baseline:

```bat
py rag_pipeline.py prepare --chunking fixed
```

Run all three fixed Top-4 pairs:

```bat
py rag_pipeline.py run --chunking fixed --top-k 4 --output-dir outputs\assignment2_fixed
```

Build the independent section-aware index and run the same three pairs:

```bat
py rag_pipeline.py prepare --chunking section_aware
py rag_pipeline.py run --chunking section_aware --top-k 4 --output-dir outputs\assignment2_section_aware
```

The first run downloads the PDFs and the embedding model; internet access is required. PDFs are stored in the ignored `sources/pdfs/` directory, and persistent Chroma indexes are stored in the ignored `vector_store/` directory. They are intentionally not included in this repository.

### Manual PDF download fallback

If a publisher blocks the automated download, manually download each paper from the URL listed in `PAPER_SOURCES.md` (or `data/pairs.json`) and place the PDF in `sources/pdfs/` using these exact filenames:

```text
pair1_A.pdf
pair1_B.pdf
pair2_A.pdf
pair2_B.pdf
pair3_A.pdf
pair3_B.pdf
```

Then run `py rag_pipeline.py prepare --chunking fixed` or `py rag_pipeline.py prepare --chunking section_aware`. The files must be valid PDFs; do not rename a publisher HTML landing page to `.pdf`.

### Optional retrieval-query experiments

Focused-query profiles are isolated experiments. Each profile is paper-specific and does not read `evidence_a` or `evidence_b` from the gold labels. Use `--retrieve-only` to inspect passages without making a Groq request:

```bat
py rag_pipeline.py run --chunking fixed --top-k 4 --pair pair1 --retrieval-profile pair1_focused --output-dir outputs\assignment2_pair1_focused_query --retrieve-only
py rag_pipeline.py run --chunking fixed --top-k 4 --pair pair2 --retrieval-profile pair2_focused --output-dir outputs\assignment2_pair2_focused_query --retrieve-only
py rag_pipeline.py run --chunking fixed --top-k 4 --pair pair3 --retrieval-profile pair3_focused --output-dir outputs\assignment2_pair3_focused_query --retrieve-only
```

After inspecting the retrieved evidence, repeat the relevant command without `--retrieve-only` to generate an answer. The Top-8 experiment for Pair 1 was run separately with `--top-k 8` and a separate output directory because run metadata enforces a consistent configuration per output directory.

## 5. Recorded experiment results

The `outputs/` directory preserves the retrieved passages and response JSON files shared during the work. `outputs/experiment_index.json` identifies the configurations and folders. The recorded classification results are:

| Pair | Gold label | Assignment 1 zero-shot | Assignment 1 structured | Fixed Top-4 generic | Fixed Top-4 focused query | Section-aware Top-4 generic |
|---|---|---|---|---|---|---|
| 1 - Anti-cheat | `methodological_disagreement` | Incorrect | Incorrect | Incorrect | Correct | Incorrect |
| 2 - Phishing | `definition_scope_mismatch` | Correct | Correct | Incorrect | Incorrect | Correct |
| 3 - AI coding | `methodological_disagreement` | Incorrect | Incorrect | Incorrect | Incorrect | Incorrect |

The fixed Top-8 Pair 1 run retained the `definition_scope_mismatch` prediction and did not improve classification. The Top-8 retrieval added some irrelevant related-work/reference material and still missed parts of HAWK's quantitative evidence. The focused-query experiments each achieved 1/3 correct classifications; the section-aware generic condition also achieved 1/3. **RAG did not improve conflict-type accuracy over Assignment 1 prompting alone:** the best RAG conditions reached 1/3, matching (not exceeding) each Assignment 1 prompt strategy.

The section-aware experiment improved retrieval for Pair 1 by surfacing HAWK's dataset composition and its reported maximum recall/accuracy. Pair 2 section-aware retrieval yielded the correct gold classification, although not all recalibration results were present in the retrieved context. Pair 3 retrieved useful discussion/conclusion context but the LLM still selected the wrong category.

Each condition was run once on only three paper pairs. The observed change from 0/3 to 1/3 is therefore descriptive and suggestive, not robust evidence of a general improvement. Repeated runs and a larger set of paper pairs would be needed to assess stability.

## 6. Evaluation and manual review

The Assignment 2 instruction requires comparing the conflicting claim/type, checking citation correctness by hand, and checking whether the retriever found gold-label evidence in both papers. The completed review is in `evaluation/assignment2_manual_review.json`; the CSV comparison is generated by:

```bat
py evaluate_rag.py
```

The main citation audit covers the six generic Top-4 responses (three fixed and three section-aware). All six passed automated citation-ID/source-membership validation. After a stricter semantic review, **20/24 citation references (83.3%)** supported their attached claims as written. The four 3/4 cases are fixed Pair 1 (the claim of distinct data-collection pipelines is an inference), fixed Pair 2 ("does not generalize" is stronger than the retrieved evidence establishes), section-aware Pair 1 (player and match counts are different units), and section-aware Pair 3 ("self-selected issues" is unsupported). The fixed Pair 3 and section-aware Pair 2 responses were 4/4.

For HAWK's dataset and metric figures, the report cites page 2 without a section label because the extracted section metadata is not dependable enough to support that more specific locator. The detailed table in `evaluation/assignment2_citation_audit.csv` records the revised counts and qualifications.

In `assignment2_manual_review.json`, `retrieval_helped` is true only when the complete gold evidence sets for both papers were retrieved; it is false when either paper's evidence set was incomplete. This records evidence completeness, not whether the LLM selected the correct conflict type. The focused-query evidence sets were not included in this six-response completeness audit and are marked not assessed in the report table. Citation-ID validation confirms only that a citation refers to a passage supplied to the model; it does not prove semantic entailment.

## 7. When retrieval can make answers worse

The experiments show several failure modes:

- A larger `top_k` can add related-work or reference passages without retrieving the decisive result table (Pair 1 Top-8).
- A relevant passage may still be incomplete or split across chunks, hiding a metric or its experimental qualification.
- Similarity ranking can favour an abstract or a prior-study comparison over the paper's own experiment.
- Two-column extraction can interleave text, while heuristic section detection can attach misleading section labels.
- Even when relevant passages are retrieved, an LLM can conflate different tasks or outcomes and choose the wrong conflict category (Pairs 2 and 3).
- Structurally valid citations can accompany an overstatement or an inference the passage does not fully support.

## 8. AI and tool-use disclosure

ChatGPT was used as a coding and writing assistant for project design, debugging, test development, output inspection, and report preparation. PDF text extraction used PyMuPDF; embeddings used `sentence-transformers/all-MiniLM-L6-v2`; vector search used ChromaDB; generated RAG answers were produced separately through Groq using `openai/gpt-oss-120b`. The original Assignment 1 responses were also generated through Groq. API keys are not included in the repository.

## 9. Submission files

- `rag_pipeline.py` - ingestion, chunking, indexing, retrieval, generation, and citation-format validation.
- `evaluate_rag.py` - comparison with Assignment 1 plus the manual-review table.
- `prompts/rag_zero_shot.txt` - RAG generation prompt.
- `gold_labels/` - original gold labels; unchanged.
- `outputs/` - recorded RAG retrievals and responses.
- `evaluation/` - Assignment 1 data, manual Assignment 2 audit, and comparison CSVs.
- `reports/assignment2_report.pdf` and `.docx` - final report (maximum two pages).

Do not commit `.env`, API keys, Python environments, `sources/pdfs/`, `vector_store/`, or cache folders.
