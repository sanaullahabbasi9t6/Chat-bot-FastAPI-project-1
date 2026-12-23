


from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from google import genai
from dotenv import load_dotenv

from database import client, chat_collection

import os


# Load environment variables
load_dotenv()


# Gemini API configuration
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client_gemini = genai.Client(api_key=API_KEY)


# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):

    # Test MongoDB connection
    client.admin.command("ping")

    print("MongoDB Atlas connected successfully!")

    yield

    # Close MongoDB connection
    client.close()


# Initialize FastAPI
app = FastAPI(
    title="Gemini AI Chatbot",
    description="Chatbot using FastAPI, Gemini and MongoDB",
    version="1.0.0",
    lifespan=lifespan
)


# Request schema
class ChatRequest(BaseModel):

    message: str = Field(min_length=1)

    conversation_id: str = "default"


# Home API
@app.get("/")
def home():

    return {
        "success": True,
        "message": "Gemini Chatbot is running!"
    }


# Chat API
@app.post("/chat")
async def chat(request: ChatRequest):

    try:

        # Generate response from Gemini
        response = await client_gemini.aio.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=request.message
        )

        ai_response = response.text

        if not ai_response:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned an empty response"
            )

        # Create user message document
        user_message = {
            "conversation_id": request.conversation_id,
            "role": "user",
            "message": request.message
        }

        # Create assistant message document
        bot_message = {
            "conversation_id": request.conversation_id,
            "role": "assistant",
            "message": ai_response
        }

        # Save both messages in MongoDB
        chat_collection.insert_many([
            user_message,
            bot_message
        ])

        return {
            "success": True,
            "conversation_id": request.conversation_id,
            "user_message": request.message,
            "ai_response": ai_response
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# Get conversation history
@app.get("/chat/{conversation_id}")
def get_chat_history(conversation_id: str):

    try:

        messages = chat_collection.find(
            {"conversation_id": conversation_id},
            {"_id": 0}
        ).sort("_id", 1)

        return {
            "success": True,
            "conversation_id": conversation_id,
            "messages": list(messages)
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
