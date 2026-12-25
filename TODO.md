# C1 Hub Improvement TODO

Use this file to plan work for the C1 Hub. Pick one item at a time, create a branch, add or update tests, and open a pull request.

## Priority rules

- **P0 — Fix before release:** Security, data loss, broken production behavior.
- **P1 — Important:** Core account, attendance, and reliability problems.
- **P2 — Improve:** Usability and maintainability.
- **P3 — Later:** New features that need product decisions.

## P0 — Security and correctness

### 1. Complete student account authentication

**Status:** In progress

- [ ] Ensure student login uses the Flask-Login session correctly or a dedicated student session helper.
- [ ] Show the logged-in student name and account state in the navigation.
- [ ] Prevent a student session from receiving staff-only routes or privileges.
- [ ] Add a tested student logout flow that removes only student session data.
- [ ] Add rate limiting for sign-up, student login, and password-reset requests.
- [ ] Lock out or delay repeated failed student logins.

**Acceptance:** A student can sign up, log in, log out, and reset a password without gaining access to staff routes. Repeated failed requests are limited.

### 2. Connect password-reset email delivery

**Status:** Not started

- [ ] Choose Resend or useSend before implementing provider-specific code.
- [ ] For this class app, start with Resend for managed delivery.
- [ ] Add `RESEND_API_KEY`, `MAIL_FROM`, and public app URL environment variables.
- [ ] Send the reset link to the email stored on the roster record.
- [ ] Never reveal whether a KOSEN ID or email exists.
- [ ] Add reset-email delivery tests using a provider mock.
- [ ] Add a short reset-link expiration, currently 1 hour.
- [ ] Log provider failures without logging API keys or reset tokens.

**Acceptance:** Forgot-password sends one real email; invalid, reused, or expired reset tokens are rejected.

### 3. Add staff account security hardening

**Status:** Not started

- [ ] Add staff password-reset or account recovery.
- [ ] Add a minimum password policy for staff accounts.
- [ ] Add login attempt throttling.
- [ ] Confirm the staff role is enforced separately from login state.
- [ ] Do not allow arbitrary role changes through current forms.

**Acceptance:** Staff accounts have a tested recovery and password policy without weakening the existing staff login.

### 4. Protect the public RSS refresh route

**Status:** Not started

- [ ] Remove the public `?refresh=1` external-fetch path or require staff login.
- [ ] Keep normal RSS refresh caching at 15 minutes.
- [ ] Validate RSS URLs using a parsed URL check, not only a string prefix.
- [ ] Block private-network, localhost, link-local, and metadata addresses if staff can add feeds.

**Acceptance:** A public visitor cannot trigger repeated outbound feed fetches or an SSRF-prone URL.

**Why:** Staff-only management data is otherwise separate, but editable RSS URLs can cause server-side requests. The public refresh parameter is also an unnecessary outbound-fetch trigger.

### 5. Prevent malformed event organizer input from crashing

**Status:** Not started

- [ ] Replace direct `int(organizer_id)` calls with safe parsing and validation.
- [ ] Add a test for non-numeric organizer IDs.
- [ ] Return a clear form error instead of a 500 response.

**Acceptance:** Invalid organizer values produce a flash message and no database change.

## P1 — Production reliability

### 6. Replace the placeholder production secret

**Status:** Not started

- [ ] Require a real `SECRET_KEY` in Railway.
- [ ] Document key generation and rotation.
- [ ] Never reuse the development or test key in production.

**Acceptance:** Production refuses to start with `dev-only-change-me`.

### 7. Add database backup procedures and a restore test

**Status:** Partial

- [ ] Schedule PostgreSQL backups.
- [ ] Store backups outside Railway's database volume.
- [ ] Record the restore owner and procedure.
- [ ] Perform one documented test restore.

**Acceptance:** A backup can be restored into a clean environment and the app passes its health check.

### 8. Improve email and database health checks

**Status:** Not started

- [ ] Add provider configuration status without exposing secrets.
- [ ] Verify migration status during deployment.
- [ ] Include only non-sensitive service status in `/health`.

**Acceptance:** The health endpoint distinguishes database and application failures without leaking configuration values.

### 9. Complete student roster data

**Status:** In progress

- [ ] Replace placeholder or missing student emails with verified official roster emails.
- [ ] Confirm the official KOSEN ID format instead of relying on roster database IDs.
- [ ] Add an admin route to edit a student's KOSEN ID and email.
- [ ] Prevent duplicate KOSEN IDs and email addresses.
- [ ] Hide the personal email consistently unless the project privacy design allows it.

**Acceptance:** Each roster student has a unique KOSEN ID and the source for the email is documented.

### 10. Add automated database migration checks

**Status:** Not started

- [ ] Run migrations against a fresh PostgreSQL-compatible test database.
- [ ] Test upgrade and downgrade on SQLite for local development.
- [ ] Add migration verification to CI.

**Acceptance:** A fresh clone can run migrations without manual database repair.

## P2 — Features and usability

### 11. Add student profile area

- [ ] Show the signed-in student's name, KOSEN ID, email, and account status.
- [ ] Let students change their password.
- [ ] Let staff mark student accounts inactive.
- [ ] Do not expose phone numbers to unauthenticated users.

### 12. Improve navigation for signed-in students

- [ ] Show a separate student and staff account menu.
- [ ] Prevent duplicate login links.
- [ ] Add an explicit logout form for student sessions.
- [ ] Improve mobile menu keyboard behavior and outside-focus handling.

### 13. Add pagination and filtering

- [ ] Paginate the directory.
- [ ] Paginate announcements and news.
- [ ] Filter schedule events by month and organizer.
- [ ] Add search for the student directory and projects.

### 14. Improve the schedule

- [ ] Prevent duplicate event join requests from the same requester.
- [ ] Add event cancellation and editing history.
- [ ] Add capacity limits for events.
- [ ] Show timezone and month clearly.

### 15. Improve attendance

- [ ] Add editing or conflict protection for a daily attendance session.
- [ ] Export only authorized or selected date ranges.
- [ ] Add audit details for every status change, not only saves.
- [ ] Improve mobile attendance entry.
- [ ] Add automated tests for daylight saving and date boundary cases.

### 16. Improve the UI and translation coverage

- [ ] Replace hardcoded English on major pages with translation keys.
- [ ] Finish Arabic translations for account pages and new features.
- [ ] Improve small-font readability.
- [ ] Add visible loading and empty states.
- [ ] Add a stronger 404/500/503 page test suite.

### 17. Add privacy and consent controls

- [ ] Document which student fields are public and staff-only.
- [ ] Add a consent or opt-out mechanism for public directory fields.
- [ ] Add a privacy page explaining storage and account behavior.

## P3 — Future features

- Notifications for announcements and events
- Push notifications
- Student-submitted project evidence
- Assignment submission and grading
- Calendar export as `.ics`
- Attendance statistics dashboard
- News source health dashboard
- Two-factor authentication for staff accounts
- Passkeys or WebAuthn
- Multi-class support
- Mobile app or installable PWA
- useSend or Resend production email integration

## UseSend decision

useSend **can** be self-hosted on Railway. Its official repository confirms a Railway deployment option, plus Docker self-hosting. It uses Amazon SES for delivery and also requires PostgreSQL and Redis.

Use this decision:

- **Use Resend now** for simple password reset and other transactional emails.
- **Use useSend later** if the class wants open-source, self-hosted email infrastructure or wants to manage AWS SES directly.
- **Do not deploy useSend only for 34 students**; the extra database, Redis, AWS SES, DNS, and maintenance cost is not justified yet.

Links:

- useSend: <https://usesend.com>
- useSend GitHub: <https://github.com/usesend/usesend>
- useSend Railway guide: <https://docs.usesend.com/self-hosting/railway>
- Resend pricing: <https://resend.com/pricing>

## Assignment for teammates

### Suggested first work

1. Student: verify official KOSEN IDs and roster emails.
2. Backend: add malformed organizer validation and RSS SSRF protection.
3. Backend: complete password-reset email delivery.
4. Frontend: finish student navigation and account pages.
5. QA: add migration, auth, and export tests.

### Work rules

- One issue or feature per branch.
- Add or update a failing test first.
- Run `python -m pytest -q`.
- Run `npm run lint:js` when JavaScript changes.
- Run migrations with Flask-Migrate.
- Never commit `.env`, API keys, database dumps, or password data.
- Ask before adding public personal fields or dependencies.
