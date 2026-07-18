# Mood-Aware Support Reply & real-time Escalation Demo

This project is a 2-part application (FastAPI backend + Vanilla JS frontend) designed for customer support live demonstrations. It uses Gemini 2.5 Flash to automatically detect user frustration in real-time, animate a mood indicator meter, and proactively hand off the conversation to a human agent with a concise system-generated summary before the customer needs to ask.

---

## Features
- **Real-Time Frustration Tracker**: Scores cumulative conversation history (0.0 to 1.0) and updates the UI's progress bar (Calm 🟢 -> Tense 🟡 -> Frustrated 🔴) with smooth animations.
- **Proactive Escalation Handshake**: When the score crosses `0.7`, the backend returns `escalate: true`. The frontend immediately disables chat inputs, displays a prominent escalation banner, and renders a structured handoff summary for human review.
- **Fail-Safe Live Demo Protection**: Includes a hard 10-second request timeout. If the AI call fails or hangs, it seamlessly auto-escalates with a fallback summary to prevent dead air on stage.
- **Reset Utility**: A "Reset Demo" button allows restarting the demo arc repeatedly without having to refresh the page or reboot the uvicorn server.

---

## Setup & Running the Project

### 1. Backend Setup
Make sure you have Python 3.9+ installed.

1. **Clone or navigate** to the project directory:
   ```bash
   cd c:/Users/karup/projects/Beyond-AI
   ```
2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```
3. **Activate the virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     source venv/bin/activate
     ```
4. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### 2. Configure the Gemini API Key
You can set up your Gemini API key in two ways:

#### Option A: Using a `.env` file (Recommended)
1. Copy `.env.example` to a new file named `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and replace `YOUR_GEMINI_API_KEY_HERE` with your actual API key from [Google AI Studio](https://aistudio.google.com/).

#### Option B: Export as Environment Variable
- **Windows (PowerShell)**:
  ```powershell
  $env:GEMINI_API_KEY="your_actual_api_key"
  ```
- **macOS / Linux**:
  ```bash
  export GEMINI_API_KEY="your_actual_api_key"
  ```

### 3. Run the Backend
Start the FastAPI server using Uvicorn:
```bash
uvicorn main:app --reload
```
The server will start on `http://localhost:8000`. You can test that it is running by visiting the health check in your browser: `http://localhost:8000/` which should return `{"status": "ok"}`.

### 4. Run the Frontend
Since the frontend is built in a single vanilla HTML/JS/CSS file, there are no build steps:
1. Double-click or open `index.html` directly in your web browser (Chrome, Edge, Safari, Firefox).
2. Alternatively, if you have VS Code, you can use the **Live Server** extension, or run a quick python server in the root directory: `python -m http.server 8080` and open `http://localhost:8080`.

---

## Running the Demo Arc
Refer to the instructions in [demo_script.md](file:///c:/Users/karup/projects/Beyond-AI/demo_script.md) for the exact conversation messages to copy/paste to showcase the full range of the frustration detection and human handoff transition on stage.
