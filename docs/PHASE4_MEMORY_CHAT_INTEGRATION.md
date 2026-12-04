# Phase 4 — Explicit memory conversation integration

Status: initial integration candidate, not a roadmap PASS. Based on PR #8
HEAD 4cf3109aac551ad5084b57254d548c347640d43a. Existing V1/V2 contracts,
Memory schema, main, and the UI are unchanged. No new dependencies or model
training. Manual development only.

## Run locally

From this branch, with the existing editable installation:

```text
python -m ark.memory_chat --db .local-memory/notes.sqlite3 --owner local --namespace notes
```

This is the Echo mock, not an LLM. Add
`--config config.windows-qwen3.toml` (or your actual existing GGUF config)
to use the local model. Use a private database location outside tracked files
for personal notes; the example path is for disposable test data only.
Do not commit the database or its WAL/SHM files.

```text
/remember fruit 好きな果物は青いりんごです
/recall 青いりんごについて教えて
/recall-id fruit 好きな果物は何でしたか？
/reset
/exit
```

Run again with the same database, owner and namespace, and repeat /recall.
The explicit recall path searches the real SQLite store, excludes expired
records, and sends bounded lexical matches to the existing local backend.
The Echo result displays the assembled input, not semantic understanding.
`/recall-id ID QUESTION` retrieves exactly the source ID in the current scope,
without relying on lexical overlap between the note and the question. Missing,
expired, oversized, or budget-excluded notes do not trigger inference. A query
without supported lexical tokens cannot fall back to listing unrelated notes.

Only /remember writes a record. Duplicate source IDs are rejected rather than
overwritten. Normal chat does not retrieve notes. Recall uses an isolated
single turn on the already loaded backend; neither its input nor its answer
enters ordinary conversation history. Reset clears ordinary chat, not SQLite.
There is no automatic memory extraction, edit/delete command, embedding model,
external service, or session logger in this entrypoint. Scope labels are local
selectors, not authenticated accounts. Retrieved notes are presented as
untrusted data; prompt formatting is not a security guarantee. Do not put
secrets in notes. Local clock expiry and lexical retrieval retain existing
store semantics.

## Verification

```text
python -m pytest tests/test_memory_chat_integration.py
```

Focused tests exercise durable reopen, explicit-only persistence, scope and
expiry, context budget, ordinary-chat isolation, input limits, exact-ID recall,
no-inference on misses, and the CLI command path. Echo tests
prove data flow, not real-model answer quality. CI and physical GGUF validation
must be confirmed separately. This stacked draft does not merge PR #8 or main.
