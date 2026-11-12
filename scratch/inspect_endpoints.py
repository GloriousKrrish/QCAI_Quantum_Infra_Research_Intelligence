import urllib.request
import json

def get_json(url):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode('utf-8'))

def post_json(url, payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode('utf-8'))

print("--- Parcels ---")
parcels = get_json('http://localhost:8000/api/parcels')
print(f"Total parcels: {len(parcels)}")
p1 = parcels[0]
print(f"P1: {p1['id']} {p1['name']}, Price: {p1['price_crore']} Cr, Area: {p1['area_acres']} Acres")

print("\n--- Feasibility ---")
feas = post_json('http://localhost:8000/api/intelligence/evaluate-parcel', {"parcel_id": "PUNE-001"})
print("Feasibility evaluated:", feas.get('parcel_name'), "Score:", feas.get('score'), "Decision:", feas.get('decision'))

print("\n--- Development Scenario ---")
scen = post_json('http://localhost:8000/api/development/scenario/generate', {
    "parcel_id": "PUNE-001",
    "typology": "commercial_office",
    "target_fsi": 2.0
})
print("Scenario ID:", scen.get('scenario_id'), "Achieved FSI:", scen.get('fsi'), "BUA m2:", scen.get('total_bua_sqm'), "BUA sqft:", scen.get('achieved_bua_sqft'))

print("\n--- Cost Estimation ---")
cost = post_json('http://localhost:8000/api/development/cost/estimate', {
    "parcel_id": "PUNE-001",
    "scenario_id": scen.get('scenario_id'),
    "total_bua_sqm": scen.get('total_bua_sqm')
})
print("Total Capex: Rs.", cost.get('total_cost_cr'), "Cr, Rate:", cost.get('cost_per_sqft_inr'), "/sqft")

print("\n--- Project Schedule ---")
sched = post_json('http://localhost:8000/api/development/project/schedule', {
    "scenario_id": scen.get('scenario_id'),
    "total_bua_sqm": scen.get('total_bua_sqm'),
    "soil_borehole_report_available": True
})
print("Total Duration Months:", sched.get('total_duration_months'), "Critical path tasks:", len(sched.get('critical_path', [])))

print("\n--- Financial Model ---")
fin = post_json('http://localhost:8000/api/intelligence/financial-model', {
    "parcel_id": "PUNE-001",
    "discount_rate": 0.12,
    "exit_cap_rate": 0.085,
    "construction_cost_sqft": cost.get('cost_per_sqft_inr', 3200)
})
print("Financial NPV: Rs.", fin.get('npv_crore'), "Cr, IRR:", fin.get('irr_percent'), "%, ROI:", fin.get('baseline_roi_percent'), "%")

