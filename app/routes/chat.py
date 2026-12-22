from fastapi import APIRouter
from pydantic import BaseModel
from app.ai.rules import analyze_symptoms

router = APIRouter(prefix="/chat")

# mémoire temporaire
messages = []

class Message(BaseModel):
    sender: str
    content: str

@router.post("/")
def send_message(msg: Message):
    messages.append(msg)

    if msg.sender == "patient":
        ai_response = analyze_symptoms(msg.content)
        messages.append({
            "sender": "IA Médicale",
            "content": ai_response
        })

    return {"messages": messages}
