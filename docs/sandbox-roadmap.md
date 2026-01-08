

### 1. User Experience
- Sandbox landing page at `/` showing status, template, resources, quick-start docs.
- In-browser terminal (xterm.js + Docker exec) with auth, timeouts, and audit logging.
- Resource manifest (`/resources.json` + UI modal) listing packages, datasets, env vars, helper scripts.
- Task-oriented agent UI (command palette, workflow builder, notebook cells) instead of raw chat.
- Run history with shareable specs, comments, and human-in-loop approvals.

### 2. Data Layer
- Curated synthetic datasets per sector (transactions, FHIR charts, contract corpora, SKU catalogs).
- Scenario packs (AML cases, HIPAA incidents, litigation bundles, promo seasons) selectable on sandbox creation.
- Dataset versioning, tagging (PII/HIPAA), retention policies, and snapshotting.

### 3. Tooling & Templates
- Preloaded SDKs/APIs per domain (fintech compliance, medical terminology, legal research, commerce ERPs).
- Helper scripts & CLI commands (`run_aml_check`, `triage_patient`, `summarize_contract`, `optimize_cart`).
- Industry dashboards with domain metrics (fraud scores, patient throughput, clause coverage, conversion rates).

### 4. Automation & Agents
- Agent launchpad: select template, sandbox, tool belts, uploads, workflow presets.
- File upload pipeline mounting to `/mnt/uploads/<run-id>` with metadata + retention tags.
- Workflow chaining (tool → sandbox → alert) with live timeline, sandbox links, and rerun/branch controls.
- Automation hooks (webhook triggers, scheduled runs, snapshot/clone flows).

### 5. Security & Governance
- Per-sandbox API keys, isolation levels (L1–L4), full command/tool-call audit log.
- Package install tracking, allow/deny lists, compliance checklists per industry.
- Snapshot / clone / pause / resume with retention + cost visibility.
- RBAC for sandboxes, agents, runs, and datasets.

---

## Industry Enhancements

| Sector     | Datasets & Tools                                                                 | Sample Use Cases |
|------------|-----------------------------------------------------------------------------------|------------------|
| **Banking**    | Synthetic ledgers, KYC docs, fraud alerts; compliance SDKs, risk engines.           | AML investigation assistant, loan review autopilot, treasury monitoring. |
| **Healthcare** | FHIR patients, lab/lab results, claims; symptom matcher, treatment planner, HIPAA logger. | Patient intake agent, triage recommendation bot, claims coding validator. |
| **Legal**      | Contract libraries, case summaries, precedent graphs; contract parser, compliance checker. | Contract drafting assistant, discovery summarizer, risk detector. |
| **E-commerce** | Catalogs, inventory feeds, order history, behavior logs; personalization toolkit, ticket/email automation. | Merch optimizer, customer support co-pilot, campaign planner. |

Each template pre-seeds data, env vars, helper commands, and dashboard cards for rapid onboarding.

---

## Agent Experience Flow
1. **Create Agent** → choose industry template (auto-suggest tool belt).
2. **Select Sandbox** → pick existing or create new; show endpoint/API key/resources; option to open terminal.
3. **Attach Files** → upload docs/datasets (tagged for compliance) mounted inside sandbox.
4. **Configure Tasks** → select preset workflows or custom steps; define parameters + timeouts.
5. **Run & Monitor** → live timeline with reasoning, tool invocations, `/execute` outputs.
6. **Review & Approve** → accept, revise, branch into sandbox; capture audit trail.
7. **Archive & Share** → export run spec, share link, snapshot sandbox for reproducibility.

---

## Implementation Roadmap

### Phase 1 (0–2 sprints)
- HTML landing page at `/` + resource manifest endpoint/UI.
- In-browser terminal or `/shell` endpoint with auth/timeouts.
- Seed baseline datasets + helper scripts for each template.
- Agent run form supporting sandbox selection + file uploads.

### Phase 2 (3–5 sprints)
- Scenario playbooks, dashboards, richer tool belts.
- Workflow builder + run history with sharing/comments.
- Observability pipeline streaming logs/metrics to Supabase.
- Snapshot/clone + auto-pause/resume sandboxes.
- CLI/SDK for lifecycle + manifest retrieval.

### Phase 3 (Longer-term)
- External integrations (core banking APIs, FHIR services, legal research, commerce platforms).
- Automation triggers, scheduled runs, webhook ingestion.
- Compliance suites (policy templates, reporting, approval flows).
- User-defined tool onboarding with governance.
- Advanced collaboration (RBAC, comments, version control, retention dashboards).

---

## Design Tenets
- **Domain-first:** everything tailored to Banking, Healthcare, Legal, E-commerce priorities.
- **Speed + Safety:** preloaded resources + guardrails let users move fast without sacrificing compliance.
- **Explainability:** every agent action, tool call, and sandbox command is traceable.
- **Composable:** users can bring their own agents, tools, datasets, and workflows while leveraging platform primitives.
