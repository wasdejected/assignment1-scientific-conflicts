# Selected paper pairs and full-text sources

**Status:** This is the original candidate set sent to the teaching assistant for the paper-pair checkpoint. Approval/feedback is pending. Keep these pairs until the TA responds; if a pair is rejected, revise it based on that feedback.

All six PDFs are included in `sources/pdfs/` for reading and later assignment work. The summaries used by the experiment are paraphrases, not verbatim abstracts. See `data/pairs.json` for the exact fixed inputs supplied to both prompts.

## Pair 1 - Video-game security / anti-cheat

**Paper A.** Loo, M. M. Z., Luzkov, G., & Burelli, P. (2025). *AntiCheatPT: A Transformer-Based Approach to Cheat Detection in Competitive Computer Games.* 2025 IEEE Conference on Games (CoG). DOI: [10.1109/CoG64752.2025.11114092](https://doi.org/10.1109/CoG64752.2025.11114092). Preprint: [arXiv:2508.06348](https://arxiv.org/abs/2508.06348). Local PDF: `pdfs/AntiCheatPT_2025.pdf`.

**Paper B.** Zhang, J., Sun, C., Gu, Y., Zhang, Q., Lin, J., Du, X., & Qian, C. (2026). *Identify As A Human Does: A Pathfinder of Next-Generation Anti-Cheat Framework for First-Person Shooter Games.* *IEEE Transactions on Information Forensics and Security*, 21, 240-255. DOI: [10.1109/TIFS.2025.3635024](https://doi.org/10.1109/TIFS.2025.3635024). Author preprint: [arXiv:2409.14830](https://arxiv.org/abs/2409.14830). Local PDF: `pdfs/HAWK_arXiv_v2_author_manuscript.pdf` (the included file is the authors’ arXiv v2 manuscript, dated 17 November 2025; use the DOI above for the published journal record).

**Relevant findings.** AntiCheatPT evaluates a transformer-based detector on Counter-Strike 2 and reports 89.17% accuracy and 93.36% ROC AUC on an unaugmented test set built from 795 matches. HAWK evaluates a server-side multi-view framework on CS:GO; its dataset includes 2,979 aimbots, 2,971 wallhacks, and 56,041 players, and the paper reports up to 84% recall and 80% accuracy for the relevant detection tasks, as well as high recall and similar false-positive rate versus the in-use anti-cheat.

**Interpretation caveat.** These are not results from a shared benchmark: the games, data, models, class definitions, and reported metrics differ. The pair is a provisional comparison of data-driven anti-cheat effectiveness and may be judged by the TA to be insufficiently conflicting. Do not claim that one paper proves the other wrong or compare 89.17% accuracy with HAWK's reported recall/accuracy as if they were measured identically.

## Pair 2 - Cybersecurity / AI-generated phishing detection

**Paper A.** Opara, C., Modesti, P., & Golightly, L. (2025). *Evaluating spam filters and Stylometric Detection of AI-generated phishing emails.* *Expert Systems with Applications*, 276, 127044. DOI: [10.1016/j.eswa.2025.127044](https://doi.org/10.1016/j.eswa.2025.127044). Full text: [Teesside University repository PDF](https://research.tees.ac.uk/ws/files/94462470/94408025.pdf). Local PDF: `pdfs/Opara_et_al_2025.pdf`.

**Paper B.** Gutierrez, R., Villegas-Ch, W., & Govea, J. (2026). *Cross-model evaluation of phishing detectors against LLM-generated emails.* *Frontiers in Big Data*, 9, 1883452. DOI: [10.3389/fdata.2026.1883452](https://doi.org/10.3389/fdata.2026.1883452). Open-access PDF: [Frontiers](https://www.frontiersin.org/journals/big-data/articles/10.3389/fdata.2026.1883452/pdf). Local PDF: `pdfs/Gutierrez_et_al_2026.pdf`.

**Relevant findings.** Opara et al. evaluate 63 GPT-4o-generated phishing emails, email-service filtering, and stylometric classifiers; their abstract reports 96% accuracy and 99% AUC for XGBoost. Gutierrez et al. evaluate 9,986 phishing emails and three generators (GPT-4.1, DeepSeek 3.2, and Llama 3.3 70B). Their study reports a 28-percentage-point default-threshold cross-generator F1 gap, reduced to 4 points after threshold recalibration; pooled training reaches F1 = 0.997 on each generator.

**Interpretation caveat.** Gutierrez et al. explicitly state that their high within-generator results confirm and extend Opara et al. (2025). Thus the newer paper does not refute the older single-generator result; it expands the evaluation to generator transfer and calibration. This pair is a provisional scope/conditions comparison, not a direct contradiction. The TA may decide that it does not satisfy the assignment's requirement for genuinely different conclusions.

## Pair 3 - Generative AI and software-developer productivity

**Paper A.** Becker, J., Rush, N., Barnes, B., & Rein, D. (2025). *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity.* [arXiv:2507.09089](https://arxiv.org/abs/2507.09089). Local PDF: `pdfs/Becker_et_al_2025.pdf`.

**Paper B.** Cui, K. Z., Demirer, M., Jaffe, S., Musolff, L., Peng, S., & Salz, T. (2025). *The Effects of Generative AI on High-Skilled Work: Evidence from Three Field Experiments with Software Developers.* Working paper, June 2025. [Full-text PDF](https://www.mertdemirer.com/Papers/Demirer_AI_productivity.pdf). Local PDF: `pdfs/Cui_et_al_2025.pdf`.

**Relevant findings.** Becker et al. report that allowing AI tools increased completion time by 19% in an RCT involving 16 experienced open-source developers and 246 tasks. Cui et al. report a 26.08% increase in completed tasks across three company field experiments involving 4,867 developers.

**Interpretation caveat.** The studies differ in participants, tools, work settings, and outcome measures (time per predefined task versus completed-task output). Their percentages are not directly comparable; the disagreement is methodological and requires explanation rather than a simple comparison of magnitudes.

## Notes for the checkpoint

The three pairs above are the intended candidate set for the TA's review. Pair 1 and Pair 2 have explicit scope/method comparability concerns, which are documented rather than hidden. If the TA rejects either pair, replace only the pair(s) identified in the feedback and update `data/pairs.json`, the corresponding gold label, and the source/report files together before generating new outputs.
