"""Built-in heuristic mappings for known source-target pairs."""
from __future__ import annotations


def _heuristic_sap_to_customer() -> dict:
    return {
        "source_system": "SAP ERP (S/4HANA)",
        "source_table": "KNA1",
        "target_schema": "unified_customer",
        "confidence_score": 0.94,
        "field_mappings": [
            {"target_field": "customer_id",      "source_field": "KUNNR",     "transformation": "prefix:SAP-",                   "example_input": "0000012345",             "example_output": "SAP-0000012345"},
            {"target_field": "display_name",     "source_field": "NAME1",     "transformation": "concat_name1_name2",             "example_input": "Acme Corporation",       "example_output": "Acme Corporation"},
            {"target_field": "email",            "source_field": "SMTP_ADDR", "transformation": "direct",                         "example_input": "procurement@acme-corp.com","example_output": "procurement@acme-corp.com"},
            {"target_field": "phone",            "source_field": "TELF1",     "transformation": "direct",                         "example_input": "+1-313-555-0100",        "example_output": "+1-313-555-0100"},
            {"target_field": "address.street",   "source_field": "STRAS",     "transformation": "direct",                         "example_input": "123 Industrial Pkwy",    "example_output": "123 Industrial Pkwy"},
            {"target_field": "address.city",     "source_field": "ORT01",     "transformation": "direct",                         "example_input": "Detroit",                "example_output": "Detroit"},
            {"target_field": "address.state",    "source_field": "REGIO",     "transformation": "direct",                         "example_input": "MI",                     "example_output": "MI"},
            {"target_field": "address.postal_code","source_field":"PSTLZ",    "transformation": "direct",                         "example_input": "48201",                  "example_output": "48201"},
            {"target_field": "address.country",  "source_field": "LAND1",     "transformation": "direct",                         "example_input": "US",                     "example_output": "US"},
            {"target_field": "industry",         "source_field": "BRSCH",     "transformation": "industry_code_lookup",            "example_input": "0001",                   "example_output": "Manufacturing"},
            {"target_field": "status",           "source_field": "LOEVM",     "transformation": "sap_status_flags",               "example_input": "",                       "example_output": "ACTIVE"},
            {"target_field": "source_system",    "source_field": None,        "transformation": "constant:SAP ERP",               "example_input": None,                     "example_output": "SAP ERP"},
            {"target_field": "source_record_id", "source_field": "KUNNR",     "transformation": "direct",                         "example_input": "0000012345",             "example_output": "0000012345"},
            {"target_field": "created_at",       "source_field": "ERDAT",     "transformation": "sap_dats_to_iso",                "example_input": "20230115",               "example_output": "2023-01-15T00:00:00Z"},
            {"target_field": "updated_at",       "source_field": None,        "transformation": "current_timestamp",              "example_input": None,                     "example_output": "2026-02-12T00:00:00Z"},
            {"target_field": "metadata",         "source_field": None,        "transformation": "collect_unmapped",               "example_input": None,                     "example_output": {"vat_number": "US123456789", "account_group": "ZDOM"}},
        ],
        "unmapped_source_fields": [
            {"field": "MANDT",  "recommendation": "metadata (SAP client)"},
            {"field": "TELFX",  "recommendation": "metadata (fax number)"},
            {"field": "STCEG",  "recommendation": "metadata (VAT number)"},
            {"field": "KTOKD",  "recommendation": "metadata (account group)"},
            {"field": "ERNAM",  "recommendation": "metadata (created by)"},
            {"field": "SPRAS",  "recommendation": "metadata (language key)"},
        ],
        "warnings": [
            "SAP DATS format (YYYYMMDD) needs conversion to ISO 8601",
            "NAME2 may contain division info - concatenated with NAME1 when non-empty",
        ],
        "transformation_notes": "SAP KNA1 maps well to unified_customer. Key challenges: German-abbreviated field names, DATS date format, BRSCH industry-key lookup, and LOEVM/SPERR status flag logic.",
    }


def _heuristic_snow_to_customer() -> dict:
    return {
        "source_system": "Snowflake Data Cloud",
        "source_table": "ANALYTICS.CUSTOMER_360.CUSTOMER_PROFILE",
        "target_schema": "unified_customer",
        "confidence_score": 0.96,
        "field_mappings": [
            {"target_field": "customer_id",      "source_field": "CUSTOMER_KEY",           "transformation": "prefix:SF-",                "example_input": 100001,                       "example_output": "SF-100001"},
            {"target_field": "display_name",     "source_field": "FULL_NAME",              "transformation": "direct",                    "example_input": "Acme Corporation",            "example_output": "Acme Corporation"},
            {"target_field": "email",            "source_field": "EMAIL_ADDRESS",           "transformation": "direct",                    "example_input": "procurement@acme-corp.com",   "example_output": "procurement@acme-corp.com"},
            {"target_field": "phone",            "source_field": "PHONE_NUMBER",            "transformation": "direct",                    "example_input": "+1-313-555-0100",             "example_output": "+1-313-555-0100"},
            {"target_field": "address.street",   "source_field": "BILLING_ADDRESS:street",  "transformation": "json_extract",              "example_input": "...",                         "example_output": "123 Industrial Pkwy"},
            {"target_field": "address.city",     "source_field": "BILLING_ADDRESS:city",    "transformation": "json_extract",              "example_input": "...",                         "example_output": "Detroit"},
            {"target_field": "address.state",    "source_field": "BILLING_ADDRESS:state",   "transformation": "json_extract",              "example_input": "...",                         "example_output": "MI"},
            {"target_field": "address.postal_code","source_field":"BILLING_ADDRESS:postal_code","transformation":"json_extract",            "example_input": "...",                         "example_output": "48201"},
            {"target_field": "address.country",  "source_field": "BILLING_ADDRESS:country", "transformation": "json_extract",              "example_input": "...",                         "example_output": "US"},
            {"target_field": "industry",         "source_field": "INDUSTRY_CODE",           "transformation": "industry_code_lookup",      "example_input": "MFG",                         "example_output": "Manufacturing"},
            {"target_field": "status",           "source_field": "ACCOUNT_STATUS",          "transformation": "direct",                    "example_input": "ACTIVE",                      "example_output": "ACTIVE"},
            {"target_field": "source_system",    "source_field": "SOURCE_SYSTEM",           "transformation": "snowflake_source_label",    "example_input": "SAP",                         "example_output": "Snowflake (via SAP)"},
            {"target_field": "source_record_id", "source_field": "SOURCE_ID",               "transformation": "direct",                    "example_input": "0000012345",                  "example_output": "0000012345"},
            {"target_field": "created_at",       "source_field": "CREATED_AT",              "transformation": "ensure_utc_suffix",         "example_input": "2023-01-15T00:00:00",         "example_output": "2023-01-15T00:00:00Z"},
            {"target_field": "updated_at",       "source_field": "UPDATED_AT",              "transformation": "ensure_utc_suffix",         "example_input": "2026-01-28T14:30:00",         "example_output": "2026-01-28T14:30:00Z"},
            {"target_field": "metadata",         "source_field": None,                      "transformation": "collect_unmapped",          "example_input": None,                          "example_output": {"segment": "ENTERPRISE", "revenue_usd": 2450000.0}},
        ],
        "unmapped_source_fields": [
            {"field": "CUSTOMER_SEGMENT",  "recommendation": "metadata"},
            {"field": "TOTAL_REVENUE_USD", "recommendation": "metadata"},
            {"field": "LAST_ORDER_DATE",   "recommendation": "metadata"},
            {"field": "NPS_SCORE",         "recommendation": "metadata"},
            {"field": "TAGS",              "recommendation": "metadata"},
        ],
        "warnings": ["BILLING_ADDRESS is VARIANT (JSON) - needs path extraction"],
        "transformation_notes": "Snowflake Customer 360 is already well-structured. Main challenge: extracting nested fields from VARIANT columns.",
    }


def _heuristic_sfdc_to_customer() -> dict:
    return {
        "source_system": "Salesforce CRM",
        "source_table": "Account",
        "target_schema": "unified_customer",
        "confidence_score": 0.95,
        "field_mappings": [
            {"target_field": "customer_id",      "source_field": "Id",                "transformation": "prefix:SFDC-",               "example_input": "001B000001A2b3cDEF",    "example_output": "SFDC-001B000001A2b3cDEF"},
            {"target_field": "display_name",     "source_field": "Name",              "transformation": "direct",                     "example_input": "Acme Corporation",       "example_output": "Acme Corporation"},
            {"target_field": "email",            "source_field": None,                "transformation": "no_email_on_account",        "example_input": None,                     "example_output": None},
            {"target_field": "phone",            "source_field": "Phone",             "transformation": "direct",                     "example_input": "+1-313-555-0100",        "example_output": "+1-313-555-0100"},
            {"target_field": "address.street",   "source_field": "BillingStreet",     "transformation": "direct",                     "example_input": "123 Industrial Pkwy",    "example_output": "123 Industrial Pkwy"},
            {"target_field": "address.city",     "source_field": "BillingCity",       "transformation": "direct",                     "example_input": "Detroit",                "example_output": "Detroit"},
            {"target_field": "address.state",    "source_field": "BillingState",      "transformation": "direct",                     "example_input": "Michigan",               "example_output": "Michigan"},
            {"target_field": "address.postal_code","source_field":"BillingPostalCode", "transformation": "direct",                    "example_input": "48201",                  "example_output": "48201"},
            {"target_field": "address.country",  "source_field": "BillingCountry",    "transformation": "country_name_to_iso",        "example_input": "United States",          "example_output": "US"},
            {"target_field": "industry",         "source_field": "Industry",          "transformation": "direct",                     "example_input": "Manufacturing",          "example_output": "Manufacturing"},
            {"target_field": "status",           "source_field": "Type",              "transformation": "sfdc_type_to_status",        "example_input": "Customer",               "example_output": "ACTIVE"},
            {"target_field": "source_system",    "source_field": None,                "transformation": "constant:Salesforce CRM",    "example_input": None,                     "example_output": "Salesforce CRM"},
            {"target_field": "source_record_id", "source_field": "Id",               "transformation": "direct",                     "example_input": "001B000001A2b3cDEF",    "example_output": "001B000001A2b3cDEF"},
            {"target_field": "created_at",       "source_field": "CreatedDate",       "transformation": "direct",                     "example_input": "2023-01-15T10:30:00Z",   "example_output": "2023-01-15T10:30:00Z"},
            {"target_field": "updated_at",       "source_field": "LastModifiedDate",  "transformation": "direct",                     "example_input": "2026-01-28T14:30:00Z",   "example_output": "2026-01-28T14:30:00Z"},
            {"target_field": "metadata",         "source_field": None,                "transformation": "collect_unmapped",           "example_input": None,                     "example_output": {"tier": "Platinum", "sap_id": "0000012345"}},
        ],
        "unmapped_source_fields": [
            {"field": "AnnualRevenue",        "recommendation": "metadata"},
            {"field": "NumberOfEmployees",    "recommendation": "metadata"},
            {"field": "Website",              "recommendation": "metadata"},
            {"field": "Customer_Tier__c",     "recommendation": "metadata"},
            {"field": "SAP_Customer_ID__c",   "recommendation": "metadata (cross-ref key)"},
        ],
        "warnings": ["Account has NO email field - email lives on Contact.", "BillingCountry stores full names, not ISO codes."],
        "transformation_notes": "Salesforce Account maps well but has gaps: no email on Account, country names instead of ISO codes.",
    }


def _heuristic_snow_to_incident() -> dict:
    return {
        "source_system": "ServiceNow (ITSM)",
        "source_table": "incident",
        "target_schema": "unified_incident",
        "confidence_score": 0.97,
        "field_mappings": [
            {"target_field": "incident_id",     "source_field": "number",            "transformation": "prefix:SNOW-",              "example_input": "INC0010042",             "example_output": "SNOW-INC0010042"},
            {"target_field": "title",           "source_field": "short_description", "transformation": "direct",                    "example_input": "SAP login failing...",    "example_output": "SAP login failing for finance team"},
            {"target_field": "description",     "source_field": "description",       "transformation": "direct",                    "example_input": "Multiple users...",      "example_output": "Multiple users..."},
            {"target_field": "severity",        "source_field": "priority",          "transformation": "priority_int_to_severity",  "example_input": 1,                        "example_output": "CRITICAL"},
            {"target_field": "status",          "source_field": "state",             "transformation": "state_int_to_status",       "example_input": 2,                        "example_output": "IN_PROGRESS"},
            {"target_field": "category",        "source_field": "category",          "transformation": "combine_cat_subcat",        "example_input": "Software",               "example_output": "Software / Application"},
            {"target_field": "assigned_team",   "source_field": "assignment_group",  "transformation": "direct",                    "example_input": "SAP_BASIS_TEAM",         "example_output": "SAP_BASIS_TEAM"},
            {"target_field": "assigned_person", "source_field": "assigned_to",       "transformation": "direct",                    "example_input": "john.doe",               "example_output": "john.doe"},
            {"target_field": "reporter",        "source_field": "caller_id",         "transformation": "direct",                    "example_input": "jane.smith",             "example_output": "jane.smith"},
            {"target_field": "opened_at",       "source_field": "opened_at",         "transformation": "direct",                    "example_input": "2026-02-10T08:15:00Z",   "example_output": "2026-02-10T08:15:00Z"},
            {"target_field": "resolved_at",     "source_field": "resolved_at",       "transformation": "direct",                    "example_input": None,                     "example_output": None},
            {"target_field": "source_system",   "source_field": None,                "transformation": "constant:ServiceNow",       "example_input": None,                     "example_output": "ServiceNow"},
            {"target_field": "source_record_id","source_field": "sys_id",            "transformation": "direct",                    "example_input": "a1b2c3d4...",            "example_output": "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6"},
            {"target_field": "metadata",        "source_field": None,                "transformation": "collect_unmapped",          "example_input": None,                     "example_output": {"impact": "High", "urgency": "High"}},
        ],
        "unmapped_source_fields": [
            {"field": "impact",         "recommendation": "metadata"},
            {"field": "urgency",        "recommendation": "metadata"},
            {"field": "cmdb_ci",        "recommendation": "metadata (CMDB ref)"},
        ],
        "warnings": ["state / priority are integers - need enum mapping"],
        "transformation_notes": "ServiceNow incident maps very well. Main work: integer-enum fields need string mapping.",
    }


def _heuristic_sap_to_payment() -> dict:
    return {
        "source_system": "SAP ERP (S/4HANA)",
        "source_table": "REGUH",
        "target_schema": "unified_payment",
        "confidence_score": 0.92,
        "field_mappings": [
            {"target_field": "payment_id",       "source_field": "VBLNR",  "transformation": "prefix:SAP-",          "example_input": "5100000001",     "example_output": "SAP-5100000001"},
            {"target_field": "payment_type",     "source_field": "RZAWE",  "transformation": "sap_payment_method",   "example_input": "A",              "example_output": "ACH"},
            {"target_field": "amount",           "source_field": "RWBTR",  "transformation": "direct",               "example_input": 15420.50,         "example_output": 15420.50},
            {"target_field": "currency",         "source_field": "WAERS",  "transformation": "direct",               "example_input": "USD",            "example_output": "USD"},
            {"target_field": "sender",           "source_field": "KUNNR",  "transformation": "prefix:SAP-",          "example_input": "0000012345",     "example_output": "SAP-0000012345"},
            {"target_field": "receiver",         "source_field": "ZNME1",  "transformation": "direct",               "example_input": "Office Supplies Inc", "example_output": "Office Supplies Inc"},
            {"target_field": "status",           "source_field": "XVORL",  "transformation": "sap_payment_status",   "example_input": "",               "example_output": "EXECUTED"},
            {"target_field": "initiated_at",     "source_field": "LAUFD",  "transformation": "sap_dats_time_to_iso", "example_input": "20260210",       "example_output": "2026-02-10T09:30:00Z"},
            {"target_field": "completed_at",     "source_field": None,     "transformation": "current_timestamp",    "example_input": None,             "example_output": "2026-02-12T00:00:00Z"},
            {"target_field": "reference_number", "source_field": "VBLNR",  "transformation": "direct",               "example_input": "5100000001",     "example_output": "5100000001"},
            {"target_field": "description",      "source_field": "SGTXT",  "transformation": "direct",               "example_input": "Invoice 2026-001 payment", "example_output": "Invoice 2026-001 payment"},
            {"target_field": "source_system",    "source_field": None,     "transformation": "constant:SAP ERP",     "example_input": None,             "example_output": "SAP ERP"},
            {"target_field": "metadata",         "source_field": None,     "transformation": "collect_unmapped",     "example_input": None,             "example_output": {"company_code": "1000", "vendor": "0000050001"}},
        ],
        "unmapped_source_fields": [
            {"field": "ZBUKR",  "recommendation": "metadata (company code)"},
            {"field": "LIFNR",  "recommendation": "metadata (vendor number)"},
            {"field": "LAUFI",  "recommendation": "metadata (payment run ID)"},
            {"field": "EMPFB",  "recommendation": "metadata (bank account)"},
        ],
        "warnings": ["RZAWE payment method codes need mapping (A=ACH, W=Wire, C=Check)"],
        "transformation_notes": "SAP REGUH payment data maps well. RZAWE needs code lookup, LAUFD+LAUFT need date+time combination.",
    }


HEURISTIC_REGISTRY: dict[tuple[str, str], callable] = {
    ("sap",          "unified_customer"):  _heuristic_sap_to_customer,
    ("snowflake",    "unified_customer"):  _heuristic_snow_to_customer,
    ("salesforce",   "unified_customer"):  _heuristic_sfdc_to_customer,
    ("servicenow",   "unified_incident"):  _heuristic_snow_to_incident,
    ("sap_payments", "unified_payment"):   _heuristic_sap_to_payment,
}
