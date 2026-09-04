import sqlite3
from datetime import datetime


DATABASE_NAME = "chat_history.db"


# ==========================================
# CONNECT TO DATABASE
# ==========================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()


    # ======================================
    # CONVERSATIONS TABLE
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_message TEXT NOT NULL,

            bot_response TEXT NOT NULL,

            created_at TEXT NOT NULL

        )
    """)


    # ======================================
    # FEEDBACK TABLE
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            conversation_id INTEGER NOT NULL,

            rating TEXT NOT NULL,

            created_at TEXT NOT NULL,

            FOREIGN KEY (conversation_id)
            REFERENCES conversations(id)

        )
    """)


    connection.commit()

    connection.close()


# ==========================================
# SAVE CONVERSATION
# ==========================================

def save_conversation(
    user_message,
    bot_response
):

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        INSERT INTO conversations
        (
            user_message,
            bot_response,
            created_at
        )

        VALUES (?, ?, ?)
    """, (

        user_message,

        bot_response,

        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    ))


    conversation_id = cursor.lastrowid


    connection.commit()

    connection.close()


    return conversation_id


# ==========================================
# GET CHAT HISTORY
# ==========================================

def get_chat_history():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT *
        FROM conversations
        ORDER BY id DESC
    """)


    conversations = cursor.fetchall()


    connection.close()


    return conversations


# ==========================================
# SAVE FEEDBACK
# ==========================================

def save_feedback(
    conversation_id,
    rating
):

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        INSERT INTO feedback
        (
            conversation_id,
            rating,
            created_at
        )

        VALUES (?, ?, ?)
    """, (

        conversation_id,

        rating,

        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    ))


    connection.commit()

    connection.close()


# ==========================================
# GET FEEDBACK STATISTICS
# ==========================================

def get_feedback_stats():

    connection = get_connection()

    cursor = connection.cursor()


    # ======================================
    # TOTAL FEEDBACK
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM feedback
    """)

    total = cursor.fetchone()["total"]


    # ======================================
    # POSITIVE FEEDBACK
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS positive
        FROM feedback
        WHERE rating = 'positive'
    """)

    positive = cursor.fetchone()["positive"]


    # ======================================
    # NEGATIVE FEEDBACK
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS negative
        FROM feedback
        WHERE rating = 'negative'
    """)

    negative = cursor.fetchone()["negative"]


    connection.close()


    return {

        "total": total,

        "positive": positive,

        "negative": negative

    }


# ==========================================
# GET DASHBOARD STATISTICS
# ==========================================

def get_dashboard_stats():

    connection = get_connection()

    cursor = connection.cursor()


    # ======================================
    # TOTAL CONVERSATIONS
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS total_conversations
        FROM conversations
    """)

    total_conversations = (
        cursor.fetchone()["total_conversations"]
    )


    # ======================================
    # TOTAL FEEDBACK
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS total_feedback
        FROM feedback
    """)

    total_feedback = (
        cursor.fetchone()["total_feedback"]
    )


    # ======================================
    # POSITIVE FEEDBACK
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS positive
        FROM feedback
        WHERE rating = 'positive'
    """)

    positive = (
        cursor.fetchone()["positive"]
    )


    # ======================================
    # NEGATIVE FEEDBACK
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS negative
        FROM feedback
        WHERE rating = 'negative'
    """)

    negative = (
        cursor.fetchone()["negative"]
    )


    connection.close()


    return {

        "total_conversations":
            total_conversations,

        "total_feedback":
            total_feedback,

        "positive":
            positive,

        "negative":
            negative

    }