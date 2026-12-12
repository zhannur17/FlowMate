
import os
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

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)


def create_embedding(text, task_type):
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type
        )
    )

    return np.array(
        response.embeddings[0].values,
        dtype=np.float64
    )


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


@lru_cache(maxsize=128)
def get_document_embedding(text):
    return create_embedding(
        text,
        "RETRIEVAL_DOCUMENT"
    )


def search_policies(query, top_k=3):
    if not query.strip():
        return []

    db = SessionLocal()

    try:
        policies = db.query(CompanyPolicy).all()

        if not policies:
            return []

        query_vector = create_embedding(
            query,
            "RETRIEVAL_QUERY"
        )

        results = []

        for policy in policies:
            document = (
                f"{policy.title}\n"
                f"{policy.category}\n"
                f"{policy.content}"
            )

            document_vector = get_document_embedding(
                document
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

    finally:
        db.close()


if __name__ == "__main__":
    questions = [
        "How many vacation days do I have?",
        "Can I work from home?",
        "How can I get an additional monitor?",
        "When should I finish my onboarding?"
    ]

    for question in questions:
        print("\n" + "=" * 60)
        print("Question:", question)

        results = search_policies(question)

        for index, result in enumerate(results, 1):
            print(f"\nResult {index}")
            print("Policy:", result["title"])
            print("Similarity:", result["similarity"])
            print("Content:", result["content"])

    print("\nSemantic search test completed!")
