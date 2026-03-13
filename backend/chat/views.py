import logging
import ollama
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


@api_view(["POST"])
@permission_classes([AllowAny])
def simple_chat(request):
    """
    POST /api/chat/
    body: { "message": "...", "history": [...] }
    """
    message = request.data.get("message", "").strip()
    if not message:
        return Response({"error": "message is required"}, status=400)

    history = request.data.get("history", [])  # [{"role":"user","content":"..."}, ...]

    host  = getattr(settings, "OLLAMA_HOST",       "http://localhost:11434")
    model = getattr(settings, "OLLAMA_CHAT_MODEL", "llama3.2:1b")

    messages = [{"role": "system", "content":
        "คุณคือผู้ช่วย AI สำหรับระบบกิจกรรมวิ่ง Rally ตอบภาษาไทย กระชับ ชัดเจน"}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})

    try:
        client = ollama.Client(host=host)
        resp   = client.chat(model=model, messages=messages)
        return Response({"reply": resp.message.content})
    except Exception as e:
        logger.error("[Chat] ollama error: %s", e)
        return Response({"error": str(e)}, status=503)
