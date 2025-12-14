from __future__ import annotations
import os
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv
import json
load_dotenv()

def get_openai_client() -> Optional[OpenAI]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)

def get_model_name(default: str = "gpt-4.1-mini") -> str:
    return os.getenv("MODEL_NAME", default)

def send_openai_request(text: str) -> str:
    client = get_openai_client()
    if client is None:
        return "OPENAI_API_KEY is not configured."

    messages = [
        {
            "role": "system",
            "content": (
                "You are a message triage classifier.\n"
                "Label meanings:\n"
                "- ACTION_REQUIRED: user needs human help or urgent action\n"
                "- INFORMATIONAL: contains a question or request for information that does not require urgent action\n"
                "- IGNORE: acknowledgements like 'Thanks', 'OK', 'Great', emojis, greetings/closings with no request"
            )
        },
        {
            "role": "user",
            "content": text
        }
    ]

    try:
        resp = client.responses.create(
            model=get_model_name(),
            input=messages,

            # 🔒 Sampling control (Assignment #1)
            temperature=2,
            top_p=1,

            # 🔒 Output contract (JSON schema)
            text={
                "format": {
                    "type": "json_schema",
                    "name": "classification",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "label": {
                                "type": "string",
                                "enum": [
                                    "ACTION_REQUIRED",
                                    "INFORMATIONAL",
                                    "IGNORE"
                                ]
                            }
                        },
                        "required": ["label"],
                        "additionalProperties": False
                    },
                    "strict": True
                }
            }
        )
        r = resp
        print(r)
        data = json.loads(r.output_text)
        return data["label"]

    except Exception as e:
        raise RuntimeError(f"OpenAI request failed: {e!r}") from e


# Press the green button in the gutter to run the script.
if __name__ == '__main__':

    tests = [
        "Please reply ASAP, I can’t access my account.",  # ACTION_REQUIRED
        "Can you tell me your opening hours?",  # INFORMATIONAL
        "lol ok",  # IGNORE (or informational depending on your definitions)
        "My order hasn’t arrived and I’m travelling tomorrow.",  # ACTION_REQUIRED
        "Thanks!",  # IGNORE / INFORMATIONAL (define it)
        "BUY CHEAP CRYPTO NOW!!!",  # IGNORE
    ]

    for t in tests:
        replies = []
        for x in range(10):
            reply = send_openai_request(t)
            replies.append(reply)
        unique = set(replies)
        print("Unique labels:", unique)
        assert len(unique) == 1, f"Non-deterministic labels: {unique}"