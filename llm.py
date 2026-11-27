"""A small Gemini client. No packages needed.

Uses a Google AI Studio key through Google's OpenAI-compatible API.
Put your key in a file called .env next to this one (see .env.example),
or set the GEMINI_API_KEY environment variable.
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

# Everyone uses the same model, so scores can be compared.
MODEL = "gemini-3.5-flash-lite"
URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MAX_RETRIES = 5

calls = 0  # successful model calls since the program started


class SetupError(RuntimeError):
    """The key or the model is not set up. Retrying other questions won't help."""


def api_key():
    key = os.environ.get("GEMINI_API_KEY", "")
    env_file = Path(__file__).resolve().parent / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() == "GEMINI_API_KEY":
                key = value.strip().strip("\"'")
    if not key:
        raise SetupError(
            "No Gemini API key. Create one at https://aistudio.google.com/apikey, "
            "then copy .env.example to .env and paste the key after GEMINI_API_KEY="
        )
    return key


def chat(messages, tools=None):
    """Sends a conversation and returns the model's reply message (a dict).

    messages  [{"role": "system" | "user" | "assistant" | "tool", "content": "..."}]
    tools     optional list of tool descriptions in the OpenAI format

    The reply has "content", and "tool_calls" when the model wants to use a tool.
    When you continue the conversation, append the reply exactly as you got it,
    then one {"role": "tool", "tool_call_id": ..., "content": ...} per tool call.
    Gemini puts extra data inside tool calls and expects to receive it back.
    """
    global calls
    body = {"model": MODEL, "messages": messages}
    if tools:
        body["tools"] = tools
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key()}"}
    data = json.dumps(body).encode()

    for attempt in range(MAX_RETRIES):
        try:
            request = urllib.request.Request(URL, data, headers)
            with urllib.request.urlopen(request, timeout=120) as response:
                reply = json.load(response)["choices"][0]["message"]
            calls += 1
            return reply
        except urllib.error.HTTPError as error:
            detail = error.read().decode(errors="replace")[:600]
            if error.code in (429, 500, 502, 503, 504) and attempt < MAX_RETRIES - 1:
                wait = 15 * (attempt + 1)
                print(f"      Gemini is busy or rate limited ({error.code}). Waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            if error.code in (401, 403, 404) or "API key" in detail or "API_KEY" in detail:
                raise SetupError(f"Gemini refused the request ({error.code}): {detail}") from None
            if error.code == 429:
                raise RuntimeError(f"Rate limit reached. Check your limits in AI Studio. {detail}") from None
            raise RuntimeError(f"Gemini error {error.code}: {detail}") from None
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt == MAX_RETRIES - 1:
                raise RuntimeError(f"Can't reach Gemini: {error}") from None
            time.sleep(5)
