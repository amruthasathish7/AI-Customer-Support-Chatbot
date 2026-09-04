# 🤖 AI Customer Support Platform

An AI-powered customer support system that provides intelligent and contextual responses to customer queries using semantic FAQ retrieval, embeddings, and Generative AI.

The system is designed to support multiple application domains such as E-commerce, Food Delivery, and Banking.

---

## 🚀 Features

### 🤖 AI Customer Support

Users can ask customer-support questions in natural language and receive AI-generated responses.

### 🧠 Semantic FAQ Retrieval

The system uses sentence embeddings to understand the meaning of a customer's question and retrieve the most relevant FAQ.

For example:

> "My biryani delivery is late"

can be matched with:

> "My food delivery is late."

This allows the system to understand similar questions even when the wording is different.

### 🌐 Multi-Domain Support

The knowledge base currently supports:

- 🛒 E-commerce
- 🍔 Food Delivery
- 🏦 Banking

The system automatically detects the most relevant domain based on the customer's question.

### 💬 Conversation History

Customer questions and AI responses are stored in a SQLite database.

### 👍👎 AI Response Feedback

Customers can provide positive or negative feedback on AI responses.

Feedback is stored in the database and used for support analytics.

### 📊 Support Dashboard

The dashboard provides information such as:

- Total conversations
- Total feedback
- Positive feedback
- Negative feedback
- Recent customer questions
- Feedback statistics

### 🔌 API Integration

The platform provides an API endpoint that allows external applications to communicate with the support system.

API endpoint:

`POST /api/chat`

Example request:

```json
{
    "message": "My food delivery is late"
}