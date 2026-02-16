"""CLI end-to-end demo — run all pipelines and query the CashApp agent."""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent.parent))

import requests
import json

BASE = "http://localhost:8000"


def main():
    print("=" * 60)
    print("  Agentic AI Data System — End-to-End Demo")
    print("=" * 60)

    # 1. Check health
    print("\n[1] Health Check")
    resp = requests.get(f"{BASE}/api/health")
    print(f"    {resp.json()}")

    # 2. List connectors
    print("\n[2] Available Connectors")
    resp = requests.get(f"{BASE}/api/connectors")
    for c in resp.json().get("connectors", []):
        print(f"    - {c['name']}: {c['system_type']} ({c['field_count']} fields)")

    # 3. Run pipelines
    pipelines = [
        ("sap", "unified_customer"),
        ("sap_payments", "unified_payment"),
        ("servicenow", "unified_incident"),
    ]
    print("\n[3] Running Pipelines")
    for connector, schema in pipelines:
        resp = requests.post(f"{BASE}/api/pipeline/run", json={"connector": connector, "target_schema": schema})
        if resp.ok:
            r = resp.json()
            print(f"    {connector} -> {schema}: {r['records_transformed']} records, quality={r['quality_score']:.1%}")
        else:
            print(f"    {connector} -> {schema}: FAILED")

    # 4. Knowledge base search
    print("\n[4] Knowledge Base Search: 'Acme Corporation'")
    resp = requests.get(f"{BASE}/api/knowledge/search", params={"q": "Acme Corporation", "top_k": 5})
    if resp.ok:
        for r in resp.json().get("fused_results", [])[:3]:
            print(f"    [{', '.join(r.get('sources', []))}] {r['text'][:100]}")

    # 5. CashApp Agent query
    print("\n[5] CashApp Agent: 'Find anomalous payments'")
    resp = requests.post(f"{BASE}/api/agents/cashapp/query", json={"query": "Find anomalous payments"})
    if resp.ok:
        r = resp.json()
        print(f"    Summary: {r['summary']}")
        print(f"    Records analyzed: {r['total_records_analyzed']}")
        for a in r.get("anomalies", [])[:5]:
            print(f"    - [{a['severity']}] {a['anomaly_type']}: {a['details'][:80]}")
        if r.get("analysis"):
            print(f"\n    Analysis:\n    {r['analysis'][:300]}")

    # 6. KB stats
    print("\n[6] Knowledge Base Stats")
    resp = requests.get(f"{BASE}/api/knowledge/stats")
    if resp.ok:
        print(f"    {json.dumps(resp.json(), indent=4)}")

    print("\n" + "=" * 60)
    print("  Demo complete! Visit http://localhost:8000")
    print("=" * 60)


if __name__ == "__main__":
    main()
