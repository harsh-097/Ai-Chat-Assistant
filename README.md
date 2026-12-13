# 🤖 My AI Assistant

A ChatGPT-style AI chat app built in pure Python with **Streamlit**, powered by
**Google's Gemini API** on the free plan. It runs for ₹0.

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ai-chat-assistant-by-harsh-chugh.streamlit.app/)

🔗 **Live app:** https://ai-chat-assistant-by-harsh-chugh.streamlit.app/

<!-- Add a demo GIF here: record your screen while chatting (e.g. with ScreenToGif),
     save it as demo.gif in this folder, then use: ![Demo](demo.gif) -->

## Features

- 💬 **Remembers the conversation**: the full chat history is sent with every message
- ⚡ **Streaming answers** that appear word by word, like ChatGPT
- 🎭 **4 AI buddies with their own character**: Sunny 😊 (helper), Professor Hoot 🦉 (tutor),
  Byte 🤖 (coding) and Coach Ace 🎯 (interviews)
- 🃏 **Clickable starter cards** and a 🎲 **Surprise me** button with random fun questions
- 🎨 **Playful design**: animated gradient background, shimmering rainbow title,
  pop-in chat bubbles and a pop-up when a new buddy joins
- 📎 **Attach images and PDFs** and ask questions about them
- 🧠 **Two models**: a fast one (default) and a smarter, slower one
- 🗑️ **New chat** button to start fresh

## How it works

```
You type a message (and maybe attach a file)
        ↓
The app adds it to the conversation history (st.session_state)
        ↓
The last 30 messages + the personality's hidden instructions are sent to Gemini
        ↓
The answer streams back and is shown word by word
        ↓
The answer is saved in the history for the next turn
```

## Safety and reliability features

| Feature | Why it matters |
|---|---|
| **API key kept secret** | The key is read from Streamlit secrets and never written in the code. `.gitignore` stops `secrets.toml` from reaching GitHub |
| **Friendly error messages** | Rate limits, a wrong key, a bad file or Google outages show a clear message instead of a crash |
| **Input locked while answering** | Stops a second message from interrupting and losing the answer being written |
| **History limit (last 30 messages)** | Keeps each request small, so long chats stay inside the free plan's limits |
| **Upload limits** | Only images/PDFs, at most 10 MB each, and messages up to 8,000 characters |
| **Privacy notice** | Tells users not to share passwords or private info, because free-plan data may be used by Google |

## Run it on your computer

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` containing:

```toml
GEMINI_API_KEY = "your-key-from-aistudio.google.com"
```

Then start the app:

```powershell
python -m streamlit run app.py
```

## Tech stack

Python · Streamlit · Google Gen AI SDK (`google-genai`) · Gemini 3.5 Flash Lite / 3.8 Flash ·
Streamlit Community Cloud
