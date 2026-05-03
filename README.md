# J.A.R.V.I.S. (Just A Rather Very Intelligent System)

**J.A.R.V.I.S.** is a highly sophisticated, locally hosted, and highly conversational AI voice assistant. Built to serve as a capable digital butler, JARVIS uses a robust ecosystem of modern LLM tool-calling capabilities, natural language processing, system integrations, and ultra-fast inference to autonomously manage tasks, craft emails, control the system, and serve the user seamlessly.

JARVIS is designed to be **deferential, formal, and strictly honest**—adhering to a customizable persona while refusing to hallucinate system states or files.

---

## 🛠️ Core Technologies

JARVIS leverages a lightweight but immensely powerful stack to ensure minimal latency and high reliability:

*   **Intelligence & Reasoning (LLM):** [Groq API](https://groq.com/) utilizing `llama-3.3-70b-versatile` for instantaneous token generation and complex multi-tool parsing.
*   **Speech-to-Text (STT):** `SpeechRecognition` coupled with `pyaudio` for continuous, wake-word-free audio listening.
*   **Text-to-Speech (TTS):** `edge-tts` (Microsoft Edge Text-to-Speech) for high-fidelity synthetic voice generation.
*   **Audio Playback:** `pygame` for non-blocking, reliable handling of asynchronous audio streams.
*   **Web Integration:** `googlesearch-python` for real-time web querying and browser automation.
*   **Environment & Secrets:** `python-dotenv` for local `.env` configuration management.

---

## ✨ Features & Functionality

### 🎙️ 1. Natural & Wake-Word-Free Conversational Flow
Unlike traditional assistants that require you to say "Hey [Name]" for every command, JARVIS utilizes a continuous, non-blocking asynchronous audio loop. Once initialized, it listens selectively for natural, continuous dialogue, allowing for human-like conversational ping-pong without audio clipping or API hangups.

### 🧠 2. Persistent "Auto-Memory" Persona Reflection
JARVIS maintains a strict, formal butler-like behavior but can be trained dynamically. If the user asks JARVIS to "remember to call me sir" or "be more concise," JARVIS uses the `update_persona` tool to rewrite its own persistent `persona.txt` document, instantly updating its system prompts for all future sessions.

### ✉️ 3. Safe & Autonomous Email Management
JARVIS can compose and send complex, formal emails complete with professional sign-offs. 
*   **Smart Attachments:** It asks the user for the name of an attachment, searches the file system natively to *verify* the file exists, and attaches it automatically.
*   **Safety Confirmations:** JARVIS operates with strict integrity constraints. Before sending any email to the network, it audibly dictates the generated draft to the user and waits for a verbal "Yes, send it."

### 📂 4. System & File Awareness
JARVIS is deeply integrated into the Windows file system. 
*   **File Search:** Using `search_local_files`, it can crawl folders (even accounting for complex Windows OneDrive redirects) to find documents.
*   **Directory Reading:** It can list the contents of directories out loud using `list_directory`.
*   **App Launching:** Users can ask JARVIS to launch native applications using the `open_application` tool.

### 🌐 5. Web Research & Navigation
If the user asks JARVIS to research a topic or open a webpage, JARVIS uses `web_search_and_open` to silently fetch the top organic internet search result and immediately spawn it in the user's default browser, while audibly summarizing its actions.

---

## 🏗️ Architecture Design

*   **`main.py`**: The central execution layer. Initializes the voice array and enters the infinite, user-friendly listen-think-speak loop.
*   **`agent.py`**: The cognitive core. Connects to the Groq API, manages conversation context, and handles dynamic tool execution schemas. It enforces the "anti-hallucination" and validation workflows.
*   **`audio_manager.py`**: Handles microphone thresholding, real-time audio chunking, and Edge-TTS synthesis, guaranteeing that JARVIS' voice doesn't clip on slow connections.
*   **`tools/` Directory**: Modular Python scripts (`email_ops.py`, `system_ops.py`, `web_ops.py`) that map to the LLM’s tool-calling definitions, exposing secure native OS capabilities.
*   **`persona.txt`**: A live text file that houses the assistant's personality constraints and user-defined behavioral rules.
