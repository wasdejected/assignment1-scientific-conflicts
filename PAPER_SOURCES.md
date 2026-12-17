# Paper pairs and full-text sources

All six papers have openly accessible full-text PDFs through the links below. The repository records those public PDF URLs; it does not redistribute copies of the papers. The model input in `data/pairs.json` contains the abstracts used in the experiment, and both prompting strategies receive the same text.

## Pair 1 - Video-game security / anti-cheat

**Paper A.** Loo, M. M. Z., Luzkov, G., & Burelli, P. (2025). *AntiCheatPT: A Transformer-Based Approach to Cheat Detection in Competitive Computer Games.* 2025 IEEE Conference on Games (CoG). DOI: [10.1109/CoG64752.2025.11114092](https://doi.org/10.1109/CoG64752.2025.11114092). Preprint: [arXiv:2508.06348](https://arxiv.org/abs/2508.06348). Full-text PDF: [arXiv PDF](https://arxiv.org/pdf/2508.06348).

**Paper B.** Zhang, J., Sun, C., Gu, Y., Zhang, Q., Lin, J., Du, X., & Qian, C. (2026). *Identify As A Human Does: A Pathfinder of Next-Generation Anti-Cheat Framework for First-Person Shooter Games.* *IEEE Transactions on Information Forensics and Security*, 21, 240-255. DOI: [10.1109/TIFS.2025.3635024](https://doi.org/10.1109/TIFS.2025.3635024). Author preprint: [arXiv:2409.14830](https://arxiv.org/abs/2409.14830). Full-text PDF: [arXiv PDF](https://arxiv.org/pdf/2409.14830) (authors’ v2 manuscript; use the DOI above for the published journal record).

**Relevant findings.** AntiCheatPT evaluates a transformer-based detector on Counter-Strike 2 and reports 89.17% accuracy and 93.36% ROC AUC on an unaugmented test set built from 795 matches. HAWK evaluates a server-side multi-view framework on CS:GO; its dataset includes 2,979 aimbots, 2,971 wallhacks, and 56,041 players, and the paper reports up to 84% recall and 80% accuracy for the relevant detection tasks, as well as high recall and similar false-positive rate versus the in-use anti-cheat.

**Interpretation.** The studies do not use a shared benchmark: the games, data, models, class definitions, and reported metrics differ. This is a methodological comparison of data-driven anti-cheat approaches under different evaluation conditions. The reported accuracy, AUC, and recall values should not be treated as directly comparable estimates.

## Pair 2 - Cybersecurity / AI-generated phishing detection

**Paper A.** Opara, C., Modesti, P., & Golightly, L. (2025). *Evaluating spam filters and Stylometric Detection of AI-generated phishing emails.* *Expert Systems with Applications*, 276, 127044. DOI: [10.1016/j.eswa.2025.127044](https://doi.org/10.1016/j.eswa.2025.127044). Full text: [Teesside University repository PDF](https://research.tees.ac.uk/ws/files/94462470/94408025.pdf).

**Paper B.** Gutierrez, R., Villegas-Ch, W., & Govea, J. (2026). *Cross-model evaluation of phishing detectors against LLM-generated emails.* *Frontiers in Big Data*, 9, 1883452. DOI: [10.3389/fdata.2026.1883452](https://doi.org/10.3389/fdata.2026.1883452). Open-access PDF: [Frontiers](https://www.frontiersin.org/journals/big-data/articles/10.3389/fdata.2026.1883452/pdf).

**Relevant findings.** Opara et al. evaluate 63 GPT-4o-generated phishing emails, email-service filtering, and stylometric classifiers; their abstract reports 96% accuracy and 99% AUC for XGBoost. Gutierrez et al. evaluate 9,986 phishing emails and three generators (GPT-4.1, DeepSeek 3.2, and Llama 3.3 70B). Their study reports a 28-percentage-point default-threshold cross-generator F1 gap, reduced to 4 points after threshold recalibration; pooled training reaches F1 = 0.997 on each generator.

**Interpretation.** The papers examine different evaluation scopes and target labels. Opara et al. classify AI-generated phishing emails against AI-generated legitimate emails, while Gutierrez et al. distinguish human-written phishing from LLM-generated phishing within the phishing category. Gutierrez et al. also add cross-generator testing and threshold calibration: the comparison asks whether strong within-generator scores establish robustness to unseen generators, and the later study reports a transfer gap under the default threshold and evaluates ways to reduce it. This is best framed as a definition/scope mismatch across task definitions and deployment conditions.

## Pair 3 - Generative AI and software-developer productivity

**Paper A.** Becker, J., Rush, N., Barnes, B., & Rein, D. (2025). *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity.* [arXiv:2507.09089](https://arxiv.org/abs/2507.09089). Full-text PDF: [arXiv PDF](https://arxiv.org/pdf/2507.09089).

**Paper B.** Cui, K. Z., Demirer, M., Jaffe, S., Musolff, L., Peng, S., & Salz, T. (2025). *The Effects of Generative AI on High-Skilled Work: Evidence from Three Field Experiments with Software Developers.* Working paper, June 2025. [Full-text PDF](https://www.mertdemirer.com/Papers/Demirer_AI_productivity.pdf).

**Relevant findings.** Becker et al. report that allowing AI tools increased completion time by 19% in an RCT involving 16 experienced open-source developers and 246 tasks. Cui et al. report a 26.08% increase in completed tasks across three company field experiments involving 4,867 developers.

**Interpretation.** The studies differ in participants, tools, work settings, and outcome measures (time per predefined task versus completed-task output). Their percentages are not directly comparable; this is a methodological disagreement that must be interpreted in the context of each study design.


## How I found the papers

I began with three topics that interested me: video-game anti-cheat, phishing detection, and AI-assisted software development. I searched Google Scholar for studies in those areas and also used AI tools to discover further candidates and search terms. I then checked the abstracts and relevant full-text sections, compared the research settings and results, and kept papers with openly accessible PDFs for the next assignment.

**Version note for Pair 3, Paper B:** The PDF linked above is the June 2025 working-paper version used for this assignment. The work was later published online in *Management Science* on 27 February 2026 under DOI [10.1287/mnsc.2025.00535](https://doi.org/10.1287/mnsc.2025.00535). The experiment input and gold label keep the 2025 working-paper citation because that is the version used in this project.
