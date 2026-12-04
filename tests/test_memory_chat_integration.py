"""Functional Phase 4 integration through the actual V2 and SQLite interfaces."""

import pytest

from ark.intelligence.contracts import Capabilities
from ark.intelligence.engine import Intelligence
from ark.memory import MemoryConflictError, MemoryQuery, MemoryScope, MemoryWrite, SQLiteMemoryStore
from ark.memory_chat import MemoryConversation, main
from ark.models import EchoBackend, GenerationConfig


def session_for(store, scope, capacity=4096):
    engine = Intelligence(
        EchoBackend(),
        Capabilities(capacity, True, "test"),
        generation=GenerationConfig(max_tokens=128),
    )
    return MemoryConversation(engine, store, scope)


def test_persist_reopen_recall_without_chat_history(tmp_path):
    path = tmp_path / "memory.sqlite3"
    scope = MemoryScope("local", "notes")
    first = session_for(SQLiteMemoryStore(path), scope)
    first.remember("fruit", "好きな果物は青いりんごです")
    second = session_for(SQLiteMemoryStore(path), scope)
    second.chat("ordinary chat")
    history = second.engine.history
    response, count = second.recall("青いりんご")
    assert count == 1
    assert "好きな果物は青いりんごです" in response.text
    assert second.engine.history == history
    second.reset()
    assert not second.engine.history
    assert second.recall("青いりんご")[1] == 1


def test_only_explicit_remember_writes(tmp_path):
    scope = MemoryScope("local")
    store = SQLiteMemoryStore(tmp_path / "memory.sqlite3")
    session = session_for(store, scope)
    session.chat("remember this please")
    session.recall("remember")
    assert store.search(MemoryQuery(scope)) == []
    assert store.events(scope) == []
    session.remember("a", "explicit note")
    with pytest.raises(MemoryConflictError):
        session.remember("a", "replacement")
    assert len(store.events(scope)) == 1


def test_scope_and_expiry(tmp_path):
    store = SQLiteMemoryStore(tmp_path / "memory.sqlite3", clock_ms=lambda: 1000)
    scope = MemoryScope("local", "notes")
    store.put(MemoryWrite(MemoryScope("other", "notes"), "a", "apple SECRET"))
    store.put(MemoryWrite(MemoryScope("local", "other"), "b", "apple PRIVATE"))
    store.put(MemoryWrite(scope, "c", "apple EXPIRED", expires_at_ms=999))
    session = session_for(store, scope)
    session.remember("d", "apple visible")
    response, count = session.recall("apple")
    assert count == 1
    assert "apple visible" in response.text
    assert all(word not in response.text for word in ("SECRET", "PRIVATE", "EXPIRED"))


def test_bounded_recall_fits_small_context(tmp_path):
    scope = MemoryScope("local")
    store = SQLiteMemoryStore(tmp_path / "memory.sqlite3")
    session = session_for(store, scope, capacity=1800)
    for n in range(3):
        session.remember(str(n), "apple " + "x" * 700)
    response, count = session.recall("apple")
    assert count < 3
    assert response.request.context.utilization_estimate <= 1


def test_normal_chat_never_retrieves_notes(tmp_path):
    scope = MemoryScope("local")
    store = SQLiteMemoryStore(tmp_path / "memory.sqlite3")
    session = session_for(store, scope)
    session.remember("a", "apple SECRET")
    assert "SECRET" not in session.chat("apple").text
    assert "SECRET" in session.recall("apple")[0].text


def test_note_and_question_bounds(tmp_path):
    session = session_for(
        SQLiteMemoryStore(tmp_path / "memory.sqlite3"), MemoryScope("local")
    )
    with pytest.raises(ValueError):
        session.remember("large", "x" * 769)
    with pytest.raises(ValueError):
        session.recall("x" * 1025)
    with pytest.raises(ValueError):
        session.recall(" ")


def test_exact_source_recall_without_lexical_overlap(tmp_path):
    store = SQLiteMemoryStore(tmp_path / "memory.sqlite3")
    scope = MemoryScope("local", "notes")
    first = session_for(store, scope)
    first.remember("project", "採用した計画は青です")
    first.remember("other", "unrelated PRIVATE")
    reopened = session_for(SQLiteMemoryStore(tmp_path / "memory.sqlite3"), scope)
    response, count = reopened.recall("What did we decide?", source_id="project")
    assert count == 1
    assert response is not None
    assert "採用した計画は青です" in response.text
    assert "PRIVATE" not in response.text
    assert not reopened.engine.history


def test_empty_recall_does_not_call_backend(tmp_path, monkeypatch):
    scope = MemoryScope("local")
    store = SQLiteMemoryStore(tmp_path / "memory.sqlite3")
    session = session_for(store, scope)
    session.remember("a", "apple PRIVATE")

    def unexpected_generate(*args, **kwargs):
        pytest.fail("no model call is permitted without a usable note")

    monkeypatch.setattr(EchoBackend, "generate", unexpected_generate)
    assert session.recall("banana") == (None, 0)
    assert session.recall("?!") == (None, 0)
    assert session.recall("質問", source_id="missing") == (None, 0)
    assert not session.engine.history


def test_exact_source_scope_and_expiry(tmp_path, monkeypatch):
    store = SQLiteMemoryStore(tmp_path / "memory.sqlite3", clock_ms=lambda: 1000)
    scope = MemoryScope("local", "notes")
    store.put(MemoryWrite(MemoryScope("other", "notes"), "a", "SECRET"))
    store.put(MemoryWrite(MemoryScope("local", "other"), "b", "PRIVATE"))
    store.put(MemoryWrite(scope, "c", "EXPIRED", expires_at_ms=999))
    session = session_for(store, scope)

    def unexpected_generate(*args, **kwargs):
        pytest.fail("out-of-scope or expired notes must not reach the model")

    monkeypatch.setattr(EchoBackend, "generate", unexpected_generate)
    for source_id in ("a", "b", "c"):
        assert session.recall("show note", source_id=source_id) == (None, 0)


def test_recall_without_budget_does_not_call_backend(tmp_path, monkeypatch):
    session = session_for(
        SQLiteMemoryStore(tmp_path / "memory.sqlite3"),
        MemoryScope("local"),
        capacity=1100,
    )
    session.remember("a", "apple " + "x" * 700)

    def unexpected_generate(*args, **kwargs):
        pytest.fail("note must fit before a model call")

    monkeypatch.setattr(EchoBackend, "generate", unexpected_generate)
    assert session.recall("apple") == (None, 0)


def test_cli_exact_source_and_missing_note(tmp_path, monkeypatch, capsys):
    path = tmp_path / "memory.sqlite3"
    commands = iter((
        "/remember project 日本語の記憶",
        "/recall-id project What was saved?",
        "/recall-id missing What was saved?",
        "/exit",
    ))
    monkeypatch.setattr("builtins.input", lambda _: next(commands))
    assert main(["--db", str(path), "--owner", "local", "--namespace", "notes"]) == 0
    output = capsys.readouterr().out
    assert "日本語の記憶" in output
    assert "model not called" in output
