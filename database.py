
import os
from pathlib import Path
from pymongo import MongoClient
from dotenv import load_dotenv

# Load .env from this file's directory
load_dotenv(Path(__file__).with_name(".env"))

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")

# Connect to MongoDB Atlas
client = MongoClient(
    DATABASE_URL,
    serverSelectionTimeoutMS=5000
)

# Select database and collection
db = client["gemini_chatbot"]
chat_collection = db["chat_messages"]

# Test connection
try:
    client.admin.command("ping")
    print("MongoDB Atlas connected successfully!")
except Exception as e:
    print("MongoDB connection failed:", e)
    raise
