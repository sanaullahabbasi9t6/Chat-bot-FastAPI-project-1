

from datetime import datetime, timezone

def create_chat_message(conversation_id, role, message):
    return {
        "conversation_id": conversation_id,
        "role": role,
        "message": message,
        "created_at": datetime.now(timezone.utc)
    }