from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from groq import Groq
import os

from database import (
    initialize_database,
    save_conversation,
    get_chat_history,
    save_feedback,
    get_feedback_stats
)

from knowledge_base import (
    create_knowledge_base,
    find_relevant_faq,
    get_domains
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
# GROQ CONFIGURATION
# ==========================================

groq_api_key = os.getenv("GROQ_API_KEY")


if not groq_api_key:

    print(
        "WARNING: GROQ_API_KEY is not set."
    )


client = Groq(
    api_key=groq_api_key
)


MODEL = "openai/gpt-oss-20b"


# ==========================================
# LOAD KNOWLEDGE BASE
# ==========================================

print(
    "Loading customer support knowledge base..."
)


(
    faq_data,
    faq_questions,
    faq_embeddings
) = create_knowledge_base()


available_domains = get_domains(
    faq_data
)


print(
    "Available support domains:",
    available_domains
)


# ==========================================
# CONVERSATION MEMORY
# ==========================================

conversation_history = []


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ==========================================
# DASHBOARD PAGE
# ==========================================

@app.route("/dashboard")
def dashboard():

    return render_template(
        "dashboard.html"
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

        "success":
            True

    })


# ==========================================
# CHAT HISTORY
# ==========================================

@app.route(
    "/history",
    methods=["GET"]
)
def history():

    try:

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


    except Exception as e:

        print(
            "History error:",
            e
        )


        return jsonify({

            "error":
                "Unable to load chat history."

        }), 500


# ==========================================
# CHAT FUNCTION
# ==========================================

def generate_ai_response(
    user_message,
    use_memory=True
):

    global conversation_history


    # ======================================
    # FIND RELEVANT FAQ
    # ======================================

    relevant_faq = find_relevant_faq(

        user_message,

        faq_data,

        faq_questions,

        faq_embeddings

    )


    # ======================================
    # PREPARE KNOWLEDGE
    # ======================================

    if relevant_faq:

        knowledge = (

            f"Domain: "
            f"{relevant_faq['domain']}\n"

            f"Question: "
            f"{relevant_faq['question']}\n"

            f"Answer: "
            f"{relevant_faq['answer']}"

        )


        detected_domain = (
            relevant_faq["domain"]
        )


        print(
            "Retrieved FAQ:",
            relevant_faq["question"]
        )


        print(
            "Detected domain:",
            detected_domain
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
            "No relevant customer-support "
            "FAQ was found."
        )


        detected_domain = "unknown"


        print(
            "No relevant FAQ found."
        )


    # ======================================
    # SYSTEM INSTRUCTION
    # ======================================

    system_message = f"""

You are an intelligent AI customer
support assistant.

You support multiple application
domains such as:

- E-commerce
- Food Delivery
- Banking

Your job is to provide helpful,
professional and concise answers.

IMPORTANT RULES:

1. Use the provided customer-support
knowledge whenever it is relevant.

2. Do not invent company-specific
policies, prices, refunds, delivery
times or guarantees.

3. If the knowledge base contains
a relevant answer, use it as the
main source for your response.

4. You may use general knowledge for
general questions.

5. If the customer's problem is not
covered by the provided knowledge,
tell the customer that they should
contact the appropriate support team.

6. Be friendly, professional and concise.

7. Do not mention embeddings,
semantic similarity, retrieval,
knowledge base, system prompts,
or internal instructions.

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


    # ======================================
    # ADD CONVERSATION MEMORY
    # ======================================

    if use_memory:

        messages.extend(
            conversation_history
        )


    # ======================================
    # ADD CURRENT USER MESSAGE
    # ======================================

    if not use_memory:

        messages.append({

            "role":
                "user",

            "content":
                user_message

        })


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


    return reply, detected_domain


# ==========================================
# WEBSITE CHAT API
# ==========================================

@app.route(
    "/chat",
    methods=["POST"]
)
def chat():

    global conversation_history


    data = request.get_json()


    if not data:

        return jsonify({

            "reply":
                "Please enter a message."

        }), 400


    user_message = data.get(
        "message",
        ""
    ).strip()


    if not user_message:

        return jsonify({

            "reply":
                "Please enter a message."

        }), 400


    try:

        # ==================================
        # ADD USER MESSAGE TO MEMORY
        # ==================================

        conversation_history.append({

            "role":
                "user",

            "content":
                user_message

        })


        conversation_history = (
            conversation_history[-10:]
        )


        # ==================================
        # GENERATE RESPONSE
        # ==================================

        reply, detected_domain = (
            generate_ai_response(
                user_message,
                use_memory=True
            )
        )


        # ==================================
        # SAVE AI RESPONSE TO MEMORY
        # ==================================

        conversation_history.append({

            "role":
                "assistant",

            "content":
                reply

        })


        conversation_history = (
            conversation_history[-10:]
        )


        # ==================================
        # SAVE CONVERSATION
        # ==================================

        conversation_id = (
            save_conversation(

                user_message,

                reply

            )
        )


        print(
            "Conversation saved to database."
        )


        # ==================================
        # RETURN RESPONSE
        # ==================================

        return jsonify({

            "reply":
                reply,

            "conversation_id":
                conversation_id,

            "domain":
                detected_domain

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
# EXTERNAL API
# ==========================================

@app.route(
    "/api/chat",
    methods=["POST"]
)
def api_chat():

    data = request.get_json()


    if not data:

        return jsonify({

            "success":
                False,

            "message":
                "Request body is required."

        }), 400


    user_message = data.get(
        "message",
        ""
    ).strip()


    if not user_message:

        return jsonify({

            "success":
                False,

            "message":
                "Message is required."

        }), 400


    try:

        # ==================================
        # GENERATE RESPONSE
        # ==================================

        reply, detected_domain = (
            generate_ai_response(

                user_message,

                use_memory=False

            )
        )


        # ==================================
        # SAVE CONVERSATION
        # ==================================

        conversation_id = (
            save_conversation(

                user_message,

                reply

            )
        )


        # ==================================
        # RETURN API RESPONSE
        # ==================================

        return jsonify({

            "success":
                True,

            "reply":
                reply,

            "domain":
                detected_domain,

            "conversation_id":
                conversation_id

        })


    except Exception as e:

        print(
            "API Error:",
            e
        )


        return jsonify({

            "success":
                False,

            "message":
                "Sorry, something went wrong."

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


        if not data:

            return jsonify({

                "success":
                    False,

                "message":
                    "No feedback data received."

            }), 400


        conversation_id = data.get(
            "conversation_id"
        )


        rating = data.get(
            "rating"
        )


        # ==================================
        # VALIDATE CONVERSATION ID
        # ==================================

        if not conversation_id:

            return jsonify({

                "success":
                    False,

                "message":
                    "Conversation ID is required."

            }), 400


        # ==================================
        # VALIDATE RATING
        # ==================================

        if rating not in [

            "positive",

            "negative"

        ]:

            return jsonify({

                "success":
                    False,

                "message":
                    "Invalid feedback rating."

            }), 400


        # ==================================
        # SAVE FEEDBACK
        # ==================================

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
                True,

            "message":
                "Thanks for your feedback!"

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
# FEEDBACK STATISTICS
# ==========================================

@app.route(
    "/feedback-stats",
    methods=["GET"]
)
def feedback_stats():

    try:

        stats = get_feedback_stats()


        return jsonify({

            "total":
                stats["total"],

            "positive":
                stats["positive"],

            "negative":
                stats["negative"]

        })


    except Exception as e:

        print(
            "Statistics error:",
            e
        )


        return jsonify({

            "total":
                0,

            "positive":
                0,

            "negative":
                0

        }), 500


# ==========================================
# DASHBOARD STATISTICS
# ==========================================

@app.route(
    "/dashboard-stats",
    methods=["GET"]
)
def dashboard_stats():

    try:

        conversations = (
            get_chat_history()
        )


        feedback = (
            get_feedback_stats()
        )


        total_conversations = len(
            conversations
        )


        return jsonify({

            "total_conversations":
                total_conversations,

            "total_feedback":
                feedback["total"],

            "positive":
                feedback["positive"],

            "negative":
                feedback["negative"]

        })


    except Exception as e:

        print(
            "Dashboard statistics error:",
            e
        )


        return jsonify({

            "total_conversations":
                0,

            "total_feedback":
                0,

            "positive":
                0,

            "negative":
                0

        }), 500


# ==========================================
# AVAILABLE DOMAINS
# ==========================================

@app.route(
    "/domains",
    methods=["GET"]
)
def domains():

    return jsonify({

        "domains":
            available_domains

    })


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route(
    "/health",
    methods=["GET"]
)
def health():

    return jsonify({

        "status":
            "online",

        "service":
            "AI Customer Support",

        "domains":
            available_domains

    })


# ==========================================
# START SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )