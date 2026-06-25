# Smart Enterprise Bot

Smart Enterprise Bot is an intelligent, multi-agent conversational AI system built with FastAPI and the Groq LLM API. It acts as an enterprise assistant capable of handling queries across different domains (HR, Finance, Security, and General Support). A Gatekeeper (Router) agent automatically classifies incoming user queries and routes them to the appropriate domain-specific agent.

## Table of Contents
- [Architecture & Features](#architecture--features)
- [Database Schema](#database-schema)
- [Frontend Integration Guide](#frontend-integration-guide)
- [Running Locally](#running-locally)

## Architecture & Features

- **Multi-Agent System**: Uses specific agents tailored for tasks (HR Policies, Finance & Budgeting, Security Alerts, and General Support).
- **Intelligent Routing**: A gatekeeper agent built with a strict few-shot prompt routes user queries to the best agent.
- **Context Awareness**: An LLM-based summarization service condenses chat histories and provides context to the agents to handle follow-up questions.
- **Auto-titling**: Conversations automatically get titles generated based on the user's initial query.

## Database Schema

The system uses a relational database (via SQLAlchemy) to store users and their conversations. Messages within a conversation are stored in a lightweight JSON format for rapid querying.

```mermaid
erDiagram
    USERS ||--o{ CONVERSATIONS : "owns"
    
    USERS {
        string id PK "UUID"
        string username "Unique"
        string email "Unique"
        string password "Hashed"
    }

    CONVERSATIONS {
        string id PK "UUID"
        string user_id FK "References USERS.id"
        string title "Auto-generated conversation title"
        json messages "List of message objects [{role: 'user/assistant', content: '...', created_at: '...'}]"
        datetime created_at
        datetime updated_at
    }
```

## Frontend Integration Guide

This section is dedicated to Frontend Engineers looking to build a UI for the Smart Enterprise Bot.

### Authentication Flow
The API is protected using JWT (JSON Web Tokens).
1. **Register**: `POST /api/v1/auth/register`
   - Body: `{"username": "...", "email": "...", "password": "..."}`
   - Returns: `{ "access_token": "...", "token_type": "bearer" }`
2. **Login**: `POST /api/v1/auth/login`
   - Body: `{"email": "...", "password": "..."}`
   - Returns: `{ "access_token": "...", "token_type": "bearer" }`
3. **Persist Token**: Store this `access_token` in `localStorage` or a secure cookie. Include it as an `Authorization: Bearer <token>` header in all subsequent requests.

### Chat Implementation Flow

#### 1. Loading Previous Conversations (Sidebar)
To display a list of the user's past chats (like ChatGPT's sidebar):
- **Endpoint**: `GET /api/v1/conversations/`
- **Response**: Array of conversation objects (each containing `id`, `title`, and `created_at`).

#### 2. Starting a New Chat
To send a message without an existing session (which creates a new conversation):
- **Endpoint**: `POST /api/v1/chat/`
- **Body**: `{"message": "Hello!"}`
- **Response**: `{ "session_id": "uuid-here", "detected_tag": "[SUPPORT]", "response": "Hello! How can I help you?" }`
- **Action**: Update the URL to include this new `session_id`, and add the new conversation to the sidebar.

#### 3. Continuing an Existing Chat
To send a follow-up message in an active conversation:
- **Endpoint**: `POST /api/v1/chat/{session_id}`
- **Body**: `{"message": "What about my budget?"}`
- **Response**: `{ "session_id": "...", "detected_tag": "[FINANCE]", "response": "Your budget is..." }`

#### 4. Loading Chat History (Main Window)
When a user clicks on a past conversation in the sidebar:
- **Endpoint**: `GET /api/v1/conversations/{session_id}/messages`
- **Response**: Array of message objects `[{ "role": "user", "content": "..." }, { "role": "assistant", "content": "..." }]`. Render these in the main chat view.

#### 5. Updating a Conversation Title
If you allow users to rename conversations manually:
- **Endpoint**: `PUT /api/v1/conversations/{session_id}/title`
- **Body**: `{"title": "New Title"}`

## Running Locally

1. Create a virtual environment: `python -m venv .venv`
2. Activate it: `.venv\Scripts\Activate.ps1` (Windows)
3. Install dependencies: `pip install -r requirements.txt`
4. Set your environment variables (e.g., `GROQ_API_KEY`) in a `.env` file.
5. Run the application: `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
6. View the Swagger UI documentation at: `http://localhost:8000/docs`
