from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from groq import Groq
import os
import json
import re
import math

from database import (
    initialize_database,
    save_conversation,
    get_chat_history
)


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(__name__)


# ==========================================
# INITIALIZE DATABASE
# ==========================================

initialize_database()


# ==========================================
# GROQ AI CONFIGURATION
# ==========================================

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-20b"


# ==========================================
# LOAD FAQ KNOWLEDGE BASE
# ==========================================

with open(
    "data/faq.json",
    "r",
    encoding="utf-8"
) as file:

    faq_data = json.load(file)


print(
    "FAQ knowledge base loaded:",
    len(faq_data),
    "FAQs"
)


# ==========================================
# CONVERSATION MEMORY
# ==========================================

conversation_history = []


# ==========================================
# TEXT PROCESSING
# ==========================================

def tokenize(text):

    return re.findall(
        r"\b[a-zA-Z0-9]+\b",
        text.lower()
    )


# ==========================================
# PREPARE FAQ QUESTIONS
# ==========================================

faq_questions = [
    item["question"]
    for item in faq_data
]

faq_words = [
    set(tokenize(question))
    for question in faq_questions
]


# ==========================================
# FIND RELEVANT FAQ
# ==========================================

def find_relevant_faq(user_question):

    user_words = set(
        tokenize(user_question)
    )

    best_match = None
    best_score = 0

    for index, words in enumerate(faq_words):

        if not user_words or not words:
            continue

        common_words = (
            user_words.intersection(words)
        )

        score = len(common_words) / math.sqrt(
            len(user_words) * len(words)
        )

        if score > best_score:

            best_score = score

            best_match = faq_data[index]

    if best_score < 0.15:

        return None

    return {

        "question": best_match["question"],

        "answer": best_match["answer"],

        "score": best_score

    }


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ==========================================
# NEW CHAT
# ==========================================

@app.route(
    "/new-chat",
    methods=["POST"]
)
def new_chat():

    global conversation_history

    conversation_history = []

    print(
        "Conversation memory cleared."
    )

    return jsonify({
        "success": True
    })


# ==========================================
# CHAT HISTORY API
# ==========================================

@app.route(
    "/history",
    methods=["GET"]
)
def history():

    conversations = get_chat_history()

    history_data = []

    for conversation in conversations:

        history_data.append({

            "id": conversation["id"],

            "user_message":
                conversation["user_message"],

            "bot_response":
                conversation["bot_response"],

            "created_at":
                conversation["created_at"]

        })

    return jsonify(history_data)


# ==========================================
# CHAT API
# ==========================================

@app.route(
    "/chat",
    methods=["POST"]
)
def chat():

    global conversation_history

    data = request.get_json()

    user_message = data.get(
        "message",
        ""
    ).strip()

    if not user_message:

        return jsonify({

            "reply":
            "Please enter a message."

        })


    try:

        # ======================================
        # SEARCH FAQ
        # ======================================

        relevant_faq = find_relevant_faq(
            user_message
        )


        # ======================================
        # PREPARE KNOWLEDGE
        # ======================================

        if relevant_faq:

            knowledge = (

                f"Question: "
                f"{relevant_faq['question']}\n"

                f"Answer: "
                f"{relevant_faq['answer']}"

            )

            print(
                "Retrieved FAQ:",
                relevant_faq["question"]
            )

            print(
                "Similarity:",
                round(
                    relevant_faq["score"],
                    2
                )
            )

        else:

            knowledge = (

                "No relevant FAQ was found. "
                "You may answer this as a "
                "general AI question."

            )

            print(
                "No relevant FAQ found. "
                "Using general AI."
            )


        # ======================================
        # ADD USER MESSAGE TO MEMORY
        # ======================================

        conversation_history.append({

            "role": "user",

            "content": user_message

        })


        conversation_history = (
            conversation_history[-10:]
        )


        # ======================================
        # SYSTEM INSTRUCTION
        # ======================================

        system_message = f"""

You are an intelligent AI assistant
with customer support capabilities.

You can answer:

1. Customer support questions
2. General questions

For customer support questions,
use the provided knowledge base
whenever it is relevant.

For general questions, you may use
your general knowledge.

Do not invent company-specific
policies.

Be friendly, professional,
and concise.

CUSTOMER SUPPORT KNOWLEDGE:

{knowledge}

"""


        # ======================================
        # CREATE MESSAGE LIST
        # ======================================

        messages = [

            {
                "role": "system",

                "content": system_message
            }

        ]

        messages.extend(
            conversation_history
        )


        # ======================================
        # SEND TO GROQ
        # ======================================

        response = (
            client.chat.completions.create(

                model=MODEL,

                messages=messages

            )
        )


        # ======================================
        # GET AI RESPONSE
        # ======================================

        reply = (
            response
            .choices[0]
            .message
            .content
        )


        # ======================================
        # SAVE BOT RESPONSE TO MEMORY
        # ======================================

        conversation_history.append({

            "role": "assistant",

            "content": reply

        })


        conversation_history = (
            conversation_history[-10:]
        )


        # ======================================
        # SAVE CONVERSATION TO SQLITE
        # ======================================

        save_conversation(
            user_message,
            reply
        )


        print(
            "Conversation saved to database."
        )


        # ======================================
        # RETURN RESPONSE
        # ======================================

        return jsonify({

            "reply": reply

        })


    except Exception as e:

        print(
            "Error:",
            e
        )

        return jsonify({

            "reply":
            "Sorry, something went wrong. "
            "Please try again."

        }), 500


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )