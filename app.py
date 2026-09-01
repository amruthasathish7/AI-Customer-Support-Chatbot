from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from groq import Groq
import os
import json

from database import (
    initialize_database,
    save_conversation,
    get_chat_history,
    save_feedback,
    get_feedback_stats
)

from embeddings import (
    create_embeddings,
    find_most_similar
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
# CREATE FAQ EMBEDDINGS
# ==========================================

faq_questions = [
    item["question"]
    for item in faq_data
]


print(
    "Creating FAQ embeddings..."
)


faq_embeddings = create_embeddings(
    faq_questions
)


print(
    "FAQ embeddings ready:",
    faq_embeddings.shape
)


# ==========================================
# CONVERSATION MEMORY
# ==========================================

conversation_history = []


# ==========================================
# FIND RELEVANT FAQ
# ==========================================

def find_relevant_faq(user_question):

    index, score = find_most_similar(
        user_question,
        faq_questions,
        faq_embeddings
    )

    # Minimum semantic similarity
    if score < 0.30:
        return None

    return {
        "question":
            faq_data[index]["question"],

        "answer":
            faq_data[index]["answer"],

        "score":
            score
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
# CHAT HISTORY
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

            "id":
                conversation["id"],

            "user_message":
                conversation["user_message"],

            "bot_response":
                conversation["bot_response"],

            "created_at":
                conversation["created_at"]

        })

    return jsonify(
        history_data
    )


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
        # SEMANTIC FAQ SEARCH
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
                "Semantic similarity:",
                round(
                    relevant_faq["score"],
                    3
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

            "role":
                "user",

            "content":
                user_message

        })


        # Keep latest 10 messages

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
                "role":
                    "system",

                "content":
                    system_message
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
        # GET RESPONSE
        # ======================================

        reply = (
            response
            .choices[0]
            .message
            .content
        )


        # ======================================
        # SAVE AI RESPONSE TO MEMORY
        # ======================================

        conversation_history.append({

            "role":
                "assistant",

            "content":
                reply

        })


        conversation_history = (
            conversation_history[-10:]
        )


        # ======================================
        # SAVE TO SQLITE
        # ======================================

        conversation_id = save_conversation(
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

            "reply":
                reply,

            "conversation_id":
                conversation_id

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
# FEEDBACK API
# ==========================================

@app.route(
    "/feedback",
    methods=["POST"]
)
def feedback():

    try:

        data = request.get_json()

        conversation_id = data.get(
            "conversation_id"
        )

        rating = data.get(
            "rating"
        )


        # ======================================
        # VALIDATE CONVERSATION ID
        # ======================================

        if not conversation_id:

            return jsonify({

                "success":
                    False,

                "message":
                    "Conversation ID is required."

            }), 400


        # ======================================
        # VALIDATE RATING
        # ======================================

        if rating not in [
            "positive",
            "negative"
        ]:

            return jsonify({

                "success":
                    False,

                "message":
                    "Invalid feedback."

            }), 400


        # ======================================
        # SAVE FEEDBACK
        # ======================================

        save_feedback(
            conversation_id,
            rating
        )


        print(
            f"Feedback received: "
            f"{rating} "
            f"for conversation "
            f"{conversation_id}"
        )


        return jsonify({

            "success":
                True

        })


    except Exception as e:

        print(
            "Feedback error:",
            e
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to save feedback."

        }), 500


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )