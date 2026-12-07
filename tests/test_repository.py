import json
import sys

import httpx
from typer.testing import CliRunner

from shadeforge.cli import app


def test_review_filters_files_before_http(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    config = tmp_path / ".shadeforge"
    config.mkdir()
    (config / "config.toml").write_text('model = "test-model"\n')
    repo = tmp_path / "project"
    repo.mkdir()
    (repo / ".git").mkdir()
    (repo / ".gitignore").write_text("ignored.py\ncache/\n")
    (repo / "app.py").write_text("print('safe')")
    (repo / "ignored.py").write_text("ignored data")
    (repo / ".env").write_text("env data")
    (repo / ".env.py").write_text("env data disguised as source")
    (repo / "credentials.py").write_text("credential data")
    (repo / "hidden.py").write_text("-----BEGIN OPENSSH PRIVATE KEY-----")
    (repo / "embedded.py").write_text('password = "private-value"')
    try:
        (repo / "symlink.py").symlink_to(config / "config.toml")
    except OSError as error:
        if sys.platform != "win32" or getattr(error, "winerror", None) != 1314:
            raise
    (repo / "cache").mkdir()
    (repo / "cache" / "nested.py").write_text("ignored directory")
    (repo / "nested").mkdir()
    (repo / "nested" / ".gitignore").write_text("*.py\n!keep.py\n")
    (repo / "nested" / "drop.py").write_text("ignored nested file")
    (repo / "nested" / "keep.py").write_text("print('keep')")
    real_client = httpx.Client
    requests = []

    def handle(request):
        requests.append(request)
        message = json.loads(request.content)["messages"][-1]["content"]
        assert json.loads(message.split("\n", 1)[1]) == {
            "app.py": "print('safe')", "nested/keep.py": "print('keep')",
        }
        return httpx.Response(200, json={"message": {"content": "review result"}})

    monkeypatch.setattr(httpx, "Client", lambda **kwargs: real_client(
        transport=httpx.MockTransport(handle), **kwargs
    ))
    result = CliRunner().invoke(app, ["review", str(repo)])
    assert result.exit_code == 0, result.output
    assert "review result" in result.stdout
    assert len(requests) == 1
    result = CliRunner().invoke(app, ["review", str(repo / "ignored.py")])
    assert result.exit_code == 1
    assert len(requests) == 1
