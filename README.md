# 🧠 Cogniva AI

**Your intelligent AI assistant, powered by Google Gemini.**

Cogniva AI is an AI-powered chatbot built with Python and Streamlit. It provides an interactive chat experience with AI-generated responses, persistent conversation management, and a clean, modern user interface.

🌐 **Live Demo:** [[Add Your Render URL Here](https://cogniva-ai-tkn0.onrender.com/)]

---

## ✨ Features

- 🤖 **AI-Powered Conversations** – Get intelligent responses using Google Gemini.
- 💬 **Real-Time Chat** – Interact with AI through a simple chat interface.
- 🗂️ **Chat History** – Automatically save conversations using SQLite.
- ➕ **New Chat** – Start separate conversations anytime.
- 🗑️ **Delete Conversations** – Delete individual chats.
- 🧹 **Clear All Chats** – Manage conversation history easily.
- ⏱️ **Message Timestamps** – View timestamps for chat messages.
- 🎨 **Modern UI** – Premium dark-themed interface with purple accents.
- 🔐 **Environment Variables** – Secure API key configuration.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| Google Gemini API | AI response generation |
| SQLite | Conversation and message storage |
| python-dotenv | Environment variable management |
| Render | Application deployment |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
Cogniva/
│
├── app.py
├── cogniva.db
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone "https://github.com/rbrinda35-source/Cogniva-AI.git"
cd Cogniva
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**
```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Key

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your Google Gemini API key.

### 6. Run the application

```bash
streamlit run app.py
```

The application will be available locally at:

`http://localhost:8501`

## 🚀 Deployment

Cogniva AI is deployed using **Render**.

Deployment configuration:
- Build Command: `pip install -r requirements.txt`
- Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
- Environment Variable: `GEMINI_API_KEY`

## 🔮 Future Improvements

- User authentication and personalized chat sessions.
- PostgreSQL database integration.
- Separate FastAPI backend.
- React-based frontend.
- Advanced AI capabilities and conversation context management.

## 👩‍💻 Author

**Brinda Rathod**

Software Developer | AI/ML Enthusiast

---

⭐ If you find this project interesting, consider giving it a star!