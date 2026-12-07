import streamlit as st
import streamlit.components.v2 as components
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

# CSS styling for the sidebar
st.markdown("""
<style>

/* ===== SIDEBAR BACKGROUND ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #171321 0%,
        #201a30 100%
    );
    border-right: 1px solid #352b49;
}

/* Sidebar spacing */
[data-testid="stSidebar"] > div:first-child {
    padding: 16px 18px;
}

/* Sidebar headings */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #e9ddff;
    margin-bottom: 0.35rem;
}

/* Sidebar descriptions */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #a99bbd;
}

/* Compact vertical spacing */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.55rem;
}

/* Markdown spacing */
[data-testid="stSidebar"] .stMarkdown {
    margin-bottom: 0.2rem;
}

/* Sidebar buttons */
[data-testid="stSidebar"] .stButton > button {
    background: #292337;
    color: #e8e0f5;
    border: 1px solid #403650;
    border-radius: 11px;
    padding: 9px 12px;
    font-weight: 500;
    transition: all 0.2s ease-in-out;
}

/* Button hover */
[data-testid="stSidebar"] .stButton > button:hover {
    background: #392c50;
    border-color: #b995ff;
    color: #ffffff;
}

/* Dividers */
[data-testid="stSidebar"] hr {
    border-color: #403650;
    margin: 0.7rem 0;
}

/* Sidebar paragraph */
[data-testid="stSidebar"] p {
    letter-spacing: 0.1px;
}

/* Main sidebar scrollbar */
[data-testid="stSidebar"] ::-webkit-scrollbar {
    width: 5px;
}

[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
    background: #514264;
    border-radius: 10px;
}


/* Premium center welcome card */
.cogniva-welcome {
    text-align: center;
    padding: 55px 20px;
    margin: 20px auto 30px auto;
    max-width: 850px;
    border-radius: 22px;
    background: linear-gradient(
        135deg,
        #191329,
        #29213d
    );
    border: 1px solid #382c4d;
    box-shadow: 0 10px 35px rgba(0, 0, 0, 0.2);
}

.cogniva-welcome h1 {
    color: #c4a5ff;
    font-size: 38px;
    margin-bottom: 28px;
}

.cogniva-welcome h3 {
    color: #ffffff;
    font-size: 25px;
    margin-bottom: 15px;
}

.cogniva-welcome p {
    color: #c5b8d8;
    font-size: 16px;
}

/* Remove outer wrapper styling */
div[data-testid="stChatInput"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

/* Actual chat input box */
div[data-testid="stChatInput"] > div {
    background: #211a30 !important;
    border: 1px solid #7650d8 !important;
    border-radius: 20px !important;
    padding: 10px 14px !important;
    box-shadow: 0 0 18px rgba(118, 80, 216, 0.12) !important;
    transition: all 0.25s ease;
}

/* Focus glow */
div[data-testid="stChatInput"]:focus-within > div {
    border-color: #a17af5 !important;
    box-shadow: 0 0 20px rgba(145, 100, 240, 0.25) !important;
}

/* Text area */
div[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #f3efff !important;
    border: none !important;
    box-shadow: none !important;
    font-size: 16px !important;
}

/* Placeholder */
div[data-testid="stChatInput"] textarea::placeholder {
    color: #aaa0bd !important;
    opacity: 1;
}

/* Send button */
div[data-testid="stChatInput"] button {
    background: #7650d8 !important;
    border: none !important;
    border-radius: 12px !important;
    color: white !important;
    transition: 0.2s ease;
}

div[data-testid="stChatInput"] button:hover {
    background: #9872ed !important;
    transform: scale(1.05);
}

</style>
""", unsafe_allow_html=True)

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

    # Branding
    st.title("🧠 Cogniva")
    st.caption("YOUR PERSONAL AI ASSISTANT")

    st.divider()

    # New Chat
    if st.button("➕ New Chat", use_container_width=True):

        new_chat_id = str(uuid.uuid4())

        st.session_state.chats[new_chat_id] = {
            "title": "New Chat",
            "messages": []
        }

        cursor.execute("""
            INSERT INTO conversations (id, title)
            VALUES (?, ?)
        """, (new_chat_id, "New Chat"))

        conn.commit()

        st.session_state.active_chat_id = new_chat_id
        st.rerun()

    # Conversation list
    st.subheader("Recent conversations")

    for chat_id, chat_data in list(st.session_state.chats.items()):

        if not chat_data["messages"]:
            continue

        col1, col2 = st.columns([4, 1])

        with col1:

            chat_label = (
                f"🟢 {chat_data['title']}"
                if chat_id == st.session_state.active_chat_id
                else chat_data["title"]
            )

            message_count = len(chat_data["messages"])
            chat_label = f"{chat_label} ({message_count})"

            if st.button(
                chat_label,
                key=f"chat_{chat_id}",
                use_container_width=True
            ):
                st.session_state.active_chat_id = chat_id
                st.rerun()

        with col2:

            if st.button(
                "🗑️",
                key=f"delete_{chat_id}",
                use_container_width=True
            ):

                cursor.execute(
                    "DELETE FROM messages WHERE conversation_id = ?",
                    (chat_id,)
                )

                cursor.execute(
                    "DELETE FROM conversations WHERE id = ?",
                    (chat_id,)
                )

                conn.commit()

                del st.session_state.chats[chat_id]

                if st.session_state.active_chat_id == chat_id:
                    st.session_state.active_chat_id = None

                st.rerun()

    # Chat management
    st.divider()

    st.markdown(
        '<p style="color:#A99DBB; font-size:11px; '
        'letter-spacing:1px;">CHAT MANAGEMENT</p>',
        unsafe_allow_html=True
    )

    if st.button(
        "🗑️ Clear all conversations",
        key="clear_all_chats",
        use_container_width=True
    ):
        st.session_state.confirm_clear = True

    if st.session_state.get("confirm_clear", False):

        st.warning("Delete all conversations?")

        if st.button("Yes, delete all", key="confirm_delete"):

            cursor.execute("DELETE FROM messages")
            cursor.execute("DELETE FROM conversations")
            conn.commit()

            st.session_state.chats = {}
            st.session_state.active_chat_id = None
            st.session_state.confirm_clear = False

            st.rerun()

        if st.button("Cancel", key="cancel_delete"):
            st.session_state.confirm_clear = False
            st.rerun()

    # About section
    st.divider()

    st.subheader("About")

    st.caption("Cogniva AI is powered by Google Gemini.")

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
    
    st.markdown("### ✨ Try something interesting")
    st.caption("Choose a topic to start chatting, or type your own question below.")

    suggestions = [
        (
            "prompt_ai",
            # "🤖",
            "🤖\uFE0F",
            "Artificial Intelligence",
            "Understand AI in simple words",
            "Explain Artificial Intelligence in simple words."
        ),
        (
            "prompt_python",
            "🐍",
            "Python Basics",
            "Start learning Python step by step",
            "Teach me Python basics with a simple example."
        ),
        (
            "prompt_ml",
            "🧠",
            "Machine Learning",
            "Explore how machines learn",
            "Explain Machine Learning with a simple real-world example."
        ),
        (
            "prompt_productivity",
            "⚡",
            "Productivity Tips",
            "Make your day more focused",
            "Give me one practical productivity tip I can use today."
        )
    ]

    CARD_HTML = """
    <div id="suggestion-grid"></div>
    """

    CARD_CSS = """
    #suggestion-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
    }

    .suggestion-card {
        background: linear-gradient(135deg, #211936, #171326);
        border: 1px solid rgba(180, 140, 255, 0.2);
        border-radius: 18px;
        padding: 8px 14px; #vertical padding reduced to 8px
        min-height: 125px;
        cursor: pointer;
        transition: all 0.25s ease;
    }

    .suggestion-card:hover {
        background: linear-gradient(135deg, #30234a, #211936);
        border-color: #a78bfa;
        transform: translateY(-3px);
    }

    .suggestion-icon {
        font-size: 32px;
        margin-bottom: 6px;
    }

    .suggestion-title {
        font-size: 17px;
        font-weight: 700;
        color: #eee5ff;
        margin-bottom: 2px;
    }

    .suggestion-description {
        font-size: 13px;
        color: #aaa0c2;
        line-height: 1.5;
    }
    """

    CARD_JS = """
    export default function(component) {
        const { data, parentElement, setTriggerValue } = component;

        const grid = parentElement.querySelector("#suggestion-grid");
        grid.replaceChildren();

        data.items.forEach((item) => {
            const card = document.createElement("div");
            card.className = "suggestion-card";
            card.tabIndex = 0;
            card.setAttribute("role", "button");

            const icon = document.createElement("div");
            icon.className = "suggestion-icon";
            icon.textContent = item.icon;

            const title = document.createElement("div");
            title.className = "suggestion-title";
            title.textContent = item.label;

            const description = document.createElement("div");
            description.className = "suggestion-description";
            description.textContent = item.description;

            card.append(icon, title, description);

            const selectCard = () => {
                setTriggerValue("selected", item.prompt);
            };

            card.addEventListener("click", selectCard);

            card.addEventListener("keydown", (event) => {
                if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    selectCard();
                }
            });

            grid.appendChild(card);
        });
    }
    """

    suggestion_component = st.components.v2.component(
        "cogniva_clickable_cards",
        html=CARD_HTML,
        css=CARD_CSS,
        js=CARD_JS,
    )

    # Display suggestion cards in 2 columns
    card_data = [
    {
        "key": key,
        "icon": icon,
        "label": label,
        "description": description,
        "prompt": prompt,
    }
        for key, icon, label, description, prompt in suggestions
    ]

    card_result = suggestion_component(
        data={"items": card_data},
        key="cogniva_suggestion_cards",
        on_selected_change=lambda: None,
    )

    if card_result.selected:
        st.session_state.selected_prompt = card_result.selected
        st.rerun()
    

# Display previous messages
for message in messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        st.caption(f"🕒 {message['time']}")

# User input
user_input = st.chat_input(
    "Ask anything...",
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