"""Rule engine for applying transformation rules to records."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


_INDUSTRY_CODES: dict[str, str] = {
    "0001": "Manufacturing", "0002": "Retail", "0003": "Technology",
    "0004": "Logistics",     "MFG": "Manufacturing", "TRN": "Transportation",
    "TEC": "Technology",     "RET": "Retail",
}

_PRIORITY_MAP: dict[int, str] = {1: "CRITICAL", 2: "HIGH", 3: "MEDIUM", 4: "LOW", 5: "LOW"}
_STATE_MAP:    dict[int, str] = {1: "OPEN", 2: "IN_PROGRESS", 3: "ON_HOLD", 6: "RESOLVED", 7: "CLOSED"}
_IMPACT_MAP:   dict[int, str] = {1: "High", 2: "Medium", 3: "Low"}
_URGENCY_MAP:  dict[int, str] = {1: "High", 2: "Medium", 3: "Low"}
_COUNTRY_NAMES: dict[str, str] = {
    "United States": "US", "United Kingdom": "GB", "Germany": "DE",
    "France": "FR", "Japan": "JP", "Canada": "CA", "Australia": "AU",
}
_PAYMENT_METHODS: dict[str, str] = {"A": "ACH", "W": "WIRE", "C": "CHECK"}


def apply_rule(rule: str, record: dict, source_field: str | None, system: str) -> Any:
    """Apply a single named transformation rule to produce an output value."""
    raw = None
    if source_field and ":" in source_field:
        parts = source_field.split(":", 1)
        obj = record.get(parts[0])
        raw = obj.get(parts[1]) if isinstance(obj, dict) else None
    elif source_field:
        raw = record.get(source_field)

    if rule == "direct":
        return raw
    if rule.startswith("prefix:"):
        prefix = rule.split(":", 1)[1]
        return f"{prefix}{raw}" if raw is not None else None
    if rule.startswith("constant:"):
        return rule.split(":", 1)[1]
    if rule == "concat_name1_name2":
        n1 = record.get("NAME1", "")
        n2 = record.get("NAME2", "")
        return f"{n1} - {n2}" if n2 else n1
    if rule == "sap_dats_to_iso":
        if raw and len(str(raw)) == 8:
            try:
                dt = datetime.strptime(str(raw), "%Y%m%d")
                return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                return str(raw)
        return str(raw) if raw else None
    if rule == "sap_dats_time_to_iso":
        date_str = str(record.get("LAUFD", ""))
        time_str = str(record.get("LAUFT", "000000"))
        if date_str and len(date_str) == 8:
            try:
                dt = datetime.strptime(date_str + time_str.ljust(6, "0"), "%Y%m%d%H%M%S")
                return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                pass
        return None
    if rule == "ensure_utc_suffix":
        s = str(raw) if raw else ""
        return (s + "Z") if s and not s.endswith("Z") else s or None
    if rule == "current_timestamp":
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if rule == "industry_code_lookup":
        return _INDUSTRY_CODES.get(str(raw), str(raw) if raw else None)
    if rule == "sap_status_flags":
        if record.get("LOEVM") == "X":
            return "DELETED"
        if record.get("SPERR") == "X":
            return "BLOCKED"
        return "ACTIVE"
    if rule == "snowflake_source_label":
        src = record.get("SOURCE_SYSTEM", "")
        return f"Snowflake (via {src})"
    if rule == "country_name_to_iso":
        return _COUNTRY_NAMES.get(str(raw), str(raw) if raw else None)
    if rule == "sfdc_type_to_status":
        return "ACTIVE"
    if rule == "no_email_on_account":
        return None
    if rule == "priority_int_to_severity":
        return _PRIORITY_MAP.get(raw, str(raw) if raw is not None else None)
    if rule == "state_int_to_status":
        return _STATE_MAP.get(raw, str(raw) if raw is not None else None)
    if rule == "combine_cat_subcat":
        cat = record.get("category", "")
        sub = record.get("subcategory", "")
        return f"{cat} / {sub}" if sub else cat
    if rule == "json_extract":
        return raw
    if rule == "sap_payment_method":
        return _PAYMENT_METHODS.get(str(raw), str(raw) if raw else "UNKNOWN")
    if rule == "sap_payment_status":
        return "PROPOSED" if record.get("XVORL") == "X" else "EXECUTED"
    if rule == "collect_unmapped":
        return _build_metadata(record, system)

    return raw


def _build_metadata(record: dict, system: str) -> dict:
    meta: dict[str, Any] = {}
    sys = system.lower()

    if sys == "sap":
        _pick = {"MANDT": "sap_client", "NAME2": "name_line_2", "TELFX": "fax",
                 "STCEG": "vat_number", "KTOKD": "account_group",
                 "ERNAM": "created_by", "SPRAS": "language"}
        for src, key in _pick.items():
            v = record.get(src)
            if v not in (None, ""):
                meta[key] = v
    elif sys == "sap_payments":
        for src, key in {"ZBUKR": "company_code", "LIFNR": "vendor", "LAUFI": "payment_run_id", "EMPFB": "bank_account", "ZNME2": "payee_name_2"}.items():
            v = record.get(src)
            if v not in (None, ""):
                meta[key] = v
    elif sys == "servicenow":
        meta["impact"]  = _IMPACT_MAP.get(record.get("impact"), "")
        meta["urgency"] = _URGENCY_MAP.get(record.get("urgency"), "")
        meta["cmdb_ci"] = record.get("cmdb_ci", "")
        meta["sys_created_by"] = record.get("sys_created_by", "")
        if record.get("closed_at"):
            meta["closed_at"] = record["closed_at"]
    elif sys == "snowflake":
        meta["segment"]         = record.get("CUSTOMER_SEGMENT", "")
        meta["revenue_usd"]     = record.get("TOTAL_REVENUE_USD")
        meta["last_order_date"] = record.get("LAST_ORDER_DATE")
        meta["nps_score"]       = record.get("NPS_SCORE")
        meta["tags"]            = record.get("TAGS", [])
        if record.get("SHIPPING_ADDRESS"):
            meta["shipping_address"] = record["SHIPPING_ADDRESS"]
        if record.get("METADATA"):
            meta["source_metadata"] = record["METADATA"]
    elif sys == "salesforce":
        _pick = {
            "AnnualRevenue": "annual_revenue", "NumberOfEmployees": "employee_count",
            "Website": "website", "Fax": "fax", "OwnerId": "sfdc_owner",
            "Customer_Tier__c": "tier", "SAP_Customer_ID__c": "sap_customer_id",
            "NPS_Score__c": "nps_score", "Contract_End_Date__c": "contract_end",
        }
        for src, key in _pick.items():
            v = record.get(src)
            if v not in (None, ""):
                meta[key] = v

    return {k: v for k, v in meta.items() if v not in (None, "")}


def set_nested(obj: dict, dot_path: str, value: Any) -> None:
    """Set a value in a dict using a dot-separated path (e.g. 'address.city')."""
    parts = dot_path.split(".")
    for part in parts[:-1]:
        obj = obj.setdefault(part, {})
    obj[parts[-1]] = value


def transform_row(row: dict, mapping: dict, system: str) -> dict:
    """Transform a single source row using the mapping."""
    result: dict = {}
    for fm in mapping.get("field_mappings", []):
        value = apply_rule(
            rule=fm.get("transformation", "direct"),
            record=row,
            source_field=fm.get("source_field"),
            system=system,
        )
        set_nested(result, fm["target_field"], value)
    return result
