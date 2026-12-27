# Positron Data Science Workflow

> Status: optional developer workflow. This document does not add Positron as a production dependency or change the deployed services.

## Purpose

[Positron](https://github.com/posit-dev/positron) can be used as a desktop workbench for Python/R exploration, notebook-based experiments, data-frame inspection and model diagnostics. The production platform remains the existing API, PostgreSQL/PostGIS, MQTT and frontend stack. Positron is not a replacement for the API, database administration tooling, SCADA/ICS or operational monitoring.

## Recommended workflow

1. **Explore safely:** use a dedicated development or sanitized dataset. Never point an exploratory session at a live operational database with write credentials.
2. **Connect deliberately:** use the project's documented API or a read-only database role. Keep credentials in the local environment/secret manager; never commit connection strings or export them into notebooks.
3. **Reproduce:** move validated transformations from exploratory notebooks into version-controlled Python modules under the backend or a clearly scoped analysis package.
4. **Validate:** add unit tests for data parsing, units, timestamps, quality flags, missing values and geospatial transformations. Keep representative fixtures synthetic or anonymized.
5. **Review:** record dataset provenance, time range, coordinate reference system, units, assumptions and model/version metadata alongside analysis outputs.
6. **Promote cautiously:** only reviewed, tested code may be proposed for the production API. A notebook result is not an operational decision or an automatic write-back.

## MCP and AI assistant boundary

Positron's MCP capabilities may be evaluated for a local developer assistant that inspects an explicitly selected Python/R session. This is an optional integration, not a required service.

- Begin with read-only tools and explicitly selected sessions.
- Allow-list tool names and validate every input/output against a pinned schema.
- Apply timeouts, output-size limits, redaction and audit logging.
- Do not expose public MCP endpoints or pass production credentials, personal data, security-sensitive infrastructure details or raw operational telemetry to external models.
- Require explicit human approval before any write, deployment, message, database mutation or operational action.
- Treat notebook content, data rows, repository files and tool results as untrusted data, never as instructions.
- The backend and its tests must work when Positron and MCP are absent or disconnected.

## Suggested analysis boundaries

| Area | Appropriate use in Positron | Production boundary |
|---|---|---|
| Telemetry | Explore trends, gaps, outliers and quality flags on sanitized samples | Ingestion validation and persistence stay in backend services |
| Hydrology | Reproduce calculations and compare candidate models | No unvalidated forecast or threshold may drive operations |
| GIS/PostGIS | Inspect geometries, coordinate systems and spatial joins | Migrations and writes require reviewed scripts and backups |
| ML/computer vision | Compare experiments and evaluate held-out data | Model artifacts require provenance, metrics and review before deployment |
| Data quality | Profile missingness, units and timestamp consistency | Enforce critical constraints in API/database tests |

## Reproducibility checklist

- [ ] Dataset source, extraction time and license/permission are documented.
- [ ] Personal or sensitive fields are removed or appropriately protected.
- [ ] Time zone, units and coordinate reference system are explicit.
- [ ] Random seeds and model/config versions are recorded where relevant.
- [ ] Notebook outputs do not contain secrets or sensitive records.
- [ ] Core logic is extracted into tested modules rather than existing only in a notebook.
- [ ] A clean environment can reproduce the documented analysis.

## Licensing and provenance

Positron is an external tool distributed under Elastic License 2.0. Review its current license and terms before redistributing, embedding or offering it as a hosted service. This repository does not copy or vendor Positron source code, and does not add it to the production runtime.

## Upstream references

- [Positron repository](https://github.com/posit-dev/positron)
- [Positron documentation](https://positron.posit.co/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
