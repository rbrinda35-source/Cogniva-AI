import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from datetime import datetime
import uuid

# Load environment variables from .env file
load_dotenv()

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
st.title("🧠 Cogniva AI")
st.caption("Your personal AI assistant")

# Initialize multiple chats
if "chats" not in st.session_state:
    st.session_state.chats = {}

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
    st.session_state.active_chat_id = new_chat_id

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

        st.session_state.active_chat_id = new_chat_id
        st.session_state.messages = []

        st.rerun()

    st.sidebar.subheader("Your conversations")

    for chat_id, chat_data in list(st.session_state.chats.items()):
        if not chat_data["messages"]:
            continue

        col1, col2 = st.sidebar.columns([4, 1])

        with col1:
            if st.button(f"{chat_data['title']}", key=f"chat_{chat_id}", use_container_width=True):
                st.session_state.active_chat_id = chat_id
                st.session_state.messages = chat_data["messages"]
                st.rerun()

        with col2:
            if st.button("🗑️", key=f"delete_{chat_id}", use_container_width=True):
                del st.session_state.chats[chat_id]

                if st.session_state.active_chat_id == chat_id:
                    st.session_state.active_chat_id = None
                    st.session_state.messages = []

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
        <div style="text-align: center; padding: 40px 10px;">
            <h2>Welcome to Cogniva 🧠</h2>
            <p>Your intelligent AI companion.</p>
            <p>Ask questions, explore ideas, and learn something new.</p>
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
user_input = st.chat_input("Ask me anything...")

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

    # Generate a title for the chat if it's the first message
    if len(messages) == 1:
        st.session_state.chats[
            st.session_state.active_chat_id
        ]["title"] = user_input[:30] + "..." if len(user_input) > 30 else user_input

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