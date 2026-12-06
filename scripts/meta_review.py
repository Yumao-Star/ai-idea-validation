#!/usr/bin/env python3
"""Meta-review a proposal with a SECOND model (Anthropic-compatible endpoint).

Usage:
    python meta_review.py --proposal proposal.md --refs paper1.txt paper2.txt --out review.md

Environment variables (all optional):
    META_REVIEW_BASE_URL   default: http://127.0.0.1:15721  (local CC Switch proxy)
    META_REVIEW_API_KEY    fallback: ANTHROPIC_AUTH_TOKEN, then "PROXY_MANAGED"
    META_REVIEW_MODEL      default: claude-sonnet-4-6
    META_REVIEW_MAX_TOKENS default: 4000
"""
import argparse
import json
import os
import sys
import urllib.request
import urllib.parse

REVIEW_PROMPT = """你是一家独立评审机构的评审人。下面是一份别人写的立项方案，以及它的参考原文。
请不要再写方案本身，只写一份元评审报告，严格回答四个问题：

1. 可行性：技术上具不具备做出来的条件？缺什么关键资源/数据/能力？
2. 撞车：和现有的工作（论文/产品/开源项目）有没有重合？撞的是哪几篇/哪个？列出来并说明重合程度。
3. 死亡环节：按方案执行下去，最容易死在哪个环节？为什么？
4. 最省钱测试：证明这个方案行不行，最省钱、最经济的验证办法是什么？（要具体到步骤、成本量级、通过/否决标准）

最后给出一句总评：值得做 / 需要修改后重审 / 建议放弃，并给出理由。

==== 立项方案 ====
{proposal}

==== 参考原文 ====
{refs}
"""


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def build_opener(base_url):
    host = urllib.parse.urlparse(base_url).hostname or ""
    if host in ("127.0.0.1", "localhost", "::1"):
        return urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener()


def call(base_url, api_key, model, prompt, max_tokens):
    url = base_url.rstrip("/") + "/v1/messages"
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "content-type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    opener = build_opener(base_url)
    with opener.open(req, timeout=300) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    parts = [b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"]
    text = "".join(parts).strip()
    if not text:
        raise RuntimeError(
            "model returned no text (stop_reason=%s); try a larger --max-tokens"
            % data.get("stop_reason")
        )
    return text


def main():
    ap = argparse.ArgumentParser(description="Meta-review a proposal with a second model.")
    ap.add_argument("--proposal", required=True, help="Path to the proposal file")
    ap.add_argument("--refs", nargs="*", default=[], help="Path(s) to reference source files")
    ap.add_argument("--out", help="Optional path to save the review markdown")
    ap.add_argument("--model", default=os.environ.get("META_REVIEW_MODEL", "claude-sonnet-4-6"))
    ap.add_argument("--base-url", default=os.environ.get("META_REVIEW_BASE_URL", "http://127.0.0.1:15721"))
    ap.add_argument("--max-tokens", type=int, default=int(os.environ.get("META_REVIEW_MAX_TOKENS", "8000")))
    args = ap.parse_args()

    api_key = (
        os.environ.get("META_REVIEW_API_KEY")
        or os.environ.get("ANTHROPIC_AUTH_TOKEN")
        or "PROXY_MANAGED"
    )

    proposal = read_text(args.proposal)
    refs = "\n\n".join(
        "----- 参考原文: %s -----\n%s" % (os.path.basename(p), read_text(p)) for p in args.refs
    ) or "（未提供参考原文）"

    prompt = REVIEW_PROMPT.format(proposal=proposal, refs=refs)
    review = call(args.base_url, api_key, args.model, prompt, args.max_tokens)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(review + "\n")
        print("saved:", args.out)
    else:
        print(review)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("ERROR:", e, file=sys.stderr)
        sys.exit(1)
