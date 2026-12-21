# Integrations

Integrations should be isolated adapters with explicit contracts, timeouts, retries, provenance and least-privilege credentials. Upstream projects are references; their source code is not copied into this repository.

## IoT
- MQTT / Eclipse Mosquitto: authenticated local broker profile is included. Define topic namespaces, payload schemas, device identity, replay protection and TLS before production.
- ThingsBoard: candidate device-management and telemetry integration. Use documented APIs and scoped credentials; it is not installed by this Compose stack.

## Geospatial and data
- PostgreSQL/PostGIS provides the spatial storage foundation.
- External GIS services should be read-only initially. Record coordinate reference systems and data licensing.

## AI provider adapters (planned)
Hosted APIs such as OpenAI, Gemini and Claude, and local runtimes such as Ollama/Qwen, may be evaluated behind a provider-neutral interface. Keep keys in a secret manager or runtime environment, never source control. Require validation, timeouts, cost limits and human review. RAG must enforce document permissions and cite source passages.

## Vision and documents
Image/video analytics, OCR and document processing should run asynchronously with retention, authorization, confidence thresholds and reviewer workflows.

## Integration checklist
1. Document purpose, owner, data classification and legal basis.
2. Define and version the schema.
3. Use a dedicated least-privilege identity.
4. Set timeout, retry/backoff, rate and payload limits.
5. Log correlation IDs without secrets or unnecessary personal data.
6. Test failure modes and revoke credentials on offboarding.
