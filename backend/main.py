
# ============================================================
# SMART WEDDING PLANNING ASSISTANT
# FASTAPI APPLICATION
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.chatbot.chatbot_service import process_chat_message


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

app = FastAPI(
    title="Smart Wedding Planning Assistant",
    description="AI-ready chatbot for all wedding planning modules",
    version="1.0.0"
)


# ============================================================
# CORS CONFIGURATION
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ============================================================
# CHAT REQUEST MODEL
# ============================================================

class ChatRequest(BaseModel):

    message: str


# ============================================================
# ROOT ENDPOINT
# ============================================================

@app.get("/")
def home():

    return {
        "success": True,
        "message": "Smart Wedding Planning Assistant API is running",
        "modules": [
            "Wedding Profile",
            "Venue and Vendor Management",
            "Budget and Expense Management",
            "Guest and Invitation Management",
            "Event and Task Management"
        ]
    }


# ============================================================
# CHATBOT ENDPOINT
# ============================================================

@app.post("/chat")
def chat(request: ChatRequest):

    response = process_chat_message(request.message)

    return response


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health_check():

    return {
        "success": True,
        "status": "running",
        "service": "Wedding Planning Chatbot"
    }
