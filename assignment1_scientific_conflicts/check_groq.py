#!/usr/bin/env python3
"""Check Groq API credentials and availability of the configured model."""
import os
import sys

try:
    from groq import Groq
except ImportError:
    print("Groq SDK is not installed. Run: python -m pip install -r requirements.txt")
    raise SystemExit(1)

key = os.getenv("GROQ_API_KEY", "").strip()
if not key:
    print('GROQ_API_KEY is not set. In Windows CMD use: set "GROQ_API_KEY=YOUR_PRIVATE_KEY"')
    raise SystemExit(1)
model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
try:
    client = Groq(api_key=key, max_retries=1, timeout=30)
    listed = {item.id for item in client.models.list().data}
except Exception as exc:
    print(f"Could not contact Groq: {type(exc).__name__}: {exc}")
    raise SystemExit(1)
if model not in listed:
    print(f"The key works, but model '{model}' is not listed for this account.")
    print("GPT-OSS alternatives visible to your key:")
    found = [m for m in ("openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b") if m in listed]
    print("\n".join(found) if found else "No listed alternative among the course notebook models.")
    print("Set GROQ_MODEL to a model visible in your account, then run this check again.")
    raise SystemExit(2)
print(f"Success: Groq API key works and model '{model}' is listed for your account.")
print("No generation request was made by this check.")
