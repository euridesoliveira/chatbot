import os
import uuid
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

app = FastAPI(title="Chatbot IA API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB
MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME")
client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]
messages_collection = db["chat_messages"]
sessions_collection = db["chat_sessions"]

# LLM Key
EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY")

# System message for the chatbot
SYSTEM_MESSAGE = """Você é um assistente virtual inteligente e amigável. 
Responda de forma clara, concisa e útil. 
Seja educado e prestativo em todas as interações.
Responda em português brasileiro."""

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str

class Message(BaseModel):
    role: str
    content: str
    timestamp: str

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        # Generate or use existing session ID
        session_id = request.session_id or str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Store user message
        await messages_collection.insert_one({
            "session_id": session_id,
            "role": "user",
            "content": request.message,
            "timestamp": timestamp
        })
        
        # Get chat history for context
        history = await messages_collection.find(
            {"session_id": session_id},
            {"_id": 0}
        ).sort("timestamp", 1).to_list(length=20)
        
        # Initialize LLM Chat
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message=SYSTEM_MESSAGE
        ).with_model("openai", "gpt-4o-mini")
        
        # Build context from history
        context_messages = []
        for msg in history[:-1]:  # Exclude current message
            context_messages.append(f"{msg['role']}: {msg['content']}")
        
        # Create message with context
        full_message = request.message
        if context_messages:
            context = "\n".join(context_messages[-10:])  # Last 10 messages for context
            full_message = f"Contexto da conversa:\n{context}\n\nUsuário: {request.message}"
        
        user_message = UserMessage(text=full_message)
        
        # Get AI response
        response_text = await chat.send_message(user_message)
        response_timestamp = datetime.now(timezone.utc).isoformat()
        
        # Store bot response
        await messages_collection.insert_one({
            "session_id": session_id,
            "role": "assistant",
            "content": response_text,
            "timestamp": response_timestamp
        })
        
        # Update session
        await sessions_collection.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "last_activity": response_timestamp,
                    "message_count": len(history) + 1
                },
                "$setOnInsert": {
                    "created_at": timestamp
                }
            },
            upsert=True
        )
        
        return ChatResponse(
            response=response_text,
            session_id=session_id,
            timestamp=response_timestamp
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/history/{session_id}")
async def get_chat_history(session_id: str):
    try:
        messages = await messages_collection.find(
            {"session_id": session_id},
            {"_id": 0}
        ).sort("timestamp", 1).to_list(length=100)
        
        return {"session_id": session_id, "messages": messages}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/chat/history/{session_id}")
async def clear_chat_history(session_id: str):
    try:
        await messages_collection.delete_many({"session_id": session_id})
        await sessions_collection.delete_one({"session_id": session_id})
        return {"status": "cleared", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
