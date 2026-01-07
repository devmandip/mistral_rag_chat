import aiohttp
import json
from typing import AsyncGenerator, List, Dict, Any
from ..config import settings


class LLMService:
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model_name = settings.model_name

    async def stream_chat(
        self,
        message: str,
        context: str = "",
        conversation_history: List[Dict[str, str]] = None
    ) -> AsyncGenerator[str, None]:
        """
        Stream chat response from Ollama
        """
        # Build conversation context
        messages = []

        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-10:]:  # Keep last 10 messages
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })

        # Add context if available
        system_prompt = "You are a helpful AI assistant."
        if context:
            system_prompt += f"\n\nUse the following context to help answer the user's question:\n{context}"

        messages.insert(0, {"role": "system", "content": system_prompt})

        # Add current message
        messages.append({"role": "user", "content": message})

        # Prepare request payload
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": True
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status != 200:
                        yield f"Error: {response.status}"
                        return

                    async for line in response.content:
                        line = line.decode('utf-8').strip()
                        if line:
                            try:
                                data = json.loads(line)
                                if 'message' in data and 'content' in data['message']:
                                    yield data['message']['content']
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            yield f"Error: {str(e)}"

    async def chat(
        self,
        message: str,
        context: str = "",
        conversation_history: List[Dict[str, str]] = None
    ) -> str:
        """
        Non-streaming chat response
        """
        response = ""
        async for chunk in self.stream_chat(message, context, conversation_history):
            response += chunk
        return response
