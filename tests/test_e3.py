from jevbench.experiments.e3_memory import compare_with_vendor, phases_from_samples


def test_phases_are_rounded_and_ordered():
    phases = phases_from_samples(1000.04, 1200.06, 1400.01, 1410.09)
    assert [phase["name"] for phase in phases] == [
        "idle",
        "first_long_request",
        "cache_full",
        "peak",
    ]
    assert phases[0]["rss_mb"] == 1000.0
    assert phases[-1]["rss_mb"] == 1410.1


def test_compare_with_vendor_adds_reference_and_share():
    phases = phases_from_samples(1000, 1200, 1400, 1410)
    enriched = compare_with_vendor(phases, total_ram_gb=32)
    assert enriched[0]["vendor_reference_mb"] == 1000.0
    assert enriched[0]["delta_vs_vendor_mb"] == 0.0
    assert enriched[1]["vendor_reference_mb"] is None
    assert enriched[-1]["pct_total_ram"] == round(1410 / (32 * 1024) * 100, 2)
