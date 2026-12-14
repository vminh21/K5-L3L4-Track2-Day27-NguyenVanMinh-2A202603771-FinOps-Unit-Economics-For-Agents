"""Đo trigram và EmbeddingGemma cục bộ. Chỉ --gemini mới gửi câu mẫu tới Google."""

import argparse
import csv
import json
import os
import sys
from http.client import HTTPConnection
from pathlib import Path
from statistics import mean

import numpy as np

if __package__:
    from . import trap
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import trap

ROOT = Path(__file__).resolve().parents[1]
GEMINI_MODEL = "gemini-embedding-001"


def local_embedding(text: str) -> np.ndarray:
    conn = HTTPConnection("127.0.0.1", 18080, timeout=60)
    try:
        body = json.dumps({"input": text, "model": "embeddinggemma"})
        conn.request("POST", "/v1/embeddings", body, {"Content-Type": "application/json"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise RuntimeError(response.read().decode())
            vector = json.load(response)["data"][0]["embedding"]
            return np.asarray(vector, dtype=float)
    finally:
        conn.close()


def gemini_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    env_file = ROOT.parent / ".env"
    if not key and env_file.is_file():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.strip().removeprefix("export ").partition("=")
            if name.strip() == "GEMINI_API_KEY":
                key = value.strip().strip("\"'")
                break
    if not key:
        raise SystemExit("Thiếu GEMINI_API_KEY trong môi trường hoặc file .env ở thư mục gốc.")
    return key


def gemini_scores(pairs):
    from google import genai

    with genai.Client(api_key=gemini_key(), vertexai=False, http_options={
        "base_url": "https://generativelanguage.googleapis.com", "timeout": 30000,
    }) as client:
        def get_embedding(text: str) -> np.ndarray:
            response = client.models.embed_content(model=GEMINI_MODEL, contents=text)
            return np.array(response.embeddings[0].values)

        return trap.score_pairs(pairs, embed_fn=get_embedding)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gemini", action="store_true", help="Đo Gemini trên 16 cặp và lưu embedding_gemini.csv.")
    args = parser.parse_args()
    pairs = trap.load_pairs()
    if args.gemini:
        output = ROOT / "embedding_gemini.csv"
        try:
            runs = [(GEMINI_MODEL, gemini_scores(pairs))]
        except ImportError:
            raise SystemExit("Cài thư viện trong requirements.txt ở thư mục gốc.") from None
        except Exception as exc:
            # Không ghi chi tiết yêu cầu HTTP hoặc thông tin xác thực ra log.
            code = getattr(exc, "code", type(exc).__name__)
            raise SystemExit(f"Lỗi Gemini ({code}). Chưa ghi kết quả.") from None
    else:
        output = ROOT / "embedding_compare.csv"
        runs = [("trigram", trap.score_pairs(pairs)),
                ("embeddinggemma", trap.score_pairs(pairs, embed_fn=local_embedding))]

    thresholds = [0.80, 0.85, 0.90, 0.95]
    rows = []
    for name, scores in runs:
        paraphrase = mean(p["similarity"] for p in scores if p["same_answer"])
        near_miss = mean(p["similarity"] for p in scores if not p["same_answer"])
        for guard in (None, trap.entity_guard):
            for result in trap.sweep(scores, thresholds, guard=guard):
                rows.append({
                    "model": name, "guarded": guard is not None,
                    "mean_paraphrase": paraphrase, "mean_near_miss": near_miss, **result,
                })
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
