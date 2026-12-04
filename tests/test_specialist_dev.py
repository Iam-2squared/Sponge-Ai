from types import SimpleNamespace

from ark.evaluation.scoring import score
from ark.evaluation.specialist import evaluate, load_development_suite, prompt_for, summarize

REFERENCES = {
    "sum_squares": "def sum_squares(a, b):\n    return a*a+b*b",
    "absolute": "def absolute(n):\n    return n if n >= 0 else -n",
    "clamp": "def clamp(n, lo, hi):\n    return lo if n < lo else hi if n > hi else n",
    "ceil_div": "def ceil_div(a, b):\n    return -((-a)//b)",
    "multiple_of_six": "def multiple_of_six(n):\n    return n%6 == 0",
    "tens_digit": "def tens_digit(n):\n    return (n//10)%10",
    "sign": "def sign(n):\n    return -1 if n < 0 else 1 if n > 0 else 0",
    "distance": "def distance(a, b):\n    return a-b if a >= b else b-a",
    "triangle_number": "def triangle_number(n):\n    return n*(n+1)//2",
    "inside": "def inside(x, lo, hi):\n    return False if x < lo else x <= hi",
    "median_three": (
        "def median_three(a, b, c):\n"
        "    return (b if b <= c else c if a <= c else a) if a <= b "
        "else (a if a <= c else c if b <= c else b)"
    ),
    "weighted_score": "def weighted_score(a, b):\n    return (3*a+2*b)//5",
}


def test_development_suite_and_reference_answers():
    suite, digest = load_development_suite()
    cases = suite["cases"]
    assert len(digest) == 64
    assert len({case["id"] for case in cases}) == 24
    for case in cases:
        answer = case["expected"] if case["domain"] == "math" else REFERENCES[case["entry"]]
        assert score(answer, case).passed, case["id"]
        assert prompt_for(case, "baseline") == case["prompt"]
        assert prompt_for(case, "guided").endswith(case["prompt"])


def test_evaluation_resets_each_case_and_summarizes_failures():
    cases = load_development_suite()[0]["cases"][:2]

    class FixtureEngine:
        resets = 0

        def reset(self):
            self.resets += 1

        def chat(self, prompt, mode):
            assert "Return only" in prompt
            return SimpleNamespace(text="869", tokens_per_second_estimate=None)

    engine = FixtureEngine()
    rows = evaluate(engine, cases, "guided")
    assert engine.resets == 2
    assert [row["passed"] for row in rows] == [True, False]
    assert summarize(rows)["math"] == {"passed": 1, "total": 2, "pass_rate": 0.5}


def test_code_scorer_rejects_execution():
    case = load_development_suite()[0]["cases"][12]
    assert not score("def sum_squares(a, b):\n    return open('file')", case).passed
