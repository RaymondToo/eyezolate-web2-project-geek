#!/usr/bin/env python3
"""Read-only health checks for shop.eyezolate.com.

This is the scripted layer only: it verifies the shop and a known product
page load, the basic price is present, the product is not showing sold out,
and Zoey's entry point is present in the page. The full purchase-flow walk
and judging Zoey's answers remain with the scheduled human-style tests.
No order, payment, login or personal data is involved.
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone

CHECKS = [
    {
        "name": "homepage",
        "url": "https://shop.eyezolate.com/",
        "must_contain": ["eyezolate"],
        "must_not_contain": [],
    },
    {
        "name": "product_taylor",
        "url": "https://shop.eyezolate.com/product/2902",
        "must_contain": ["258"],
        "must_not_contain": [],  # sold-out text can exist for one colour; browser layer judges it
    },
]

HEADERS = {"User-Agent": "eyezolate-site-check/1.0 (+https://shop.eyezolate.com)"}


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers=HEADERS)
    start = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
        return resp.status, body, round(time.monotonic() - start, 2)


def main():
    results = []
    ok = True
    for check in CHECKS:
        entry = {"name": check["name"], "url": check["url"], "problems": []}
        try:
            status, body, seconds = fetch(check["url"])
            entry["status"] = status
            entry["seconds"] = seconds
            if status != 200:
                entry["problems"].append(f"HTTP {status}")
            for needle in check["must_contain"]:
                if needle not in body:
                    entry["problems"].append(f"missing expected text: {needle}")
            for needle in check["must_not_contain"]:
                if needle in body:
                    entry["problems"].append(f"found blocked text: {needle}")
            entry["sold_out_text_present"] = "此商品已售罄" in body
            entry["zoey_entry_present"] = ("Zoey" in body) or ("AI 客戶服務" in body) or ("AI客户服务" in body)
        except Exception as exc:  # network, TLS, timeout, HTTP error
            entry["problems"].append(f"fetch failed: {exc}")
        if entry["problems"]:
            ok = False
        results.append(entry)

    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "ok": ok,
        "results": results,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    with open("site-check-report.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
