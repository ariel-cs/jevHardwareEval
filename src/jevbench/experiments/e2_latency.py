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


def choose_text(texts: list[str], index: int, cache_mode: str) -> str:
    if cache_mode == "repeat":
        return texts[0]
    if cache_mode == "distinct":
        return texts[index % len(texts)]
    raise ValueError(f"unknown cache mode: {cache_mode}")


def load_texts(data_dir, text_size: str) -> list[str]:
    from pathlib import Path

    paths = sorted(Path(data_dir, "texts").glob(f"{text_size}_*.txt"))
    if not paths:
        raise FileNotFoundError(f"no {text_size} texts under {data_dir}")
    return [path.read_text(encoding="utf-8") for path in paths]


def shuffle_scenarios(scenarios: list[Scenario], seed: int) -> list[Scenario]:
    import random

    shuffled = list(scenarios)
    random.Random(seed).shuffle(shuffled)
    return shuffled


def cooldown(seconds: float = COOLDOWN_S, sleep_fn=None) -> None:
    import time

    sleep_fn = sleep_fn or time.sleep
    if seconds > 0:
        sleep_fn(seconds)


def throughput(
    client, texts: list[str], n_questions: int, duration_s: float = THROUGHPUT_S
) -> float:
    """Sequential requests completed per second during ``duration_s``."""
    import time

    questions = make_questions(n_questions)
    deadline = time.perf_counter() + duration_s
    completed = 0
    index = 0
    while time.perf_counter() < deadline:
        client.decide(texts[index % len(texts)], questions)
        completed += 1
        index += 1
    return completed / duration_s
