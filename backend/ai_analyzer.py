"""Groq integration for incident analysis."""

import json
import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from groq import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    Groq,
    InternalServerError,
    NotFoundError,
    RateLimitError,
)
from pydantic import ValidationError

try:
    from .prompt import SYSTEM_PROMPT
    from .schemas import IncidentAnalysis
except ImportError:
    from prompt import SYSTEM_PROMPT
    from schemas import IncidentAnalysis

load_dotenv()


class AIConfigurationError(RuntimeError):
    pass


class AIProviderError(RuntimeError):
    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.status_code = status_code


class AIAuthenticationError(AIProviderError):
    def __init__(self) -> None:
        super().__init__("Groq authentication failed.", 502)


class AIRateLimitError(AIProviderError):
    def __init__(self) -> None:
        super().__init__("Groq rate limit reached. Please retry later.", 429)


class AIModelUnavailableError(AIProviderError):
    def __init__(self) -> None:
        super().__init__("The configured Groq model is unavailable.", 503)


class AIAnalyzer:
    def __init__(self) -> None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise AIConfigurationError(
                "GROQ_API_KEY is not configured."
            )

        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        try:
            self.timeout = float(os.getenv("GROQ_TIMEOUT_SECONDS", "30"))
        except ValueError as exc:
            raise AIConfigurationError(
                "GROQ_TIMEOUT_SECONDS must be a number."
            ) from exc
        self.client = Groq(api_key=api_key, timeout=self.timeout)

    def request(
        self,
        messages: List[Dict[str, str]],
        *,
        temperature: float = 0.2,
        response_format: Optional[Dict[str, str]] = None,
    ) -> str:
        """Send a reusable chat completion request with safe error mapping."""
        try:
            kwargs: Dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
            }
            if response_format:
                kwargs["response_format"] = response_format
            response = self.client.chat.completions.create(**kwargs)
        except AuthenticationError as exc:
            raise AIAuthenticationError() from exc
        except RateLimitError as exc:
            raise AIRateLimitError() from exc
        except (NotFoundError, InternalServerError) as exc:
            raise AIModelUnavailableError() from exc
        except APITimeoutError as exc:
            raise AIProviderError("The Groq request timed out.", 504) from exc
        except APIConnectionError as exc:
            raise AIProviderError("Could not connect to Groq.", 502) from exc
        except APIError as exc:
            raise AIProviderError("Groq returned an API error.", 502) from exc
        except Exception as exc:
            raise AIProviderError(
                "An unexpected Groq request error occurred.", 502
            ) from exc

        content = response.choices[0].message.content
        if not content:
            raise AIProviderError("Groq returned an empty response.", 502)
        return content

    def verify_connection(self) -> bool:
        """Make a real minimal request and verify model and credentials."""
        content = self.request(
            messages=[
                {"role": "system", "content": "Reply with valid JSON only."},
                {"role": "user", "content": '{"status":"ready"}'},
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )
        json.loads(content)
        return True

    def analyze(
        self,
        incident: Dict[str, Any],
        similar_incidents: Optional[List[Dict[str, Any]]] = None,
    ) -> IncidentAnalysis:
        context = json.dumps(
            {
                "incident": incident,
                "similar_incidents": similar_incidents or [],
            },
            ensure_ascii=False,
        )

        content = self.request(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": context},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )

        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise AIProviderError("Groq returned invalid JSON.") from exc

        parsed["similar_incidents"] = similar_incidents or []

        try:
            return IncidentAnalysis.model_validate(parsed)
        except ValidationError as exc:
            raise AIProviderError(
                "Groq returned an analysis that did not match the required schema."
            ) from exc
