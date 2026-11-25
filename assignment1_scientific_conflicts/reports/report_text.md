# Assignment 1 - Detecting Scientific Conflicts with Prompting

**Erfan Asadi Gholami | Engineering with Generative AI | WS 2026/27**  
**Working draft: TA approval and restored-pair Groq results pending**

## Aim and setup
This experiment compares zero-shot and structured-comparison prompting for identifying tensions between three paper pairs. Both prompts receive the same fixed, abstract-derived summaries. The model returns JSON with `conflicting_claim`, `conflict_type`, and a 2-4 sentence `explanation`. The candidate set is the original one sent to the TA; approval is pending. The papers were selected from related work/evaluation studies in the three chosen areas, and openly accessible full-text PDFs were obtained from publisher, institutional-repository, or arXiv sources.

## Candidate paper pairs
1. **Video-game anti-cheat - AntiCheatPT (Loo et al., 2025) vs. HAWK (Zhang et al., 2026).** AntiCheatPT reports 89.17% accuracy and 93.36% ROC AUC on Counter-Strike 2 data; HAWK evaluates a multi-view server-side system on CS:GO. Different games, datasets, tasks, and metrics prevent direct score comparison. Provisional label: `methodological_disagreement`.
2. **AI-generated phishing - Opara et al. (2025) vs. Gutierrez et al. (2026).** Opara et al. study GPT-4o-generated phishing emails; Gutierrez et al. test three generators and cross-generator transfer/calibration. The later paper says its within-generator results confirm and extend Opara et al., so this is a scope/conditions comparison, not a refutation. Provisional label: `definition_scope_mismatch`.
3. **AI coding productivity - Becker et al. (2025) vs. Cui et al. (2025).** Becker et al. report 19% longer completion time in a small developer RCT, while Cui et al. report 26.08% more completed tasks across company experiments. Different participants, settings, and outcome measures make this a methodological comparison rather than directly comparable percentages. Provisional label: `methodological_disagreement`.

## Prompts used
**Zero-shot template:**
> You are comparing two scientific papers for a university assignment. Identify the main substantive tension, disagreement, or difference in scope between them. Do not force a direct contradiction when one paper extends, qualifies, or evaluates a narrower condition than the other. Choose exactly one conflict_type from: contradictory_results, methodological_disagreement, replication_failure, definition_scope_mismatch, effect_size_disagreement, outdated_information. Use only the supplied paper summaries. Do not invent facts. When the papers use different games, datasets, populations, generators, experimental settings, metrics, or outcome definitions, state why that limits direct comparison. Return only valid JSON with exactly these keys: conflicting_claim, conflict_type, explanation. The explanation must contain 2-4 sentences.

**Structured-comparison template:**
> Compare the two scientific papers systematically before answering. Consider: (1) whether they ask the same or closely related research question; (2) their populations, games, datasets, LLM generators, and settings; (3) their methods and outcome measures; (4) whether the reported results point in different directions or instead differ in scope/conditions; and (5) whether the apparent disagreement is best explained by methodology, failed replication, or a difference in definitions/scope. Do not treat results measured on different outcomes or non-matching datasets as directly interchangeable. If the later paper confirms, extends, or qualifies the earlier paper rather than refuting it, explicitly say so. Do not invent facts absent from the summaries. Choose exactly one conflict_type from: contradictory_results, methodological_disagreement, replication_failure, definition_scope_mismatch, effect_size_disagreement, outdated_information. Return only valid JSON with exactly these keys: conflicting_claim, conflict_type, explanation. The explanation must contain 2-4 sentences and state the key reason for the disagreement or scope difference.

For both templates, the runner inserts the same `Paper A: {paper_a_title} / {paper_a_text}` and `Paper B: {paper_b_title} / {paper_b_text}` fields from `data/pairs.json`.

## Results - pending approved-pair run
| Pair | Prompt | Type correct? | Main claim? | Explanation / 5 |
|---|---|---|---|---:|
| Anti-cheat | Zero-shot | Pending | Pending | - |
| Anti-cheat | Structured | Pending | Pending | - |
| Phishing | Zero-shot | Pending | Pending | - |
| Phishing | Structured | Pending | Pending | - |
| AI productivity | Zero-shot | Pending | Pending | - |
| AI productivity | Structured | Pending | Pending | - |

## Failure case and abstract-only assessment
Failure case: pending inspection of the six restored-pair outputs. Select a real error and explain its likely cause. Abstracts may reveal broad questions and headline findings, but can omit operational definitions, dataset construction, sampling, baselines, uncertainty, subgroup results, and limitations. Full-text methods, results, tables, and appendices are needed to judge comparability; this is the evidence gap to revisit with RAG in Assignment 2.

## AI/tool-use disclosure
ChatGPT was used as a coding and writing assistant to inspect candidate papers, prepare fixed summaries and provisional gold labels, design prompts, implement/test scripts, and prepare this draft. Insert the actual Groq model ID from `run_metadata.json` after the approved-pair run.

## References
1. Loo et al. (2025), *AntiCheatPT*, IEEE Conference on Games. DOI: 10.1109/CoG64752.2025.11114092.
2. Zhang et al. (2026), *HAWK*, IEEE TIFS 21, 240-255. DOI: 10.1109/TIFS.2025.3635024. Included PDF is arXiv v2 author manuscript.
3. Opara et al. (2025), *Expert Systems with Applications*, 276, 127044. DOI: 10.1016/j.eswa.2025.127044.
4. Gutierrez et al. (2026), *Frontiers in Big Data*, 9, 1883452. DOI: 10.3389/fdata.2026.1883452.
5. Becker et al. (2025), arXiv:2507.09089.
6. Cui et al. (2025), working paper.
