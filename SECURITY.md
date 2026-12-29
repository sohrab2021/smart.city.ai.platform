# Security Policy

## Reporting a vulnerability

Report suspected vulnerabilities privately through GitHub's private vulnerability reporting for this repository, if it is enabled. Do not open a public issue for a security problem.

Do not include credentials, API keys, tokens, private data, production configuration, or precise sensitive infrastructure details in a report. Describe the affected component, impact, and the smallest safe steps needed to reproduce the issue.

## Critical-infrastructure caution

This project discusses smart-city, water, dam, GIS, IoT, and AI systems. Do not connect experimental code to production control systems or safety-critical infrastructure without documented authorization, a formal risk assessment, network segmentation, and human oversight.

Treat sensor, MQTT, model, and external API input as untrusted. Validate ranges and provenance, authenticate devices and services, use least-privilege credentials, and keep audit logs without secrets or unnecessary personal data.

## Supported versions

Only the current `main` branch is supported unless a release is explicitly marked as supported.

## Response

Reports are reviewed on a best-effort basis. Please allow time for investigation and remediation before public disclosure.
