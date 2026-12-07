import httpx
import pytest
from typer.testing import CliRunner

from shadeforge.cli import app


@pytest.mark.parametrize(("answer", "expected_calls"), [("n", 0), ("Y", 0), ("y", 1)])
def test_remote_review_requires_approval(tmp_path, monkeypatch, answer, expected_calls):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))
    config = tmp_path / ".shadeforge"
    config.mkdir()
    (config / "config.toml").write_text(
        'provider = "openai"\nbase_url = "https://models.example/v1"\nmodel = "custom"\n'
    )
    (tmp_path / "example.py").write_text("print(42)\n")
    real_client = httpx.Client
    requests = []

    def respond(request):
        requests.append(request)
        return httpx.Response(200, json={"choices": [{"message": {"content": "reviewed"}}]})

    monkeypatch.setattr(httpx, "Client", lambda **kwargs: real_client(
        transport=httpx.MockTransport(respond), **kwargs
    ))
    result = CliRunner().invoke(app, ["review", "example.py"], input=f"{answer}\n")
    assert len(requests) == expected_calls
    assert result.exit_code == (0 if expected_calls else 1)
    assert "https://models.example/v1" in result.output
    assert "example.py" in result.output


def test_remote_plain_http_with_credentials_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))
    config = tmp_path / ".shadeforge"
    config.mkdir()
    (config / "config.toml").write_text(
        'base_url = "http://models.example/v1"\nmodel = "custom"\napi_key_env = "TEST_KEY"\n'
    )
    result = CliRunner().invoke(app, ["doctor"])
    assert result.exit_code == 1
    assert "require HTTPS" in result.output
