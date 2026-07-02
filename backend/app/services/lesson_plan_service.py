"""
Lesson plan generation service.

Supports two AI providers via AI_PROVIDER in .env:
  "anthropic"  →  claude-haiku-4-5
  "openai"     →  gpt-4o-mini

Both providers receive the same prompt and return the same JSON structure.
Falls back to a mock plan when no valid API key is set (useful for dev).
"""

import json
import re
from app.config import settings


# ── Prompt ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """
You are an expert primary school teacher and curriculum designer.
Your task is to generate complete, structured lesson plans.
Always respond with ONLY valid JSON — no markdown fences, no explanation.
""".strip()

USER_PROMPT_TEMPLATE = """
Generate a lesson plan for:
  Level:   {level}
  Subject: {subject}
  Topic:   {topic}

Return a single JSON object with this exact structure:
{{
  "objectives": ["objective 1", "objective 2", "objective 3"],
  "materials":  ["item 1", "item 2"],
  "duration":   "45 minutes",
  "sections": {{
    "introduction": {{
      "duration":      "10 min",
      "activities":    ["activity description"],
      "teacher_notes": "tips for the teacher"
    }},
    "main_activity": {{
      "duration":      "25 min",
      "activities":    ["activity 1", "activity 2"],
      "teacher_notes": "tips for the teacher"
    }},
    "assessment": {{
      "duration":      "10 min",
      "activities":    ["assessment activity"],
      "teacher_notes": "how to evaluate students"
    }}
  }},
  "homework": "homework description",
  "differentiation": {{
    "for_struggling": "support strategies",
    "for_advanced":   "extension activities"
  }}
}}
""".strip()


# ── Helpers ───────────────────────────────────────────────────────────────────

def _clean_json(raw: str) -> dict:
    """Strip accidental markdown fences and parse JSON."""
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


# ── Provider: Anthropic ───────────────────────────────────────────────────────

def _generate_anthropic(level: str, subject: str, topic: str) -> dict:
    import anthropic

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    message = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": USER_PROMPT_TEMPLATE.format(
                    level=level, subject=subject, topic=topic
                ),
            }
        ],
    )
    return _clean_json(message.content[0].text)


# ── Provider: OpenAI ──────────────────────────────────────────────────────────

def _generate_openai(level: str, subject: str, topic: str) -> dict:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=1500,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": USER_PROMPT_TEMPLATE.format(
                    level=level, subject=subject, topic=topic
                ),
            },
        ],
    )
    return _clean_json(response.choices[0].message.content)


# ── Mock (no API key configured) ─────────────────────────────────────────────

def _generate_mock(level: str, subject: str, topic: str) -> dict:
    """Returns a realistic plan without calling any API. Used in development."""
    return {
        "objectives": [
            f"Understand the key concepts of {topic}",
            f"Apply knowledge of {topic} through practical exercises",
            "Demonstrate understanding via formative assessment",
        ],
        "materials": [
            "Whiteboard and markers",
            "Student worksheets",
            "Textbook",
            "Colored pencils",
        ],
        "duration": "45 minutes",
        "sections": {
            "introduction": {
                "duration":      "10 min",
                "activities": [
                    f"Class discussion to activate prior knowledge about {topic}",
                    "Write the lesson objectives on the board",
                ],
                "teacher_notes": "Encourage all students to participate. Link to previous lessons.",
            },
            "main_activity": {
                "duration":      "25 min",
                "activities": [
                    f"Direct instruction: explain the core concepts of {topic} with examples",
                    "Guided practice: work through examples together as a class",
                    "Independent practice: students complete the worksheet",
                ],
                "teacher_notes": "Circulate and provide individual support.",
            },
            "assessment": {
                "duration":      "10 min",
                "activities": [
                    "Exit ticket: students write 3 things they learned today",
                    "Quick oral review of the main points",
                ],
                "teacher_notes": "Collect exit tickets to inform the next lesson.",
            },
        },
        "homework": f"Complete exercises 1–5 on {topic} from the textbook.",
        "differentiation": {
            "for_struggling": "Provide a simplified reference sheet and pair with a peer buddy.",
            "for_advanced":   f"Research an advanced application of {topic} and write a short summary.",
        },
    }


# ── Public entry point ────────────────────────────────────────────────────────

def generate_lesson_plan(level: str, subject: str, topic: str) -> dict:
    """
    Route to the correct AI provider based on settings.ai_provider.
    Falls back to mock when the API key is missing or is a placeholder.
    """
    provider = settings.ai_provider.lower()

    if provider == "anthropic":
        key = settings.anthropic_api_key
        if not key or key.startswith("your-"):
            return _generate_mock(level, subject, topic)
        return _generate_anthropic(level, subject, topic)

    if provider == "openai":
        key = settings.openai_api_key
        if not key or key.startswith("your-"):
            return _generate_mock(level, subject, topic)
        return _generate_openai(level, subject, topic)

    return _generate_mock(level, subject, topic)