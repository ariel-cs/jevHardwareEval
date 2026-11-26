"""E3: RSS across the phases of a run."""

from __future__ import annotations


def phases_from_samples(
    idle_mb: float,
    first_long_mb: float,
    cache_full_mb: float,
    peak_mb: float,
) -> list[dict]:
    return [
        {"name": "idle", "rss_mb": round(idle_mb, 1)},
        {"name": "first_long_request", "rss_mb": round(first_long_mb, 1)},
        {"name": "cache_full", "rss_mb": round(cache_full_mb, 1)},
        {"name": "peak", "rss_mb": round(peak_mb, 1)},
    ]


def run_e3(
    machine_id: str,
    binary: str,
    data_dir,
    model_dir: str | None = None,
    port: int = 8017,
    seed: int = 42,
    timeout: float = 120.0,
    max_cache_texts: int = 50,
    run_id: str | None = None,
    start_fn=None,
    stop_fn=None,
    client_cls=None,
    rss_fn=None,
    free_ram_fn=None,
    total_ram_fn=None,
) -> dict:
    import psutil

    from jevbench.client import JevClient
    from jevbench.experiments import make_envelope, new_run_id, utc_now
    from jevbench.experiments.e2_latency import load_texts, make_questions
    from jevbench.process import rss_mb, start_server, stop_server

    start_fn = start_fn or start_server
    stop_fn = stop_fn or stop_server
    client_cls = client_cls or JevClient
    rss_fn = rss_fn or rss_mb
    free_ram_fn = free_ram_fn or (lambda: psutil.virtual_memory().available / 1024**3)
    total_ram_fn = total_ram_fn or (lambda: psutil.virtual_memory().total / 1024**3)

    run_id = run_id or new_run_id()
    started_utc = utc_now()
    long_texts = load_texts(data_dir, "long")
    short_texts = load_texts(data_dir, "short")
    divider = 1.0
    before_free = free_ram_fn()
    proc = None
    try:
        proc, _health = start_fn(binary, model_dir, None, port, timeout)
        idle = rss_fn(proc.pid)
        client = client_cls(base_url=f"http://127.0.0.1:{port}", timeout=timeout)
        try:
            client.decide(long_texts[0], make_questions(1))
            first_long = rss_fn(proc.pid)
            previous = first_long
            for index, text in enumerate(long_texts[:max_cache_texts]):
                client.decide(text, make_questions(1))
                current = rss_fn(proc.pid)
                if abs(current - previous) < 0.01 * divider:
                    break
                previous = current
            cache_full = previous
        finally:
            client.close()
    finally:
        if proc is not None:
            stop_fn(proc)

    phases = phases_from_samples(
        idle, first_long, cache_full, max(cache_full, first_long, idle)
    )
    phases = compare_with_vendor(phases, total_ram_fn())
    data = {
        "phases": phases,
        "ram_free_gb_before": round(before_free, 2),
        "ram_free_gb_after": round(free_ram_fn(), 2),
        "ram_total_gb": round(total_ram_fn(), 1),
        "n_long_texts_loaded": index + 1 if "index" in locals() else 1,
    }
    config = {"max_cache_texts": max_cache_texts, "seed": seed}
    jev = {"binary_version": None, "model_sha256": None, "variant": "openvino_int8"}
    return make_envelope("e3_memory", machine_id, run_id, seed, config, jev, started_utc, data)


VENDOR_REFERENCE_MB = {"idle": 1000.0, "cache_full": 1400.0}


def compare_with_vendor(phases: list[dict], total_ram_gb: float) -> list[dict]:
    """Annotate each phase with the vendor reference and its share of RAM."""
    enriched = []
    for phase in phases:
        item = dict(phase)
        reference = VENDOR_REFERENCE_MB.get(phase["name"])
        item["vendor_reference_mb"] = reference
        item["delta_vs_vendor_mb"] = (
            round(phase["rss_mb"] - reference, 1) if reference is not None else None
        )
        item["pct_total_ram"] = round(phase["rss_mb"] / (total_ram_gb * 1024) * 100, 2)
        enriched.append(item)
    return enriched
