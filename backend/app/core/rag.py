import os
import time
import requests


class EmbeddingEngine:
    DIM = 384

    def __init__(self):
        self.hf_token = os.getenv("HF_TOKEN")
        self.api_url = (
            "https://router.huggingface.co/hf-inference/models/"
            "sentence-transformers/all-MiniLM-L6-v2/pipeline/feature-extraction"
        )
        self.headers = {"Authorization": f"Bearer {self.hf_token}"}
        print(f"--- RAG: HF_TOKEN present: {bool(self.hf_token)} ---")

    def generate_embedding(self, text: str) -> list[float]:
        if not self.hf_token:
            raise RuntimeError("HF_TOKEN is not set")

        for _ in range(3):
            response = requests.post(
                self.api_url, headers=self.headers, json={"inputs": [text]}, timeout=30
            )
            if response.status_code == 503:  # model loading
                time.sleep(5)
                continue
            if response.status_code != 200:
                raise RuntimeError(
                    f"HF embeddings error {response.status_code}: {response.text[:300]}"
                )
            result = response.json()
            vec = result[0] if result and isinstance(result[0], list) else result
            if len(vec) != self.DIM or not any(vec):
                raise RuntimeError(f"Bad embedding returned (len={len(vec)})")
            return vec

        raise RuntimeError("HF embeddings model still loading after retries")


embedding_engine = EmbeddingEngine()
