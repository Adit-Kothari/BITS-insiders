"""The only file that talks to Gemini. To use another model, change generate().

The key is read from the .env file (GEMINI_API_KEY=...). Never put it in code.
Google may use what is sent on the free tier to improve its products, so do not
send anything private.
"""
import hashlib
import json
import os
import time
from pathlib import Path

import requests

MODEL = "gemini-3.5-flash-lite"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
CACHE = Path("data/answer_cache.json")           # the same prompt is never paid for twice
WAITS = (15, 30, 60)                             # seconds, after "too many requests"


class LLMError(Exception):
    pass


def api_key():
    env = Path(".env")
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "GEMINI_API_KEY" and value.strip():
                return value.strip().strip("\"'")
    return os.environ.get("GEMINI_API_KEY", "").strip()


def output_text(reply):
    return "".join(part.get("text", "") for step in reply.get("steps", []) if step.get("type") == "model_output"
                   for part in step.get("content", []) if part.get("type") == "text").strip()


def error_message(response):
    try:
        body = response.json()
        body = body[0] if isinstance(body, list) else body
        return str(body["error"]["message"])[:300]
    except (ValueError, KeyError, IndexError, TypeError):
        return response.text[:300]


def generate(instructions, prompt):
    """Send one prompt and return the reply as text."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    key = hashlib.sha256("\n".join([MODEL, instructions, prompt]).encode("utf-8")).hexdigest()
    if key in cache:
        return cache[key]
    secret = api_key()
    if not secret:
        raise LLMError("No Gemini key found. Add GEMINI_API_KEY=... to the .env file.")
    body = {"model": MODEL, "system_instruction": instructions, "input": prompt, "store": False,
            "generation_config": {"thinking_level": "low", "max_output_tokens": 2000}}
    for wait in (*WAITS, None):
        try:
            response = requests.post(URL, json=body, headers={"x-goog-api-key": secret}, timeout=60)
        except requests.RequestException as error:
            if wait is None:
                raise LLMError(f"Could not reach Gemini: {type(error).__name__}") from None
            time.sleep(wait)
            continue
        if response.status_code not in (429, 500, 502, 503, 504) or wait is None:
            break
        print(f"  Gemini is busy or the free limit was reached ({response.status_code}). Waiting {wait} s ...", flush=True)
        time.sleep(wait)
    if response.status_code != 200:
        raise LLMError(f"Gemini returned {response.status_code}: {error_message(response)}")
    reply = response.json()
    text = output_text(reply)
    if reply.get("status") != "completed" or not text:
        raise LLMError(f"Gemini gave no complete answer (status: {reply.get('status')}).")
    cache[key] = text
    CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    return text
