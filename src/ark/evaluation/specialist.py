"""CPU-only public specialist development evaluation; not an official milestone gate."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Sequence
from dataclasses import asdict
from datetime import UTC, datetime
from importlib.resources import files
from pathlib import Path
from time import perf_counter

from ..config import load_config
from ..intelligence import Intelligence, TaskMode
from ..intelligence.context import ContextBudgetError
from ..intelligence.policy import system_instruction
from ..intelligence.runtime import local_engine
from ..measurement import peak_ram_mib
from .runner import source_hash
from .scoring import score
from .specialist_knowledge import VECTOR_VERSION, KnowledgeIndex, augment

PROFILES = {
    "baseline": {"math": "", "coding": ""},
    "guided": {
        "math": (
            "Check arithmetic and signs, use exact fractions when possible, "
            "and verify the result before returning the requested format."
        ),
        "coding": (
            "Check the specified signature, boundary values and negative inputs. "
            "Keep the implementation within the requested Python subset."
        ),
    },
}


def load_development_suite() -> tuple[dict, str]:
    raw = files("ark.evaluation").joinpath("data/specialist_dev.json").read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def prompt_for(case: dict, profile: str) -> str:
    hint = PROFILES["guided" if profile == "retrieval" else profile][case["domain"]]
    return f"{hint}\n\n{case['prompt']}" if hint else case["prompt"]


def evaluate(
    engine: Intelligence,
    cases: list[dict],
    profile: str,
    knowledge: KnowledgeIndex | None = None,
) -> list[dict]:
    if profile == "retrieval" and knowledge is None:
        knowledge = KnowledgeIndex.bundled()
    rows = []
    for case in cases:
        engine.reset()
        before = perf_counter()
        response = None
        error = None
        verdict = None
        matches = ()
        try:
            prompt = prompt_for(case, profile)
            mode = TaskMode(case["mode"])
            if profile == "retrieval" and knowledge is not None:
                matches = knowledge.search(case["prompt"], case["domain"])
                while matches:
                    candidate = augment(prompt, matches)
                    try:
                        engine.context.prepare(
                            system_instruction(mode), (), candidate, engine.generation.max_tokens
                        )
                    except ContextBudgetError:
                        matches = matches[:-1]
                        continue
                    prompt = candidate
                    break
            response = engine.chat(prompt, mode)
            verdict = score(response.text, case)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        rows.append({
            "id": case["id"],
            "domain": case["domain"],
            "topic": case["topic"],
            "passed": verdict.passed if verdict else False,
            "reason": error or (verdict.reason if verdict else "no_result"),
            "runtime_error": error,
            "response": response.text if response else None,
            "retrieved": [
                {"id": match.note.id, "similarity": match.similarity, "source": match.note.source}
                for match in matches
            ],
            "latency_seconds": perf_counter() - before,
            "tokens_per_second_estimate": (
                response.tokens_per_second_estimate if response else None
            ),
        })
    return rows


def summarize(rows: list[dict]) -> dict:
    result = {}
    for domain in ("math", "coding"):
        group = [row for row in rows if row["domain"] == domain]
        passed = sum(row["passed"] for row in group)
        result[domain] = {
            "passed": passed,
            "total": len(group),
            "pass_rate": passed / len(group) if group else None,
        }
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", choices=(*PROFILES, "retrieval"), default="baseline")
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error("output already exists; use a new path to preserve earlier results")
    config = load_config(args.config)
    if config.backend != "llama-cpp" or not config.model_path:
        parser.error("a real local GGUF model is required")
    model_path = Path(config.model_path).expanduser()
    with model_path.open("rb") as handle:
        weights_hash = hashlib.file_digest(handle, "sha256").hexdigest()
    suite, suite_hash = load_development_suite()
    engine = local_engine(config)
    started = perf_counter()
    knowledge = KnowledgeIndex.bundled() if args.profile == "retrieval" else None
    rows = evaluate(engine, suite["cases"], args.profile, knowledge)
    try:
        ram = peak_ram_mib()
    except OSError:
        ram = None
    report = {
        "schema_version": 1,
        "measurement_kind": "real_local_cpu_development",
        "official_gate": False,
        "held_out": False,
        "suite_id": suite["suite_id"],
        "suite_sha256": suite_hash,
        "implementation_sha256": source_hash((
            "evaluation/specialist.py", "evaluation/scoring.py", "evaluation/coding.py",
            "evaluation/specialist_knowledge.py",
            "intelligence/engine.py", "intelligence/context.py", "intelligence/policy.py",
            "intelligence/contracts.py", "intelligence/runtime.py", "models.py", "config.py",
        )),
        "timestamp": datetime.now(UTC).isoformat(),
        "profile": args.profile,
        "knowledge": (
            {"corpus_sha256": knowledge.digest, "vector_version": VECTOR_VERSION}
            if knowledge else None
        ),
        "model": {"name": model_path.name, "sha256": weights_hash},
        "configuration": {
            "context_size": config.context_size,
            "threads": config.threads,
            "generation": asdict(config.generation),
        },
        "domains": summarize(rows),
        "elapsed_seconds": perf_counter() - started,
        "peak_ram_mib": ram,
        "cases": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps(report["domains"], indent=2))
    print(f"Development report: {args.output}")
    return int(any(row["runtime_error"] for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
