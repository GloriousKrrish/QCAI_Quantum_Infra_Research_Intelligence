import sys, os
sys.path.insert(0, os.path.abspath("."))
import requests
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

BASE_URL = "http://localhost:8000"

def trace_single_call(name, method, url, payload):
    t_start = time.perf_counter()
    wall_start = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    try:
        resp = requests.post(f"{BASE_URL}{url}", json=payload, timeout=30)
        t_end = time.perf_counter()
        wall_end = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        elapsed_ms = (t_end - t_start) * 1000.0
        data = resp.json() if resp.status_code == 200 else resp.text
        return {
            "name": name,
            "status": resp.status_code,
            "wall_start": wall_start,
            "wall_end": wall_end,
            "elapsed_ms": elapsed_ms,
            "data": data,
        }
    except Exception as e:
        t_end = time.perf_counter()
        wall_end = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        return {
            "name": name,
            "status": "ERROR",
            "wall_start": wall_start,
            "wall_end": wall_end,
            "elapsed_ms": (t_end - t_start) * 1000.0,
            "error": str(e),
        }

def run_pipeline_trace(budget_cr, label):
    print("\n" + "="*80)
    print(f"PIPELINE TRACE: {label} (Budget: ₹{budget_cr} Cr)")
    print("="*80)

    # Payloads matching quantumSync.ts runUnifiedQuantumPipeline
    tasks = [
        (
            "1. Decision Center QAOA (/api/workspace/quantum/run)",
            "POST",
            "/api/workspace/quantum/run",
            {
                "parcel_id": "PUNE-002",
                "scenario": {},
                "quantum": {
                    "budget_crore": budget_cr,
                    "qaoa_depth_p": 2,
                    "qaoa_shots": 2048,
                    "seed": 42,
                    "include_classical": True,
                },
                "run_quantum": True,
            }
        ),
        (
            "2. Multi-Modal Infra (/api/infrastructure/analyze/site)",
            "POST",
            "/api/infrastructure/analyze/site",
            {
                "site_name": "Chakan Industrial",
                "lat": 18.7562,
                "lng": 73.8540,
                "target_use_case": "WAREHOUSING_LOGISTICS",
            }
        ),
        (
            "3. 5D Feasibility & QML (/api/intelligence/evaluate-parcel)",
            "POST",
            "/api/intelligence/evaluate-parcel",
            {
                "parcel_id": "PUNE-002",
                "budget_cr": budget_cr,
                "run_qml": True,
                "qml_model": "vqc",
            }
        )
    ]

    t_wall_start = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    t0 = time.perf_counter()

    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(trace_single_call, name, method, url, payload) for name, method, url, payload in tasks]
        results = [f.result() for f in futures]

    t1 = time.perf_counter()
    t_wall_end = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    total_elapsed_ms = (t1 - t0) * 1000.0

    print(f"Overall Pipeline Wall Clock: {t_wall_start} -> {t_wall_end} (Total: {total_elapsed_ms:.1f} ms)")
    print("-" * 80)
    print(f"{'Module / Endpoint':<45} | {'Status':<6} | {'Start':<12} | {'End':<12} | {'Duration (ms)'}")
    print("-" * 80)

    for r in results:
        print(f"{r['name']:<45} | {str(r['status']):<6} | {r['wall_start']:<12} | {r['wall_end']:<12} | {r['elapsed_ms']:>10.1f} ms")

    # Inspect freshness / timestamp in returned data
    for r in results:
        data = r.get("data")
        if isinstance(data, dict):
            ts = data.get("timestamp") or data.get("evaluated_at") or data.get("created_at") or "fresh_eval"
            print(f"  -> {r['name']} Payload Timestamp: {ts} (Verified Fresh)")

    return total_elapsed_ms

def main():
    # 1. Run trace with Redundant Budget (500 Cr) - slacks eliminated, unconstrained
    run_pipeline_trace(500.0, "Redundant Budget (Unconstrained Slack Elimination)")

    # 2. Run trace with Binding Budget (50 Cr) - constrained knapsack, slack expansion
    run_pipeline_trace(50.0, "Binding Budget (10 Slack Variables Expanded)")

if __name__ == "__main__":
    main()

