from jevbench.experiments.e2_latency import (
    Scenario,
    build_scenarios,
    choose_text,
    shuffle_scenarios,
    summarize_scenario,
)


def test_build_scenarios_covers_factorial_matrix():
    scenarios = build_scenarios(8)
    assert len(scenarios) == 18
    keys = {scenario.key for scenario in scenarios}
    assert "t2_short_q1_distinct" in keys
    assert "t8_long_q3_distinct" in keys
    assert "t2_short_q1_repeat" in keys
    assert all(scenario.threads <= 8 for scenario in scenarios)


def test_build_scenarios_dedupes_threads_above_logical_cores():
    scenarios = build_scenarios(2)
    assert {scenario.threads for scenario in scenarios} == {2}
    assert len(scenarios) == 6


def test_shuffle_is_deterministic_with_seed():
    scenarios = build_scenarios(8)
    first = [scenario.key for scenario in shuffle_scenarios(scenarios, 42)]
    second = [scenario.key for scenario in shuffle_scenarios(scenarios, 42)]
    assert first == second
    assert sorted(first) == sorted(scenario.key for scenario in scenarios)


def test_choose_text_modes():
    texts = ["a", "b", "c"]
    assert choose_text(texts, 4, "distinct") == "b"
    assert choose_text(texts, 4, "repeat") == "a"


def test_summarize_scenario_reports_summary_and_ci():
    scenario = Scenario(4, "short", 1)
    result = summarize_scenario(scenario, [10.0, 11.0, 12.0, 13.0], throughput_rps=9.5)
    assert result["key"] == "t4_short_q1_distinct"
    assert result["summary"]["n"] == 4
    assert result["summary"]["p50"] == 11
    assert result["median_ci95_ms"][0] <= 11 <= result["median_ci95_ms"][1]
    assert result["throughput_rps"] == 9.5
