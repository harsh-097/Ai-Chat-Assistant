# Setup guide: your own AI chat assistant (100% free)

## First, the big idea (read this, it's important)

ChatGPT, Gemini and Claude each have two parts:

1. **The brain (the AI model).** This is a huge program trained on a big part of the
   internet. Training one costs **millions of dollars** and thousands of computers.
   No person builds this at home, not even big startups.
2. **The app.** This is the chat window you type into. It remembers the conversation,
   shows the answer as it's being written, lets you upload files, and so on.

Companies like Google **rent out their brain** through something called an **API**.
An API is a way for your code to send a message to Google's AI and get the answer back.

**So here's what we'll build:** the **app** part, our own ChatGPT-style website. It uses
**Google's Gemini brain** through its **free** API. This is exactly how real AI startups
work, and it costs you **₹0**.

| Part | Who provides it | Cost |
|---|---|---|
| The AI brain | Google Gemini API | Free (has a daily limit) |
| The chat website | **You** (written in Python with Streamlit) | Free |
| Putting it online | Streamlit Community Cloud | Free |
| Storing your code | GitHub | Free |

Work through this guide one step at a time. When you finish, tell Claude
**"setup done"** and Claude will build the app.

---

## Step 0: What you already have ✅

I checked your computer. You already have:

| Tool | What it is |
|---|---|
| Python 3.14 | The programming language we'll write the app in |
| Git | Saves versions of your code and uploads it to GitHub |

You don't need to install either of these again.

---

## Step 1: Open a terminal in the project folder

**What it is:** A *terminal* is a window where you type commands instead of clicking.
On Windows it's called **PowerShell**.

**Do this:**
1. Open the folder `F:\projects\AI data chatbot` in File Explorer.
2. Click the address bar at the top, type `powershell` and press **Enter**.
3. A window opens, and the line ends with `F:\projects\AI data chatbot>`.
   That means "I'm working inside this folder".

---

## Step 2: Create a virtual environment

**What it is:** A *virtual environment* (venv) is a private box of Python libraries for
**this project only**. Your UPI project already has one (the `.venv` folder you saw there).

**Why we need it:** Different projects need different libraries. The box keeps them
from mixing up and breaking each other.

**Do this:** type these commands one at a time and press Enter after each one:

```powershell
python -m venv .venv
```
This **creates** the box: a new folder called `.venv`.

```powershell
.\.venv\Scripts\Activate.ps1
```
This **opens** the box. Now `(.venv)` appears at the start of the line.
**You must do this every time you open a new terminal for this project.**

> ⚠️ If you see a red error saying *"running scripts is disabled on this system"*,
> run this command once, type `Y` and press Enter, then try the activate command again:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```
> This lets PowerShell run script files that you created yourself on your own computer.

---

## Step 3: Install the Python libraries

**What it is:** A *library* (or *package*) is code someone else wrote that you can reuse.
`pip` is Python's "app store" for libraries.

| Library | What it does in our app |
|---|---|
| `streamlit` | Builds the chat website using only Python. No HTML needed |
| `google-genai` | Google's official library for talking to the Gemini AI |
| `pypdf` | Reads PDF files, so you can upload a PDF and ask questions about it |

**Do this:** make sure `(.venv)` is showing, then run:

```powershell
python -m pip install --upgrade pip
```
```powershell
python -m pip install streamlit google-genai pypdf
```
(`python -m pip` means "use the pip that belongs to this Python". It works even when
the plain `pip` command can't be found.)

This takes 1–2 minutes and lots of text scrolls past. That's normal.
It's finished when you see `Successfully installed ...`.

**Check it worked:**
```powershell
python -m streamlit hello
```
(On your PC, Windows **Smart App Control** blocks the small `streamlit.exe` launcher file,
so we always start Streamlit through Python with `python -m streamlit ...`.)

A demo website opens in your browser. 🎉 That means Streamlit works.
Go back to the terminal and press **Ctrl + C** to stop it.

> If any install fails with red errors, copy the **last 10 lines** of the error and
> show them to Claude.

---

## Step 4: Get your free Gemini API key

**What it is:** An **API key** is like a password that lets *your* code talk to Google's
AI. Google uses it to know whose app is asking, and to apply your free daily limit.
Anyone who has your key can use up that limit, so **keep it secret**.

**Do this:**
1. Go to <https://aistudio.google.com> and sign in with your Google (Gmail) account.
2. Click **Get API key**, then **Create API key**.
3. Copy the key. It's a long string of letters and numbers.

No credit card is needed. On the free plan, Google may use what you send to improve
their products, so **don't type passwords or private personal information into your bot**.

---

## Step 5: Put your key in a secrets file

**What it is:** Streamlit reads secret values from a special file,
`.streamlit/secrets.toml`. Our code reads the key from this file, so the key is
**never written into the code itself**.

**Why it matters:** Later we upload the code to GitHub, where it's **public**. We'll tell
Git to **ignore** this file so your key is never uploaded. On the live website, you'll
paste the key into Streamlit Cloud's secret settings instead.

**Do this:**
1. In the project folder, create a new folder named `.streamlit` (the dot at the start matters).
2. Inside it, create a file named `secrets.toml`. In Notepad, choose
   *Save as type: All files* so it doesn't become `secrets.toml.txt`.
3. Paste this line into the file and replace the placeholder with your real key:

```toml
GEMINI_API_KEY = "paste-your-key-here"
```

4. Save the file.

> 🔒 **Never paste your API key into the chat with Claude.** Claude doesn't need to
> see it, because the code reads it straight from this file.

---

## Step 6: Make the accounts for putting it online

- **GitHub:** if you don't already have an account, sign up at <https://github.com>.
- **Streamlit Community Cloud:** sign up at <https://share.streamlit.io> with
  **Continue with GitHub**. We'll use it at the very end.

---

## Step 7: Tell Claude you're done

- [ ] `.venv` created and the libraries installed (`streamlit hello` worked)
- [ ] Gemini API key saved in `.streamlit/secrets.toml`
- [ ] GitHub and Streamlit Cloud accounts created

…then type **"setup done"** in the chat. Claude will build the app, test it, and help
you put it online with a public link. After that, Claude will teach you how every
part works.
