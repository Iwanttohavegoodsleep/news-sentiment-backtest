from typing import Protocol

import httpx


class LlmProvider(Protocol):
    def complete(self, prompt: str) -> str: ...


class HttpLlm:
    def __init__(self, base_url: str, api_key: str | None, model: str) -> None:
        self.url = f"{base_url.rstrip('/')}/chat/completions"
        self.headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self.model = model

    def complete(self, prompt: str) -> str:
        try:
            response = httpx.post(
                self.url,
                headers=self.headers,
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=30,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"LLM returned HTTP {error.response.status_code}"
            ) from error
        except httpx.RequestError as error:
            raise RuntimeError(
                f"LLM request failed ({type(error).__name__})"
            ) from error

        try:
            content = response.json()["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise RuntimeError(
                "LLM response did not contain an assistant message"
            ) from error
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("LLM returned empty assistant text")
        return content
