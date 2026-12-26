# SABT Development Progress

## Windows CI stabilization and review gate — 2026-11-30

- **Exact-head verification at the time of this entry:** commit `6c33f6cdd28677eb3d6934b34bcf6c128c01cff3` passed both Windows CI runs: [Pull Request run 46488186805](https://github.com/kokoosabzi/sabt/actions/runs/46488186805) and [branch push run 46488179993](https://github.com/kokoosabzi/sabt/actions/runs/46488179993). The Windows test job reported **272 passed, 4 warnings**; fresh SQLite upgrade, Alembic head, downgrade/re-upgrade, and the Windows launcher/transfer/backup/restore/restart smoke all passed.
- **Windows smoke coverage:** checked the legacy-database safety guard, setup, initial administrator, startup, Health/Portal, login, first project, Parent Contract `760123`, approved Buyer / Transferee transfer to `760123/1`, online backup, post-backup mutation, offline restore, restored transfer ownership, restart persistence, and process/PID cleanup.
- **Review findings:** CI previously syntax-checked only the two external Koko JavaScript files, not the large inline script in `app/static/index.html`; a previous browser failure had originated in that inline script. The coding-agent merge guidance also contradicted the user's explicit Windows acceptance gate.
- **Hardening added after the verified commit:** introduced `scripts/check_inline_js.py` and `tests/test_portal_inline_script_syntax.py` so the inline portal script is checked by Node during the Windows pytest run; aligned `SKILL.md` and `AGENTS.md` with the explicit manual Windows acceptance and user-approval merge gate.
- **Verification pending for the hardening commits:** rerun exact-head Windows CI after these new changes. Do not mark the inline syntax regression test as passed until that run completes.
- **Release gate:** PR #61 remains Draft and unmerged. Manual installation and acceptance on the user's own Windows PC, human visual review, and explicit merge authorization are still required. Linux and Android remain out of scope.
- **Next:** obtain green exact-head CI for the new syntax guard and documentation changes; then prepare the controlled Windows candidate for user acceptance. No feature expansion before this gate.

## Transfer operation portal and Windows MVP verification — 2026-11-20

- **Portal implementation:** added a Koko UI workspace dedicated to Parent Contract transfers. It loads the project's enabled `TRANSFER` type, people, properties, and active party roles; resolves the six-digit Parent Contract to its project-scoped record; creates the Operation; adds parties with optimistic version checks; and finalizes the transfer.
- **Operations list and resume:** added project-authorized, paginated `GET /operations?project_id=...` with optional status filter. The portal lists stored operations and can reopen an existing draft, in-progress, or finalized transfer by its operation ID. The list and detail are reloaded from SQLite after page refresh/server restart.
- **Dynamic workflow:** added `GET /projects/{project_id}/operation-types/{operation_type_id}/workflow-states`. Project-specific active states override global active states. The API reports invalid configurations (duplicate state/sequence, missing reserved states, or a configured `FINALIZED` state); the portal advances only to the next configured state and stops at `READY_FOR_FINALIZATION` for the dedicated finalize action. The UI intentionally filters to `TRANSFER` so non-transfer operation types are not run through the transfer state machine.
- **Party-role API:** added `GET /projects/{project_id}/party-roles`, requiring an active project and project-scoped `operation.view`. Only active, non-retired roles are returned; tests verify the approved Buyer / Transferee role and deny unauthenticated or unauthorized callers.
- **Browser coverage:** Chromium tests exercise the client-side workflow against a deterministic API test double, including create, party addition, reopen/resume, configured transitions, and finalization. This validates browser interactions and resume behavior; it is not a live-browser-to-Windows-server test.
- **Exact-head verification:** GitHub Actions run [44770942504](https://github.com/kokoosabzi/sabt/actions/runs/44770942504) passed on commit `4ffabe15d7e3bc75776ca11a09aadce5bed15d3c`: **268 tests passed, 4 warnings**; fresh SQLite upgrade, Alembic head, and downgrade/re-upgrade passed. The `windows-smoke` job also passed setup, fresh migration, administrator bootstrap, launcher startup, health/portal, API login, first project, Parent Contract `760123`, transfer finalization to `760123/1`, approved current-owner verification, online backup, post-backup mutation, offline restore, restart persistence, and process/PID cleanup.
- **Scope and limitations:** the portal's operation-entry workspace currently supports Parent Contract transfers only. Other operation-specific forms, approval/decision records, document attachment and review, and broader contract/restriction UI are not claimed complete. The operations table currently loads up to 100 rows per request. The server remains local-only on `127.0.0.1:8000`; manual acceptance on the user's own Windows PC is still outstanding.
- **Next:** add the remaining MVP operation fields and document/approval workflow for transfer cases, then prepare a controlled Windows candidate for the user's manual acceptance. Keep Android/mobile outside the current scope.

## First-project onboarding — 2026-11-19

- **Implemented:** `app/projects/service.py` and `app/projects/routes.py` add authenticated project creation and membership-filtered listing. `POST /projects` requires the global `project.create` permission, validates a unique internal code, mandatory unique two-digit contract code (10–99), and IANA timezone, then creates the Project and grants the creator active ProjectAccess in the same transaction.
- **Portal onboarding:** after login, the portal requests the user's accessible projects. If none exist, it shows a first-project form; after successful creation it selects the new project and continues to the existing dashboard. Existing users with accessible projects proceed directly to the portal.
- **Security:** unauthenticated users and users without `project.create` cannot create projects. The project list returns only active memberships for which `project.view` authorization succeeds. Project-scoped business permissions still require project access.
- **Tests added:** API coverage for first project creation, creator access, accessible project listing, unauthenticated/unauthorized denial, invalid two-digit code, and duplicate internal/contract codes; browser coverage for first-run onboarding visibility and automatic project selection.
- **Verification:** GitHub Actions run [44610454622](https://github.com/kokoosabzi/sabt/actions/runs/44610454622) passed on commit `2d482ba416d73a81494109f786bea7bfab76d4e4`: **228 tests passed**, including first-project API authorization, active membership, portal first-run onboarding, existing portal browser flows, Chromium E2E, fresh SQLite migration, Alembic head, and downgrade/re-upgrade. Three non-blocking warnings remain. The project creation flow and portal onboarding are validated on CI; no Windows installation package is claimed complete.
- **End-to-end verification:** GitHub Actions run [44611058327](https://github.com/kokoosabzi/sabt/actions/runs/44611058327) passed on commit `dc226a4e793f56de1577f7a01ccf864f14d5b8a5`: **229 tests passed**, including one fresh configured-database flow covering Alembic migration, first-admin creation, login, first-project creation, project listing, timezone context, and management dashboard. The same run passed Chromium E2E, fresh SQLite migration, Alembic head, and downgrade/re-upgrade. Four non-blocking warnings remain.
- **Windows launcher verification:** GitHub Actions run [44613817489](https://github.com/kokoosabzi/sabt/actions/runs/44613817489) passed on commit `75dc7b1321afa12b322958538dffb43491ccd3be`. The actual `windows-latest` job verified refusal to silently ignore a repository-local legacy database, dependency installation, fresh migration, first-admin seeding, launcher startup, Health and Portal HTTP 200, API login, first project creation, stop/start restart, persistence of both project data and authenticated session after restart, final stop, and process/PID cleanup. Linux suite: **230 passed**; Alembic fresh upgrade/head/downgrade/re-upgrade passed. Four non-blocking warnings remain.
- **SQLite backup/restore:** `app/backup.py` provides `python -m app.backup create` using SQLite's online backup API (including committed WAL data) and `python -m app.backup restore <file> --confirm` for offline restore. Restore refuses while the server PID file exists, validates SQLite integrity and SABT migration metadata, creates an automatic `sabt-pre-restore-*` safety copy, removes stale WAL/SHM sidecars, and atomically replaces the database. `sabt-backup` is also exposed as a console command.
- **End-to-end Windows backup verification:** GitHub Actions run [44615138143](https://github.com/kokoosabzi/sabt/actions/runs/44615138143) passed on commit `9a695182276116bb98d8ba36dd8ad60c367b3799`: **235 tests passed**; Windows runner verified legacy database guard, setup, migration, admin bootstrap service, start, health/portal, login, first project, online backup while running, stop, deliberate post-backup data mutation, offline restore, automatic pre-restore safety copy, restart, restored project/session persistence, and clean stop/PID removal. Fresh Alembic upgrade/head/downgrade/re-upgrade also passed. Four non-blocking warnings remain.
- **Current limitation:** the Windows server binds only to `127.0.0.1:8000`; this is a local single-machine preview. Backup encryption, retention policy, LAN access, password recovery, a standalone MSI/EXE installer, and human visual testing on a user's own Windows PC are not delivered.
- **Next:** prepare the Sabt Windows MVP candidate for controlled use on the user's machine, then apply the same installation, first-run, data persistence, and backup/restore discipline to Store and ClinicCore. Do not merge PRs until explicitly requested.

## Initial administrator bootstrap — 2026-11-19

- **Implemented:** centralized permission catalog in `app/auth/permission_catalog.py`; interactive one-time bootstrap in `app/bootstrap.py`; command entry point `sabt-bootstrap`; Windows PowerShell instructions in `HELP/ADMIN_BOOTSTRAP.md`.
- **Security behavior:** requires an Alembic database at the current head; prompts for username/display name/password without command-line secrets; enforces a 12-character minimum; hashes with the existing Scrypt implementation; creates a global Administrator role, its catalog permissions, and the initial user-role assignment in one transaction; refuses to proceed when any user already exists; does not overwrite accounts or generate a default password.
- **Authorization note:** the administrator role grants catalogued capabilities, but project-scoped actions still require active membership in the target project under the existing authorization service.
- **Verification:** GitHub Actions run [44608617274](https://github.com/kokoosabzi/sabt/actions/runs/44608617274) passed on commit `49fa47214537a7af40f4c4049a1c018783c29c7f`: **222 tests passed**, including first-admin creation, Scrypt password verification, permission seeding, invalid inputs, refusal after an account exists, Chromium browser E2E, fresh SQLite migration, Alembic head, and downgrade/re-upgrade. Three non-blocking deprecation warnings remain in the test output. No Windows package or launcher is claimed complete.
- **Known next dependency:** there is not yet a complete project-creation API/UI flow. The next MVP task after CI is a secure first-project creation path that grants the initial administrator active project access, followed by an end-to-end login/project smoke test.

## Windows MVP execution track — 2026-11-19

- **Platform scope:** Windows desktop/local-LAN only for the current MVP. Android and mobile application delivery are explicitly out of scope; mobile visual review is not an MVP gate.
- **Starting GitHub baseline:** PR #59 head `9d530f2ee2d3a94bacb9fb5f84a78dc0688cb007`; its associated GitHub Actions run `43956567360` completed successfully before this workstream.
- **Confirmed deployment gaps:** no root `setup.bat`, `start.bat`, or `stop.bat`; no first-admin bootstrap or centralized permission seed; runtime SQLite URL was hard-coded as `sqlite:///./sabt.db`, while Alembic separately read `alembic.ini`.
- **Delivered:** `app/db/config.py` now resolves an opt-in `SABT_DATA_DIR` to a stable `sabt.db` path shared by runtime and Alembic. The historical repository-relative default remains unchanged for development and existing installations. No existing database is moved, copied, or overwritten automatically.
- **Verification:** GitHub Actions PR run [44607369521](https://github.com/kokoosabzi/sabt/actions/runs/44607369521) passed on commit `8d6d3decc6f538065667703f7255419f60e99c50`, including the full pytest suite, Chromium browser tests, fresh SQLite upgrade, Alembic head check, and downgrade/re-upgrade. This verifies the database-path change, not the full Windows installer or MVP.
- **Next concrete tasks:** verify the database configuration tests in CI; then implement and test one-time interactive administrator bootstrap and a reviewed permission catalog; then implement the minimum project-creation/access workflow needed to reach a usable first project; only then add Windows setup/start/stop scripts and persistence/restart smoke coverage.

## Current status — reconciled 2026-10-21 (after PR #55)

- **Current phase:** Phase 0 — Foundation audit and stabilization. Reporting/UI additions are available, but they do not replace the foundational lifecycle, security, and data-integrity gates below.
- **Current `main` code milestone:** `0d9cc6df1ecfd3405aeb5aba7b50638f37790fac` (includes the operation transition/finalization guard and regression coverage for report exports, Jalali picker behavior, cross-project report isolation, and project-access checks for operation create/edit/finalize/party edits plus the legacy report alias).
- **Latest verified CI:** [run 39538937466](https://github.com/kokoosabzi/sabt/actions/runs/39538937466) passed on the post-merge `main` commit: full test suite, Chromium browser E2E, fresh SQLite migration upgrade, Alembic head verification, and downgrade/re-upgrade checks all passed.
- **Merged milestones:** PR #1 foundation/import stabilization; PR #7 Jalali calendar and controlled time selectors; PR #8 permission-scoped Excel exports; PR #9 print-ready report views. See the historical entries below for feature-specific CI evidence.
- **Implemented on `main`:** Parent Contract create/history/current-owner derivation and staged CSV/XLSX import; initial Persian RTL portal; management/workflow/event reports; CSV/XLSX exports; Jalali report date picker and project-timezone conversion; browser print-to-PDF views.
- **Still incomplete:** comprehensive workflow-event coverage; full operation lifecycle guarantees beyond the newly enforced transition/finalization-readiness path; full Contract/restriction services; managed document storage; appointments/reminders; template designer and server-side reproducible PDF generation; full search/admin UI; backup/restore and packaging.
- **Working rule:** Treat current code, tests, and migration evidence as implementation facts; treat architecture documents as requirements. Do not infer unrecorded events or time-in-state. Do not guess unresolved business rules.
- **Merge rule:** After a focused change passes required CI/tests and review, merge it promptly; do not leave stable PRs open by default. Never merge failing or unverified work.

> Historical notes below are retained as an audit trail. Where an older unchecked item or status statement conflicts with this reconciled section or a later dated entry, treat it as superseded and update it when its section is next touched.

## Phase plan

### Phase 0 — Foundation audit and stabilization
- [x] Review authentication/session expiry, revocation, password hashing, and deny-by-default authorization for the currently exposed API surface: service/unit tests cover project access and roles, API tests cover login/me/logout, expired/revoked sessions, inactive accounts, and invalid credentials, and password verification rejects unbounded stored scrypt parameters (PRs #36 and #38; CI passed in [run 39329277841](https://github.com/kokoosabzi/sabt/actions/runs/39329277841)).
- [x] Bound password-hash verification to the supported scrypt cost parameters and salt/digest lengths so malformed stored values cannot request unbounded derivation work (PR #36; CI passed in [run 39328523927](https://github.com/kokoosabzi/sabt/actions/runs/39328523927)).
- [ ] Verify project isolation for every service and resource lookup.
- [x] Scope parent-contract history, current-owner derivation, and report joins to the owning project, with cross-project regression tests (PR #15; CI passed in [run 39148879162](https://github.com/kokoosabzi/sabt/actions/runs/39148879162)).
- [x] Harden current-owner person lookups against inconsistent legacy links lacking ProjectPerson membership; foreign-project transferees and missing initial-owner membership are covered by regression tests (PR #16; CI passed in [run 39152941082](https://github.com/kokoosabzi/sabt/actions/runs/39152941082)).
- [x] Verify registration-number allocation under four concurrent independent SQLite sessions; allocations were unique and the persisted sequence counter matched the successful allocation count (PR #32; CI passed in [run 39326782286](https://github.com/kokoosabzi/sabt/actions/runs/39326782286)).
- [x] Review operation creation/finalization transaction boundaries and validation order; explicitly document caller-owned commit/rollback and test rollback of draft creation links/events plus transfer sequence, status, snapshots, version rows, and finalization events (PR #34; CI passed in [run 39327559692](https://github.com/kokoosabzi/sabt/actions/runs/39327559692)).
- [x] Reject inactive Property records during operation creation, with a regression test that verifies no Operation row is written (PR #11; CI passed in [run 39147040578](https://github.com/kokoosabzi/sabt/actions/runs/39147040578)).
- [x] Revalidate Property, ProjectProperty association, Person, ProjectPerson membership, and PartyRole active/retired state before finalization side effects (PR #12; CI passed in [run 39147926546](https://github.com/kokoosabzi/sabt/actions/runs/39147926546)).
- [x] Validate registration-number format configuration before sequence state changes (PR #13; CI passed in [run 39148105940](https://github.com/kokoosabzi/sabt/actions/runs/39148105940)). PR #14 also rejects attribute access in templates before sequence state changes; CI passed in [run 39148808964](https://github.com/kokoosabzi/sabt/actions/runs/39148808964).
- [x] Compare ORM metadata against migrations for tables, columns, nullability, foreign keys, unique constraints, CHECK constraints, and explicit indexes; the parity test also treats SQLite unique indexes as equivalent uniqueness enforcement (PR #30; CI passed in [run 39325948273](https://github.com/kokoosabzi/sabt/actions/runs/39325948273)).
- [x] Enforce project-scoped composite foreign keys for operation property/parent-contract references and parent-contract initial-person/property references (PR #17; CI passed in [run 39153566324](https://github.com/kokoosabzi/sabt/actions/runs/39153566324)).
- [x] Bind workflow events to the same project as their operation with a composite foreign key and cross-project regression test (PR #19; CI passed in [run 39157027847](https://github.com/kokoosabzi/sabt/actions/runs/39157027847)).
- [x] Bind each OperationParty to both its operation project and a ProjectPerson membership through composite foreign keys; migration preflights existing data rather than inventing missing memberships (PR #21; CI passed in [run 39297451554](https://github.com/kokoosabzi/sabt/actions/runs/39297451554)).
- [x] Enforce same-project appointment-operation junctions with composite foreign keys and reject legacy cross-project links during migration preflight (PR #23; CI passed in [run 39298120817](https://github.com/kokoosabzi/sabt/actions/runs/39298120817)).
- [x] Scope person/property snapshots to the owning operation project, enforce snapshot party/person and operation/property consistency, and preflight legacy snapshot rows (PR #25; CI passed in [run 39298821916](https://github.com/kokoosabzi/sabt/actions/runs/39298821916)).
- [x] Require every operation to reference an operation type configured for the same project, with a composite foreign key and migration preflight (PR #27; CI passed in [run 39299732784](https://github.com/kokoosabzi/sabt/actions/runs/39299732784)).
- [x] Bind Contract rows to the project and property of their source operation, with a migration preflight for inconsistent existing rows (PR #29; CI passed in [run 39300745345](https://github.com/kokoosabzi/sabt/actions/runs/39300745345)).
- [x] Reject existing bearer sessions when their user account is deactivated (PR #18; post-merge CI passed in [run 39156896547](https://github.com/kokoosabzi/sabt/actions/runs/39156896547)).
- [x] Add CI for tests and fresh-database migration round-trip.
- [x] Add regression tests for authorization, session expiry/revocation, numbering behavior, operation project isolation, and ORM/migration parity.
- [x] Require active ProjectPerson membership before adding an OperationParty; reject missing, inactive, or cross-project membership before writes.
- [x] Require an expected operation version for party edits and finalization; reject stale party edits without side effects.
- [x] Record the verified findings and exact CI evidence in this progress ledger.

### Parent Contract schema foundation
- [x] Add additive Alembic migration for Project.contract_code, ParentContract, and Operation transfer-chain fields.
- [x] Add matching ORM models/constraints and update the logical ERD/database schema documentation.
- [x] Verify migration upgrade/downgrade/re-upgrade and ORM table/column/foreign-key/nullability parity in CI (run `38590960614`).
- [x] Add pure validation/formatting helpers and tests for two-digit Project contract codes, six-digit Parent Contract numbers, four-digit suffixes, and positive child sequences.\n- [x] Integrate validation helpers into authorized Parent Contract creation and enforce project-code immutability after first use.
- [x] Add transactional transfer child-number allocation on finalization; never use MAX()+1.
- [x] Add service tests for authorized Parent Contract creation, leading-zero preservation, missing project code, invalid suffixes, project membership/property association, duplicate suffix, and missing project access.
- [x] Add tests for project-code immutability, stale project versions, and invalid project contract codes.
- [x] Add tests for transfer sequence uniqueness and rollback.

### Phase 1 — Complete operation lifecycle
- [ ] Define and implement working snapshots at operation creation.
- [ ] Validate required parties, documents, fields, and workflow before finalization.
- [ ] Integrate registration-number allocation into finalization with safe rollback semantics.
- [ ] Include optional Contract and required historical data in operation snapshots.
- [ ] Make optimistic-locking guarantees mandatory for mutating operation services where required.
- [ ] Add tests for finalization failures, success, idempotency/conflict, and immutable version snapshots.

### Phase 2 — Contracts and restrictions
- [ ] Implement Contract service and its exactly-one-Property invariant.
- [ ] Implement configurable Contract Number uniqueness scopes transactionally.
- [ ] Implement rule-based restriction evaluation and audited overrides.
- [ ] Add CSV/Excel/clipboard import staging, preview, validation, and transactional confirmation.
- [ ] Add tests for uniqueness scopes, restriction rules, import rollback, and authorization.

### Phase 3 — Documents and storage
- [ ] Implement safe filesystem storage service and logical storage keys.
- [ ] Implement document metadata, authorization, replacement, archive, and Admin-only physical deletion.
- [ ] Add size/type validation and SHA-256 integrity hashes.
- [ ] Add tests for traversal prevention, unauthorized access, replacement audit, and archival.

### Phase 4 — Appointments and reminders
- [ ] Implement appointment type behavior and configurable slot duration.
- [ ] Implement reservation capacity/conflict handling with concurrency protection.
- [ ] Implement Present/No-Show/Cancel/Done transitions and Operation links.
- [ ] Implement in-app reminders with deduplication and retry policy.
- [ ] Add tests for conflicting reservations, status transitions, and duplicate reminders.

### Phase 5 — Forms, templates, and PDF
- [ ] Implement immutable template revisions and activation validation.
- [ ] Implement approved data bindings only; never execute template-supplied code.
- [ ] Implement PDF generation and direct-print flow.
- [ ] Record exact template revision and immutable branding/QR inputs for reproducibility.
- [ ] Add rendering and historical reproducibility tests.

### Phase 6 — Search, UI, and administration
- [ ] Implement authorized search across supported entities.
- [ ] Build Persian RTL dashboard, operation stepper, quick navigation, and configuration screens.
- [ ] Add project/global role management and a documented permission matrix.
- [ ] Add UI/API integration tests for permission boundaries and project isolation.

### Phase 7 — Backup, restore, packaging, and release
- [ ] Implement full restorable snapshots with database, managed files, templates, branding, and generated documents.
- [ ] Add manifest, checksums, safe SQLite snapshot, atomic publication, and rotation.
- [ ] Implement Admin-only restore with mandatory pre-restore backup and post-restore validation.
- [ ] Package for Windows/LAN deployment and document installation/recovery.
- [ ] Run release checklist and restore drill.

## Verified baseline

### Implemented foundation components
- [x] Architecture/domain documentation and coding-agent guidance.
- [x] FastAPI, SQLAlchemy, Alembic model/migration foundation.
- [x] Password hashing, bearer sessions, and authorization foundation.
- [x] Operation create/party/finalize service skeleton and snapshot structures.
- [x] Operation–Appointment many-to-many association; redundant direct appointment FK removed.
- [x] Transactional registration-number allocator with policy/scope checks; currently supports reset policy `NEVER` only.
- [x] CI workflow runs pytest and Alembic upgrade/downgrade/re-upgrade checks on pushes and pull requests.

### Verified on GitHub Actions
- [x] On commit `e5a882401f62c1f68c302ea94c89783bff5ef73e`: **25 passed, 2 warnings**; Python test suite passed.
- [x] On commit `1b1903875e7ddcfe4bcfc2289324aafae9ad76a8`: **27 passed, 2 warnings**; added tests for inactive roles and revoked project access.
- [x] Fresh SQLite Alembic upgrade reached `0006_remove_operation_appointment_id (head)`.
- [x] Alembic downgrade to base and re-upgrade to head passed.
- [x] ORM/migration parity test passed for table names, column names, foreign keys, and column nullability (run `38343796388`, commit `1cc1ed2b946db611d7af6bbb751f7020fbd74fdc`).
- [x] Latest branch head `014e868cf88bd0e10332986abf081f2c25165319`: GitHub Actions run **38343582096 completed successfully**. This commit only updates progress documentation; the run verifies the current branch's CI workflow.
- [x] Latest test run `38343819274` succeeded on commit `1b1903875e7ddcfe4bcfc2289324aafae9ad76a8`: 27 tests passed, fresh migration succeeded, and downgrade/re-upgrade round trip succeeded.

## Known implementation gaps and risks

- [ ] Registration-number allocation is not integrated into finalization.
- [ ] Finalization does not yet validate required party/document/workflow/restriction rules.
- [ ] Working snapshot at operation creation is not implemented.
- [ ] Finalization snapshot does not include Contract data.
- [ ] Numbering concurrency has not been tested in this workstream.
- [ ] `OperationTypeWorkflow` uniqueness with nullable `project_id` needs review because SQLite permits multiple NULL values in unique keys.
- [ ] Migration 0006 downgrade re-adds legacy `appointment_id` without restoring the former foreign-key behavior.
- [ ] Runtime database URL is hard-coded as `sqlite:///./sabt.db`; validated environment configuration is still needed.
- [ ] Authorization guard currently accepts a fixed `project_id`; it does not yet resolve project scope dynamically from a request path/body.
- [ ] Optimistic locking is optional in current operation-service calls when `expected_version` is omitted.

## Decision log

- 2026-10-09: Added `SKILL.md`, `AGENTS.md`, and initial progress tracking.
- 2026-10-13: Added CI and expanded foundation regression tests on `codex/foundation-audit`.
- 2026-10-13: CI run `38343582096` passed for branch head `014e868cf88bd0e10332986abf081f2c25165319`.
- 2026-10-13: CI run `38343819274` passed with 27 tests, including revoked-project-access/inactive-role checks and schema nullability parity.
- 2026-10-13: CI run `38468577088` passed with 36 tests and SQLite migration upgrade/downgrade/re-upgrade checks. Added project-membership validation for OperationParty writes and mandatory optimistic version checks for party edits/finalization.
- 2026-10-13: Documented the Parent Contract / transfer Operation architecture proposal; implementation and numbering edge cases remain open.
- 2026-10-14: Added `create_parent_contract` and `set_project_contract_code` services on `codex/foundation-audit`, including authorization, project/person/property association checks, string-safe six-digit number creation, duplicate safeguards, optimistic project version checks, and project-code immutability after first use.
- 2026-10-14: Added migration `0008_transfer_sequence_counter`, the ParentContract counter, validation when linking an Operation to a Parent Contract, atomic child-number allocation during finalization, and rollback/sequential-number tests. CI run `38594111665` passed 85 tests and the migration upgrade/downgrade/re-upgrade round-trip through `0008_transfer_sequence_counter`.

## Parent Contract transfer-chain design update — 2026-10-13

- [x] Recorded the proposed stable six-digit Parent Contract root and per-transfer child business number convention in architecture/domain/workflow/schema documents.
- [x] Confirmed Project codes are two numeric digits starting at `10`; `01`–`09` are not used. The code is shared by all members/contracts in a Project.
- [x] Confirmed the four-digit parent suffix may be entered manually or imported from Excel/CSV; imports may also include optional unit/property details.
- [x] Distinguished a genuine transfer (new Operation) from a correction to an existing finalized transfer (OperationVersion/correction workflow).
- [x] Documented parent-number search/history, current-owner derivation, transactional child numbering, and staged Excel/CSV import as design targets.
- [x] Freeze Project contract-code rules: unique two-digit codes from `10` to `99`; a code cannot be changed or cleared after a Parent Contract uses it.
- [x] Freeze child numbering as positive decimal suffixes (`/1`, `/2`, `/10`); allocation is transactional and issued child numbers are never reused.
- [x] Confirm ownership changes only from a valid finalized transfer and the `BUYER_TRANSFEREE` role; draft/non-finalized operations do not change the current owner.
- [ ] Resolve remaining import policy questions: legacy historical ordering, duplicate Person/Property matching, and whether later import-template versions should accept additional source columns.
- [x] Implement Parent Contract schema, create service, child-number allocation, authorized history/current-owner query, and staged CSV/XLSX import with preview, revalidation, explicit confirmation, and transaction rollback coverage.
- [x] Expose authorized Parent Contract history and current-owner information in the reporting portal.

## Next task

Continue Phase 0 foundation audit: verify authorization/project isolation across service and resource lookups, operation creation/finalization transaction boundaries, registration-number allocation rollback/concurrency assumptions, and ORM/migration parity. Keep event-coverage limitations explicit; do not report time-in-state until all relevant transitions are persisted.


## Confirmed ownership rule — 2026-10-14
- [x] User confirmed the owner-changing party role is **Buyer / Transferee**.
- [x] Canonical role code is `BUYER_TRANSFEREE`; a Parent Contract transfer cannot be finalized without at least one active party with this role.
- [x] Current owner is derived from the latest valid finalized transfer with a finalized current OperationVersion and Buyer / Transferee party; draft operations do not change ownership.
- [x] Parent Contract history response includes the current owner and identifies whether it came from the initial contract or a finalized transfer.
- [ ] Verify latest CI for the buyer/transferee rule and current-owner derivation; then expose the history service through an authorized API route.


## API and management reporting update — 2026-10-14
- [x] Added authenticated `GET /contracts/parent/{contract_number}/history` route using the authorized service; maps invalid number, missing contract, and forbidden access to HTTP 422/404/403.
- [x] Registered the contract-history router in the FastAPI app.
- [x] Specified a Persian RTL management portal, daily/date-range workflow reports, contract transfer-chain report, ad-hoc reports, drill-down behavior, permissions, timezone/Jalali date handling, pagination, and export/audit rules in `UI_FLOW.md`.
- [x] Add API tests for contract-history route authentication, authorization, invalid numbers, not-found responses, and response shape.
- [x] Implement portal summary/report APIs from verified stored data with project-scope and permission checks.
- [x] Implement initial contract-history UI and Persian RTL portal/report screens; advanced UI and browser end-to-end tests remain.
- [ ] Implement staged Excel/CSV import with validation, preview, explicit confirmation, transactional persistence, and import result report.
- [ ] Keep PR #1 draft and do not merge until tests and review are complete.

- [x] GitHub Actions run [38602455911](https://github.com/kokoosabzi/sabt/actions/runs/38602455911) passed on API route/test commit `814f87851f9c439bb66c22b83e6f5d255088834d`; the CI workflow includes the full pytest suite and SQLite migration round-trip.



## Reporting implementation (2026-10-15)
- [x] Add project-scoped management summary indicators and paginated workflow report queries with status/type/contract/property/creator filters.
- [x] Expose `/reports/management/summary` and `/reports/workflow`; retain `/reports/management-summary` as a deprecated compatibility alias.
- [x] Add service tests for metrics, project permission, range validation, filters and pagination, plus route-registration checks.
- [x] Add route-level tests for report permissions, range validation, empty metrics and paginated results.
- [x] Verify GitHub Actions run [38636249232](https://github.com/kokoosabzi/sabt/actions/runs/38636249232): 105 tests passed; fresh SQLite upgrade, Alembic head, downgrade and re-upgrade passed.
- [x] Check report authorization before resolving the requested Project, avoiding disclosure of inaccessible Project existence; add a cross-project regression test.
- [x] Add WorkflowEvent records for operation creation/finalization and a project-scoped, paginated `/reports/workflow/events` API; report only persisted events.
- [ ] Extend event capture to all relevant lifecycle changes (party edits, cancellation/rejection, assignments and appointment transitions) before claiming comprehensive workflow history or time-in-state.


## Management and workflow reports — 2026-10-15
- [x] Implement project-scoped management summary from stored operation and Parent Contract records.
- [x] Implement a paginated workflow report with time range, status, operation type, Parent Contract/child number, property and creator filters.
- [x] Expose authenticated report endpoints; permission checks and project scope are enforced in the service.
- [x] Add report service/API tests and fix route-registration test compatibility with current FastAPI.
- [x] CI run [38635961043](https://github.com/kokoosabzi/sabt/actions/runs/38635961043) passed: 104 tests, 2 warnings; fresh SQLite migration, Alembic head, downgrade and re-upgrade checks also passed.
- [x] Add workflow event history endpoint based on persisted events; no inferred events or hidden time-in-state estimates.
- [ ] Extend event recording to every relevant workflow transition before offering a comprehensive event timeline.
- [ ] Build the Persian RTL portal and report pages; add CSV/Excel/PDF export after UI/API contract review.

- [x] Require timezone-aware report range bounds and normalize them to UTC; add malformed parent/child contract filter validation.
- [x] Add dashboard counts for currently open operations and parent-contract transfers finalized in the selected period, without inferring unrecorded state transitions.
- [x] Latest verification: [GitHub Actions run 38636446498](https://github.com/kokoosabzi/sabt/actions/runs/38636446498) passed **105 tests, 2 warnings**, plus fresh SQLite upgrade, Alembic head, downgrade and re-upgrade checks.


## Workflow event audit stream — 2026-10-15
- [x] Add migration `0009_workflow_events` and matching `WorkflowEvent` ORM model with project/operation/actor references and time indexes.
- [x] Record `OPERATION_CREATED`, `PARTY_ADDED`, and `OPERATION_FINALIZED` in the same database transaction as their source actions.
- [x] Add project-scoped, time-filtered, paginated `GET /reports/workflow/events` using event occurrence time rather than operation creation time.
- [x] Document the event table, transaction behavior, and current event coverage in `DATABASE_SCHEMA.md`.
- [x] Verify CI run [38636861666](https://github.com/kokoosabzi/sabt/actions/runs/38636861666): 106 tests passed; migration upgrade/downgrade/re-upgrade checks passed.
- [x] Verify latest CI run [38637141106](https://github.com/kokoosabzi/sabt/actions/runs/38637141106): 106 tests passed, including registration of the event report endpoint; SQLite migration round-trip passed.
- [ ] Extend event recording to every implemented workflow state transition as the workflow engine grows; do not report time-in-state until all required transitions and timestamps are persisted.
- [ ] Build the Persian RTL portal UI after the foundation stabilization gate; the repository currently has no frontend application.

- [x] Latest workflow-event verification: [GitHub Actions run 38636873310](https://github.com/kokoosabzi/sabt/actions/runs/38636873310) passed **106 tests, 2 warnings**, including fresh SQLite migration and downgrade/re-upgrade checks.

- [x] Add API regression coverage for `GET /reports/workflow/events` and ensure both event and linked Operation queries are scoped to the authorized project.
- [x] Latest verified branch checks: [GitHub Actions run 38637248974](https://github.com/kokoosabzi/sabt/actions/runs/38637248974) passed **107 tests, 2 warnings**, plus fresh SQLite migration, Alembic head, downgrade and re-upgrade checks.


## Persian reporting portal UI — 2026-10-16
- [x] Add responsive Persian RTL interface at `/portal/` with login/logout, management summary, paginated workflow report, persisted workflow events and Parent Contract history lookup.
- [x] Add a smoke test confirming the portal is served as Persian RTL HTML.
- [x] GitHub Actions run [38881571821](https://github.com/kokoosabzi/sabt/actions/runs/38881571821) passed on the portal implementation commit; the workflow runs pytest and SQLite migration round-trip checks.
- [x] Add permission-scoped CSV exports for workflow and workflow-event reports, with UTF-8 BOM for Persian text and a 5,000-row export ceiling.\n- [x] Add Excel exports, Jalali calendar/time controls, and project-timezone-aware date display (completed in later entries below).
- [x] Add Chromium browser E2E coverage for critical reporting/import flows.
- [ ] Add a dedicated graphical transfer-tree visualization; current portal supports parent-contract history lookup but this does not imply a full graphical tree.


## CSV report exports — 2026-10-17
- [x] Add `GET /reports/workflow/export.csv` and `GET /reports/workflow/events/export.csv`, reusing the report service's project and permission checks.
- [x] Preserve filters and time bounds in exported data; export all matching rows up to 5,000 and reject larger exports instead of silently truncating them.
- [x] Emit UTF-8 CSV with BOM for Persian-compatible spreadsheet opening and safe CSV escaping via Python's csv writer.
- [x] Add portal download buttons for workflow and event reports; downloads reuse the visible filters and bearer session.
- [x] Add tests for CSV encoding, response headers, and project access denial.
- [x] GitHub Actions run [39053557591](https://github.com/kokoosabzi/sabt/actions/runs/39053557591) passed after fixing the BOM test expectation. PR validation is being checked separately.
- [x] Neutralize spreadsheet formula injection in text cells beginning with `=`, `+`, `-` or `@`; add a regression test.

- [x] Added a regression test for spreadsheet formula injection protection in commit `df5751b3b3a5cbc7ca58ea5885624499ff39905f`; final CI verification is pending.


## Project-timezone reporting update — 2026-10-17
- [x] Added authenticated `GET /reports/project-context?project_id=...`; it returns the project's configured timezone only to users who have dashboard or workflow-report permission and active project access.
- [x] Reject invalid configured timezone identifiers rather than silently displaying timestamps in another timezone.
- [x] Updated the portal to format displayed timestamps in the selected project's IANA timezone.
- [x] Updated datetime-local report filters to interpret entered wall-clock times in the project's timezone and convert them to UTC before calling report APIs; nonexistent local times caused by timezone transitions are rejected with a user-facing message.
- [x] Default report range is now initialized in project-local time after authorized project context loads.
- [x] Added API tests for timezone context, workflow-only permission, and denial without report permissions.
- [x] CI run [39054310436](https://github.com/kokoosabzi/sabt/actions/runs/39054310436): test suite passed; fresh SQLite migration, Alembic head, downgrade and re-upgrade steps all passed on commit `338e414d10a017ea0c82f80c812010b83c4cace8`.
- [x] Superseded by the shared Jalali date/time picker standard recorded below; report dates are selected from a Jalali calendar and time uses controlled hour/minute selectors.

## Latest work — staged contract import API

- [x] Bulk-import feature browser end-to-end automation is implemented and verified on Chromium.
- [x] Added a bounded CSV/XLSX parser for parent-contract import rows (`suffix`, `initial_person_id`, optional `property_id`), including strict column checks, row limits, file-size limits, and row-level format validation.
- [x] Added an authenticated preview endpoint that checks project authorization, project status/code, existing duplicates, active people/project membership, and optional property/project association without writing records.
- [x] Added a confirmation endpoint that revalidates client-submitted rows and attempts all contract creations within one transaction; it relies on existing parent-contract service rules and database constraints.
- [x] Added parser tests for CSV/XLSX success, invalid columns/data, unsupported file types, encoding, empty data, and size limits.
- [x] Added a Persian RTL portal page for file selection, preview table, validation issues, explicit confirmation, and success/error feedback.
- [x] Added API tests for preview-without-writes, successful confirmation, duplicate rows, and missing create permission.
- [x] Added API regression tests that force a failure on the second row and simulate a uniqueness conflict arising after preflight; both assert that the entire batch is rolled back with zero persisted contracts.
- [x] Added inline editable fields for suffix, initial person ID, and optional property ID in the preview table, plus a no-write `/contracts/parent/import/validate` endpoint to refresh duplicate and association checks after edits.
- [x] Added API regression coverage proving duplicate suffixes can be corrected and revalidated without creating records, plus a portal smoke test for the inline-edit/revalidate controls.
- [x] Inline preview correction and server-side revalidation are implemented and covered by API/UI smoke tests; malformed file structure/columns still require fixing the source file and uploading again.
- [x] Hardened parser resource limits: CSV rows are processed incrementally, the 2,000-row cap is enforced during parsing, duplicate/blank headers and mismatched row widths are rejected, and XLSX archives are screened for encryption, excessive ZIP entries, and expanded size above 50 MiB.
- [x] Added regression tests for malformed CSV headers/rows, the row cap, and invalid XLSX ZIP content.
- [x] CI run [39055555558](https://github.com/kokoosabzi/sabt/actions/runs/39055555558) passed: **135 tests passed**, plus fresh SQLite migration, Alembic head, downgrade and re-upgrade checks.
- [x] Added a real Playwright/Chromium browser E2E covering sign-in, CSV selection, duplicate preview, inline correction, server revalidation, explicit confirmation, and persisted contract-number verification.
- [x] GitHub Actions run [39055125021](https://github.com/kokoosabzi/sabt/actions/runs/39055125021) passed on commit `583878d27e93b75c71ebf00e657fe58f5bed4c3d`: **128 tests passed**, fresh SQLite migration upgrade, Alembic head verification, and downgrade/re-upgrade all succeeded (2 deprecation warnings).
- [x] GitHub Actions run [39055134348](https://github.com/kokoosabzi/sabt/actions/runs/39055134348) also passed on the latest documentation commit `f18768092ceb1a925e9fe1eb00266b4f121bd214`.
- [x] GitHub Actions run [39055279448](https://github.com/kokoosabzi/sabt/actions/runs/39055279448) passed after inline correction and UI smoke-test additions: **130 tests passed**, fresh SQLite upgrade, Alembic head, downgrade, and re-upgrade all succeeded.
- [x] Latest progress-documentation CI run [39055286369](https://github.com/kokoosabzi/sabt/actions/runs/39055286369) passed on commit `cb8606c253057654bea74f5be636eed52f14c253`.
- [x] Browser E2E verified in CI run [39056308692](https://github.com/kokoosabzi/sabt/actions/runs/39056308692): **136 tests passed**, plus fresh SQLite migration, Alembic head, downgrade and re-upgrade checks.
- **Integrated:** PR #4 (browser E2E) merged into PR #3; PR #3 (parser hardening) merged into PR #2; PR #2 (staged import) merged into PR #1.
- **Stable foundation milestone:** PR #1 merged into `main` as commit `083f6728adf3107c04535b05fe944f94b5b0b802` after the combined 136-test CI and SQLite migration round-trip passed.


## Jalali reporting-period controls — 2026-10-17
- [x] Replace Gregorian browser datetime-local inputs with explicit Jalali date and time fields in the Persian RTL reporting portal.
- [x] Accept Persian and Latin numerals, validate Jalali month/day combinations using the browser's Persian calendar data, and convert the selected date/time using the authorized project's timezone before sending UTC API bounds.
- [x] Initialize the seven-day report window and current time using the selected project's timezone and display timestamps using Persian locale formatting.
- [x] Add Playwright/Chromium browser coverage for invalid Jalali dates, Persian-digit input, and successful report loading with a Jalali date range.
- [x] Update the README to describe current date handling and separate implemented from planned export/event work.
- [x] Verified GitHub Actions run [39057009090](https://github.com/kokoosabzi/sabt/actions/runs/39057009090) on commit `1d7aa9dd922cd7914c6b5ca3b1494eafdde67dea`: **137 tests passed, 2 warnings**; Chromium browser E2E passed and fresh SQLite upgrade, Alembic head, downgrade, and re-upgrade all passed.


## Shared date/time picker standard — 2026-10-17
- [x] Replace manual Jalali date text entry with a read-only, keyboard-accessible calendar picker; dates are selected from valid Jalali calendar days only.
- [x] Replace free-entry time fields with hour/minute selection controls in 24-hour format; initialize from the selected project's timezone.
- [x] Use the browser's built-in Persian calendar data (Intl) without CDN or runtime network dependency, preserving offline/LAN compatibility.
- [x] Keep UTC storage/API timestamps and project-timezone conversion unchanged; add Chromium browser E2E coverage for picker-only date entry and hour/minute controls.
- [x] GitHub Actions run [39057857094](https://github.com/kokoosabzi/sabt/actions/runs/39057857094) passed on commit `b6152b0dc0a1c4aaedab877af0ac03e346b37627`: **137 tests passed, 2 warnings**; Chromium E2E and fresh SQLite upgrade, Alembic head, downgrade, and re-upgrade checks all passed.


## Excel report exports — 2026-10-17
- [x] Add permission-scoped Excel (.xlsx) export for management summary metrics, workflow operations, and persisted workflow events.
- [x] Reuse the same project authorization and report filters as the corresponding JSON/CSV endpoints; cap bulk exports at 5,000 rows.
- [x] Create right-to-left worksheets with Persian headers, freeze panes, filters, and bounded column widths.
- [x] Neutralize formula-like untrusted text cells and serialize structured event metadata safely.
- [x] Add API tests that reopen generated workbooks, validate Persian headers/content type, and verify project authorization.
- [x] GitHub Actions run [39058393067](https://github.com/kokoosabzi/sabt/actions/runs/39058393067) passed on commit `f36c746d6f2696171b39046a8942bdc104f0642d`: **142 tests passed, 2 warnings**; Chromium E2E and fresh SQLite upgrade, Alembic head, downgrade, and re-upgrade checks all passed. Excel timestamp columns are explicitly labeled UTC; PDF/print exports remain the next slice.


## PDF-ready report printing — 2026-10-17
- [x] Add print-ready RTL layouts for management summary, all filtered workflow rows, all filtered persisted-event rows, and contract transfer history.
- [x] Provide an explicit “Print / Save PDF” action in the print view; use the browser/Windows print engine so the user can choose “Save as PDF” without a server-side PDF dependency or internet access.
- [x] Keep dynamic report values in text nodes rather than injecting them as HTML; enforce project-scoped APIs and a 5,000-row limit for bulk print reports.
- [x] Add a Chromium E2E check for the RTL, PDF-ready management print view.
- [x] GitHub Actions run [39058723867](https://github.com/kokoosabzi/sabt/actions/runs/39058723867) passed on commit `1344fe479d6d973225b4c8d50b27773899a96301`: **143 tests passed, 2 warnings**; Chromium E2E and fresh SQLite upgrade, Alembic head, downgrade, and re-upgrade checks all passed.
- [x] Final merged `main` verification: [GitHub Actions run 39058901990](https://github.com/kokoosabzi/sabt/actions/runs/39058901990) passed **143 tests, 2 warnings** after PR #9 was merged.


## Project-isolation audit — 2026-10-20

- [x] Merged PR #40 after CI passed: inaccessible and nonexistent Parent Contract numbers now return the same HTTP status and response body; inactive-user authorization errors remain distinct. Merge commit: `cbf1fd5dace789c791e6e06ea6190c4027e5ad36`.
- [x] Reviewed project-scoped report queries: management summary, workflow operations, workflow events, and report project context authorize project access before returning data; report queries filter by project ID, and workflow-event queries also verify the linked operation belongs to that project.
- [x] Reviewed core project-scoped relations already protected by composite foreign keys: operations ↔ project operation type/property/parent contract; operation parties ↔ operation/project-person membership; operation appointments ↔ appointment/operation; snapshots ↔ operation/person/property/party; contracts ↔ operation/property; workflow events ↔ operation.
- [x] Found a remaining database-integrity gap in project-specific configuration: workflow, numbering, and contract-number policies could pair a project ID with an operation type configured only for another project.
- [x] Added migration 0017 and matching ORM composite foreign keys for `operation_type_workflows`, `numbering_policies`, and `contract_number_policies`; `NULL project_id` remains the global-configuration mode.
- [x] Migration 0017 checks for existing invalid scoped configuration rows and aborts with counts instead of silently changing them.
- [x] Added a database regression test proving all three policy tables reject cross-project operation-type references while global configuration rows remain valid.
- [x] Verified CI for migration 0017 and the full suite on commit `ce45e31d2bed627de42e26103256026977402df6`; GitHub Actions run [39485712728](https://github.com/kokoosabzi/sabt/actions/runs/39485712728) passed, including fresh SQLite upgrade, Alembic head, downgrade, and re-upgrade.
- [x] Focus-reviewed existing Operation service entry points: create and finalize authorize against the operation's project; operation-type activation, property/project association, parent-contract project, appointment project, and party membership are checked against that same project before writes/finalization.
- [x] Focus-reviewed Parent Contract service entry points: creation and project-code changes authorize against the supplied project; history lookup authorizes against the resolved Parent Contract's project and scopes linked Operations and owner/person membership to that project.
- [x] Focus-reviewed report service entry points: report project context authorizes before returning project data; management/workflow/event queries filter by project, and event reports also constrain the linked Operation to the same project.
- [x] Merged PR #41 by squash after CI run [39485712728](https://github.com/kokoosabzi/sabt/actions/runs/39485712728) passed on code commit `ce45e31d2bed627de42e26103256026977402df6`. Merge commit: `88f062f3cab2f1bc293707e2298f36dc3db79d1a`.
- [x] Confirmed the current app entrypoint mounts contracts, contract import, and reports routes; no policy-configuration mutation router is mounted in `app/main.py`. Operation services are currently reviewed at service level, but are not mounted as an API router in that entrypoint.
- [ ] Continue the broader Phase 0 service/resource authorization audit and add route-level authorization tests whenever policy/configuration mutation endpoints are introduced. The focused review above is not proof that every service is covered; database constraints do not replace service authorization.
- [ ] Verify post-merge CI on `main` for merge commit `88f062f3cab2f1bc293707e2298f36dc3db79d1a`; the available workflow lookup has not returned a post-merge run yet.

## Operation lifecycle audit — 2026-10-20

- [x] Compared `app/operations/service.py::finalize_operation` with `WORKFLOWS.md` and `DOMAIN_MODEL.md`.
- [x] Found a concrete lifecycle gap: finalization currently rejects already-finalized operations and stale versions, but does not enforce the documented transition path `Draft → In Progress → Ready for Finalization → Finalized`. Existing tests intentionally finalize drafts directly, so adding a simple status guard alone would break established test fixtures and transfer-finalization tests.
- [x] Implemented on PR #42: permission-checked workflow transitions, optimistic-version checks, persisted workflow events, configured ready-for-finalization guard, and regression coverage for skipped/stale transitions and transfer/finalization side effects. CI run [39487383294](https://github.com/kokoosabzi/sabt/actions/runs/39487383294) passed on the prior code revision; a later review added rejection of duplicate workflow sequence numbers, so the latest head still requires CI.
- [x] Implemented the focused lifecycle change on branch `feature/operation-workflow-transitions`; PR #42 adds the transition service and enforces the ready-for-finalization guard. Full CI passed on the final branch head in run [39488009480](https://github.com/kokoosabzi/sabt/actions/runs/39488009480), including browser tests and SQLite migration round-trip.


## Operation workflow transition implementation — 2026-10-20

- [x] Added a service-level `transition_operation` function on focused branch `feature/operation-workflow-transitions`. It requires project-scoped `operation.edit`, checks optimistic version, rejects transitions from finalized operations, uses active project-specific workflow states (falling back to global states only when no project-specific states exist), allows only the next configured `sequence_no`, and records a workflow event.
- [x] Added focused service tests for rejecting skipped transitions, successful state/event/version updates, missing configuration, and stale versions.
- [x] Reviewed the branch diff against the workflow model and service tests; found and fixed an ambiguity where duplicate `sequence_no` values could make the next configured state depend on row ID.
- [x] CI run [39488009480](https://github.com/kokoosabzi/sabt/actions/runs/39488009480) passed on the updated head: browser tests, full test suite, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade.
- [x] Follow-up completed in the same PR: finalization now requires the configured `READY_FOR_FINALIZATION` state, and finalization/transfer tests advance through configured states before finalizing.


## Finalization readiness enforcement — 2026-10-20

- [x] `finalize_operation` now rejects operations unless `current_workflow_state == READY_FOR_FINALIZATION` and the active workflow configuration contains that state.
- [x] Project-specific workflow configuration takes precedence; global workflow configuration is used only when no active project-specific workflow is configured.
- [x] Existing successful/negative finalization and transfer tests were adjusted to use the transition service instead of bypassing the lifecycle.
- [x] Added a regression test proving a DRAFT operation cannot be finalized directly.
- [x] Initial CI run [39487122804](https://github.com/kokoosabzi/sabt/actions/runs/39487122804) found two stale assertions expecting DRAFT after advancing operations to READY_FOR_FINALIZATION. The assertions were corrected; subsequent CI run [39487383294](https://github.com/kokoosabzi/sabt/actions/runs/39487383294) passed on the prior revision; final-head CI run [39488009480](https://github.com/kokoosabzi/sabt/actions/runs/39488009480) also passed after adding duplicate-sequence validation and its regression test.


## Excel Parent Contract import leading-zero handling — 2026-10-20

- [x] Audited the existing CSV/XLSX import path before extending it; parsing and preview are side-effect free, duplicate detection is present, confirmation revalidates submitted rows, and API tests cover rollback on later-row failure and a duplicate appearing after preview.
- [x] Found an Excel usability edge case: numeric suffix cells formatted as `0000` display leading zeroes in Excel, but parsing only saw the underlying numeric value and rejected it.
- [x] Added support for preserving leading zeroes only when the XLSX suffix cell explicitly uses the four-zero number format. Plain numeric/general cells are not guessed or silently rewritten.
- [x] Added parsing tests for formatted numeric cells and unformatted numeric cells.
- [x] CI run [39488513533](https://github.com/kokoosabzi/sabt/actions/runs/39488513533) passed on this PR head: full pytest suite, Chromium browser E2E coverage, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade checks.

## Import endpoint authorization regression coverage — 2026-10-20

- [x] Security review confirmed that import preview, edited-row validation, and confirmation all flow through project-scoped `parent_contract.create` authorization before returning preview data or writing contracts.
- [x] Added explicit negative API regression tests for `/validate` and `/confirm` when project create permission is absent; both assert HTTP 403 and no contract writes.
- [x] CI run [39489204971](https://github.com/kokoosabzi/sabt/actions/runs/39489204971) passed on this test head: full test suite, Chromium browser E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade checks.

## Report export authorization audit — 2026-10-20

- [x] Reviewed management summary, workflow report, workflow event report, and export routes; report services authorize project scope before querying report data.
- [x] Added negative API regression coverage for management-summary XLSX, workflow-events XLSX, and workflow-events CSV exports when project access is revoked; each must return HTTP 403.
- [x] PR [#45](https://github.com/kokoosabzi/sabt/pull/45) merged as `fe64f420b6fd587badddac432e17cea36f06ce41` after CI run [39489639488](https://github.com/kokoosabzi/sabt/actions/runs/39489639488) passed on the exact PR head: full pytest suite, Chromium browser E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade checks.
- [x] Post-merge CI run [39489788033](https://github.com/kokoosabzi/sabt/actions/runs/39489788033) passed on `main` (`fe64f420b6fd587badddac432e17cea36f06ce41`): full test suite, Chromium browser E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade checks.


## Jalali picker browser edge coverage — 2026-10-20

- [x] Existing Chromium E2E already verifies picker-only report date selection, next-month navigation, 24-hour hour/minute selectors, and successful project-local report loading.
- [x] Added browser regression coverage for previous/next month navigation across calendar year boundaries, Escape dismissal, explicit close, Today selection in the project timezone, and aria-expanded state restoration.
- [x] CI run [39490535124](https://github.com/kokoosabzi/sabt/actions/runs/39490535124) passed on code head `fca86516c9b5ab3f6a750d864f0f4a2355430811`: full test suite (including Chromium browser E2E), fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade. The progress-ledger update itself must also pass CI on the new exact head before merge.
- [x] PR [#47](https://github.com/kokoosabzi/sabt/pull/47) merged as `5070fa33fdb480b3b93ea50b4465bc5432bc7ca1`; post-merge CI run [39490899824](https://github.com/kokoosabzi/sabt/actions/runs/39490899824) passed on `main`, including the full test suite, Chromium browser E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade.

## Cross-project report isolation regression — 2026-10-21

- [x] Extended the authorization audit beyond missing-access cases: a user with a global report role and access to one project must not query or export report data for a different project.
- [x] Added API regression coverage across management summary, workflow report, workflow-event report, and representative XLSX/CSV export routes.
- [x] PR [#49](https://github.com/kokoosabzi/sabt/pull/49) merged as `ffd1c5e7dd7ccc162b5ffaf7c2318c3d52bd9de8`; exact-head CI run [39537854800](https://github.com/kokoosabzi/sabt/actions/runs/39537854800) passed, and the later post-merge `main` CI run [39538937466](https://github.com/kokoosabzi/sabt/actions/runs/39538937466) passed the full test and migration suite.

## Operation creation project-access regression — 2026-10-21

- [x] Added a service-level regression test proving a global `operation.create` role does not bypass project access. Revoking the user's project access must reject operation creation and leave both operations and workflow events unchanged.
- [x] Exact-head CI run [39538033155](https://github.com/kokoosabzi/sabt/actions/runs/39538033155) passed; post-merge `main` CI run [39538132382](https://github.com/kokoosabzi/sabt/actions/runs/39538132382) also passed.


## Operation transition project-access regression — 2026-10-21

- [x] Added a service-level regression test proving that revoking project access blocks workflow transitions even when the user retains the global `operation.edit` role.
- [x] Asserted the operation status, workflow state, optimistic version, and workflow-event count remain unchanged after denial.
- [x] Exact-head CI run [39538171164](https://github.com/kokoosabzi/sabt/actions/runs/39538171164) passed; subsequent post-merge `main` CI [39538546535](https://github.com/kokoosabzi/sabt/actions/runs/39538546535) passed the merged operation-access regression set.


## Operation finalization project-access regression — 2026-10-21

- [x] Added a service-level regression test proving finalization is denied when project access is revoked, even while the user retains the global `operation.finalize` role.
- [x] Asserted denied finalization leaves the operation unfinalized, preserves its optimistic version, creates no operation-version snapshot, and adds no workflow event.
- [x] Exact-head CI run [39538418993](https://github.com/kokoosabzi/sabt/actions/runs/39538418993) passed the full test suite, Chromium browser E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade.
- [x] PR #53 merged as `c956a65aae085da5166925331a65dfa0d29c6f02`; post-merge `main` CI run [39538546535](https://github.com/kokoosabzi/sabt/actions/runs/39538546535) passed all test and migration checks.


## Operation party-edit project-access regression — 2026-10-21

- [x] Added a service-level regression test proving that adding a party is denied after project access is revoked, despite the global `operation.edit` role.
- [x] Asserted denied party editing preserves the operation version and creates neither an `OperationParty` row nor a workflow event.
- [x] Exact-head CI run [39538603636](https://github.com/kokoosabzi/sabt/actions/runs/39538603636) passed all test and migration checks.
- [x] Post-merge `main` CI run [39538709426](https://github.com/kokoosabzi/sabt/actions/runs/39538709426) passed all test and migration checks.


## Legacy management-report alias authorization regression — 2026-10-21

- [x] Added API regression coverage for the deprecated `/reports/management-summary` compatibility endpoint.
- [x] Asserted that a user without project access receives `403 forbidden`, matching the authorization behavior of the current report routes.
- [x] Exact-head CI run [39538815596](https://github.com/kokoosabzi/sabt/actions/runs/39538815596) passed the full test suite, Chromium browser E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade.
- [x] PR #55 merged as `0d9cc6df1ecfd3405aeb5aba7b50638f37790fac`; post-merge `main` CI run [39538937466](https://github.com/kokoosabzi/sabt/actions/runs/39538937466) passed the same full suite and migration checks.


## Operation transition API — 2026-10-27

- [x] Added authenticated `POST /operations/{operation_id}/transition` backed by the existing project-authorized transition service.
- [x] Added request validation for target state, expected version, and optional reason; successful requests commit and rejected requests roll back.
- [x] Mounted the operations router and added API tests for successful transitions/event recording, authentication, stale versions, forbidden permission, invalid/skipped states, and missing operations.
- [x] Fixed two failures found by CI: the route test now checks the public OpenAPI schema (compatible with deferred FastAPI routers), and the Jalali browser test no longer advances the end-date picker an extra month.
- [x] Exact-head CI run [40573573599](https://github.com/kokoosabzi/sabt/actions/runs/40573573599) passed the full test suite, Chromium browser setup/E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade.
- [x] PR #58 marked ready for review after exact-head CI passed; it remains open and unmerged.
- Next task: continue Phase 0 audit with focused API/service authorization and project-isolation coverage.


## Operation API project-isolation follow-up — 2026-10-27

- [x] Added API regression coverage proving project access and a global `operation.view` permission do not expose another project's operation details or party list.
- [x] Exact-head CI run [#619](https://github.com/kokoosabzi/sabt/actions/runs/40576122396) passed on commit `32a6ec29b3b9ffd60522913e92c07e65187b661d`: full test suite, Chromium browser E2E, fresh SQLite upgrade, Alembic head verification, and downgrade/re-upgrade.
- [x] Updated PR #58 verification notes with the exact-head CI result; PR remains open and unmerged.
- Next task: continue Phase 0 audit of service/resource project isolation and transaction boundaries before expanding the operation API surface.

## Atomic workflow transition concurrency — 2026-10-27

- [x] Replaced the transition's read-then-write version increment with a conditional database update on the expected version.
- [x] Added a regression test simulating a competing version change between the initial read and conditional update; stale transition returns `409 stale_operation` and records no transition event.
- [x] Exact-head CI run [#622](https://github.com/kokoosabzi/sabt/actions/runs/40577183228) passed the full test suite, Chromium browser E2E, fresh SQLite migration, Alembic head verification, and downgrade/re-upgrade.
- [x] Updated PR #58 verification notes; PR remains open and unmerged.
- Next task: continue the Phase 0 audit with transaction/concurrency checks for other operation mutations, especially adding parties.

## Atomic party mutation concurrency — 2026-10-27

- [x] Changed `add_party` to increment the operation version with a conditional database update, rejecting stale concurrent writes before inserting a party or event.
- [x] Added a regression test that simulates a competing version change after the initial read and asserts the request returns `409 stale_operation` without persisting a party or event.
- Verification pending: exact-head CI for the new service and test changes.


## Atomic operation finalization concurrency — 2026-10-27

- [x] Added a conditional version claim before transfer-number allocation and snapshot writes, so concurrent finalization requests cannot both proceed with the same expected version.
- [x] Added a service regression test simulating a competing version change after validation; stale finalization must raise `stale_operation` and persist no finalization version, property snapshot, or finalization event.
- Verification pending: exact-head CI for finalization concurrency changes.
- PR #58 remains open and unmerged.
## Manual Parent Contract and transfer finalization API — 2026-11-20

- **Manual Parent Contract API:** added authenticated `POST /contracts/parent`. It uses the project's fixed two-digit code plus a validated four-digit suffix, preserves leading zeroes, requires active project membership for the initial person and optional property, and maps authorization/validation/conflict failures to 403/422/409 without partial writes.
- **Operation finalization API:** added authenticated `POST /operations/{operation_id}/finalize` with mandatory `expected_version` and optional reason. The route owns the transaction boundary and commits the immutable operation version, person/property snapshots, transfer number allocation, and workflow event together; rejected finalizations roll back.
- **Transfer API regression tests:** added coverage for manual parent creation, duplicate/invalid suffixes, authentication and create permission, finalization readiness, stale versions, finalize permission denial, immutable snapshots, and the finalized transfer/current-owner response.
- **End-to-end transfer API test:** creates Parent Contract `760123`, creates a transfer Operation, adds the `BUYER_TRANSFEREE` party, advances through `DRAFT → IN_PROGRESS → READY_FOR_FINALIZATION`, finalizes to `760123/1`, and verifies the approved transferee becomes current owner. A negative test proves missing buyer/transferee rolls back the transfer sequence.
- **Windows runner smoke expanded:** after first project creation it seeds isolated person/property/type data, executes the real Parent Contract and transfer APIs, verifies `760123/1` and current owner, creates an online backup, deliberately mutates the project name and transfer sequence/child number, restores the backup, restarts SABT, and verifies the original transfer and session are intact.
- **Verified CI:** GitHub Actions run [44764282904](https://github.com/kokoosabzi/sabt/actions/runs/44764282904) passed on commit `12122edfbc801921910311402bcc9e6c04f119e9`: **248 tests passed, 4 warnings**; fresh SQLite upgrade/head/downgrade/re-upgrade passed; Windows setup, login, project creation, Parent Contract creation, transfer finalization, approved current-owner lookup, backup mutation, restore, restart persistence and PID/process cleanup all passed.
- **Scope limitation:** this is API and automated Windows-runner verification, not a complete user-facing transaction-entry UI. Person/property CRUD screens and operation entry/approval forms are still needed before calling the entire SABT workflow a usable desktop MVP. Manual acceptance on the user's own Windows machine remains outstanding.


## Windows MVP candidate verification reconciliation — 2026-12-26

- **Exact candidate commit verified:** `ed4d8c7515e75e1f463d282d5cc93b48cd917021` on PR #61. GitHub Actions PR run [46503911276](https://github.com/kokoosabzi/sabt/actions/runs/46503911276) and branch-push run [46503899392](https://github.com/kokoosabzi/sabt/actions/runs/46503899392) both completed successfully.
- **Windows test suite:** 273 passed, 4 warnings in 42.96 seconds. The inline portal JavaScript syntax regression test ran as part of pytest; the two standalone Koko JavaScript files also passed `node --check`.
- **Migration checks:** fresh SQLite upgrade, Alembic head verification, downgrade to base, and re-upgrade all completed successfully.
- **Windows launcher smoke:** setup's legacy-database guard, dependency installation, fresh migration, first-admin bootstrap, launcher startup, Health/Portal, login, first-project creation, Parent Contract `760123`, transfer finalization to `760123/1`, approved transferee/current-owner verification, online backup, offline restore, restart persistence, and process/PID cleanup all passed.
- **Warnings:** four non-blocking pytest warnings across two deprecation categories: Starlette TestClient's use of `httpx`, and Alembic's missing `path_separator` setting. GitHub Actions also emitted a runner-level Node.js 20 deprecation notice for the pinned checkout/setup actions; no job failed.
- **Documentation reconciliation:** the 2026-11-30 entry correctly recorded that hardening verification was pending at that time. The later exact-head run above closes that pending CI item; it does not close manual acceptance.
- **Installer status:** this candidate is installable through `setup.bat` but is not a standalone EXE/MSI. It requires Python 3.12, Python Launcher, and internet access for initial package installation. Runtime data is stored separately under `%LOCALAPPDATA%\\SABT`.
- **Release gate remains open:** the user has not yet reported a successful installation and visual/operational acceptance on their own Windows PC. PR #61 remains Draft and must not be merged until that acceptance and explicit authorization.
- **Next:** perform the controlled Windows installation and acceptance checklist; record defects and fix them in a focused change. Only after acceptance should standalone installer packaging be treated as the next release task.


## Standalone Windows installer implementation — 2026-12-26

- PR #61 was merged into main after explicit user approval (squash merge cd48e818ba3c2097df230f3d7c4480b4968ad9da).
- Added a self-contained Windows CLI entry point for setup, migrations, first-admin bootstrap, local start/stop, and SQLite backup/restore.
- Added an Inno Setup definition for a per-user SABT-Setup.exe. Program files are installed separately from %LOCALAPPDATA%\SABT; uninstall deliberately preserves the database and backups.
- Added a Windows GitHub Actions workflow that builds with PyInstaller, compiles the installer with Inno Setup, installs it silently, checks migrations and first-admin status, verifies Health/Portal startup and stop/PID cleanup, uninstalls, and verifies database preservation.
- Build and validation pending: the installer is not considered delivered until the Windows workflow completes successfully and its SABT-Setup.exe artifact is retrieved and verified.
- Release limitations: x64 Windows 10/11 only; the installer is not code-signed; SmartScreen may show an unknown-publisher warning; local-only server binding remains unchanged. Manual installation and visual acceptance on the user's own Windows PC are still required.


- First installer CI attempt (run 51891143595) correctly reached PyInstaller but failed because the relative --add-data paths were resolved relative to the generated spec/work directory. The workflow now supplies absolute source paths and no longer attempts to collect Alembic's optional test submodules. No installer artifact was produced by that failed attempt.


- Second installer CI attempt (run 51891270407) successfully built SABT.exe and SABT-Setup.exe, silently installed the package, applied migrations, reported needs-admin, started the packaged server, passed Health and Portal checks, stopped the server, and removed the PID file. The final uninstall-preservation assertion failed because a PowerShell environment variable was set only in the preceding workflow step and was not persisted to the next step. The check now resolves the isolated data path directly from RUNNER_TEMP; this was a test-harness issue, not a product uninstall deletion. The failed run did not publish an artifact.


- Third installer CI attempt (run 51891477983) again passed the complete packaged install/start/Health/Portal/stop smoke. The uninstall assertion still referenced the step-local SABT_DATA_DIR in its separate step; the previous patch changed the earlier database-existence assertion but not this second occurrence. Both assertions now use the same explicit RUNNER_TEMP data path. The installer artifact was not published by the failed run.


- Fourth installer CI attempt (run 51891690530) passed PyInstaller, Inno Setup compilation, silent install, migrations, first-admin status, packaged server startup, Health and Portal checks, stop/PID cleanup, and uninstall while preserving the database. Artifact upload alone failed because a backslash was accidentally retained before the GitHub Actions run-number expression in the artifact name. The workflow now removes that invalid character; the previous run did not publish an artifact.


- **Installer build succeeded:** GitHub Actions run [51891916559](https://github.com/kokoosabzi/sabt/actions/runs/51891916559), source commit fa8d5bc72eb9099ee4ecb2da5a309a6df6fcbc0e, completed successfully. PyInstaller build, Inno Setup compilation, silent install, fresh SQLite migration, needs-admin state, packaged server Health and Portal checks, stop/PID cleanup, silent uninstall, and preservation of the user database all passed.
- **Generated artifact:** SABT-Windows-Setup-5, artifact ID 17889998514, 23,087,520-byte ZIP containing SABT-Setup.exe (23,636,139 bytes). Artifact retention expires 2027-01-25.
- **Installer SHA-256:** d3263aa2482a77675d0839ce968ab26fdc4f4184695e2b3e23360f42e76feb0c.
- The artifact was downloaded and the contained executable extracted for delivery in this conversation. This build is not code-signed. Manual installation and visual/operational acceptance on the user's own Windows PC remain the final release gate.
