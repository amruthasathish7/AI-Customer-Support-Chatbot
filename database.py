import sqlite3
from datetime import datetime


DATABASE_NAME = "chat_history.db"


# ==========================================
# CONNECT TO DATABASE
# ==========================================

def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# CREATE TABLE
# ==========================================

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            bot_response TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()

    connection.close()


# ==========================================
# SAVE CONVERSATION
# ==========================================

def save_conversation(user_message, bot_response):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO conversations
        (user_message, bot_response, created_at)
        VALUES (?, ?, ?)
    """, (
        user_message,
        bot_response,
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    ))

    connection.commit()

    connection.close()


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