import sys, os
sys.path.insert(0, os.path.abspath("."))
import requests
import time
import json
from backend.app.engines.real_estate.land_intelligence import get_all_parcels

BASE_URL = "http://localhost:8000"

def test_budget(budget):
    payload = {
        "parcel_id": "PUNE-001",
        "quantum": {
            "budget_crore": budget,
            "qaoa_depth_p": 2,
            "qaoa_shots": 2048,
            "seed": 42,
            "include_classical": True
        }
    }

    t0 = time.perf_counter()
    try:
        resp = requests.post(f"{BASE_URL}/api/workspace/quantum/run", json=payload, timeout=40)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return resp.status_code, resp.json() if resp.status_code == 200 else resp.text, elapsed_ms
    except requests.exceptions.Timeout:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return 408, "TIMEOUT (>40s)", elapsed_ms
    except Exception as e:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return 500, str(e), elapsed_ms

def main():
    parcels = get_all_parcels()
    total_cost = sum(p.price_crore for p in parcels)
    cheapest = min(p.price_crore for p in parcels) # 8.8 Cr (Mamurdi)
    print(f"Catalog Summary: 8 parcels, Total Cost = ₹{total_cost:.2f} Cr, Cheapest = ₹{cheapest:.2f} Cr")

    test_cases = [
        # 11 Reported budgets
        ("Reported 15 Cr", 15.0),
        ("Reported 25 Cr", 25.0),
        ("Reported 40 Cr", 40.0),
        ("Reported 60 Cr", 60.0),
        ("Reported 80 Cr", 80.0),
        ("Reported 94.7 Cr (Exact Catalog)", 94.7),
        ("Reported 100 Cr", 100.0),
        ("Reported 250 Cr", 250.0),
        ("Reported 500 Cr", 500.0),
        ("Reported 1500 Cr", 1500.0),
        ("Reported 4000 Cr", 4000.0),

        # Edge cases requested
        ("Zero Budget (0.0 Cr)", 0.0),
        ("Negative Budget (-10.0 Cr)", -10.0),
        ("Below Cheapest (3.0 Cr < 8.8 Cr)", 3.0),
        ("Exact Asset Cost (8.8 Cr - Mamurdi)", 8.8),
        ("Slightly Below Boundary (8.7 Cr)", 8.7),
        ("Slightly Above Boundary (8.9 Cr)", 8.9),
        ("Extreme Surplus (6000.0 Cr)", 6000.0),
    ]

    print("\n" + "="*95)
    print(f"{'Label':<35} | {'Budget':<10} | {'Status':<6} | {'Time (ms)':<10} | {'Feasible?':<10} | {'QAOA Selected'}")
    print("="*95)

    for label, b in test_cases:
        status, res, t_ms = test_budget(b)
        if status == 200:
            qaoa_sol = res.get("qaoa_solution", {})
            feasible = "YES" if qaoa_sol.get("feasible") else "NO"
            sel = [p["name"] for p in qaoa_sol.get("selected_parcels", [])]
            sel_str = f"{len(sel)} parcels: {', '.join(sel[:2])}..." if sel else "0 parcels"
            print(f"{label:<35} | ₹{b:<9.1f} | {status:<6} | {t_ms:<10.1f} | {feasible:<10} | {sel_str}")
        else:
            # Error or validation rejection
            err_msg = str(res)[:45].replace("\n", " ")
            print(f"{label:<35} | ₹{b:<9.1f} | {status:<6} | {t_ms:<10.1f} | {'REJECTED':<10} | {err_msg}")

if __name__ == "__main__":
    main()
