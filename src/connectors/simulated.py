"""Simulated enterprise system connectors with realistic schemas and data."""
from __future__ import annotations

from typing import Any

from src.connectors.base import BaseConnector


# ============================================================================
# SAP ERP (S/4HANA)
# ============================================================================
SAP_SCHEMA = {
    "system": "SAP ERP (S/4HANA)",
    "table": "KNA1",
    "description": "Customer Master Data table in SAP. Fields use SAP-standard German abbreviations.",
    "fields": {
        "MANDT":     {"type": "CHAR(3)",     "description": "Client number (SAP mandant)"},
        "KUNNR":     {"type": "CHAR(10)",    "description": "Customer number (unique identifier)"},
        "NAME1":     {"type": "CHAR(35)",    "description": "Customer name line 1"},
        "NAME2":     {"type": "CHAR(35)",    "description": "Customer name line 2 (division / department)"},
        "STRAS":     {"type": "CHAR(35)",    "description": "Street address"},
        "ORT01":     {"type": "CHAR(35)",    "description": "City"},
        "REGIO":     {"type": "CHAR(3)",     "description": "Region / State / Province code"},
        "PSTLZ":     {"type": "CHAR(10)",    "description": "Postal code / ZIP code"},
        "LAND1":     {"type": "CHAR(3)",     "description": "Country key (ISO 3166)"},
        "TELF1":     {"type": "CHAR(16)",    "description": "Primary telephone number"},
        "TELFX":     {"type": "CHAR(31)",    "description": "Fax number"},
        "SMTP_ADDR": {"type": "CHAR(241)",   "description": "Email address (SMTP)"},
        "STCEG":     {"type": "CHAR(20)",    "description": "VAT registration number"},
        "BRSCH":     {"type": "CHAR(4)",     "description": "Industry sector key"},
        "KTOKD":     {"type": "CHAR(4)",     "description": "Customer account group"},
        "ERDAT":     {"type": "DATS",        "description": "Date record was created (YYYYMMDD)"},
        "ERNAM":     {"type": "CHAR(12)",    "description": "Name of person who created the record"},
        "LOEVM":     {"type": "CHAR(1)",     "description": "Deletion flag (X = marked for deletion)"},
        "SPERR":     {"type": "CHAR(1)",     "description": "Central posting block"},
        "SPRAS":     {"type": "LANG",        "description": "Language key"},
    },
}

SAP_DATA = [
    {
        "MANDT": "100", "KUNNR": "0000012345",
        "NAME1": "Acme Corporation", "NAME2": "",
        "STRAS": "123 Industrial Pkwy", "ORT01": "Detroit",
        "REGIO": "MI", "PSTLZ": "48201", "LAND1": "US",
        "TELF1": "+1-313-555-0100", "TELFX": "+1-313-555-0101",
        "SMTP_ADDR": "procurement@acme-corp.com",
        "STCEG": "US123456789", "BRSCH": "0001", "KTOKD": "ZDOM",
        "ERDAT": "20230115", "ERNAM": "JSMITH",
        "LOEVM": "", "SPERR": "", "SPRAS": "EN",
    },
    {
        "MANDT": "100", "KUNNR": "0000012346",
        "NAME1": "Global Logistics Ltd", "NAME2": "EMEA Division",
        "STRAS": "45 Harbour Road", "ORT01": "London",
        "REGIO": "", "PSTLZ": "E14 9GE", "LAND1": "GB",
        "TELF1": "+44-20-7946-0958", "TELFX": "+44-20-7946-0959",
        "SMTP_ADDR": "info@globallogistics.co.uk",
        "STCEG": "GB987654321", "BRSCH": "0004", "KTOKD": "ZINT",
        "ERDAT": "20240310", "ERNAM": "MBROWN",
        "LOEVM": "", "SPERR": "", "SPRAS": "EN",
    },
    {
        "MANDT": "100", "KUNNR": "0000012347",
        "NAME1": "TechStart GmbH", "NAME2": "",
        "STRAS": "Friedrichstrasse 78", "ORT01": "Berlin",
        "REGIO": "BE", "PSTLZ": "10117", "LAND1": "DE",
        "TELF1": "+49-30-1234567", "TELFX": "",
        "SMTP_ADDR": "kontakt@techstart.de",
        "STCEG": "DE301234567", "BRSCH": "0003", "KTOKD": "ZDOM",
        "ERDAT": "20250101", "ERNAM": "KMUELLER",
        "LOEVM": "", "SPERR": "", "SPRAS": "DE",
    },
]

# ============================================================================
# SAP Payment Data (BSEG/REGUH-style) for CashApp Agent
# ============================================================================
SAP_PAYMENT_SCHEMA = {
    "system": "SAP ERP (S/4HANA)",
    "table": "REGUH",
    "description": "Payment run items from SAP. Combines BSEG (accounting docs) and REGUH (payment proposal) data.",
    "fields": {
        "LAUFD":     {"type": "DATS",       "description": "Payment run date (YYYYMMDD)"},
        "LAUFI":     {"type": "CHAR(6)",     "description": "Payment run identifier"},
        "ZBUKR":     {"type": "CHAR(4)",     "description": "Company code for payment"},
        "LIFNR":     {"type": "CHAR(10)",    "description": "Vendor / payee number"},
        "KUNNR":     {"type": "CHAR(10)",    "description": "Customer number (payer)"},
        "VBLNR":     {"type": "CHAR(10)",    "description": "Payment document number"},
        "RWBTR":     {"type": "DEC(13,2)",   "description": "Amount in payment currency"},
        "WAERS":     {"type": "CHAR(5)",     "description": "Currency key"},
        "RZAWE":     {"type": "CHAR(1)",     "description": "Payment method (A=ACH, W=Wire, C=Check)"},
        "ZNME1":     {"type": "CHAR(35)",    "description": "Payee name line 1"},
        "ZNME2":     {"type": "CHAR(35)",    "description": "Payee name line 2"},
        "EMPFB":     {"type": "CHAR(10)",    "description": "Payee bank account number"},
        "XVORL":     {"type": "CHAR(1)",     "description": "Proposal flag (X = proposed only)"},
        "LAUFT":     {"type": "TIME",        "description": "Payment run time (HHMMSS)"},
        "SGTXT":     {"type": "CHAR(50)",    "description": "Text description / memo"},
    },
}

SAP_PAYMENT_DATA = [
    # Normal ACH payments
    {"LAUFD": "20260210", "LAUFI": "PM0001", "ZBUKR": "1000", "LIFNR": "0000050001",
     "KUNNR": "0000012345", "VBLNR": "5100000001", "RWBTR": 15420.50, "WAERS": "USD",
     "RZAWE": "A", "ZNME1": "Office Supplies Inc", "ZNME2": "", "EMPFB": "9876543210",
     "XVORL": "", "LAUFT": "093000", "SGTXT": "Invoice 2026-001 payment"},
    {"LAUFD": "20260210", "LAUFI": "PM0001", "ZBUKR": "1000", "LIFNR": "0000050002",
     "KUNNR": "0000012345", "VBLNR": "5100000002", "RWBTR": 8750.00, "WAERS": "USD",
     "RZAWE": "A", "ZNME1": "Tech Parts Ltd", "ZNME2": "", "EMPFB": "1234567890",
     "XVORL": "", "LAUFT": "093000", "SGTXT": "PO 4500012345 monthly"},
    # Normal Wire transfer
    {"LAUFD": "20260211", "LAUFI": "PM0002", "ZBUKR": "1000", "LIFNR": "0000050003",
     "KUNNR": "0000012346", "VBLNR": "5100000003", "RWBTR": 142500.00, "WAERS": "USD",
     "RZAWE": "W", "ZNME1": "Global Machinery GmbH", "ZNME2": "EMEA Operations", "EMPFB": "DE89370400440532013000",
     "XVORL": "", "LAUFT": "110000", "SGTXT": "Capital equipment Q1-2026"},
    # Normal Check
    {"LAUFD": "20260211", "LAUFI": "PM0002", "ZBUKR": "1000", "LIFNR": "0000050004",
     "KUNNR": "0000012345", "VBLNR": "5100000004", "RWBTR": 3200.00, "WAERS": "USD",
     "RZAWE": "C", "ZNME1": "Local Cleaning Services", "ZNME2": "", "EMPFB": "",
     "XVORL": "", "LAUFT": "140000", "SGTXT": "Monthly cleaning Feb 2026"},

    # === ANOMALIES ===
    # Anomaly 1: Unusually large ACH payment (10x typical)
    {"LAUFD": "20260212", "LAUFI": "PM0003", "ZBUKR": "1000", "LIFNR": "0000050001",
     "KUNNR": "0000012345", "VBLNR": "5100000005", "RWBTR": 487500.00, "WAERS": "USD",
     "RZAWE": "A", "ZNME1": "Office Supplies Inc", "ZNME2": "", "EMPFB": "9876543210",
     "XVORL": "", "LAUFT": "023000", "SGTXT": "URGENT bulk order"},
    # Anomaly 2: Duplicate payment (same vendor, same amount, same day)
    {"LAUFD": "20260212", "LAUFI": "PM0003", "ZBUKR": "1000", "LIFNR": "0000050002",
     "KUNNR": "0000012345", "VBLNR": "5100000006", "RWBTR": 8750.00, "WAERS": "USD",
     "RZAWE": "A", "ZNME1": "Tech Parts Ltd", "ZNME2": "", "EMPFB": "1234567890",
     "XVORL": "", "LAUFT": "023500", "SGTXT": "PO 4500012345 monthly"},
    # Anomaly 3: Off-hours wire transfer (2:30 AM)
    {"LAUFD": "20260212", "LAUFI": "PM0004", "ZBUKR": "1000", "LIFNR": "0000050005",
     "KUNNR": "0000012347", "VBLNR": "5100000007", "RWBTR": 95000.00, "WAERS": "EUR",
     "RZAWE": "W", "ZNME1": "Unknown Consulting AG", "ZNME2": "", "EMPFB": "CH9300762011623852957",
     "XVORL": "", "LAUFT": "023000", "SGTXT": "Advisory services"},
    # Anomaly 4: Rapid-fire payments (3 payments in 5 minutes)
    {"LAUFD": "20260212", "LAUFI": "PM0005", "ZBUKR": "1000", "LIFNR": "0000050006",
     "KUNNR": "0000012345", "VBLNR": "5100000008", "RWBTR": 12000.00, "WAERS": "USD",
     "RZAWE": "A", "ZNME1": "Quick Services LLC", "ZNME2": "", "EMPFB": "5555666677",
     "XVORL": "", "LAUFT": "160100", "SGTXT": "Service charge"},
    {"LAUFD": "20260212", "LAUFI": "PM0005", "ZBUKR": "1000", "LIFNR": "0000050006",
     "KUNNR": "0000012345", "VBLNR": "5100000009", "RWBTR": 12000.00, "WAERS": "USD",
     "RZAWE": "A", "ZNME1": "Quick Services LLC", "ZNME2": "", "EMPFB": "5555666677",
     "XVORL": "", "LAUFT": "160300", "SGTXT": "Service charge"},
    {"LAUFD": "20260212", "LAUFI": "PM0005", "ZBUKR": "1000", "LIFNR": "0000050006",
     "KUNNR": "0000012345", "VBLNR": "5100000010", "RWBTR": 12000.00, "WAERS": "USD",
     "RZAWE": "A", "ZNME1": "Quick Services LLC", "ZNME2": "", "EMPFB": "5555666677",
     "XVORL": "", "LAUFT": "160500", "SGTXT": "Service charge"},
]


# ============================================================================
# ServiceNow (ITSM)
# ============================================================================
SERVICENOW_SCHEMA = {
    "system": "ServiceNow (ITSM)",
    "table": "incident",
    "description": "Incident table in ServiceNow ITSM. Uses sys_ prefixed system fields and reference fields.",
    "fields": {
        "sys_id":            {"type": "GUID",                       "description": "Unique 32-char system identifier"},
        "number":            {"type": "String(40)",                  "description": "Incident number (e.g., INC0010001)"},
        "short_description": {"type": "String(160)",                 "description": "Brief summary of the incident"},
        "description":       {"type": "Text",                        "description": "Detailed incident description"},
        "state":             {"type": "Integer",                     "description": "Incident state: 1=New, 2=In Progress, 3=On Hold, 6=Resolved, 7=Closed"},
        "impact":            {"type": "Integer",                     "description": "Impact level: 1=High, 2=Medium, 3=Low"},
        "urgency":           {"type": "Integer",                     "description": "Urgency level: 1=High, 2=Medium, 3=Low"},
        "priority":          {"type": "Integer",                     "description": "Calculated priority: 1=Critical, 2=High, 3=Moderate, 4=Low, 5=Planning"},
        "category":          {"type": "String(40)",                  "description": "Incident category (e.g., Network, Hardware, Software)"},
        "subcategory":       {"type": "String(40)",                  "description": "Incident subcategory"},
        "assignment_group":  {"type": "Reference(sys_user_group)",   "description": "Reference to the assigned support group"},
        "assigned_to":       {"type": "Reference(sys_user)",         "description": "Reference to the assigned technician"},
        "caller_id":         {"type": "Reference(sys_user)",         "description": "Reference to the person who reported the incident"},
        "opened_at":         {"type": "DateTime",                    "description": "Date/time incident was opened (ISO 8601)"},
        "resolved_at":       {"type": "DateTime",                    "description": "Date/time incident was resolved"},
        "closed_at":         {"type": "DateTime",                    "description": "Date/time incident was closed"},
        "sys_created_on":    {"type": "DateTime",                    "description": "Record creation timestamp"},
        "sys_updated_on":    {"type": "DateTime",                    "description": "Last update timestamp"},
        "sys_created_by":    {"type": "String(40)",                  "description": "User who created the record"},
        "cmdb_ci":           {"type": "Reference(cmdb_ci)",          "description": "Configuration item affected"},
    },
}

SERVICENOW_DATA = [
    {
        "sys_id": "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6",
        "number": "INC0010042",
        "short_description": "SAP login failing for finance team",
        "description": "Multiple users in the finance department report they cannot log into SAP S/4HANA since 8 AM. Error: 'Authorization check failed'. Approx 25 users affected.",
        "state": 2, "impact": 1, "urgency": 1, "priority": 1,
        "category": "Software", "subcategory": "Application",
        "assignment_group": "SAP_BASIS_TEAM", "assigned_to": "john.doe",
        "caller_id": "jane.smith",
        "opened_at": "2026-02-10T08:15:00Z",
        "resolved_at": None, "closed_at": None,
        "sys_created_on": "2026-02-10T08:15:00Z",
        "sys_updated_on": "2026-02-10T09:30:00Z",
        "sys_created_by": "jane.smith",
        "cmdb_ci": "SAP_PROD_01",
    },
    {
        "sys_id": "b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7",
        "number": "INC0010043",
        "short_description": "Snowflake warehouse query timeouts",
        "description": "Analytics team reports Snowflake queries timing out on the ANALYTICS_WH warehouse.",
        "state": 1, "impact": 2, "urgency": 2, "priority": 3,
        "category": "Software", "subcategory": "Database",
        "assignment_group": "DATA_PLATFORM_TEAM", "assigned_to": None,
        "caller_id": "mike.johnson",
        "opened_at": "2026-02-11T14:22:00Z",
        "resolved_at": None, "closed_at": None,
        "sys_created_on": "2026-02-11T14:22:00Z",
        "sys_updated_on": "2026-02-11T14:22:00Z",
        "sys_created_by": "mike.johnson",
        "cmdb_ci": "SNOWFLAKE_PROD",
    },
    {
        "sys_id": "c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8",
        "number": "INC0010044",
        "short_description": "VPN disconnections across EMEA offices",
        "description": "Users across EMEA offices report intermittent VPN disconnections since the morning.",
        "state": 6, "impact": 1, "urgency": 2, "priority": 2,
        "category": "Network", "subcategory": "VPN",
        "assignment_group": "NETWORK_OPS", "assigned_to": "sarah.chen",
        "caller_id": "alex.kumar",
        "opened_at": "2026-02-09T06:45:00Z",
        "resolved_at": "2026-02-09T11:30:00Z", "closed_at": None,
        "sys_created_on": "2026-02-09T06:45:00Z",
        "sys_updated_on": "2026-02-09T11:30:00Z",
        "sys_created_by": "alex.kumar",
        "cmdb_ci": "GLOBALVPN_01",
    },
]


# ============================================================================
# Snowflake Data Cloud
# ============================================================================
SNOWFLAKE_SCHEMA = {
    "system": "Snowflake Data Cloud",
    "table": "ANALYTICS.CUSTOMER_360.CUSTOMER_PROFILE",
    "description": "Customer 360 profile in Snowflake. Uses uppercase naming, VARIANT columns for semi-structured data.",
    "fields": {
        "CUSTOMER_KEY":      {"type": "NUMBER(38,0)",   "description": "Surrogate key (auto-increment)"},
        "SOURCE_SYSTEM":     {"type": "VARCHAR(50)",    "description": "Originating system (SAP, SFDC, WEB)"},
        "SOURCE_ID":         {"type": "VARCHAR(100)",   "description": "Original ID in the source system"},
        "FULL_NAME":         {"type": "VARCHAR(200)",   "description": "Full customer name"},
        "EMAIL_ADDRESS":     {"type": "VARCHAR(320)",   "description": "Primary email address"},
        "PHONE_NUMBER":      {"type": "VARCHAR(30)",    "description": "Primary phone number"},
        "BILLING_ADDRESS":   {"type": "VARIANT",        "description": "JSON: {street, city, state, postal_code, country}"},
        "SHIPPING_ADDRESS":  {"type": "VARIANT",        "description": "JSON: {street, city, state, postal_code, country}"},
        "INDUSTRY_CODE":     {"type": "VARCHAR(10)",    "description": "Industry classification code"},
        "CUSTOMER_SEGMENT":  {"type": "VARCHAR(50)",    "description": "Segment: ENTERPRISE, MID_MARKET, SMB, STARTUP"},
        "ACCOUNT_STATUS":    {"type": "VARCHAR(20)",    "description": "ACTIVE, INACTIVE, CHURNED, PROSPECT"},
        "TOTAL_REVENUE_USD": {"type": "NUMBER(18,2)",   "description": "Lifetime revenue in USD"},
        "LAST_ORDER_DATE":   {"type": "DATE",           "description": "Date of most recent order"},
        "NPS_SCORE":         {"type": "NUMBER(3,0)",    "description": "Net promoter score (-100 to 100)"},
        "TAGS":              {"type": "ARRAY",          "description": "Array of string tags for segmentation"},
        "METADATA":          {"type": "VARIANT",        "description": "Flexible JSON metadata blob"},
        "CREATED_AT":        {"type": "TIMESTAMP_NTZ",  "description": "Record creation timestamp (UTC)"},
        "UPDATED_AT":        {"type": "TIMESTAMP_NTZ",  "description": "Last update timestamp (UTC)"},
        "_ETL_LOADED_AT":    {"type": "TIMESTAMP_NTZ",  "description": "ETL pipeline load timestamp"},
    },
}

SNOWFLAKE_DATA = [
    {
        "CUSTOMER_KEY": 100001, "SOURCE_SYSTEM": "SAP", "SOURCE_ID": "0000012345",
        "FULL_NAME": "Acme Corporation",
        "EMAIL_ADDRESS": "procurement@acme-corp.com",
        "PHONE_NUMBER": "+1-313-555-0100",
        "BILLING_ADDRESS": {"street": "123 Industrial Pkwy", "city": "Detroit", "state": "MI", "postal_code": "48201", "country": "US"},
        "SHIPPING_ADDRESS": {"street": "456 Warehouse Blvd", "city": "Detroit", "state": "MI", "postal_code": "48202", "country": "US"},
        "INDUSTRY_CODE": "MFG", "CUSTOMER_SEGMENT": "ENTERPRISE",
        "ACCOUNT_STATUS": "ACTIVE", "TOTAL_REVENUE_USD": 2450000.00,
        "LAST_ORDER_DATE": "2026-01-28", "NPS_SCORE": 72,
        "TAGS": ["strategic", "manufacturing", "na-region"],
        "METADATA": {"sales_rep": "tom.wilson", "contract_renewal": "2026-12-31"},
        "CREATED_AT": "2023-01-15T00:00:00", "UPDATED_AT": "2026-01-28T14:30:00",
        "_ETL_LOADED_AT": "2026-02-01T06:00:00",
    },
    {
        "CUSTOMER_KEY": 100002, "SOURCE_SYSTEM": "SAP", "SOURCE_ID": "0000012346",
        "FULL_NAME": "Global Logistics Ltd",
        "EMAIL_ADDRESS": "info@globallogistics.co.uk",
        "PHONE_NUMBER": "+44-20-7946-0958",
        "BILLING_ADDRESS": {"street": "45 Harbour Road", "city": "London", "state": "", "postal_code": "E14 9GE", "country": "GB"},
        "SHIPPING_ADDRESS": None,
        "INDUSTRY_CODE": "TRN", "CUSTOMER_SEGMENT": "MID_MARKET",
        "ACCOUNT_STATUS": "ACTIVE", "TOTAL_REVENUE_USD": 890000.00,
        "LAST_ORDER_DATE": "2026-02-05", "NPS_SCORE": 58,
        "TAGS": ["logistics", "emea-region"],
        "METADATA": {"sales_rep": "lisa.patel", "contract_renewal": "2027-03-15"},
        "CREATED_AT": "2024-03-10T00:00:00", "UPDATED_AT": "2026-02-05T09:15:00",
        "_ETL_LOADED_AT": "2026-02-06T06:00:00",
    },
]


# ============================================================================
# Salesforce CRM
# ============================================================================
SALESFORCE_SCHEMA = {
    "system": "Salesforce CRM",
    "table": "Account",
    "description": "Account object in Salesforce CRM. Standard + custom (__c) fields.",
    "fields": {
        "Id":                   {"type": "ID(18)",          "description": "Salesforce 18-char unique record ID"},
        "Name":                 {"type": "String(255)",     "description": "Account / company name"},
        "Type":                 {"type": "Picklist",        "description": "Account type: Customer, Partner, Prospect, Vendor"},
        "Industry":             {"type": "Picklist",        "description": "Industry vertical"},
        "AnnualRevenue":        {"type": "Currency",        "description": "Annual revenue in account currency"},
        "NumberOfEmployees":    {"type": "Integer",         "description": "Number of employees"},
        "BillingStreet":        {"type": "TextArea",        "description": "Billing street address"},
        "BillingCity":          {"type": "String(40)",      "description": "Billing city"},
        "BillingState":         {"type": "String(80)",      "description": "Billing state or province"},
        "BillingPostalCode":    {"type": "String(20)",      "description": "Billing postal / ZIP code"},
        "BillingCountry":       {"type": "String(80)",      "description": "Billing country"},
        "Phone":                {"type": "Phone",           "description": "Primary phone number"},
        "Fax":                  {"type": "Phone",           "description": "Fax number"},
        "Website":              {"type": "URL",             "description": "Company website URL"},
        "OwnerId":              {"type": "Reference(User)", "description": "Record owner (sales rep)"},
        "CreatedDate":          {"type": "DateTime",        "description": "Record creation date (ISO 8601)"},
        "LastModifiedDate":     {"type": "DateTime",        "description": "Last modification date"},
        "Customer_Tier__c":     {"type": "Picklist",        "description": "Custom: Customer tier"},
        "SAP_Customer_ID__c":   {"type": "String(10)",      "description": "Custom: Linked SAP customer number"},
        "NPS_Score__c":         {"type": "Number(3,0)",     "description": "Custom: Latest NPS score"},
        "Contract_End_Date__c": {"type": "Date",            "description": "Custom: Current contract end date"},
    },
}

SALESFORCE_DATA = [
    {
        "Id": "001B000001A2b3cDEF", "Name": "Acme Corporation",
        "Type": "Customer", "Industry": "Manufacturing",
        "AnnualRevenue": 150000000, "NumberOfEmployees": 2500,
        "BillingStreet": "123 Industrial Pkwy", "BillingCity": "Detroit",
        "BillingState": "Michigan", "BillingPostalCode": "48201", "BillingCountry": "United States",
        "Phone": "+1-313-555-0100", "Fax": "+1-313-555-0101",
        "Website": "https://www.acme-corp.com", "OwnerId": "005B0000003XyZ",
        "CreatedDate": "2023-01-15T10:30:00Z", "LastModifiedDate": "2026-01-28T14:30:00Z",
        "Customer_Tier__c": "Platinum", "SAP_Customer_ID__c": "0000012345",
        "NPS_Score__c": 72, "Contract_End_Date__c": "2026-12-31",
    },
    {
        "Id": "001B000001A2b3cGHI", "Name": "Global Logistics Ltd",
        "Type": "Customer", "Industry": "Transportation",
        "AnnualRevenue": 85000000, "NumberOfEmployees": 1200,
        "BillingStreet": "45 Harbour Road", "BillingCity": "London",
        "BillingState": "", "BillingPostalCode": "E14 9GE", "BillingCountry": "United Kingdom",
        "Phone": "+44-20-7946-0958", "Fax": "+44-20-7946-0959",
        "Website": "https://www.globallogistics.co.uk", "OwnerId": "005B0000003AbC",
        "CreatedDate": "2024-03-10T08:00:00Z", "LastModifiedDate": "2026-02-05T09:15:00Z",
        "Customer_Tier__c": "Gold", "SAP_Customer_ID__c": "0000012346",
        "NPS_Score__c": 58, "Contract_End_Date__c": "2027-03-15",
    },
]


# ============================================================================
# System Registry
# ============================================================================
SYSTEMS: dict[str, dict] = {
    "sap":         {"schema": SAP_SCHEMA,         "data": SAP_DATA},
    "sap_payments": {"schema": SAP_PAYMENT_SCHEMA, "data": SAP_PAYMENT_DATA},
    "servicenow":  {"schema": SERVICENOW_SCHEMA,  "data": SERVICENOW_DATA},
    "snowflake":   {"schema": SNOWFLAKE_SCHEMA,   "data": SNOWFLAKE_DATA},
    "salesforce":  {"schema": SALESFORCE_SCHEMA,   "data": SALESFORCE_DATA},
}


def describe_schema(system_name: str) -> str:
    schema = SYSTEMS[system_name.lower()]["schema"]
    lines = [
        f"System: {schema['system']}",
        f"Table:  {schema['table']}",
        f"Description: {schema['description']}",
        "",
        f"Fields ({len(schema['fields'])} total):",
        f"{'Field Name':<25} {'Type':<25} Description",
        f"{'-'*25} {'-'*25} {'-'*50}",
    ]
    for field_name, info in schema["fields"].items():
        lines.append(f"{field_name:<25} {info['type']:<25} {info['description']}")
    return "\n".join(lines)


# ============================================================================
# Connector classes
# ============================================================================

class SAPConnector(BaseConnector):
    name = "sap"
    system_type = "SAP ERP (S/4HANA)"

    def discover_schema(self) -> dict[str, Any]:
        return SAP_SCHEMA

    def fetch_data(self) -> list[dict[str, Any]]:
        return SAP_DATA


class SAPPaymentConnector(BaseConnector):
    name = "sap_payments"
    system_type = "SAP ERP (S/4HANA) - Payments"

    def discover_schema(self) -> dict[str, Any]:
        return SAP_PAYMENT_SCHEMA

    def fetch_data(self) -> list[dict[str, Any]]:
        return SAP_PAYMENT_DATA


class ServiceNowConnector(BaseConnector):
    name = "servicenow"
    system_type = "ServiceNow (ITSM)"

    def discover_schema(self) -> dict[str, Any]:
        return SERVICENOW_SCHEMA

    def fetch_data(self) -> list[dict[str, Any]]:
        return SERVICENOW_DATA


class SnowflakeConnector(BaseConnector):
    name = "snowflake"
    system_type = "Snowflake Data Cloud"

    def discover_schema(self) -> dict[str, Any]:
        return SNOWFLAKE_SCHEMA

    def fetch_data(self) -> list[dict[str, Any]]:
        return SNOWFLAKE_DATA


class SalesforceConnector(BaseConnector):
    name = "salesforce"
    system_type = "Salesforce CRM"

    def discover_schema(self) -> dict[str, Any]:
        return SALESFORCE_SCHEMA

    def fetch_data(self) -> list[dict[str, Any]]:
        return SALESFORCE_DATA
