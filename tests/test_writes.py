import json

import httpx
import pytest
from typer.testing import CliRunner

from shadeforge.cli import app
from shadeforge.settings import load_settings
from shadeforge.writes import WriteError, apply_after_confirmation


@pytest.mark.parametrize(("answer", "expected"), [("n", False), ("Y", False), ("y", True)])
def test_config_init_requires_literal_confirmation(tmp_path, monkeypatch, answer, expected):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    result = CliRunner().invoke(app, ["config", "--init"], input=f"\n\nexample\n\n{answer}\n")
    assert result.exit_code == 0, result.output
    assert '+model = "example"' in result.stdout
    assert result.stdout.index("+model") < result.stdout.index("Type y")
    path = tmp_path / ".shadeforge" / "config.toml"
    assert path.exists() == expected
    if expected:
        assert load_settings(path).model == "example"
    else:
        assert not path.parent.exists()


@pytest.mark.parametrize(("answer", "expected"), [("no", "old\n"), ("y", "new\n")])
def test_edit_proposes_diff_then_applies_only_on_y(tmp_path, monkeypatch, answer, expected):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    config = tmp_path / ".shadeforge"
    config.mkdir()
    (config / "config.toml").write_text('model = "test"\n')
    target = tmp_path / "app.py"
    target.write_text("old\n")
    real_client = httpx.Client

    def handle(request):
        assert target.read_text() == "old\n"
        return httpx.Response(200, json={"message": {"content": json.dumps({"content": "new\n"})}})

    monkeypatch.setattr(httpx, "Client", lambda **kwargs: real_client(
        transport=httpx.MockTransport(handle), **kwargs
    ))
    result = CliRunner().invoke(app, ["chat"], input=f"/edit app.py\nUpdate it\n{answer}\n/exit\n")
    assert result.exit_code == 0, result.output
    assert result.stdout.index("+new") < result.stdout.index("Type y")
    assert target.read_text() == expected


def test_confirmed_write_rejects_concurrent_change(tmp_path, monkeypatch):
    target = tmp_path / "app.py"
    target.write_bytes(b"before\n")

    def approve(_prompt):
        target.write_bytes(b"other editor\n")
        return "y"

    monkeypatch.setattr("builtins.input", approve)
    with pytest.raises(WriteError, match="Target changed"):
        apply_after_confirmation(target, "before\n", "proposed\n")
    assert target.read_bytes() == b"other editor\n"
