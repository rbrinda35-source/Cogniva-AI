import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from datetime import datetime
import uuid
import sqlite3

# Load environment variables from .env file
load_dotenv()

# Connect to SQLite database
conn = sqlite3.connect("cogniva.db")

# Enable foreign key support
conn.execute("PRAGMA foreign_keys = ON")

# Create a database cursor
cursor = conn.cursor()

# Create a table to store chat history if it doesn't exist
cursor.execute('''
    CREATE TABLE IF NOT EXISTS conversations (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP )
''')

conn.commit()

# Create messages table if it doesn't exist
cursor.execute('''
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (conversation_id) REFERENCES conversations (id)
    )
''')

conn.commit()

# App UI
st.set_page_config(page_title="Cogniva AI", page_icon="🧠")

# Get the API key from environment variables
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not found. Please check your .env file.")
    st.stop()

# Configure the Google GenAI client with the API key
client = genai.Client(api_key=api_key)

# Main app header
# st.title("🧠 Cogniva AI")
# st.caption("Your personal AI assistant")

# Initialize multiple chats
if "chats" not in st.session_state:
    st.session_state.chats = {}

    cursor.execute('''
        SELECT id, title FROM conversations ORDER BY created_at DESC
    ''')

    saved_chats = cursor.fetchall()

    for chat_id, title in saved_chats:

        cursor.execute('''
            SELECT role, content, created_at FROM messages
            WHERE conversation_id = ?
            ORDER BY created_at ASC
        ''', (chat_id,))

        saved_messages = cursor.fetchall()

        st.session_state.chats[chat_id] = {
            "title": title,
            "messages": [
                {
                    "role": role,
                    "content": content,
                    "time": datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S").strftime("%I:%M %p")
                } for role, content, created_at in saved_messages
            ]
        }

# Create the first chat if no chat is active
if ("active_chat_id" not in st.session_state
    or st.session_state.active_chat_id is None
    or st.session_state.active_chat_id not in st.session_state.chats
):
    new_chat_id = str(uuid.uuid4())

    st.session_state.chats[new_chat_id] = {
        "title": "New Chat",
        "messages": []
    }

    cursor.execute('''
        INSERT INTO conversations (id, title)
        VALUES (?, ?)
    ''', (new_chat_id, "New Chat"))

    conn.commit()

    st.session_state.active_chat_id = new_chat_id
    st.rerun()

# Sidebar
with st.sidebar:
    st.title("🧠 Cogniva")
    st.caption("Your AI workspace")

    st.divider()

    if st.button("➕ New Chat", use_container_width=True):

        new_chat_id = str(uuid.uuid4())

        st.session_state.chats[new_chat_id] = {
            "title": "New Chat",
            "messages": []
        }

        cursor.execute('''
            INSERT INTO conversations (id, title)
            VALUES (?, ?)
        ''', (new_chat_id, "New Chat"))

        conn.commit()

        st.session_state.active_chat_id = new_chat_id
        st.session_state.messages = []

        st.rerun()

    st.sidebar.subheader("Your conversations")

    for chat_id, chat_data in list(st.session_state.chats.items()):
        if not chat_data["messages"]:
            continue

        col1, col2 = st.sidebar.columns([4, 1])

        with col1:
            chat_label = (
                f"🟢 {chat_data['title']}"
                if chat_id == st.session_state.active_chat_id
                else chat_data["title"]
            )
            message_count = len(chat_data["messages"])
            if message_count > 0:
                chat_label = f"{chat_label} ({message_count})"

            if st.button(
                chat_label,
                key=f"chat_{chat_id}", use_container_width=True):
                st.session_state.active_chat_id = chat_id
                st.session_state.messages = chat_data["messages"]
                st.rerun()

        with col2:
            if st.button("🗑️", key=f"delete_{chat_id}", use_container_width=True):
                del st.session_state.chats[chat_id]

               
                cursor.execute('''
                    DELETE FROM messages
                    WHERE conversation_id = ?
                ''', (chat_id,))

                cursor.execute('''
                    DELETE FROM conversations
                    WHERE id = ?
                ''', (chat_id,))
                
                conn.commit()

                if st.session_state.active_chat_id == chat_id:
                    st.session_state.active_chat_id = None
                    st.session_state.messages = []
                
                st.rerun()
                
    if st.button("🧹 Clear All Chats", use_container_width=True):
        st.session_state.confirm_clear = True

    if st.session_state.get("confirm_clear", False):

        st.warning("Are you sure you want to delete all conversations?")

        if st.button("Yes, delete all chats"):
            cursor.execute("DELETE FROM messages")
            cursor.execute("DELETE FROM conversations")
            conn.commit()

            st.session_state.chats = {}
            st.session_state.active_chat_id = None
            st.session_state.confirm_clear = False

            st.rerun()

        if st.button("Cancel"):
            st.session_state.confirm_clear = False
            st.rerun()

    st.divider()

    st.subheader("About")
    st.write(
        "Cogniva is an AI assistant powered by "
        "Google Gemini."
    )

    st.caption("Version 1.0")

# Get messages from the active chat
messages = st.session_state.chats[
    st.session_state.active_chat_id]["messages"]

# Welcome screen
if not messages:

    st.markdown(
        """
            <div style="
                text-align: center;
                padding: 55px 15px 35px 15px;
                background: linear-gradient(135deg, #191329, #252137);
                border-radius: 18px;
                margin-bottom: 25px;
            ">
            <h1 style="
                color: #c4a5ff;
                font-size: 38px;
                margin-bottom: 12px;
            ">
                🧠 Cogniva AI
            </h1>

            <h3 style="color: #ffffff;">
                Your intelligent AI companion
            </h3>

            <p style="
                color: #c5c0d4;
                font-size: 16px;
            ">
                Ask questions, explore ideas, and learn something new.
            </p>
            </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown("### Try asking")

    suggestions = [
        "Explain Artificial Intelligence",
        "Teach me Python basics",
        "What is Machine Learning?",
        "Give me a productivity tip"
    ]

    for i in range(0, len(suggestions), 2):
        col1, col2 = st.columns(2)

        with col1:
            if st.button(suggestions[i], use_container_width=True):
                st.session_state.selected_prompt = suggestions[i]
                st.rerun()

        with col2:
            if i + 1 < len(suggestions):
                if st.button(suggestions[i + 1], use_container_width=True):
                    st.session_state.selected_prompt = suggestions[i + 1]
                    st.rerun()

# Display previous messages
for message in messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        st.caption(f"🕒 {message['time']}")

# User input
user_input = st.chat_input(
    "Message Cogniva...",
    key="cogniva_chat_input"
)

if "selected_prompt" in st.session_state:
    user_input = st.session_state.selected_prompt
    del st.session_state.selected_prompt

if user_input:

    # Save user message to session state
    messages.append({
        "role": "user",
        "content": user_input,
        "time": datetime.now().strftime("%I:%M %p")
    })

    cursor.execute('''
        INSERT INTO messages (conversation_id, role, content)
        VALUES (?, ?, ?)
    ''', (st.session_state.active_chat_id, "user", user_input))

    conn.commit()

    # Generate a title for the chat if it's the first message
    if len(messages) == 1:
        st.session_state.chats[
            st.session_state.active_chat_id
        ]["title"] = user_input[:30] + "..." if len(user_input) > 30 else user_input

    cursor.execute('''
        UPDATE conversations
        SET title = ?
        WHERE id = ?
    ''', (st.session_state.chats[st.session_state.active_chat_id]["title"], st.session_state.active_chat_id))

    conn.commit()

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)
        st.caption(datetime.now().strftime("%I:%M %p"))

    # Convert conversation history to Gemini format
    conversation_history = []
    for message in messages:
        conversation_history.append({
            "role": "model" if message["role"] == "assistant" else "user",
            "parts": [{"text": message["content"]}],
        })

    assistant_stream = None

    # Generate a response using the Google GenAI client
    with st.chat_message("assistant"):
        with st.spinner("Cogniva is thinking..."):

            try:
                assistant_stream = client.models.generate_content_stream(
                    model="gemini-3.5-flash-lite",
                    contents=conversation_history,
                    config=types.GenerateContentConfig(
                         system_instruction="""
                            You are Cogniva, a friendly and intelligent AI assistant.

                            Follow these rules:
                            1. Be friendly, polite and professional.
                            2. Explain difficult topics in simple language.
                            3. Give step-by-step explanations when needed.
                            4. Keep answers clear and well structured.
                            5. Avoid unnecessary lengthy responses.
                            6. If you don't know something, admit it.
                            7. Never invent facts or information.
                            """,
                            max_output_tokens=500,
                            temperature=0.7
                    )
                )

                # Stream the assistant's response
                assistant_reply = st.write_stream(
                    chunk.text
                    for chunk in assistant_stream
                    if chunk.text
                )

                st.caption(datetime.now().strftime("%I:%M %p"))
                
                if not assistant_reply:
                    assistant_reply = "I couldn't generate a response."
                    st.warning(assistant_reply)
                    
            except Exception as e:

                assistant_reply = (
                    "Sorry, Cogniva couldn't complete the response. "
                    "Please check your connection and try again."
                )
                st.error(assistant_reply)
                st.caption(datetime.now().strftime("%I:%M %p"))
                
                with st.expander("Technical error details"):
                    st.code(str(e))

    # Save assistant message to session state
    messages.append({
        "role": "assistant",
        "content": assistant_reply,
        "time": datetime.now().strftime("%I:%M %p")
    })

    # Save assistant message to database
    cursor.execute('''
        INSERT INTO messages (conversation_id, role, content)
        VALUES (?, ?, ?)
    ''', (st.session_state.active_chat_id, "assistant", assistant_reply))
    conn.commit()