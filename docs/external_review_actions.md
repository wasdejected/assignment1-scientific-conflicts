# Review of the seven external suggestions

| # | Decision | Action in this update |
|---|---|---|
| 1. Two-column PDF extraction | Important; not silently changed | Documented as a limitation in the report and README. The current pipeline uses PyMuPDF sorted text extraction; no column-aware re-extraction or new RAG run was performed, so recorded outputs are not represented as if they came from a fixed parser. A proper fix requires parser change and rerunning the six-paper preparation plus experiments. |
| 2. HAWK section locator | Important | Changed the report's HAWK metrics citation to page-only `[Paper B, p. 2]`; it no longer claims the metrics are in the named subsection. |
| 3. Noisy section labels | Important | Documented heuristic heading detection and the saved labels' limitations; the final report uses stable concise section identifiers only where verified and page-only citations otherwise. Historical JSON outputs remain unchanged because rewriting their metadata would make them look like re-generated results. |
| 4. Citation audit leniency | Important; corrected | Re-reviewed fixed Pair 1 and Pair 2 comparative statements. Both were downgraded from 4/4 to 3/4. Audit total is now 20/24 (83.3%), with four documented 3/4 cases. JSON and CSV were updated. |
| 5. Report table and conclusion | Important; corrected | Separated classification and evidence legends; shortened gold-label display names; marked focused-query evidence completeness as `n/a` because it was not part of the six-response audit; explicitly states RAG did not beat Assignment 1 prompting accuracy. |
| 6. Small sample | Important; documented | Added caution that each condition ran once on only three pairs; 0/3 to 1/3 is descriptive/suggestive, not robust evidence of general improvement. |
| 7. Reproducibility | Important; corrected where possible | Added manual PDF download fallback and exact expected filenames. The section-aware total chunk count was not preserved; no value is invented. README now tells the user to record the `Index ready: ... (N chunks)` line when rebuilding. |

The full pipeline was not re-run. In particular, changing PDF reading order would alter chunk contents and could change retrieved passages, citation IDs, and generated answers. The report therefore describes the existing experiments and their limitations rather than claiming an unperformed improved run.
