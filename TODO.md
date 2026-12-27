# C1 Hub TODO

Last updated: 2026-12-27 (after safe rollback of broken student-accounts deploy)

## P0 — Production / recovery (do now)

- [x] Preserve broken work on branch: `wip/student-accounts-broken` (points to `c0b433b`).
- [x] Safe rollback on `main`: reverted `c0b433b` with `5d428cb` (pushed to GitHub).
- [ ] Confirm Railway redeployed `main@5d428cb` and site is healthy.
  - [ ] `GET /health` => 200 `{"status":"ok","database":"ok"}`
  - [ ] `GET /directory` => 200
  - [ ] `GET /schedule` => 200
  - [ ] `GET /student/<id>` => 200
- [ ] If 503 persists after deploy: check Railway logs and DB state (likely DB schema drift / missing or partially applied migration). Back up DB before any manual fix.
- [ ] Rotate/confirm staff admin credentials (do not use weak passwords like `1`). Reset via: `flask --app wsgi create-admin --username admin`.
- [ ] Confirm production `SECRET_KEY` is set (not `dev-only-change-me`).

## P0 — Fix the broken feature (on `wip/student-accounts-broken`, not on main)

Root cause (suspected, confirmed by live behavior): `c0b433b` added `Student.kosen_id/password_hash` + migration `6b237bb6b96b_add_student_account_fields.py`, but production DB was not migrated. Pages querying `Student` (`/directory`, `/schedule`, `/student/*`) returned 503; `/health` stayed 200 because it only runs `SELECT 1`.

- [ ] Run `flask --app wsgi db upgrade` on Railway before/with deploy that includes model+schema changes.
- [ ] Add a deploy/release step that runs migrations automatically (or documented Railway release command).
- [ ] Add a startup/schema check that fails clearly when DB is behind migrations.
- [ ] Smoke-test after migration: `/health`, `/directory`, `/schedule`, `/auth/login`, student login/signup/reset.
- [ ] Only merge `wip/student-accounts-broken` back to `main` after migration + smoke tests pass.

## P1 — CI / tests (why this wasn’t caught)

- [ ] Add GitHub Actions CI (no workflows currently exist).
  - [ ] Run `python -m pytest -q` on push/PR.
  - [ ] Run `npm run lint:js` when JS changes.
- [ ] Add migration smoke test in CI: apply `flask --app wsgi db upgrade` on a fresh DB, then run tests.
- [ ] Add tests that exercise migrated schema (not only `db.create_all()` from models) for key routes: `/directory`, `/schedule`, `/student/<id>`, auth flows.
- [ ] Add a post-deploy smoke script for key routes.

## P1 — Student accounts (finish safely)

- [ ] Verify official KOSEN IDs and roster emails (replace placeholders/missing data).
- [ ] Prevent duplicate KOSEN IDs/emails; confirm official ID format.
- [ ] Add rate limiting / lockout for student signup/login/reset.
- [ ] Ensure student sessions cannot access staff-only routes; add tested logout (student session only).
- [ ] Connect real password-reset email delivery (pick Resend or useSend; configure env vars; mock tests). Never reveal whether account exists.
- [ ] Do not expose student phone numbers to unauthenticated users.

## P2 — Reliability / security / UX

- [ ] Protect public RSS refresh path (`?refresh=1`) / require staff; validate feed URLs to block SSRF (localhost/private/link-local/metadata).
- [ ] Validate event organizer input safely (no 500 on non-numeric input).
- [ ] Add DB backup procedure + tested restore.
- [ ] Improve `/health` to distinguish service states without leaking secrets.
- [ ] Pagination/search/filter for directory, announcements, news, schedule.
- [ ] Complete i18n coverage and mobile UI polish.

## Notes

- Working baseline: `98c382023fc4a30baf6ff48af4c3ebdb37b1a69b`
- Broken feature preserved at: `wip/student-accounts-broken` (`c0b433b`)
- Rollback commit on main: `5d428cb`
