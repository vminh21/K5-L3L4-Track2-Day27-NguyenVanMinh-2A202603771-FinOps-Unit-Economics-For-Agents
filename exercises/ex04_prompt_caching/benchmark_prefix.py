"""Đo TTFT trên llama-server ở 127.0.0.1:18080, một slot, bật cache_prompt."""

import csv
import json
import math
import statistics
import time
from http.client import HTTPConnection
from pathlib import Path

POLICY = "Return policy: ask for proof of purchase before approving a refund.\n" * 60
OUTPUT = Path(__file__).resolve().parents[1] / "llama_prefix.csv"


def measure(prompt: str) -> tuple[float, int, int]:
    payload = json.dumps({
        "prompt": prompt, "n_predict": 8, "temperature": 0, "cache_prompt": True, "stream": True,
    })
    conn = HTTPConnection("127.0.0.1", 18080, timeout=120)
    first_ms = None
    timings = {}
    try:
        start = time.perf_counter()
        conn.request("POST", "/completion", payload, {"Content-Type": "application/json"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise RuntimeError(response.read().decode())
            for line in response:
                if not line.startswith(b"data:"):
                    continue
                raw = line[5:].strip()
                if raw == b"[DONE]":
                    break
                event = json.loads(raw)
                if "error" in event:
                    raise RuntimeError(event["error"])
                if first_ms is None and event.get("content"):
                    first_ms = (time.perf_counter() - start) * 1000
                timings.update(event.get("timings") or {})
    finally:
        conn.close()
    if first_ms is None or not {"cache_n", "prompt_n"} <= timings.keys():
        raise RuntimeError(f"Thiếu nội dung hoặc thống kê token: {timings}")
    return first_ms, timings["cache_n"], timings["prompt_n"]


def main():
    rows = []
    # Đảo thứ tự A/B rồi B/A. Mỗi lượt bỏ mẫu làm nóng, giữ cùng 10 mã đơn.
    for block, layout in enumerate(("stable", "id_first", "id_first", "stable")):
        for i in range(11):
            order = f"Order {100 + i}.\n"
            prefix = POLICY + order if layout == "stable" else order + POLICY
            ms, cached, fresh = measure(prefix + "Reply with OK.")
            if i:
                rows.append((layout, block, i, ms, cached, fresh, cached / (cached + fresh)))

    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["layout", "block", "sample", "ttft_ms", "cache_n", "prompt_n", "reuse"])
        writer.writerows(rows)
    for layout in ("stable", "id_first"):
        group = [r for r in rows if r[0] == layout]
        times = sorted(r[3] for r in group)
        hits = sum(r[6] >= 0.8 for r in group)
        print(layout, f"hit={hits}/{len(group)}, reuse={statistics.mean(r[6] for r in group):.2%}, "
              f"p50={statistics.median(times):.2f} ms, p95={times[math.ceil(.95 * len(times)) - 1]:.2f} ms")


if __name__ == "__main__":
    main()
