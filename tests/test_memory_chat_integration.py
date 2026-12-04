"""Functional Phase 4 integration through the actual V2 and SQLite interfaces."""

import pytest

from ark.intelligence.contracts import Capabilities
from ark.intelligence.engine import Intelligence
from ark.memory import MemoryConflictError, MemoryQuery, MemoryScope, MemoryWrite, SQLiteMemoryStore
from ark.memory_chat import MemoryConversation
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
    session = session_for(store, scope, capacity=1100)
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
