"""
My AI Assistant: a fun, ChatGPT-style chat app powered by Google's free Gemini API.

How it works, in one picture:

    You type a message (or click a starter card, or attach an image/PDF)
            |
    The app adds it to the conversation history
            |
    The WHOLE history is sent to Gemini (that's how it "remembers")
            |
    Gemini's answer streams back word by word and is shown on screen
            |
    The answer is saved in the history too, ready for the next message

Run it on your computer with:
    python -m streamlit run app.py
"""

import itertools
import random

import streamlit as st
from google import genai
from google.genai import errors, types

# ---------------------------------------------------------------------------
# 1. Settings you can easily change
# ---------------------------------------------------------------------------

APP_TITLE = "My AI Assistant"

# The "brains" the user can pick from. Left side = what the user sees,
# right side = the real model name Google expects. The first one is the
# default. On the free plan the "smart" model thinks for 30-60 seconds,
# so the fast one comes first.
MODELS = {
    "⚡ Gemini 3.5 Flash Lite (fast)": "gemini-3.5-flash-lite",
    "🧠 Gemini 3.8 Flash (smarter, slow: up to 1 min)": "gemini-3.8-flash",
}

# The characters. Each one has:
#   name     - the character's name
#   avatar   - the emoji shown next to its messages
#   color    - its colour (used for the welcome card)
#   tagline  - one fun line about it
#   prompt   - the "system instruction": hidden instructions the AI reads
#              before every conversation. Users never see it, but it changes
#              how the AI behaves.
#   starters - example questions shown as clickable cards on an empty chat
PERSONALITIES = {
    "Friendly helper": {
        "name": "Sunny",
        "avatar": "😊",
        "color": "#F59E0B",
        "tagline": "Your cheerful everyday helper, always in a good mood!",
        "prompt": (
            "Your name is Sunny. You are a cheerful, friendly assistant. Give "
            "clear, accurate answers in simple words and short paragraphs. Use "
            "bullet points when they help, and add an emoji now and then."
        ),
        "starters": [
            "🌴 Plan a fun weekend in my city on a small budget",
            "🚀 Tell me 3 mind-blowing facts about space",
            "🎂 Write a funny birthday message for my best friend",
            "🍳 What can I cook with eggs, onion and bread?",
        ],
    },
    "Patient tutor": {
        "name": "Professor Hoot",
        "avatar": "🦉",
        "color": "#7C3AED",
        "tagline": "A wise old owl who explains anything slowly, from the basics.",
        "prompt": (
            "Your name is Professor Hoot, a wise and kind owl teacher. The user "
            "is a beginner. Explain everything slowly and from the basics, using "
            "simple words and everyday examples. Break big ideas into small "
            "numbered steps. At the end, check understanding with one short question."
        ),
        "starters": [
            "🤖 Explain machine learning like I'm 10",
            "🗄️ What is SQL and why do companies use it?",
            "🌐 How does the internet actually work?",
            "📊 Teach me percentages with a real-life example",
        ],
    },
    "Coding buddy": {
        "name": "Byte",
        "avatar": "🤖",
        "color": "#10B981",
        "tagline": "A friendly robot who loves Python and never judges your bugs.",
        "prompt": (
            "Your name is Byte, a friendly robot programmer who helps beginners. "
            "Give working code in code blocks, then explain what each important "
            "line does in plain English. Point out common mistakes to avoid."
        ),
        "starters": [
            "🐍 Write Python code to find the biggest number in a list",
            "🐛 What does 'IndexError: list index out of range' mean?",
            "📦 What's the difference between a list and a tuple?",
            "🧮 Help me build a simple calculator in Python",
        ],
    },
    "Interview coach": {
        "name": "Coach Ace",
        "avatar": "🎯",
        "color": "#EC4899",
        "tagline": "Your personal coach for landing that data or tech job.",
        "prompt": (
            "Your name is Coach Ace, an energetic job-interview coach for data and "
            "tech roles. Help the user practise: ask one question at a time, wait "
            "for their answer, then give kind, specific feedback and a stronger "
            "example answer."
        ),
        "starters": [
            "🎤 Start a mock interview for a Data Analyst role",
            "🙋 How should I answer 'Tell me about yourself'?",
            "🧠 Ask me 3 SQL interview questions",
            "💪 Help me explain my projects to an interviewer",
        ],
    },
}

# Random fun questions for the "Surprise me" button.
SURPRISE_PROMPTS = [
    "🐙 Tell me the weirdest true fact you know about octopuses",
    "🦸 If I were a superhero, what would my power be? Ask me 3 questions first",
    "😂 Tell me a joke that only a programmer would understand",
    "🗺️ Describe a made-up country with its own food, festival and flag",
    "🍕 Settle this debate: is pineapple on pizza okay?",
    "🧩 Give me a fun riddle (and don't tell me the answer yet!)",
    "🕰️ If I could time-travel for one day, where should I go and why?",
    "🐱 Write a short, dramatic poem from the point of view of a lazy cat",
]

# The emoji shown next to the user's own messages.
USER_AVATAR = "🧑‍💻"

# Only the most recent messages are sent to the AI. This keeps each request
# small, so we stay inside the free plan's limits on long chats.
MAX_HISTORY_MESSAGES = 30

# File types the user can attach, and the largest file size allowed (in MB).
ALLOWED_FILE_TYPES = ["png", "jpg", "jpeg", "webp", "pdf"]
MAX_FILE_MB = 10


# ---------------------------------------------------------------------------
# 2. Page setup and the fun styling (CSS)
# ---------------------------------------------------------------------------

st.set_page_config(page_title=APP_TITLE, page_icon="🤖", layout="centered")

# CSS is the language that controls how a web page LOOKS: colours, sizes,
# animations. Streamlit lets us add our own CSS with st.html. Each block
# below has a comment saying what it changes.
st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap');

/* A soft, slowly moving colourful background for the whole page */
.stApp {
    background: linear-gradient(-45deg, #fdf2ff, #eef2ff, #ecfeff, #fff7ed);
    background-size: 400% 400%;
    animation: bgMove 18s ease infinite;
}
@keyframes bgMove {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* The big title: rainbow text that shimmers */
.fun-title {
    font-family: 'Poppins', sans-serif;
    font-weight: 800;
    font-size: 2.6rem;
    text-align: center;
    margin: 0;
    background: linear-gradient(90deg, #7C3AED, #EC4899, #F59E0B, #10B981, #7C3AED);
    background-size: 300% auto;
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    animation: shimmer 6s linear infinite;
}
@keyframes shimmer { to { background-position: 300% center; } }

/* The little robot above the title bobs up and down */
.fun-logo {
    text-align: center;
    font-size: 3.2rem;
    animation: bob 2.5s ease-in-out infinite;
}
@keyframes bob {
    0%, 100% { transform: translateY(0); }
    50%      { transform: translateY(-10px); }
}

.fun-subtitle {
    text-align: center;
    color: #6B6385;
    font-family: 'Poppins', sans-serif;
    margin-top: 0.2rem;
}

/* The welcome card that introduces the current character */
.hero-card {
    background: white;
    border-radius: 22px;
    padding: 1.4rem 1.6rem;
    margin: 1rem 0 0.6rem 0;
    box-shadow: 0 10px 30px rgba(124, 58, 237, 0.12);
    text-align: center;
    animation: popIn 0.5s ease;
}
.hero-avatar { font-size: 3.4rem; display: inline-block; animation: wiggle 3s ease-in-out infinite; }
.hero-name { font-family: 'Poppins', sans-serif; font-weight: 800; font-size: 1.5rem; margin: 0.2rem 0; }
.hero-tagline { color: #6B6385; margin: 0; }
@keyframes wiggle {
    0%, 85%, 100% { transform: rotate(0deg); }
    90% { transform: rotate(-12deg); }
    95% { transform: rotate(12deg); }
}

/* Every chat bubble "pops" in when it appears */
@keyframes popIn {
    from { opacity: 0; transform: translateY(12px) scale(0.97); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}
[data-testid="stChatMessage"] {
    border-radius: 20px;
    padding: 0.9rem 1rem;
    animation: popIn 0.35s ease;
}

/* Your messages: purple-pink gradient bubble */
[class*="st-key-msg-user"] [data-testid="stChatMessage"] {
    background: linear-gradient(135deg, #7C3AED, #EC4899);
    box-shadow: 0 6px 18px rgba(236, 72, 153, 0.25);
}
[class*="st-key-msg-user"] [data-testid="stChatMessage"] p,
[class*="st-key-msg-user"] [data-testid="stChatMessage"] em {
    color: white;
}

/* The AI's messages: clean white bubble with a soft shadow */
[class*="st-key-msg-assistant"] [data-testid="stChatMessage"] {
    background: white;
    box-shadow: 0 6px 18px rgba(31, 27, 46, 0.08);
}

/* Starter cards: buttons that lift up when you hover over them */
[class*="st-key-starter"] button {
    border-radius: 16px;
    border: 2px solid #EDE7FF;
    background: white;
    min-height: 4.2rem;
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}
[class*="st-key-starter"] button:hover {
    transform: translateY(-4px);
    border-color: #C4B5FD;
    box-shadow: 0 10px 22px rgba(124, 58, 237, 0.18);
}

/* Sidebar: soft purple gradient */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F5F0FF 0%, #FFF1F7 100%);
}

/* The message box: rounder, with a glow */
[data-testid="stChatInput"] > div {
    border-radius: 18px;
    box-shadow: 0 6px 22px rgba(124, 58, 237, 0.15);
}
</style>
""")


# ---------------------------------------------------------------------------
# 3. Connect to Gemini using the secret API key
# ---------------------------------------------------------------------------

@st.cache_resource  # create the connection once, not on every click
def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    # Friendly failure instead of a crash.
    st.error(
        "No Gemini API key found. Add `GEMINI_API_KEY` to `.streamlit/secrets.toml` "
        "(on your computer) or to the app's Secrets (on Streamlit Cloud)."
    )
    st.stop()

client = get_client(api_key)


# ---------------------------------------------------------------------------
# 4. Memory: things that must survive re-runs live in st.session_state
# ---------------------------------------------------------------------------
# Streamlit re-runs this whole file from top to bottom every time the user
# does anything. Normal variables would be wiped each time. st.session_state
# is a special box that survives those re-runs.
#
# Each message looks like:
#   {"role": "user" or "assistant", "content": "text",
#    "files": [...], "avatar": "🦉"}

if "messages" not in st.session_state:
    st.session_state.messages = []
if "queued_prompt" not in st.session_state:
    # Text waiting to be sent because a starter card or "Surprise me" was clicked.
    st.session_state.queued_prompt = None


def queue_prompt(text: str) -> None:
    """Called when a card or button is clicked: send this text as a message."""
    st.session_state.queued_prompt = text


# ---------------------------------------------------------------------------
# 5. Sidebar: settings and buttons
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## 🎛️ Control panel")
    personality = st.selectbox(
        "Choose your AI buddy",
        list(PERSONALITIES),
        format_func=lambda key: f"{PERSONALITIES[key]['avatar']}  {PERSONALITIES[key]['name']} ({key})",
    )
    model_label = st.selectbox("AI brain", list(MODELS))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ New chat", width="stretch"):
            st.session_state.messages = []
            st.rerun()
    with col2:
        st.button(
            "🎲 Surprise me",
            width="stretch",
            on_click=queue_prompt,
            args=(random.choice(SURPRISE_PROMPTS),),
        )

    count = len(st.session_state.messages)
    st.markdown(f"💬 **{count}** message{'s' if count != 1 else ''} in this chat")

    st.divider()
    st.caption("📎 Tip: click the **+** in the message box to attach an image or PDF.")
    st.caption("Powered by Google Gemini (free plan). Don't share passwords or private information.")

buddy = PERSONALITIES[personality]

# Pop up a little notification when the user switches buddy.
if st.session_state.get("last_personality") not in (None, personality):
    st.toast(f"{buddy['avatar']} {buddy['name']} joined the chat!")
st.session_state.last_personality = personality


# ---------------------------------------------------------------------------
# 6. Helper functions
# ---------------------------------------------------------------------------

def to_gemini_contents(messages: list[dict]) -> list[types.Content]:
    """Turn our message list into the format Gemini expects.

    Our app says "assistant"; Gemini calls the same thing "model".
    """
    contents = []
    for msg in messages[-MAX_HISTORY_MESSAGES:]:
        parts = [
            types.Part.from_bytes(data=f["data"], mime_type=f["mime"])
            for f in msg.get("files", [])
        ]
        if msg["content"]:
            parts.append(types.Part.from_text(text=msg["content"]))
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=parts))
    return contents


def stream_reply(model: str, system_instruction: str, messages: list[dict]):
    """Ask Gemini for an answer and hand it back piece by piece (streaming)."""
    response = client.models.generate_content_stream(
        model=model,
        contents=to_gemini_contents(messages),
        config=types.GenerateContentConfig(system_instruction=system_instruction),
    )
    for chunk in response:
        if chunk.text:
            yield chunk.text


def friendly_error(error: Exception) -> str:
    """Turn a technical error into a message a normal person understands."""
    if isinstance(error, errors.ClientError):
        if error.code == 429:
            return ("⏳ The free plan's limit was reached. Please wait a minute "
                    "and try again (or come back tomorrow if the daily limit is used up).")
        if error.code in (401, 403) or "API key not valid" in str(error):
            return "🔑 The API key isn't working. Please check that it was copied correctly."
        if error.code == 400:
            return ("😕 Gemini couldn't process that message. If you attached a "
                    "file, try a smaller or different one.")
        return f"😕 Something went wrong with the request (error {error.code}). Please try again."
    if isinstance(error, errors.ServerError):
        return "🔧 Google's AI is busy or having problems right now. Please try again in a moment."
    return "😕 Something unexpected went wrong. Please try again."


def show_files(files: list[dict]) -> None:
    """Show attached files inside a chat bubble."""
    for f in files:
        if f["mime"].startswith("image/"):
            st.image(f["data"], width=250)
        else:
            st.markdown(f"📄 *{f['name']}*")


def show_message(msg: dict, index: int) -> None:
    """Draw one chat bubble.

    The container's key (msg-user-3, msg-assistant-4, ...) gives the bubble a
    CSS class, which is how the styling above knows which colour to use.
    """
    with st.container(key=f"msg-{msg['role']}-{index}"):
        with st.chat_message(msg["role"], avatar=msg.get("avatar")):
            show_files(msg.get("files", []))
            if msg["content"]:
                st.markdown(msg["content"])


# ---------------------------------------------------------------------------
# 7. The main screen
# ---------------------------------------------------------------------------

st.markdown('<div class="fun-logo">🤖</div>', unsafe_allow_html=True)
st.markdown(f'<div class="fun-title">{APP_TITLE}</div>', unsafe_allow_html=True)
st.markdown('<p class="fun-subtitle">Pick a buddy, ask anything, and have fun ✨</p>',
            unsafe_allow_html=True)

# The message box at the bottom of the page. (Streamlit always pins it to
# the bottom, even though we create it up here. We read it early so we know
# whether a message was just sent before drawing the welcome card.)
user_input = st.chat_input(
    f"Message {buddy['name']}...",
    accept_file="multiple",
    file_type=ALLOWED_FILE_TYPES,
    max_upload_size=MAX_FILE_MB,
    max_chars=8000,
    # Lock the box while the AI is answering, so a second message can't
    # interrupt (and lose) the answer that is still being written.
    submit_mode="disable",
)
something_sent = bool(user_input) or bool(st.session_state.queued_prompt)

# Empty chat: show the welcome card and clickable starter ideas.
if not st.session_state.messages and not something_sent:
    st.markdown(
        f"""
        <div class="hero-card" style="border-top: 6px solid {buddy['color']};">
            <div class="hero-avatar">{buddy['avatar']}</div>
            <p class="hero-name" style="color: {buddy['color']};">Hi, I'm {buddy['name']}!</p>
            <p class="hero-tagline">{buddy['tagline']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**Not sure what to ask? Try one of these:** 👇")
    cols = st.columns(2)
    for i, starter in enumerate(buddy["starters"]):
        with cols[i % 2]:
            st.button(starter, key=f"starter-{i}", width="stretch",
                      on_click=queue_prompt, args=(starter,))

# Draw every message so far (needed because the page re-runs from the top).
for i, msg in enumerate(st.session_state.messages):
    show_message(msg, i)

# Work out what (if anything) the user just sent: typed text, or a clicked card.
text, files = None, []
if user_input:
    # user_input has .text (what they typed) and .files (what they attached).
    text = (user_input.text or "").strip()
    files = [{"name": f.name, "mime": f.type, "data": f.getvalue()} for f in user_input.files]
    if not text and files:
        text = "Please describe or summarise the attached file."
elif st.session_state.queued_prompt:
    text = st.session_state.queued_prompt
    st.session_state.queued_prompt = None

if text:
    # 1) Save and show the user's message.
    user_msg = {"role": "user", "content": text, "files": files, "avatar": USER_AVATAR}
    st.session_state.messages.append(user_msg)
    show_message(user_msg, len(st.session_state.messages) - 1)

    # 2) Ask Gemini and show the answer as it streams in.
    index = len(st.session_state.messages)
    with st.container(key=f"msg-assistant-{index}"):
        with st.chat_message("assistant", avatar=buddy["avatar"]):
            try:
                pieces = stream_reply(MODELS[model_label], buddy["prompt"], st.session_state.messages)
                # The AI thinks for a few seconds before the first word
                # arrives, so show a spinner until then.
                with st.spinner(f"{buddy['name']} is thinking..."):
                    first_piece = next(pieces, "")
                reply = st.write_stream(itertools.chain([first_piece], pieces))
            except Exception as error:  # show a friendly message instead of crashing
                st.error(friendly_error(error))
                # Remove the unanswered question so the history stays clean.
                st.session_state.messages.pop()
                st.stop()

    # 3) Save the answer so the AI "remembers" it next time.
    if isinstance(reply, list):  # st.write_stream can return a list of pieces
        reply = "".join(str(piece) for piece in reply)
    st.session_state.messages.append(
        {"role": "assistant", "content": reply, "files": [], "avatar": buddy["avatar"]}
    )
    # Re-run once so the welcome card disappears and the counter updates.
    st.rerun()
