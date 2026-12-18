import json
import logging
import re
from typing import Any

from groq import Groq

from config import settings
from services.errors import AIServiceError

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are MemoryCode AI, a senior code reviewer. Review the submitted code carefully.
Return only valid JSON with this exact structure:
{
  "overall_assessment": "Concise assessment that explicitly states that correctness and security are not guaranteed",
  "bugs": [{"id":"bug-1","title":"...","description":"...","severity":"critical|high|medium|low","category":"bug","confirmed":true,"line":null,"suggestion":"..."}],
  "security_issues": [{"id":"security-1","title":"...","description":"...","severity":"critical|high|medium|low","category":"security","confirmed":false,"line":null,"suggestion":"..."}],
  "readability_improvements": [{"id":"readability-1","title":"...","description":"...","severity":"low|medium","category":"readability","confirmed":false,"line":null,"suggestion":"..."}],
  "performance_improvements": [{"id":"performance-1","title":"...","description":"...","severity":"low|medium|high","category":"performance","confirmed":false,"line":null,"suggestion":"..."}],
  "personalized_recommendations": [{"id":"preference-1","title":"...","description":"...","severity":"low|medium","category":"preference","confirmed":false,"line":null,"suggestion":"..."}]
}
Use confirmed=true only for defects directly established by the supplied code. Security findings are potential unless directly exploitable from the code. Do not invent line numbers. Use the supplied team memories when present, but do not blindly force a low-value style change. If no meaningful issue exists, return an empty array. Keep each field concise and actionable."""


class AIService:
    def __init__(self) -> None:
        self._client: Groq | None = None

    @property
    def configured(self) -> bool:
        return bool(settings.groq_api_key)

    @property
    def model(self) -> str:
        return settings.groq_model

    def _get_client(self) -> Groq:
        if not self.configured:
            raise AIServiceError(
                "GROQ_API_KEY is not configured. AI code review is unavailable.",
                code="groq_not_configured",
                status_code=503,
            )
        if self._client is None:
            self._client = Groq(api_key=settings.groq_api_key, timeout=60.0)
        return self._client

    def review_code(
        self,
        code: str,
        language: str,
        memories: list[dict[str, Any]] | None = None,
        reflection: str | None = None,
        context: str | None = None,
    ) -> dict[str, Any]:
        memory_text = "\n".join(
            f"- [{memory.get('type', 'memory')}] {memory.get('text', '')}"
            for memory in (memories or [])
        )
        memory_section = memory_text or "No team memories were available."
        reflection_section = reflection or "No memory reflection was available."
        user_prompt = f"""Review this {language} code.

Language: {language}
Project context: {context or "Not provided"}

Retrieved team memories:
{memory_section}

Reflection over team memories:
{reflection_section}

Source code:
```{language}
{code}
```

Return the required JSON structure. Distinguish confirmed bugs from potential issues and do not claim the code is secure or correct."""
        client = self._get_client()
        try:
            completion = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
                max_completion_tokens=5000,
                response_format={"type": "json_object"},
            )
        except Exception as exc:
            raise self._translate_error(exc) from exc
        content = completion.choices[0].message.content
        if not content:
            raise AIServiceError(
                "Groq returned an empty response.",
                code="ai_empty_response",
                status_code=502,
            )
        return self._parse_json(content)

    @staticmethod
    def _parse_json(content: str) -> dict[str, Any]:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if not match:
                raise AIServiceError(
                    f"Groq returned malformed JSON: {exc.msg}",
                    code="ai_malformed_response",
                    status_code=502,
                ) from exc
            try:
                parsed = json.loads(match.group(0))
            except json.JSONDecodeError as inner_exc:
                raise AIServiceError(
                    f"Groq returned malformed JSON: {inner_exc.msg}",
                    code="ai_malformed_response",
                    status_code=502,
                ) from inner_exc
        if not isinstance(parsed, dict):
            raise AIServiceError(
                "Groq response must be a JSON object.",
                code="ai_malformed_response",
                status_code=502,
            )
        return parsed

    @staticmethod
    def _translate_error(exc: Exception) -> AIServiceError:
        message = str(exc) or exc.__class__.__name__
        lowered = message.lower()
        if "429" in lowered or "rate limit" in lowered:
            return AIServiceError(
                f"Groq rate limit reached: {message}",
                code="groq_rate_limited",
                status_code=429,
            )
        if "401" in lowered or "unauthorized" in lowered or "api key" in lowered:
            return AIServiceError(
                f"Groq authentication failed: {message}",
                code="groq_authentication_failed",
                status_code=401,
            )
        return AIServiceError(
            f"Groq request failed: {message}",
            code="groq_request_failed",
            status_code=503,
        )


ai_service = AIService()
