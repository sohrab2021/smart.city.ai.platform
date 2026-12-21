# Contributing

Thank you for helping improve Smart City AI Platform.

## Principles
- Keep the water-infrastructure use case and safety boundary clear.
- Prefer small, reviewable changes and documented interfaces.
- Do not copy code from other repositories unless licensing and attribution have been reviewed and the change is explicitly approved.
- Never commit secrets, private data, production telemetry or credentials.
- Label demo and simulated data clearly.

## Development
- Backend: Python 3.12; install backend/requirements.txt and run pytest -q.
- Frontend: Node.js 22; run npm install, npm run typecheck and npm run build.
- For container changes, validate Compose configuration and document required environment variables.

## Pull requests
Include purpose, design notes, tests run, screenshots for UI changes, migration/rollback notes and security implications. Version and document breaking API/data-contract changes.

## Safety review
Changes touching telemetry, maps, AI outputs or critical infrastructure must describe provenance, uncertainty, access control and human-review behavior. Autonomous control features are out of scope.
