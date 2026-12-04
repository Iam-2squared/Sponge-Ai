from ark.evaluation.specialist import evaluate, load_development_suite, prompt_for
from ark.evaluation.specialist_knowledge import KnowledgeIndex, augment, cosine, vector
from ark.intelligence import Capabilities, Intelligence, TaskMode
from ark.intelligence.policy import system_instruction
from ark.models import EchoBackend, GenerationConfig


def test_sparse_vectors_and_cosine():
    assert cosine(vector("fraction denominator"), vector("fraction denominator")) == 1
    assert cosine(vector("fraction"), vector("python")) == 0
    assert cosine(vector(""), vector("python")) == 0


def test_retrieval_domain_and_bilingual_query():
    index = KnowledgeIndex.bundled()
    assert len(index.digest) == 64
    assert index.search("分数 通分 約分", "math")[0].note.id == "math-fractions"
    assert index.search("polynomial derivative", "math")[0].note.id == "math-derivative"
    assert all(m.note.domain == "coding" for m in index.search("python floor division", "coding"))
    assert index.search("!? 123", "math") == ()
    assert index.search("python floor division", "coding") == index.search(
        "python floor division", "coding"
    )


def test_augment_preserves_question_and_does_not_inject_expected_answer():
    index = KnowledgeIndex.bundled()
    prompt = "Compute 5/6 - 7/15. Return only a fraction."
    matches = index.search("fraction subtraction", "math")
    result = augment(prompt, matches)
    assert result.endswith(prompt)
    assert "math-fractions" in result
    assert "11/30" not in result
    assert augment(prompt, ()) == prompt


def test_retrieval_profile_records_used_notes():
    engine = Intelligence(
        EchoBackend(), Capabilities(4096, True, "test"),
        generation=GenerationConfig(max_tokens=128),
    )
    case = dict(load_development_suite()[0]["cases"][1])
    case["prompt"] = "Compute this fraction using a common denominator: 5/6 - 7/15."
    row = evaluate(engine, [case], "retrieval")[0]
    assert row["runtime_error"] is None
    assert row["retrieved"]
    assert row["retrieved"][0]["id"] == "math-fractions"
    assert not row["passed"]  # Echo is not a measured model.


def test_retrieval_respects_context_budget():
    case = dict(load_development_suite()[0]["cases"][1])
    case["prompt"] = "Compute this fraction using a common denominator: 5/6 - 7/15."
    generation = GenerationConfig(max_tokens=128)
    roomy = Intelligence(EchoBackend(), Capabilities(4096, True, "test"), generation=generation)
    prepared = roomy.context.prepare(
        system_instruction(TaskMode.CONCISE), (), prompt_for(case, "retrieval"), 128
    )
    capacity = prepared.prompt_tokens_estimate + 128 + prepared.safety_margin
    engine = Intelligence(
        EchoBackend(), Capabilities(capacity, True, "test"), generation=generation
    )
    row = evaluate(engine, [case], "retrieval")[0]
    assert row["runtime_error"] is None
    assert row["retrieved"] == []
