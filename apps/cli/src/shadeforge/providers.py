from abc import ABC, abstractmethod

import httpx

from .settings import Settings


class ProviderError(Exception):
    pass


class Provider(ABC):
    chat_path: str
    health_path: str

    def __init__(self, settings: Settings, client: httpx.Client):
        self.settings = settings
        self.client = client
        self.base_url = str(settings.base_url).rstrip("/")
        self.headers = {}
        key = settings.api_key()
        if key:
            self.headers["Authorization"] = f"Bearer {key}"

    def request(self, method: str, path: str, **kwargs) -> httpx.Response:
        try:
            response = self.client.request(
                method, self.base_url + path, headers=self.headers, **kwargs
            )
            response.raise_for_status()
            return response
        except httpx.HTTPStatusError as error:
            raise ProviderError(f"Provider returned HTTP {error.response.status_code}.") from None
        except (httpx.RequestError, ValueError):
            raise ProviderError("Could not connect to the configured provider.") from None

    def probe(self) -> None:
        self.request("GET", self.health_path)

    def chat(self, messages: list[dict[str, str]]) -> str:
        response = self.request("POST", self.chat_path, json={
            "model": self.settings.model, "messages": messages, "stream": False
        })
        try:
            content = self.extract(response.json())
            if not isinstance(content, str) or not content.strip():
                raise ValueError
            return content
        except (ValueError, TypeError, KeyError, IndexError):
            raise ProviderError("Provider response did not contain a text reply.") from None

    @abstractmethod
    def extract(self, payload: dict) -> str:
        raise NotImplementedError


class Ollama(Provider):
    chat_path = "/api/chat"
    health_path = "/api/tags"

    def extract(self, payload: dict) -> str:
        return payload["message"]["content"]


class OpenAICompatible(Provider):
    chat_path = "/chat/completions"
    health_path = "/models"

    def extract(self, payload: dict) -> str:
        return payload["choices"][0]["message"]["content"]


def provider_for(settings: Settings, client: httpx.Client) -> Provider:
    adapter = Ollama if settings.provider == "ollama" else OpenAICompatible
    return adapter(settings, client)
