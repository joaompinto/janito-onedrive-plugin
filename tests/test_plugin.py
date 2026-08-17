"""Tests for the onedriver plugin contract (__init__.py, on_start)."""

import importlib
import sys
from pathlib import Path

# Make the plugin's parent directory importable so the package can be
# imported by its directory name (``janito-onedrive-plugin``).
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pytest

onedrive_plugin = importlib.import_module("janito-onedrive-plugin")


def test_plugin_contract_symbols():
    """The plugin exposes the full contract (name, on_start, ...)."""
    assert onedrive_plugin.name == "onedrive"
    assert callable(onedrive_plugin.on_start)
    assert isinstance(onedrive_plugin.SYSTEM_PROMPT, str)
    assert "ListOneDriveFiles" in onedrive_plugin.SYSTEM_PROMPT
    assert isinstance(onedrive_plugin.TOOLS, list)
    assert len(onedrive_plugin.TOOLS) == 8
    assert isinstance(onedrive_plugin.CMD_HANDLERS, list)
    assert len(onedrive_plugin.CMD_HANDLERS) == 1
    assert onedrive_plugin.REQUIRED_SECRETS == ("azure_client_id",)


def test_on_start_runs_auth_when_client_id_set(monkeypatch):
    """on_start() initiates the auth flow when azure_client_id is configured."""
    monkeypatch.setattr(
        "janito.secrets_config.get_secret",
        lambda key: "client-id" if key == "azure_client_id" else None,
    )
    calls = {"n": 0}
    monkeypatch.setattr(
        onedrive_plugin,
        "handle_onedrive_auth",
        lambda: calls.__setitem__("n", calls["n"] + 1) or 0,
    )
    assert onedrive_plugin.on_start() is None
    assert calls["n"] == 1


def test_on_start_reports_missing_client_id(monkeypatch):
    """on_start() returns an error telling the user to set the secret and restart."""
    monkeypatch.setattr("janito.secrets_config.get_secret", lambda key: None)
    calls = {"n": 0}
    monkeypatch.setattr(
        onedrive_plugin,
        "handle_onedrive_auth",
        lambda: calls.__setitem__("n", calls["n"] + 1) or 0,
    )
    error = onedrive_plugin.on_start()
    assert error is not None
    assert "azure_client_id" in error
    assert "restart janito" in error
    # The auth flow is not initiated when the secret is missing.
    assert calls["n"] == 0


def test_on_start_reports_failed_auth(monkeypatch):
    """on_start() returns an error string when the auth flow fails."""
    monkeypatch.setattr(
        "janito.secrets_config.get_secret",
        lambda key: "client-id" if key == "azure_client_id" else None,
    )
    monkeypatch.setattr(onedrive_plugin, "handle_onedrive_auth", lambda: 1)
    error = onedrive_plugin.on_start()
    assert error is not None
    assert "azure_client_id" in error
    assert "restart janito" in error


def test_tools_are_tool_classes():
    """Every tool in TOOLS is a @tool class with the expected permission."""
    from janito.tooling import BaseTool
    from janito.tooling.decorator import is_tool

    expected = {
        "CreateOneDriveFolder": "w",
        "DeleteOneDriveFile": "rw",
        "DownloadOneDriveFile": "r",
        "GetOneDriveShareLink": "r",
        "ListOneDriveFiles": "r",
        "ReadOneDriveFile": "r",
        "SearchOneDriveFiles": "r",
        "UploadOneDriveFile": "w",
    }
    assert {t.__name__ for t in onedrive_plugin.TOOLS} == set(expected)

    for cls in onedrive_plugin.TOOLS:
        assert issubclass(cls, BaseTool)
        assert is_tool(cls)
        assert cls._tool_permissions == expected[cls.__name__]


def test_cmd_handler_responds_to_onedrive():
    """The /onedrive CmdHandler handles status/logout subcommands."""
    handler = onedrive_plugin.CMD_HANDLERS[0]()
    assert handler.name == "/onedrive"
    # Unknown subcommands return True (handled) with a usage message.
    assert handler.handle(None, "/onedrive bogus") is True
    # Non-matching input is not handled.
    assert handler.handle(None, "/other") is False
