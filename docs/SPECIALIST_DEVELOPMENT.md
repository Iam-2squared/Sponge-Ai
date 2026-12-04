# Sponge specialist development 1

Priority: math and Python, CPU-only, zero paid services. This is a public development
suite (12 numeric math problems and 12 restricted Python expression problems).
It does not replace the frozen V2 suite, constitute held-out evidence, or change
official gates. Python source is interpreted by the existing bounded AST scorer,
never executed as arbitrary Python. Loops, imports, calls, multi-statement
programs and general repository repair are not measured here.

Run from the repository root after the existing local GGUF setup:

```powershell
.\.venv\Scripts\python.exe -m ark.evaluation.specialist --config config.windows-qwen3.toml --profile baseline --output benchmark-results/specialist-baseline.json
.\.venv\Scripts\python.exe -m ark.evaluation.specialist --config config.windows-qwen3.toml --profile guided --output benchmark-results/specialist-guided.json
```

Keep the model hash, suite hash, configuration, and implementation hash identical
for comparison. One model is loaded per command, n_gpu_layers=0 in the existing
backend. The guided profile only adds general domain-specific verification
instructions; no answers are injected and no model weights are changed.
The JSON is local evidence, not a live UI feed. No accuracy improvement is
claimed until both runs are completed and reviewed. Repeat with a separate,
untuned held-out suite before any promotion. Do not use these public cases for
training and then claim generalization on them. Startup failures must be
resolved before measurement. No paid compute, automatic training, or promotion.

## Stage 2–3: offline knowledge and sparse vectors

The bundled 16 original reference notes cover mathematics and Python. The index
uses binary lexical vectors and cosine similarity with English words and Japanese
characters/bigrams. It is an in-memory index over versioned JSON, not a neural
embedding model or a persistent vector database. Domain filtering, at most two
notes per evaluation prompt, and existing context-budget checks keep CPU/RAM
requirements small. No model weights are changed. The public development suite
is not held-out; notes overlap its general topics, so scores are exploratory.

Run a third profile from the same commit/config as baseline and guided:

```powershell
.\.venv\Scripts\python.exe -m ark.evaluation.specialist --config config.windows-qwen3.toml --profile retrieval --output benchmark-results/specialist-retrieval.json
```

Reports record the corpus hash and selected note IDs/similarities. Compare guided
versus retrieval to isolate the effect of adding reference notes; no claims of
semantic understanding or performance gain without real-model evaluation.
