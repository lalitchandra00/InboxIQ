
import json
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

_client = None


def _client_instance():

    global _client

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing from .env. Add it to enable the assistant."
        )

    if _client is None:
        _client = genai.Client(api_key=api_key)

    return _client


def _model_name():
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def _configs(system_instruction, temperature, max_output_tokens):

    base = {
        "system_instruction": system_instruction,
        "temperature": temperature,
    }

    if max_output_tokens:
        base["max_output_tokens"] = max_output_tokens

    configs = []

    try:
        configs.append(types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_budget=256),
            **base,
        ))
    except Exception:
        pass

    configs.append(types.GenerateContentConfig(**base))

    return configs


def generate_text(system_instruction, prompt, temperature=0.2, max_output_tokens=None):
    """Generate text with Gemini and return a stripped string."""

    client = _client_instance()
    model = _model_name()

    last_error = None

    for config in _configs(system_instruction, temperature, max_output_tokens):
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=config,
            )

            text = (response.text or "").strip()

            if text:
                return text

        except Exception as error:
            last_error = error

    raise RuntimeError(f"LLM request failed: {last_error}")


def parse_json(text):
    """Parse JSON from an LLM response, tolerating code fences and prose."""

    if not text:
        return None

    text = text.strip()

    try:
        return json.loads(text)
    except Exception:
        pass

    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE)
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except Exception:
        pass

    start = text.find("{")
    end = text.rfind("}")

    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except Exception:
            return None

    return None


def generate_json(system_instruction, prompt, temperature=0.1, max_output_tokens=None):
    """Generate a JSON object and return it parsed."""

    instruction = (
        system_instruction
        + "\n\nRespond with a single valid JSON object only. "
        + "Do not include markdown fences or any text outside the JSON."
    )

    text = generate_text(instruction, prompt, temperature, max_output_tokens)

    return parse_json(text)
