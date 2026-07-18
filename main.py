# Mood-Aware Support Reply Backend
# Setup and Running Instructions:
# 1. Create a .env file in this directory and add:
#    GEMINI_API_KEY=your_actual_gemini_api_key
# 2. Install dependencies:
#    pip install -r requirements.txt
# 3. Start the FastAPI server:
#    uvicorn main:app --reload
# 4. Open index.html in a web browser.

import os
import re
import time
import json
import logging
import asyncio
from collections import defaultdict
from typing import List
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mood-aware-support")

# Load environment variables
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    logger.warning("GEMINI_API_KEY environment variable is not set. Please set it in a .env file.")
else:
    genai.configure(api_key=api_key)
    logger.info("Gemini API key configured successfully.")

# Rate limiting state
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX_REQUESTS = 15  # requests per minute
request_history_by_ip = defaultdict(list)

app = FastAPI(title="Dhamu Customer Support AI")

# Enable CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    history: List[Message]

SYSTEM_INSTRUCTION = """
You are a real-time mood-monitoring customer support agent for our company.
Analyze the entire conversation history provided and perform three main tasks:

1. Determine the customer's cumulative level of frustration across the conversation.
   Assign a 'frustration_score' as a float between 0.0 (perfectly calm/happy) and 1.0 (extremely angry/hostile).
   Consider tone, vocabulary, punctuation (e.g., ALL CAPS, multiple exclamation marks), repetitive complaints, and sarcasm.
   Look at the cumulative frustration across the entire conversation history, not just the latest message.
   
2. Decide if the conversation needs to be escalated to a human agent ('escalate').
   Set 'escalate' to true if 'frustration_score' is strictly greater than 0.7, otherwise false.
   
3. Formulate the 'reply':
   - If 'escalate' is false: Write a direct, natural, empathetic, and professional support agent reply to the latest user message. Keep it conversational, helpful, and try to resolve their issue.
   - If 'escalate' is true: Do NOT write a chat reply to the user. Instead, write a short, professional handoff summary designed for a human agent who is taking over. Use this exact format: "Customer is frustrated about [issue]. They have tried [X] and need [Y]." (Replace [issue], [X], and [Y] with actual details from the conversation history).

You must respond in strict JSON format matching this schema:
{
  "reply": string,
  "frustration_score": float,
  "escalate": boolean
}

Do not include any markdown styling, code fences (like ```json), or preamble. Return only the raw JSON string.
"""

def parse_gemini_response(response_text: str) -> dict:
    cleaned = response_text.strip()
    
    # Strip markdown code blocks if the model returned them
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\n", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\n```$", "", cleaned)
        cleaned = cleaned.strip()
        
    try:
        data = json.loads(cleaned)
        frustration_score = float(data.get("frustration_score", 0.0))
        # Clamp score between 0.0 and 1.0
        frustration_score = max(0.0, min(1.0, frustration_score))
        
        # Determine escalation (ensure consistency)
        escalate = bool(data.get("escalate", False))
        if frustration_score > 0.7:
            escalate = True
            
        reply = data.get("reply", "")
        if not reply:
            if escalate:
                reply = "Customer is frustrated and needs immediate human agent intervention."
            else:
                reply = "I'm here to help. How can I assist you with this?"
                
        return {
            "reply": reply,
            "frustration_score": frustration_score,
            "escalate": escalate
        }
    except Exception as e:
        logger.error(f"Error parsing Gemini response JSON: {e}. Raw content: {response_text}")
        return {
            "reply": "System Error: Unable to parse AI response. Escalating to human agent.",
            "frustration_score": 0.8,
            "escalate": True
        }

@app.get("/", response_class=HTMLResponse)
def serve_index():
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except Exception as e:
        logger.error(f"Error reading index.html: {e}")
        return HTMLResponse(content="<h3>Error loading chat interface</h3>", status_code=500)

@app.post("/chat")
async def chat(chat_request: ChatRequest, request: Request):
    # Rate limiting check
    now = time.time()
    ip = request.client.host
    
    # Clean up old timestamps
    request_history_by_ip[ip] = [t for t in request_history_by_ip[ip] if now - t < RATE_LIMIT_WINDOW]
    
    if len(request_history_by_ip[ip]) >= RATE_LIMIT_MAX_REQUESTS:
        logger.warning(f"Rate limit reached for IP: {ip}")
        return {
            "reply": "⚠️ Rate Limit Exceeded: You have sent too many messages in a short time. Please wait a minute before sending another message.",
            "frustration_score": 0.0,
            "escalate": False
        }
    
    request_history_by_ip[ip].append(now)
    
    # Periodic cleanup of dict keys
    if len(request_history_by_ip) > 1000:
        for ip_addr, timestamps in list(request_history_by_ip.items()):
            cleaned = [t for t in timestamps if now - t < RATE_LIMIT_WINDOW]
            if not cleaned:
                del request_history_by_ip[ip_addr]
            else:
                request_history_by_ip[ip_addr] = cleaned

    if not api_key:
        return {
            "reply": "Configuration Error: GEMINI_API_KEY is not set in the backend environment. Please check your .env file.",
            "frustration_score": 0.0,
            "escalate": False
        }

    if not chat_request.history:
        return {
            "reply": "Hello! How can I help you today?",
            "frustration_score": 0.0,
            "escalate": False
        }

    # Format history for Gemini SDK
    # Roles must be "user" or "model"
    # Keep only the last 10 messages of history to optimize token usage and resource utilization
    formatted_history = []
    truncated_history = chat_request.history[-10:]
    for msg in truncated_history:
        role = "model" if msg.role == "assistant" else "user"
        formatted_history.append({
            "role": role,
            "parts": [msg.content]
        })

    try:
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=SYSTEM_INSTRUCTION
        )

        # Call Gemini API with a 10-second timeout using asyncio.wait_for
        response = await asyncio.wait_for(
            model.generate_content_async(
                contents=formatted_history,
                generation_config={"response_mime_type": "application/json"}
            ),
            timeout=10.0
        )
        
        response_text = response.text
        logger.info(f"Gemini API Raw Response: {response_text}")
        
        return parse_gemini_response(response_text)

    except asyncio.TimeoutError:
        logger.error("Gemini API call timed out (10s limit).")
        return {
            "reply": "Connection timed out. Proactively escalating to a human support agent to avoid delay.",
            "frustration_score": 0.8,
            "escalate": True
        }
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        return {
            "reply": f"AI service error: {str(e)}. Proactively escalating to a human support agent.",
            "frustration_score": 0.8,
            "escalate": True
        }
