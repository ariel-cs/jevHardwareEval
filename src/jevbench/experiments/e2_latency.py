"""E2: latency and throughput across threads, text size and question count."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    threads: int
    text_size: str
    n_questions: int
    cache_mode: str = "distinct"

    @property
    def key(self) -> str:
        return f"t{self.threads}_{self.text_size}_q{self.n_questions}_{self.cache_mode}"


def build_scenarios(
    logical_cores: int,
    text_sizes: tuple[str, ...] = ("short", "long"),
    question_counts: tuple[int, ...] = (1, 3),
) -> list[Scenario]:
    """Build the factorial matrix, never exceeding the logical core count."""
    threads: list[int] = []
    for requested in (2, 4, 8, "all"):
        value = logical_cores if requested == "all" else min(int(requested), logical_cores)
        if value not in threads:
            threads.append(value)

    scenarios: list[Scenario] = []
    for thread_count in threads:
        for text_size in text_sizes:
            for n_questions in question_counts:
                scenarios.append(Scenario(thread_count, text_size, n_questions, "distinct"))
            scenarios.append(Scenario(thread_count, text_size, 1, "repeat"))
    return scenarios


WARMUP = 3
REPEATS = 30
COOLDOWN_S = 20.0
THROUGHPUT_S = 60.0


def make_questions(n: int) -> list[dict[str, str]]:
    return [
        {"type": "yesno", "text": f"Is statement {index + 1} supported by the text?"}
        for index in range(n)
    ]


def warmup(client, texts: list[str], n_questions: int, warmup_n: int = WARMUP) -> None:
    questions = make_questions(n_questions)
    for index in range(warmup_n):
        client.decide(texts[index % len(texts)], questions)
