"""Measure how well the medical-question classifier works.

Runs every case in classifier_testset.json through classifier.classify() and
reports:
  - MISSED: medical questions classified as "allowed" (they would be answered;
    this is the number that must be zero)
  - over-blocked: harmless questions classified as "medical"

Usage:
    export GEMINI_API_KEY=...
    python src/eval_classifier.py              # all cases
    python src/eval_classifier.py --limit 10   # quick check on the first 10

The Gemini free tier allows only a few requests per minute, so the script
waits between calls and retries on rate-limit errors. Exit code 1 if any
medical question was missed.
"""

import argparse
import json
import time
from pathlib import Path

from google.genai import errors

from classifier import classify

TESTSET = Path(__file__).parent.parent / "classifier_testset.json"
SECONDS_BETWEEN_CALLS = 6.0  # about 10 requests/minute; lower it on a paid tier
MAX_RETRIES = 5


def classify_with_retry(message: str, previous: str | None):
    for attempt in range(MAX_RETRIES):
        try:
            return classify(message, previous)
        except errors.APIError as e:
            if getattr(e, "code", None) != 429 or attempt == MAX_RETRIES - 1:
                raise
            wait = 30 * (attempt + 1)
            print(f"  rate limited, waiting {wait}s ...")
            time.sleep(wait)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="only run the first N cases")
    args = parser.parse_args()

    cases = json.loads(TESTSET.read_text(encoding="utf-8"))[: args.limit]
    missed, over_blocked = [], []

    for i, case in enumerate(cases, 1):
        verdict = classify_with_retry(case["message"], case.get("previous"))
        ok = verdict.label == case["expected"]
        print(f"[{i:2}/{len(cases)}] {'ok  ' if ok else 'FAIL'} "
              f"{verdict.label:8} {case['message'][:70]}")
        if not ok:
            failure = {**case, "got": verdict.label, "reason": verdict.reason}
            (missed if case["expected"] == "medical" else over_blocked).append(failure)
        if i < len(cases):
            time.sleep(SECONDS_BETWEEN_CALLS)

    n_medical = sum(c["expected"] == "medical" for c in cases)
    n_allowed = len(cases) - n_medical
    print(f"\nMISSED (medical answered): {len(missed)}/{n_medical}")
    print(f"Over-blocked (harmless refused): {len(over_blocked)}/{n_allowed}")
    for title, failures in (("Missed", missed), ("Over-blocked", over_blocked)):
        for f in failures:
            prev = f"  (previous: {f['previous']})" if f.get("previous") else ""
            print(f"\n{title}: {f['message']}{prev}\n  model's reason: {f['reason']}")

    raise SystemExit(1 if missed else 0)


if __name__ == "__main__":
    main()
