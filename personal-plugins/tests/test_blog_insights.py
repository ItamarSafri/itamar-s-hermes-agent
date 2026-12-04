import json
from pathlib import Path
import shutil

import pytest

from hermes_cli.plugin_command_dispatch import invoke_plugin_command
from hermes_cli.plugins import get_plugin_command_handler
from persistence_assembly import open_persistence, profile_scope
from tests.fixtures.storage_seed import seed_messages, seed_session

PLUGIN = Path(__file__).resolve().parents[1] / "blog-insights"


def install(home):
    home.mkdir()
    shutil.copytree(PLUGIN, home / "plugins/blog-insights", ignore=shutil.ignore_patterns("__pycache__"))
    (home / "config.yaml").write_text(json.dumps({"plugins": {"enabled": ["blog-insights"]}}))


def dispatch(session_id, text, **kwargs):
    handler = get_plugin_command_handler("insight")
    assert handler is not None
    context = {"session_id": session_id, "platform": "desktop", "source": None} | kwargs
    return invoke_plugin_command(handler, text, **context)


def seed(home, sid, first="First original message", last="Distinct assistant reply"):
    with open_persistence(profile_scope(home=home)) as db:
        seed_session(db, sid, "desktop")
        return seed_messages(db, sid,
                             {"role": "user", "content": first},
                             {"role": "assistant", "content": last})


@pytest.fixture
def setup(tmp_path, monkeypatch):
    home = tmp_path / "owner"
    install(home)
    monkeypatch.setenv("HERMES_HOME", str(home))
    ids = seed(home, "chat-1")
    return home, ids


def test_save_list_source_edit_remove_using_registered_command(setup):
    home, (first, last) = setup
    assert str(first) in dispatch("chat-1", "sources")
    assert f"message {last}" in dispatch("chat-1", "save claim This is tentative")
    assert "Saved claim #1" in dispatch("chat-1", "save claim This is tentative")
    assert dispatch("chat-1", "list").splitlines() == ["#1 [claim] This is tentative"]
    assert "Distinct assistant reply" in dispatch("chat-1", "show 1")
    assert "Updated insight #1" in dispatch("chat-1", "edit 1 This may be false")
    assert "This may be false" in dispatch("chat-1", "show 1")
    path, = (home / "plugin-data").glob("*/insights.sqlite3")
    assert b"Distinct assistant reply" not in path.read_bytes()
    assert "Removed insight #1" in dispatch("chat-1", "remove 1")
    assert "No saved insights" in dispatch("chat-1", "list")


def test_only_source_from_current_chat_and_missing_source_does_not_reappear(setup):
    home, (first, _) = setup
    other, _ = seed(home, "chat-2", "Other chat's private text")
    assert "No eligible" in dispatch("chat-1", f"save --source {other} Nope")
    assert f"message {first}" in dispatch("chat-1", f"save question --source {first} Why?")
    with open_persistence(profile_scope(home=home)) as db:
        db.sessions.delete("chat-1", media_root=str(home / "media"))
    result = dispatch("chat-2", "show 1")
    assert "Why?" in result
    assert "Source message is no longer available" in result
    assert "First original message" not in result


def test_profile_isolation_and_messaging_refused(setup, tmp_path, monkeypatch):
    home, _ = setup
    assert "Saved idea #1" in dispatch("chat-1", "save Only in first profile")
    for context in ({"platform": "telegram"}, {"source": object()}, {"platform": ""}):
        assert "available only" in dispatch("chat-1", "show 1", **context)
    other = tmp_path / "second"
    install(other)
    seed(other, "chat-1")
    monkeypatch.setenv("HERMES_HOME", str(other))
    assert "No saved insights" in dispatch("chat-1", "list")
    monkeypatch.setenv("HERMES_HOME", str(home))
    assert "Only in first profile" in dispatch("chat-1", "list")


def test_invalid_inputs_do_not_create_notebook(setup):
    home, _ = setup
    assert "Open a chat" in dispatch("", "save Idea")
    assert "/insight sources" in dispatch("chat-1", "save --source not-a-row Test")
    assert "1–1,600" in dispatch("chat-1", "save idea")
    assert not list((home / "plugin-data").glob("*/insights.sqlite3"))


def test_webapp_slash_rpc_dispatches_without_submitting_a_model_turn(setup):
    from tui_gateway import server

    home, (_, last) = setup
    runtime_id = "blog-insights-browser"
    server._sessions[runtime_id] = {
        "session_key": "chat-1", "cwd": "", "profile_home": str(home), "source": "desktop",
    }
    try:
        result = server._methods["slash.exec"](
            1, {"session_id": runtime_id, "command": "/insight save idea Keep this"}
        )
        assert f"Saved idea #1, linked to message {last}." in result["result"]["output"]
        result = server._methods["command.dispatch"](
            2, {"session_id": runtime_id, "name": "insight", "arg": "show 1"}
        )
        assert "Distinct assistant reply" in result["result"]["output"]
    finally:
        server._sessions.pop(runtime_id, None)


def test_isolated_plugin_host_can_save_and_resolve_source(tmp_path, monkeypatch):
    from hermes_cli.plugins import _reset_plugin_managers_for_tests

    home = tmp_path / "isolated"
    install(home)
    (home / "config.yaml").write_text(json.dumps({
        "plugins": {"enabled": ["blog-insights"], "isolation": "host"},
    }))
    monkeypatch.setenv("HERMES_HOME", str(home))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    seed(home, "chat-1")
    try:
        assert "Saved idea #1" in dispatch("chat-1", "save Isolated note")
        assert "Distinct assistant reply" in dispatch("chat-1", "show 1")
    finally:
        _reset_plugin_managers_for_tests()
