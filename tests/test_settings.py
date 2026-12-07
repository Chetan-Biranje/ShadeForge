import pytest
from typer.testing import CliRunner

from shadeforge.cli import app
from shadeforge.settings import SettingsError, load_settings


def test_command_registration():
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert all(name in result.stdout for name in ("chat", "review", "doctor", "config"))


def test_environment_key(tmp_path, monkeypatch):
    path = tmp_path / "config.toml"
    path.write_text('model = " chosen-model "\napi_key_env = "SHADE_TEST_KEY"\n')
    current = load_settings(path)
    assert current.model == "chosen-model"
    with pytest.raises(SettingsError, match="SHADE_TEST_KEY"):
        current.api_key()
    monkeypatch.setenv("SHADE_TEST_KEY", "test-value")
    assert current.api_key() == "test-value"


@pytest.mark.parametrize("entry", ['api_key = "test-secret"', 'model = " "'])
def test_invalid_config_does_not_echo_input(tmp_path, entry):
    path = tmp_path / "config.toml"
    path.write_text(entry)
    with pytest.raises(SettingsError) as error:
        load_settings(path)
    assert "test-secret" not in str(error.value)
