"""Validate a Tushare API token without printing the token.

Usage:
    python scripts/test_tushare_key.py
    python scripts/test_tushare_key.py --key-file key.txt
    $env:TUSHARE_TOKEN="..."; python scripts/test_tushare_key.py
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
from typing import Iterable

TUSHARE_URL = "https://api.tushare.pro"
TEST_CALLS = [
    ("trade_cal", {"exchange": "SSE", "start_date": "20240101", "end_date": "20240110"}, "exchange,cal_date,is_open"),
    ("stock_basic", {"exchange": "", "list_status": "L"}, "ts_code,symbol,name"),
    ("namechange", {"ts_code": "000001.SZ"}, "ts_code,name,start_date,end_date,change_reason"),
]
INVALID_TOKEN_CODES = {"-2001", "-2002", "2002", "401", "403"}
NO_PERMISSION_CODES = {"40203", "40204", "40205"}


def _token_candidates_from_text(text: str) -> list[str]:
    candidates: list[str] = []

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "tushare" in stripped.lower() or "ts_token" in stripped.lower():
            for value in re.findall(r"[A-Za-z0-9]{32,80}", stripped):
                if not value.startswith("sk"):
                    candidates.append(value)

    for value in re.findall(r"(?<![A-Za-z0-9_-])[A-Za-z0-9]{32,80}(?![A-Za-z0-9_-])", text):
        if not value.startswith("sk"):
            candidates.append(value)

    deduped: list[str] = []
    seen = set()
    for token in candidates:
        if token not in seen:
            seen.add(token)
            deduped.append(token)
    return deduped


def load_tokens(key_file: Path) -> list[str]:
    env_token = os.getenv("TUSHARE_TOKEN", "").strip()
    tokens: list[str] = [env_token] if env_token else []

    if key_file.exists():
        tokens.extend(_token_candidates_from_text(key_file.read_text(encoding="utf-8", errors="ignore")))

    deduped: list[str] = []
    seen = set()
    for token in tokens:
        if token and token not in seen:
            seen.add(token)
            deduped.append(token)
    return deduped


def call_tushare(token: str, api_name: str, params: dict, fields: str) -> dict:
    payload = {"api_name": api_name, "token": token, "params": params, "fields": fields}
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        TUSHARE_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        body = response.read().decode("utf-8", errors="replace")
    return json.loads(body)


def validate_token(token: str) -> tuple[bool, str, list[str]]:
    details: list[str] = []
    saw_permission_response = False

    for api_name, params, fields in TEST_CALLS:
        try:
            result = call_tushare(token, api_name, params, fields)
        except urllib.error.HTTPError as exc:
            details.append(f"{api_name}: HTTP {exc.code}")
            continue
        except urllib.error.URLError as exc:
            details.append(f"{api_name}: 网络错误")
            continue
        except TimeoutError:
            details.append(f"{api_name}: 请求超时")
            continue
        except json.JSONDecodeError:
            details.append(f"{api_name}: 接口返回不是 JSON")
            continue

        code = str(result.get("code"))
        message = str(result.get("msg", ""))
        data = result.get("data") or {}
        items = data.get("items") or []
        if code == "0":
            return True, f"可用，接口 {api_name} 返回 {len(items)} 条数据", details
        if code in INVALID_TOKEN_CODES or "token" in message.lower() and ("invalid" in message.lower() or "无效" in message):
            details.append(f"{api_name}: token 无效或未授权登录")
            return False, "token 无效", details
        if code in NO_PERMISSION_CODES or "没有接口" in message or "权限" in message:
            saw_permission_response = True
            details.append(f"{api_name}: token 被平台识别，但没有该接口权限")
            continue
        details.append(f"{api_name}: code={code}, msg={message}")

    if saw_permission_response:
        return True, "token 可被 Tushare 平台识别，但当前账号缺少已测试接口权限", details
    return False, "未通过 Tushare 接口验证", details


def validate(tokens: Iterable[str]) -> tuple[bool, str, int, list[str]]:
    last_message = "未找到可用 token"
    all_details: list[str] = []
    attempts = 0
    for token in tokens:
        attempts += 1
        ok, message, details = validate_token(token)
        all_details.extend(details)
        if ok:
            return True, message, attempts, all_details
        last_message = message
    return False, last_message, attempts, all_details


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Tushare API token safely.")
    parser.add_argument("--key-file", default="key.txt", help="Path to key file, default: key.txt")
    args = parser.parse_args()

    tokens = load_tokens(Path(args.key_file))
    ok, message, attempts, details = validate(tokens)
    print("platform=Tushare")
    print(f"endpoint={TUSHARE_URL}")
    print(f"attempts={attempts}")
    print(f"result={'ok' if ok else 'failed'}")
    print(f"message={message}")
    for detail in details:
        print(f"detail={detail}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())