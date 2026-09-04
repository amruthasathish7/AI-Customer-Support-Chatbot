import json
import os

from embeddings import (
    create_embeddings,
    find_most_similar
)


# ==========================================
# KNOWLEDGE BASE CONFIGURATION
# ==========================================

FAQ_FILE = os.path.join(
    "data",
    "faq.json"
)

SIMILARITY_THRESHOLD = 0.30


# ==========================================
# LOAD FAQ DATA
# ==========================================

def load_faq_data():

    with open(
        FAQ_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        faq_data = json.load(file)

    print(
        "Knowledge base loaded:",
        len(faq_data),
        "FAQs"
    )

    return faq_data


# ==========================================
# CREATE KNOWLEDGE BASE
# ==========================================

def create_knowledge_base():

    faq_data = load_faq_data()

    faq_questions = [
        item["question"]
        for item in faq_data
    ]

    print(
        "Creating knowledge base embeddings..."
    )

    faq_embeddings = create_embeddings(
        faq_questions
    )

    print(
        "Knowledge base embeddings ready:",
        faq_embeddings.shape
    )

    return (
        faq_data,
        faq_questions,
        faq_embeddings
    )


# ==========================================
# FIND RELEVANT FAQ
# ==========================================

def find_relevant_faq(
    user_question,
    faq_data,
    faq_questions,
    faq_embeddings
):

    index, score = find_most_similar(
        user_question,
        faq_questions,
        faq_embeddings
    )

    # --------------------------------------
    # LOW SIMILARITY
    # --------------------------------------

    if score < SIMILARITY_THRESHOLD:

        return None


    faq = faq_data[index]


    # --------------------------------------
    # RETURN MATCH
    # --------------------------------------

    return {

        "domain":
            faq.get(
                "domain",
                "general"
            ),

        "question":
            faq["question"],

        "answer":
            faq["answer"],

        "score":
            score

    }


# ==========================================
# GET AVAILABLE DOMAINS
# ==========================================

def get_domains(faq_data):

    domains = sorted(
        set(
            item.get(
                "domain",
                "general"
            )
            for item in faq_data
        )
    )

    return domains