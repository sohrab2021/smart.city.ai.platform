# Integrations

Integrations should be isolated adapters with explicit contracts, timeouts, retries, provenance and least-privilege credentials. Upstream projects are references; their source code is not copied into this repository.

## Operator entry — default operational workflow\nThe dashboard manual-entry form is the default path for operational readings. An authenticated operator selects a registered sensor, enters the observed value and source time, and identifies themselves. New entries default to `unverified`; they are excluded from AI analytics until an authorized reviewer explicitly marks quality as `good`. No field data is preloaded or fabricated.\n\n## MQTT telemetry — optional integration (disabled by default)
When the Compose `iot` profile is enabled, Mosquitto and a dedicated Python ingestion worker start. Only enable this integration after an explicit deployment decision and source authorization. When enabled, the worker subscribes to `<MQTT_TOPIC_PREFIX>/telemetry/+`; the final topic segment is the registered sensor code. MQTT messages are integration inputs, not operator-verified records. The worker forwards JSON payloads to the protected API using `INGEST_API_TOKEN`.

Example topic: `smartcity/telemetry/LEVEL-001`

Example payload:
```json
{
  "observed_at": "2026-12-22T10:00:00Z",
  "value": 12.45,
  "unit": "m",
  "quality": "good",
  "source": "field-gateway-01",
  "is_simulated": false,
  "event_id": "gateway-01-sequence-0001"
}
```

Create the MQTT broker password file and configure the same username/password in `.env` before enabling the profile. The password file is local-only and must never be committed. Production deployments should add TLS, per-device identities and topic ACLs; this starter profile uses a single ingestion identity.

## ThingsBoard
ThingsBoard remains a candidate device-management and telemetry integration. It is not included in this Compose stack. An adapter should use documented APIs and scoped credentials.

## Geospatial and data
PostgreSQL/PostGIS provides the spatial storage foundation. The current API exposes asset coordinates and a GeoJSON FeatureCollection endpoint; full GIS layers and spatial analysis are future work. External GIS services should be read-only initially. Record coordinate reference systems and data licensing.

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

## Weather and hydrology data — first integration slice
- Open-Meteo forecast adapter: hourly precipitation, rain, snowfall, temperature, humidity, reference ET₀, runoff and wind; daily precipitation, ET₀ and temperature summaries.
- Open-Meteo historical archive adapter: ERA5/ERA5-Land reanalysis for asset coordinates and a bounded date interval. Archive estimates are not local station observations and may have a publication delay.
- Hydrology station observations can be imported in batches through `POST /api/v1/hydrology/import`. Register sensors first, preserve the provider's source name and quality status, use stable event IDs, and review units/timezone/vertical datum before import.
- Iranian regional water authorities' hydrometric feeds are not presumed to have a public API. A source-specific connector requires an authorized endpoint or a supplied export and its data dictionary.
