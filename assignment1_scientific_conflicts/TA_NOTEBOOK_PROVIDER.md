# Which LLM provider does the TA use?

I inspected all four uploaded notebooks. The course examples use more than one kind of model setup, so it is useful to distinguish them:

| Notebook | What the notebook uses | Relevant details |
|---|---|---|
| `Ex1_AI_Study_Buddy.ipynb` | **Groq-hosted cloud LLM** | Explicitly says each student creates a Groq account and API key; installs `groq`; reads `GROQ_API_KEY`; tries `openai/gpt-oss-20b` and then `qwen/qwen3.8-27b`. |
| `Ex4_PE_DeepEval.ipynb` | **Groq for generation; Gemini for judging** | Sets `GROQ_MODEL = 'openai/gpt-oss-120b'`; uses `GROQ_API_KEY` and the Groq Python client. Separately uses Gemini 2.5 Flash with `GOOGLE_API_KEY` as the DeepEval evaluation judge. |
| `Ex2_CharacterGPT.ipynb` | Locally trained/custom GPT exercise | Character-level GPT built as a learning exercise, not the hosted API service for this assignment. |
| `Ex3_PEFT.ipynb` | Hugging Face model fine-tuning | Uses a Qwen3-0.6B model with PEFT/LoRA; this is a fine-tuning exercise, not the hosted Groq service used in Exercise 1. |

## Decision for Assignment 1

Use **Groq** as the API provider. Use `openai/gpt-oss-120b` as the initial model because that is the explicit generation model in Exercise 4. The word `openai` is part of the model ID only: the request is sent to Groq using the `groq` Python SDK and the student's Groq API key. It is not sent to OpenAI's API.

If the 120B model is not available for the account's Free tier, Exercise 1 also demonstrates `openai/gpt-oss-20b`. It is acceptable to configure that model instead if it is visible to the account, but the same model must be kept fixed for all six calls for a fair prompt comparison and its ID must be reported accurately.

This assignment does not need a Gemini judge. The assignment instructions require comparing each generated response with the human-authored gold label and manually scoring claim identification and explanation quality. The `GOOGLE_API_KEY` step from Exercise 4 is therefore intentionally omitted.

## Source of this decision

The model/provider details above come directly from the four TA-provided notebooks uploaded with this assignment. Current Groq documentation additionally lists `openai/gpt-oss-120b` and `openai/gpt-oss-20b` as supporting strict JSON Schema structured output. The Python runner uses that feature so the response is constrained to the required JSON keys and allowed conflict labels.
