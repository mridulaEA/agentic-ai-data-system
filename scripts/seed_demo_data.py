"""Seed all enterprise systems through the pipeline."""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent.parent))

import requests

BASE = "http://localhost:8000"

PIPELINES = [
    {"connector": "sap", "target_schema": "unified_customer"},
    {"connector": "snowflake", "target_schema": "unified_customer"},
    {"connector": "salesforce", "target_schema": "unified_customer"},
    {"connector": "servicenow", "target_schema": "unified_incident"},
    {"connector": "sap_payments", "target_schema": "unified_payment"},
]


def main():
    print("Seeding demo data...\n")
    for p in PIPELINES:
        print(f"  Running: {p['connector']} -> {p['target_schema']}")
        try:
            resp = requests.post(f"{BASE}/api/pipeline/run", json=p)
            if resp.ok:
                result = resp.json()
                print(f"    Records: {result.get('records_transformed', 0)} | Quality: {result.get('quality_score', 0):.1%} | Indexed: {result.get('records_indexed', 0)}")
            else:
                print(f"    FAILED: {resp.status_code} {resp.text[:200]}")
        except Exception as e:
            print(f"    ERROR: {e}")
    print("\nDone! Visit http://localhost:8000 to explore.")


if __name__ == "__main__":
    main()
