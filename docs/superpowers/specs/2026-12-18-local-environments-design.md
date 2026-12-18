# Local Development, Test, and Production Environments

## Intent

Keep the current working application as production while giving development and test work isolated Docker services, URLs, databases, backups, and visible labels.

## Goals

- `main` is the production branch and production remains at `http://localhost:3030`.
- `dev` is the shared development branch at `http://localhost:3031`.
- `test` is the pre-production testing branch at `http://localhost:3032`.
- Development and test each use a different PostgreSQL volume, backend port, backup directory, and Compose project name.
- Development and test show a persistent, accessible environment badge. Production has no non-production badge.
- Changes move through pull requests: feature → dev → test → main.

## Non-goals

- No cloud deployment, external CI service, or automatic merge is introduced now.
- Production financial data is never copied into development or test.
- No existing user data is altered.

## Approaches considered

1. One Compose stack with dynamically switched ports and data volumes. This risks starting the wrong environment with production data.
2. **Selected: one Compose configuration with committed environment files and distinct Compose project names.** It keeps configuration small while Compose isolates every named volume and container.
3. Three duplicated Compose files. This would drift over time and make maintenance harder.

## Design

The Compose configuration accepts frontend, backend, database, backup, and environment-label variables. Committed example files define the exact values for production, development, and test. Docker commands use a matching `--project-name` value so the `postgres_data` volume remains isolated per environment.

The frontend receives `APP_ENV` at runtime. A small environment banner renders only for `development` and `test`, using labels "DEVELOPMENT" and "TEST ENVIRONMENT". The production user interface remains unchanged.

The README provides exact start, stop, and update commands plus the promotion path. Branch protection and GitHub review requirements will be configured manually in the GitHub repository settings after the branches exist.
