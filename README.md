# Agentic AI Data System

AI-powered enterprise data integration platform with governance workflows, schema mapping, and a knowledge base. Point it at any enterprise system — SAP, ServiceNow, Snowflake, Salesforce — and it automatically discovers schemas, generates field mappings, transforms data, and enforces governance policies.

**[Read the full article](https://enterpriseaitech.com/articles/ai-based-connectors-enterprise-integration)** | **[Prototype (quick demo)](https://github.com/enterpriseaitech/ai-connectors-prototype)**

## What It Does

```
Source Systems          AI Universal Connector              Output
┌─────────┐     ┌──────────────────────────────┐     ┌──────────────┐
│   SAP    │────>│  1. Schema Discovery         │────>│  Unified     │
│Salesforce│────>│  2. AI Mapping Generation     │────>│  Customer    │
│ServiceNow│────>│  3. Governance Classification │────>│  Records     │
│Snowflake │────>│  4. Data Transformation       │────>│              │
└─────────┘     │  5. Quality Validation         │     └──────────────┘
                │  6. Knowledge Base Indexing     │
                └──────────────────────────────┘
```

- **Schema Discovery** — Introspects source systems and tracks schema versions with change detection
- **AI Mapping** — LLM generates field-by-field mappings with confidence scores (falls back to heuristics offline)
- **Governance** — Risk-tiered approval (Tier 1/2/3), confidence-based routing, auto-approval for low-risk mappings
- **Security** — Prompt injection detection, PII masking before LLM calls, output validation
- **Audit Trail** — Every mapping generated, approved, rejected, and every schema change logged
- **Knowledge Base** — Hybrid retrieval (vector + graph + sparse) over transformed records
- **Web UI** — Dashboard, connector management, mapping review, governance dashboard, quality reports

## Quick Start

```bash
git clone https://github.com/enterpriseaitech/agentic-ai-data-system.git
cd agentic-ai-data-system
pip install -r requirements.txt
cp .env.example .env      # optionally add your API key
python run.py
```

Open **http://localhost:8000** in your browser.

Works with or without an LLM API key:
- **With key** — Real AI-powered schema understanding and mapping generation
- **Without key** — Built-in heuristic mappings demonstrate the full flow

## Configuration

Edit `.env` or set environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic` |
| `OPENAI_API_KEY` | *(empty)* | OpenAI API key (optional) |
| `OPENAI_MODEL` | `gpt-4o` | OpenAI model |
| `ANTHROPIC_API_KEY` | *(empty)* | Anthropic API key (optional) |
| `ANTHROPIC_MODEL` | `claude-sonnet-4-20250514` | Anthropic model |
| `PORT` | `8000` | Server port |

## Project Structure

```
src/
├── api/                    # FastAPI route handlers
│   ├── routes_connectors.py    # Connector management + schema discovery
│   ├── routes_mappings.py      # Mapping generation, approval, application
│   ├── routes_pipeline.py      # End-to-end pipeline with governance checkpoint
│   ├── routes_governance.py    # Approval queues, audit log, schema versions, patterns
│   ├── routes_knowledge.py     # Knowledge base search
│   ├── routes_quality.py       # Quality validation
│   ├── routes_agents.py        # AI agents
│   └── routes_jobs.py          # Job tracking
├── connectors/             # Source system connectors (SAP, ServiceNow, etc.)
├── mapping/                # Mapping engine, heuristics, prompts, transformer
├── governance/             # Governance classification + schema change detection
│   ├── classifier.py           # Tier/risk/confidence routing + auto-approval logic
│   └── schema_tracker.py       # SHA-256 hash comparison + field diff
├── security/               # Input sanitization
│   └── sanitizer.py            # Prompt injection, PII masking, output validation
├── models/                 # Pydantic data models
│   ├── schemas.py              # SchemaMapping, FieldMapping, etc.
│   └── governance.py           # GovernanceTier, ApprovalStatus, AuditEntry, etc.
├── persistence/            # SQLite database + CRUD repositories
├── knowledge/              # Vector store, graph store, sparse store, hybrid retriever
├── quality/                # Data quality validation rules
├── agents/                 # AI agents for data querying
├── frontend/               # Jinja2 templates + static JS
│   ├── templates/
│   │   ├── index.html          # Dashboard
│   │   ├── governance.html     # Governance dashboard
│   │   ├── mappings.html       # Mapping management
│   │   └── ...
│   └── static/app.js
└── main.py                 # FastAPI app factory + lifespan
```

## Governance Model

Every mapping is automatically classified:

| Tier | Scope | Auto-Approve | Example |
|------|-------|-------------|---------|
| **Tier 1** | Read-only, non-sensitive | Yes (if confidence >= 90%) | SAP customers -> unified_customer |
| **Tier 2** | Read-only, sensitive | No — requires manual approval | SAP payments -> unified_payment |
| **Tier 3** | Write-back | No — full review cycle | Any bidirectional sync |

**Confidence routing:**
- **Expedited** (>90%) — Auto-approved for Tier 1
- **Standard** (80-90%) — Requires review
- **Expert** (<80%) — Routed to expert review queue

## API Endpoints

### Pipeline
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/pipeline/run` | Run end-to-end pipeline (discover -> map -> govern -> transform -> validate -> index) |

### Mappings
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/mappings/generate` | Generate a new mapping |
| `GET` | `/api/mappings` | List all mappings |
| `PUT` | `/api/mappings/{id}/approve` | Approve a mapping |
| `POST` | `/api/mappings/{id}/apply` | Apply mapping to transform data |

### Governance
| Method | Endpoint | Description |
|--------|----------|-------------|
| `PUT` | `/api/governance/mappings/{id}/approve` | Approve with reason + actor |
| `PUT` | `/api/governance/mappings/{id}/reject` | Reject with reason + actor |
| `GET` | `/api/governance/mappings/{id}/audit` | Audit trail for a mapping |
| `GET` | `/api/governance/mappings/pending` | Pending approval queue |
| `GET` | `/api/governance/mappings/needs-expert` | Expert review queue |
| `GET` | `/api/governance/audit` | Full audit log (filterable by entity_type) |
| `GET` | `/api/governance/schema-versions` | Schema version history |
| `GET` | `/api/governance/patterns` | Pattern library |
| `POST` | `/api/governance/patterns` | Add a pattern |

### Connectors
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/connectors` | List connectors |
| `POST` | `/api/connectors/{name}/discover` | Discover schema (with version tracking) |

## Testing the Governance Flow

**Auto-approved pipeline** (Tier 1, high confidence):
```bash
curl -X POST http://localhost:8000/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{"connector": "sap", "target_schema": "unified_customer"}'
```
Returns `"status": "completed"` with `"approval_status": "auto_approved"`.

**Governance hold** (Tier 2, sensitive data):
```bash
curl -X POST http://localhost:8000/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{"connector": "sap_payments", "target_schema": "unified_payment"}'
```
Returns `"status": "governance_hold"` — pipeline pauses until approved.

**Approve a held mapping:**
```bash
curl -X PUT http://localhost:8000/api/governance/mappings/{mapping_id}/approve \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "reviewer", "reason": "Verified field mappings"}'
```

**View audit trail:**
```bash
curl http://localhost:8000/api/governance/audit
```

## Tech Stack

- **Backend:** Python, FastAPI, SQLite, Pydantic
- **LLM:** OpenAI or Anthropic (optional — works offline with heuristics)
- **Knowledge Base:** ChromaDB (vector), NetworkX (graph), BM25 (sparse)
- **Frontend:** Jinja2, Tailwind CSS, vanilla JavaScript

## License

MIT
