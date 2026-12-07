import json

import httpx
import pytest

from shadeforge.providers import ProviderError, provider_for
from shadeforge.settings import Settings


@pytest.mark.parametrize(("name", "base_path", "chat_path", "health_path", "response"), [
    ("ollama", "", "/api/chat", "/api/tags", {"message": {"content": "answer"}}),
    ("openai", "/v1", "/chat/completions", "/models",
     {"choices": [{"message": {"content": "answer"}}]}),
])
def test_adapters(name, base_path, chat_path, health_path, response, monkeypatch):
    monkeypatch.setenv("SHADE_TEST_KEY", "test-key")
    messages = [{"role": "user", "content": "question"}]

    def handle(request):
        assert request.headers["Authorization"] == "Bearer test-key"
        if request.method == "GET":
            assert request.url.path == base_path + health_path
        else:
            assert request.url.path == base_path + chat_path
            assert json.loads(request.content) == {
                "model": "custom", "messages": messages, "stream": False,
            }
        return httpx.Response(200, json=response)

    settings = Settings(provider=name, model="custom", api_key_env="SHADE_TEST_KEY",
                        base_url="http://localhost:1234" + base_path)
    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        provider = provider_for(settings, client)
        provider.probe()
        assert provider.chat(messages) == "answer"


@pytest.mark.parametrize(("status", "match"), [(400, "HTTP 400"), (200, "text reply")])
def test_provider_errors_are_sanitized(status, match):
    transport = httpx.MockTransport(lambda _: httpx.Response(status, text="sensitive body"))
    with httpx.Client(transport=transport) as client:
        with pytest.raises(ProviderError, match=match) as error:
            provider_for(Settings(model="custom"), client).chat([])
    assert "sensitive body" not in str(error.value)
