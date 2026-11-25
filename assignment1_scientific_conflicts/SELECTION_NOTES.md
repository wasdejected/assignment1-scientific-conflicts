# Selection notes - TA checkpoint pending

## Candidate set to keep for now

These are the original three pairs selected and sent to the teaching assistant for review. Do not silently replace them with other fields or topics while the TA's decision is pending:

1. **Video-game security:** AntiCheatPT (Loo et al., 2025) vs. HAWK (Zhang et al., 2026).
2. **Cybersecurity / AI-generated phishing:** Opara et al. (2025) vs. Gutierrez et al. (2026).
3. **AI coding productivity:** Becker et al. (2025) vs. Cui et al. (2025).

## Suitability caveats that must remain visible

- **Pair 1:** AntiCheatPT uses Counter-Strike 2 and a transformer model; HAWK uses CS:GO, a server-side multi-view framework, and different data and metrics. The papers are related, but not a common benchmark. The values cannot be compared as if they measure the same task under the same protocol. This pair is kept because it is the originally selected candidate under TA review, not because a direct contradiction has been proven.
- **Pair 2:** Opara et al. test one generator (GPT-4o) and report high stylometric detection performance. Gutierrez et al. test three generators and add cross-model transfer and threshold calibration. Their discussion explicitly says the within-generator results confirm and extend Opara et al. This is a scope/condition extension, not a refutation of Opara et al.
- **Pair 3:** Becker et al. measure time per predefined task; Cui et al. measure completed-task output in company field experiments. The findings point in different productivity directions, but the two percentages are not directly comparable.

## How to proceed after TA feedback

If the TA approves all three pairs, keep this data set and run the six Groq calls. If the TA rejects Pair 1 or Pair 2, replace only the rejected pair(s) and update its entry in `data/pairs.json`, matching file in `gold_labels/`, citations in `sources/paper_sources.md`, and report text before running the experiment. Do not reuse results produced from a previous pair set.
