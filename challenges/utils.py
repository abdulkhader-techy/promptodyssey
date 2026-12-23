import json
import requests
from django.conf import settings


HF_CHAT_ENDPOINT = "https://router.huggingface.co/v1/chat/completions"
HF_EVAL_MODEL = "meta-llama/Llama-3.1-8B-Instruct"


def evaluate_prompt_llm(prompt_text, challenge):
    """
    Calls Hugging Face chat model to evaluate a user's prompt.
    Returns RAW text (expected to be JSON).
    """

    system_prompt = f"""
You are an AI mentor and evaluator inside a gamified learning platform called "Prompt Odyssey".

Platform Purpose:
Prompt Odyssey teaches users how to write high-quality prompts for AI systems.

Rules:
- Do NOT solve the challenge.
- Do NOT rewrite the user's prompt.
- Do NOT reveal ideal prompts.
- Always be encouraging and educational.
- Output STRICT JSON only.
- No explanations outside JSON.

Also list:

2–3 strengths

2–3 improvement suggestions

Challenge Information:
Title: {challenge.title}
Difficulty: {challenge.difficulty}
Scenario: {challenge.scenario}
Goal: {challenge.goal}
Constraints: {challenge.constraints}

Evaluation Criteria (0–10 each):
1. Clarity
2. Context
3. Structure
4. Constraint Handling
5. Goal Alignment
6. Score is out of 50

Required JSON format:
{{
  "total_score": number,
  "criteria_scores": {{
    "clarity": number,
    "context": number,
    "structure": number,
    "constraints": number,
    "goal_alignment": number
  }},
  "strengths": [string],
  "improvements": [string],
  "final_feedback": string
}}
"""

    payload = {
        "model": HF_EVAL_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt_text}
        ],
        "temperature": 0.3,
        "max_tokens": 450
    }

    headers = {
        "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
        "Content-Type": "application/json"
    }

    response = requests.post(
        HF_CHAT_ENDPOINT,
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    return response.json()["choices"][0]["message"]["content"]


def parse_evaluation_json(raw_text):
    """
    Safely parses and validates AI evaluation JSON.
    Falls back gracefully if AI response is malformed.
    """

    try:
        data = json.loads(raw_text)

        # Required top-level keys
        required_keys = {
            "total_score",
            "criteria_scores",
            "strengths",
            "improvements",
            "final_feedback"
        }

        if not required_keys.issubset(data.keys()):
            raise ValueError("Missing required keys")

        # Validate criteria scores
        criteria = data["criteria_scores"]
        for key in ["clarity", "context", "structure", "constraints", "goal_alignment"]:
            if key not in criteria or not isinstance(criteria[key], int):
                raise ValueError("Invalid criteria scores")

        return data

    except Exception:
        # 🔒 Safe fallback (never breaks your app)
        return {
            "total_score": 0,
            "criteria_scores": {
                "clarity": 0,
                "context": 0,
                "structure": 0,
                "constraints": 0,
                "goal_alignment": 0
            },
            "strengths": [
                "The system could not reliably evaluate this submission."
            ],
            "improvements": [
                "Please try submitting again."
            ],
            "final_feedback": (
                "AI evaluation failed safely. "
                "Your submission was saved, but scoring could not be completed."
            )
        }

from django.utils.timezone import now

def refresh_daily_challenges():
    """
    Checks if the current 'daily' challenge is from a previous date.
    If so, unmarks it.
    """
    from .models import Challenge # Import here to avoid circular dependency
    active_daily = Challenge.objects.filter(is_today=True).first()
    
    if active_daily:
        # If daily_date is not set (legacy) or is not today, it's expired.
        # We use strict equality to today().
        if not active_daily.daily_date or active_daily.daily_date != now().date():
            active_daily.is_today = False
            active_daily.save(update_fields=["is_today"])
            return True # Indicates a reset happened
            
    return False


