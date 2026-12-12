
import os
import sys
import time
import sqlite3
import hashlib

from pathlib import Path
from functools import lru_cache

import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.database import SessionLocal
from backend.models import CompanyPolicy


load_dotenv(Path(__file__).parent / ".env")

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "gemini-embedding-001"
)

CACHE_PATH = (
    Path(__file__).parent / "embedding_cache.db"
)

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)


def initialize_cache():

    with sqlite3.connect(CACHE_PATH, timeout=30) as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                cache_key TEXT PRIMARY KEY,
                vector BLOB NOT NULL
            )
        """)


def generate_cache_key(text, task_type):

    value = (
        f"{EMBEDDING_MODEL}\n"
        f"{task_type}\n"
        f"{text}"
    )

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def create_embedding(text, task_type):

    for attempt in range(3):

        try:

            response = client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=text,
                config=types.EmbedContentConfig(
                    task_type=task_type
                )
            )

            vector = np.array(
                response.embeddings[0].values,
                dtype=np.float64
            )

            if (
                vector.size == 0
                or not np.all(np.isfinite(vector))
            ):
                raise ValueError("Invalid embedding")

            return vector

        except Exception as error:

            print(
                f"[Embedding API] Attempt {attempt + 1}: "
                f"{type(error).__name__}, "
                f"code={getattr(error, 'code', 'unknown')}",
                file=sys.stderr
            )

            retryable = (
                str(getattr(error, "code", ""))
                in {"429", "500", "502", "503", "504"}
            )

            if attempt == 2 or not retryable:
                raise

            time.sleep(2 ** (attempt + 1))


def cosine_similarity(vector_a, vector_b):

    denominator = (
        np.linalg.norm(vector_a)
        * np.linalg.norm(vector_b)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(vector_a, vector_b) / denominator
    )


@lru_cache(maxsize=256)
def get_document_embedding(text):

    initialize_cache()

    cache_key = generate_cache_key(
        text,
        "RETRIEVAL_DOCUMENT"
    )

    with sqlite3.connect(CACHE_PATH, timeout=30) as db:

        cached = db.execute(
            """
            SELECT vector
            FROM embeddings
            WHERE cache_key = ?
            """,
            (cache_key,)
        ).fetchone()

    if cached is not None:

        vector = np.frombuffer(
            cached[0],
            dtype=np.float64
        ).copy()

        if (
            vector.size > 0
            and np.all(np.isfinite(vector))
        ):
            return vector

    vector = create_embedding(
        text,
        "RETRIEVAL_DOCUMENT"
    )

    with sqlite3.connect(CACHE_PATH, timeout=30) as db:

        db.execute(
            """
            INSERT OR REPLACE INTO embeddings
            (cache_key, vector)
            VALUES (?, ?)
            """,
            (cache_key, vector.tobytes())
        )

    return vector


def policy_document(policy):

    return (
        f"{policy.title}\n"
        f"{policy.category}\n"
        f"{policy.content}"
    )


def search_policies(query, top_k=3):

    if not query.strip():
        return []

    with SessionLocal() as db:

        policies = db.query(CompanyPolicy).all()

        if not policies:
            return []

        query_vector = create_embedding(
            query,
            "RETRIEVAL_QUERY"
        )

        results = []

        for policy in policies:

            document_vector = get_document_embedding(
                policy_document(policy)
            )

            score = cosine_similarity(
                query_vector,
                document_vector
            )

            results.append({
                "id": policy.id,
                "title": policy.title,
                "category": policy.category,
                "content": policy.content,
                "similarity": round(score, 4)
            })

        results.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return results[:top_k]


def cache_count():

    initialize_cache()

    with sqlite3.connect(CACHE_PATH, timeout=30) as db:

        return db.execute(
            "SELECT COUNT(*) FROM embeddings"
        ).fetchone()[0]


def warmup_cache():

    initialize_cache()

    started = time.perf_counter()
    initial_count = cache_count()

    with SessionLocal() as db:

        policies = db.query(CompanyPolicy).all()

        total = len(policies)

        print("=" * 55)
        print("FlowMate Embedding Cache")
        print("=" * 55)
        print("Model:", EMBEDDING_MODEL)
        print("Total policies:", total)
        print("Existing cached vectors:", initial_count)
        print("-" * 55)

        for index, policy in enumerate(policies, 1):

            get_document_embedding(
                policy_document(policy)
            )

            print(
                f"[{index}/{total}] Ready: {policy.title}"
            )

    final_count = cache_count()

    print("-" * 55)
    print("Cache entries:", final_count)
    print("New entries:", final_count - initial_count)
    print(
        "Elapsed time:",
        round(time.perf_counter() - started, 2),
        "seconds"
    )
    print("Embedding cache ready!")


if __name__ == "__main__":
    warmup_cache()
