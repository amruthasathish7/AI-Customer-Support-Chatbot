from sentence_transformers import SentenceTransformer
import numpy as np
import json


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

print("Loading embedding model...")

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

print("Embedding model loaded.")


# ==========================================
# CREATE EMBEDDINGS
# ==========================================

def create_embeddings(texts):

    embeddings = model.encode(
        texts,
        convert_to_numpy=True
    )

    return embeddings


# ==========================================
# FIND MOST SIMILAR TEXT
# ==========================================

def find_most_similar(
    query,
    texts,
    embeddings
):

    query_embedding = model.encode(
        query,
        convert_to_numpy=True
    )


    # Calculate cosine similarity

    similarities = np.dot(
        embeddings,
        query_embedding
    ) / (

        np.linalg.norm(
            embeddings,
            axis=1
        )

        *

        np.linalg.norm(
            query_embedding
        )

    )


    best_index = int(
        np.argmax(similarities)
    )


    best_score = float(
        similarities[best_index]
    )


    return (
        best_index,
        best_score
    )


# ==========================================
# TEST WITH FAQ DATA
# ==========================================

if __name__ == "__main__":

    # Load FAQ data

    with open(
        "data/faq.json",
        "r",
        encoding="utf-8"
    ) as file:

        faq_data = json.load(file)


    # Get FAQ questions

    faq_questions = [

        item["question"]

        for item in faq_data

    ]


    # Create embeddings

    faq_embeddings = create_embeddings(
        faq_questions
    )


    print(
        "FAQ embeddings created:",
        faq_embeddings.shape
    )


    # Test questions

    test_questions = [

        "Where is my package?",

        "My card payment failed.",

        "I received a damaged product."

    ]


    # Test each question

    for question in test_questions:

        index, score = find_most_similar(

            question,

            faq_questions,

            faq_embeddings

        )


        print("\nUser question:")

        print(question)


        print("\nBest matching FAQ:")

        print(
            faq_questions[index]
        )


        print("\nSimilarity score:")

        print(
            round(score, 3)
        )


        print(
            "-" * 50
        )