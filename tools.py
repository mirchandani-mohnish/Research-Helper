import json
from pathlib import Path

RUNS = Path(__file__).parent / "runs"


def list_runs() -> list[str]:
    """List all experiment runs."""
    return sorted(p.name for p in RUNS.iterdir() if p.is_dir())


def compare_to_baseline(run_id: str) -> dict:
    """Compare one run's metrics with the baseline."""
    if run_id not in list_runs():
        return {"error": f"{run_id} not found"}

    run = json.loads((RUNS / run_id / "metrics.json").read_text())
    base = json.loads((RUNS / "baseline" / "metrics.json").read_text())

    result = {"source": f"runs/{run_id}/metrics.json"}
    for name in base:
        result[name] = {
            "run": run[name],
            "baseline": base[name],
            "diff": round(run[name] - base[name], 4),
        }
    return result


if __name__ == "__main__":
    print(list_runs())
    print(compare_to_baseline("run_012"))
    print(compare_to_baseline("run_999"))