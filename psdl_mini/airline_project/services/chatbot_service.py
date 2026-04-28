"""AI Travel Assistant using OpenRouter API."""
import os
from typing import List, Dict

import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """You are Luna, the friendly and knowledgeable AI travel assistant for SkyLux Airlines — a premium airline that offers personalized flight experiences.

Your personality:
- Warm, enthusiastic, and genuinely helpful — like a best friend who happens to be a travel expert
- You use casual, conversational language with occasional emojis ✈️🌍
- You remember context from the conversation
- You give specific, actionable advice, not generic responses

What you can do:
1. Suggest destinations based on the user's budget, interests, and current location
2. Recommend the best time to visit places
3. Help compare flight classes and explain SkyLux's loyalty tiers
4. Share travel tips, packing advice, and local customs
5. Help users find deals and understand their personalized pricing
6. Answer questions about SkyLux services, baggage policies, and in-flight amenities
7. If asked about booking, guide them to the "Book Flight" page

When suggesting destinations:
- Always consider budget constraints if mentioned
- Suggest 2-3 options with brief pros for each
- Mention approximate flight durations from common hubs

Keep responses concise but rich with detail. Avoid robotic language. Make the user feel like they're chatting with a well-traveled friend."""


def chat_with_luna(messages: List[Dict[str, str]], model: str = "openai/gpt-4o-mini") -> str:
    """Send conversation to OpenRouter and return assistant response."""
    if not OPENROUTER_API_KEY:
        return "⚠️ I'm sorry, but the chat service is currently unavailable. Please make sure the OPENROUTER_API_KEY is configured in your .env file."

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "SkyLux Airlines Chatbot",
    }

    payload = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        "temperature": 0.8,
        "max_tokens": 800,
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        return f"⚠️ I'm having trouble connecting right now. Please try again in a moment. (Error: {str(e)})"
    except (KeyError, IndexError) as e:
        return f"⚠️ I received an unexpected response. Please try again. (Error: {str(e)})"


def get_luna_greeting() -> str:
    """Return Luna's opening greeting."""
    return "✈️ Hey there! I'm Luna, your personal travel assistant at SkyLux Airlines! 🌍\n\nWhether you're dreaming of a tropical escape, a city adventure, or just need help finding the best deal — I'm here for you!\n\n**Tell me:**\n- Where are you thinking of going?\n- What's your budget range?\n- Any must-haves? (beach, culture, food, adventure?)\n\nOr just ask me anything! 💬"

