# Local Environments Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Provide safely isolated local development, test, and production Docker environments with clear non-production UI labels.

**Architecture:** Parameterize the existing Compose stack through committed environment templates and unique Compose project names. Add a runtime environment badge in the shared workspace shell, then document the commands and pull-request promotion flow.

**Tech Stack:** Docker Compose, PostgreSQL, Next.js 16, TypeScript, FastAPI.

**Spec:** `docs/superpowers/specs/2026-12-18-local-environments-design.md`

## Global Constraints

- Production remains `main` at `http://localhost:3030`.
- Development and test data must never share Docker volumes, backups, or ports with production.
- Production must not display a non-production environment badge.
- Do not add cloud services or automatic merges.

## Review Focus

- An incorrect project name must not make development/test reuse production data.
- The environment badge must not appear when `APP_ENV=production` or unset.
- The documented URLs must map to unique frontend, backend, and PostgreSQL ports.
- Environment files must not contain real secrets.
- Existing production startup remains backward-compatible with the current `.env` values.

---

### Task 1: Parameterize Docker environments

**Files:**
- Modify: `compose.yaml`
- Create: `env/production.env.example`
- Create: `env/development.env.example`
- Create: `env/test.env.example`

**Interfaces:**
- Consumes: Docker Compose variable interpolation.
- Produces: `APP_ENV`, `FRONTEND_PORT`, `BACKEND_PORT`, `POSTGRES_PORT`, and `BACKUP_DIR` configuration inputs.

- [ ] Add a failing configuration check that renders development and test Compose configurations with different host ports and environment names.
- [ ] Run the configuration check and verify it fails before the new templates and variables exist.
- [ ] Parameterize database host port, backend backup mount, and `APP_ENV` frontend/backend variables in `compose.yaml`.
- [ ] Add the three safe environment templates with ports: production 3030/8080/55432, development 3031/8081/55433, test 3032/8082/55434.
- [ ] Run `docker compose config` for all three templates and verify distinct ports and backup paths.

### Task 2: Show non-production environments visibly

**Files:**
- Create: `frontend/src/components/layouts/EnvironmentBadge.tsx`
- Modify: `frontend/src/components/layouts/WorkspaceShell.tsx`
- Modify: `frontend/src/app/globals.css`
- Test: `frontend/tests/environment-badge.test.mjs`

**Interfaces:**
- Produces: `EnvironmentBadge({ environment?: string })` that returns nothing for production and a labelled badge for development/test.

- [ ] Write a failing test proving production is hidden and development/test labels are exposed.
- [ ] Run the frontend test and confirm it fails because the badge module does not exist.
- [ ] Implement `EnvironmentBadge` and render it in the top bar with accessible label text.
- [ ] Add compact responsive styles that distinguish development from test without obscuring navigation.
- [ ] Run the focused test and the frontend test suite.

### Task 3: Document safe usage and branch workflow

**Files:**
- Modify: `README.md`
- Modify: `.gitignore`

**Interfaces:**
- Consumes: environment templates and Compose project names from Task 1.
- Produces: copyable startup commands and the feature → dev → test → main PR process.

- [ ] Document setup commands that copy templates to local `.env` files and start each named Compose project.
- [ ] Document that production data/backups must never be used in dev/test.
- [ ] Add ignore rules for per-environment local overrides and backup folders.
- [ ] Verify documentation commands match the committed files and port values.

### Task 4: Create branches and validate isolation

**Files:**
- Modify: Git branches `dev`, `test`

**Interfaces:**
- Consumes: committed environment configuration.
- Produces: `dev` and `test` branches originating from the validated `main` commit.

- [ ] Commit the environment implementation on a reviewable setup branch.
- [ ] Create `dev` and `test` from the approved setup commit and push all branches to GitHub.
- [ ] Render Compose configuration for production, development, and test; run backend and frontend automated tests.
- [ ] Start development and test stacks, verify health endpoints and badges, then stop only those two stacks.
