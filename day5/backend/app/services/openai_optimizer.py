import json
import re

from fastapi import HTTPException
from openai import NotFoundError, OpenAI, OpenAIError

from backend.app.schemas import OptimizedBullet, OptimizeResponse
from backend.app.settings import Settings


RESUME_BULLET_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "results": {
            "type": "array",
            "minItems": 3,
            "maxItems": 3,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "bullet": {
                        "type": "string",
                        "description": "A polished English resume bullet that starts with an action verb.",
                    },
                    "star": {
                        "type": "string",
                        "description": "Short STAR breakdown: Situation/Task, Action, Result.",
                    },
                },
                "required": ["bullet", "star"],
            },
        }
    },
    "required": ["results"],
}


DEVELOPER_PROMPT = """
You are a Fortune 500 multinational company HR leader and resume reviewer.
Rewrite the user's casual internship experience into professional English resume bullets.

Hard rules:
- Return exactly 3 results.
- Each bullet must start with a strong action verb.
- Each bullet must follow STAR: Situation/Task, Action, Result.
- Do not invent unverifiable numbers. If metrics are missing, describe credible qualitative impact.
- Use concise, recruiter-ready English.
- Do not add numbering, headings, markdown, or commentary.
"""


ACTION_VERB_PATTERN = re.compile(r"^[A-Z][a-z]+ed\b|^(Built|Led|Drove|Owned|Created|Improved|Reduced|Increased|Analyzed|Developed|Streamlined|Coordinated|Implemented|Optimized|Delivered|Managed|Designed|Supported|Launched|Researched)\b")


def _build_user_prompt(experience: str, target_role: str | None, tone: str) -> str:
    role_line = f"Target role: {target_role}" if target_role else "Target role: internship or entry-level resume"
    return f"""
{role_line}
Tone: {tone}

Casual experience:
{experience}

Create three distinct resume bullets. Every bullet must begin with an action verb and include the STAR logic in one sentence.
"""


def _build_messages(experience: str, target_role: str | None, tone: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": DEVELOPER_PROMPT},
        {"role": "user", "content": _build_user_prompt(experience, target_role, tone)},
    ]


def _extract_json(response: object) -> dict:
    output_text = getattr(response, "output_text", None)
    if not output_text:
        raise ValueError("OpenAI response did not include output_text.")
    return json.loads(output_text)


def _extract_chat_json(response: object) -> dict:
    content = response.choices[0].message.content
    if not content:
        raise ValueError("Chat completion did not include message content.")

    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(cleaned)


def _validate_action_verbs(results: list[OptimizedBullet]) -> None:
    invalid = [item.bullet for item in results if not ACTION_VERB_PATTERN.search(item.bullet.strip())]
    if invalid:
        raise ValueError("One or more bullets did not start with an action verb.")


def _validate_response(payload: dict) -> OptimizeResponse:
    optimized = OptimizeResponse.model_validate(payload)
    _validate_action_verbs(optimized.results)
    return optimized


def _create_with_responses_api(
    client: OpenAI,
    *,
    model: str,
    experience: str,
    target_role: str | None,
    tone: str,
) -> OptimizeResponse:
    response = client.responses.create(
        model=model,
        input=[
            {"role": "developer", "content": DEVELOPER_PROMPT},
            {"role": "user", "content": _build_user_prompt(experience, target_role, tone)},
        ],
        text={
            "format": {
                "type": "json_schema",
                "name": "optimized_internship_experience",
                "schema": RESUME_BULLET_SCHEMA,
                "strict": True,
            }
        },
        temperature=0.3,
    )
    return _validate_response(_extract_json(response))


def _create_with_chat_completions(
    client: OpenAI,
    *,
    model: str,
    experience: str,
    target_role: str | None,
    tone: str,
) -> OptimizeResponse:
    json_instruction = (
        "Return only valid JSON in this exact shape: "
        '{"results":[{"bullet":"...","star":"Situation/Task: ... Action: ... Result: ..."}]}. '
        "The results array must contain exactly 3 objects."
    )
    messages = _build_messages(experience, target_role, tone)
    messages[0]["content"] = f"{messages[0]['content']}\n\n{json_instruction}"

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    return _validate_response(_extract_chat_json(response))


def optimize_experience(
    *,
    experience: str,
    target_role: str | None,
    tone: str,
    settings: Settings,
) -> OptimizeResponse:
    if not settings.openai_api_key:
        raise HTTPException(
            status_code=503,
            detail="OPENAI_API_KEY is not configured on the server.",
        )

    client = OpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )

    try:
        if settings.openai_api_mode == "chat_completions":
            return _create_with_chat_completions(
                client,
                model=settings.openai_model,
                experience=experience,
                target_role=target_role,
                tone=tone,
            )

        if settings.openai_api_mode == "responses":
            return _create_with_responses_api(
                client,
                model=settings.openai_model,
                experience=experience,
                target_role=target_role,
                tone=tone,
            )

        try:
            return _create_with_responses_api(
                client,
                model=settings.openai_model,
                experience=experience,
                target_role=target_role,
                tone=tone,
            )
        except NotFoundError:
            return _create_with_chat_completions(
                client,
                model=settings.openai_model,
                experience=experience,
                target_role=target_role,
                tone=tone,
            )
    except (json.JSONDecodeError, ValueError) as exc:
        raise HTTPException(
            status_code=502,
            detail=f"The model response did not match the required format: {exc}",
        ) from exc
    except OpenAIError as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI API error: {exc}") from exc
