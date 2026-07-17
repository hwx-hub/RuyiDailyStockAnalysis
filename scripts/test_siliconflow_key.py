#!/usr/bin/env python
"""Check whether a SiliconFlow API key can call the OpenAI-compatible API.

Default key source order:
1. --key argument
2. SILICONFLOW_API_KEY environment variable
3. key.txt in the project root
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_KEY_FILE = PROJECT_ROOT / "key.txt"
DEFAULT_BASE_URL = "https://api.siliconflow.cn/v1"
PREFERRED_MODELS = (
    "Qwen/Qwen2.5-7B-Instruct",
    "Qwen/Qwen2.5-7B-Instruct-Turbo",
    "Qwen/Qwen3-8B",
    "THUDM/glm-4-9b-chat",
    "deepseek-ai/DeepSeek-V3",
)


def normalize_key(raw_key: str) -> str:
    text = raw_key.strip()
    match = re.search(r"sk-[A-Za-z0-9_\-]+", text)
    return match.group(0) if match else text


def mask_key(api_key: str) -> str:
    if len(api_key) <= 10:
        return "*" * len(api_key)
    return f"{api_key[:6]}...{api_key[-4:]}"


def load_api_key(args: argparse.Namespace) -> str:
    if args.key:
        return normalize_key(args.key)

    env_key = os.getenv("SILICONFLOW_API_KEY", "").strip()
    if env_key:
        return normalize_key(env_key)

    if args.key_file.exists():
        return normalize_key(args.key_file.read_text(encoding="utf-8"))

    raise FileNotFoundError(
        f"No API key found. Use --key, SILICONFLOW_API_KEY, or {args.key_file}."
    )


def request_json(
    method: str,
    url: str,
    api_key: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 30,
) -> tuple[int, dict[str, Any]]:
    data = None
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(url=url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            return response.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            parsed = {"raw": body}
        return exc.code, parsed


def list_models(base_url: str, api_key: str, timeout: int) -> list[str]:
    status, body = request_json("GET", f"{base_url.rstrip('/')}/models", api_key, timeout=timeout)
    if status != 200:
        raise RuntimeError(f"GET /models failed: HTTP {status}, body={body}")

    data = body.get("data", [])
    models = []
    for item in data:
        if isinstance(item, dict) and item.get("id"):
            models.append(str(item["id"]))
    if not models:
        raise RuntimeError(f"GET /models returned no model ids: {body}")
    return models


def choose_model(models: list[str], requested_model: str | None) -> str:
    if requested_model:
        return requested_model

    available = set(models)
    for model in PREFERRED_MODELS:
        if model in available:
            return model

    for model in models:
        lowered = model.lower()
        if any(name in lowered for name in ("qwen", "glm", "deepseek", "chat", "instruct")):
            return model

    return models[0]


def chat_once(base_url: str, api_key: str, model: str, timeout: int) -> tuple[int, dict[str, Any]]:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": "Reply with only: ok",
            }
        ],
        "temperature": 0,
        "max_tokens": 8,
    }
    return request_json(
        "POST",
        f"{base_url.rstrip('/')}/chat/completions",
        api_key,
        payload=payload,
        timeout=timeout,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Test a SiliconFlow API key.")
    parser.add_argument("--key", help="API key. Prefer env or key.txt to avoid shell history.")
    parser.add_argument("--key-file", type=Path, default=DEFAULT_KEY_FILE, help="Key file path.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="SiliconFlow API base URL.")
    parser.add_argument("--model", help="Model id to test. Defaults to an available listed model.")
    parser.add_argument("--timeout", type=int, default=30, help="HTTP timeout in seconds.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        api_key = load_api_key(args)
        if not api_key:
            raise ValueError("API key is empty.")

        print(f"Key source: {'argument/env' if args.key or os.getenv('SILICONFLOW_API_KEY') else args.key_file}")
        print(f"Key: {mask_key(api_key)}")
        print(f"Base URL: {args.base_url.rstrip('/')}")

        models = list_models(args.base_url, api_key, args.timeout)
        print(f"GET /models: ok, model_count={len(models)}")

        model = choose_model(models, args.model)
        print(f"Chat test model: {model}")
        status, body = chat_once(args.base_url, api_key, model, args.timeout)
        if status != 200:
            print(f"POST /chat/completions: failed, HTTP {status}, body={body}")
            return 1

        choices = body.get("choices", [])
        content = ""
        if choices and isinstance(choices[0], dict):
            content = str(choices[0].get("message", {}).get("content", "")).strip()

        print(f"POST /chat/completions: ok, response={content!r}")
        print("SiliconFlow API key is usable.")
        return 0
    except Exception as exc:
        print(f"SiliconFlow API key test failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


