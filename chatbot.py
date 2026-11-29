
import os
from dotenv import load_dotenv
from groq import Groq


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY missing from .env")


client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-20b"


def get_ai_response(user_message, history=None):
    """Normal AI response."""

    messages = [
        {
            "role": "system",
            "content": "You are Anatrix-AI, a friendly and helpful AI assistant."
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages
    )

    return response.choices[0].message.content


def get_ai_response_stream(
    user_message,
    history=None,
    model=None
):
    """Stream AI response progressively."""

    messages = [
        {
            "role": "system",
            "content": "You are Anatrix-AI, a friendly and helpful AI assistant."
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_message
    })

    stream = client.chat.completions.create(
        model=model or MODEL,
        messages=messages,
        stream=True
    )

    for chunk in stream:

        if not chunk.choices:
            continue

        content = chunk.choices[0].delta.content

        if content:
            yield content


def get_available_models():
    """Retrieve models available to this Groq API key."""

    try:
        models = client.models.list()

        model_ids = sorted(
            model.id for model in models.data
        )

        if MODEL not in model_ids:
            model_ids.insert(0, MODEL)

        return model_ids

    except Exception as error:
        print("Could not retrieve models:", error)
        return [MODEL]

