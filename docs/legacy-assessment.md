# Legacy Code Assessment - MailPilot AI

This document assesses the existing Python prototype scripts (`legacy/`) to determine what logic and patterns are viable for the upcoming MailPilot AI SaaS architecture.

## Reusable Logic & Patterns

| Feature | Assessment | Migration Action |
|:---|:---|:---|
| `pandas` Integration | Highly relevant. Reading from diverse spreadsheet formats is core functionality. | Reuse standardized `pandas` loading logic in the background worker. |
| Email Validation Regex | Solid foundation. | Centralize this as a utility in `packages/shared`. |
| `.env` Configuration | Standard practice. | Adopt a robust `pydantic-settings` or similar library for production. |
| Personalized Email Template Pattern | Simple use case (string replacement). | Use Jinja2 or MJML-based templates in the new version. |

## Required Rewrites

1.  **Direct SMTP Handling**: The current `smtplib` implementation is blocking and synchronous. Production should use an async-first library (e.g., `aiosmtplib`) or a dedicated provider API Wrapper (SendGrid/Mailgun/AWS SES).
2.  **Persistence Layer**: Move from one-off spreadsheet batching to a persistent database (PostgreSQL) where campaign state, recipient status, and logs are tracked.
3.  **UI/GUI**: The PyQt5 desktop app will be fully replaced by a modern Web Frontend (`apps/web`).
4.  **Worker Architecture**: Background jobs should be handled by an asynchronous worker queue (Celery/BullMQ/Temporal) rather than manual loops with `time.sleep()`.

## Known Technical Debt & Risks

- **Sync Blocking**: `time.sleep(2)` blocks the entire process; in production, this should be handled by a distributed scheduler.
- **Compliance Risk**: Lack of an automated "unsubscribe" loop and "opt-out" list management is a high risk for real-world usage.
- **Security**: Current `ssl.create_default_context()` is basic. Production will need more robust certificate handling and encryption-at-rest for any temporary storage.

## Migration Recommendation

We recommend **Scaffold & Rewrite** rather than direct porting. 
1. Establish the `apps/api` and `apps/worker` structure first.
2. Extract the cleaning/validation logic into a shared package.
3. Implement the new email engine using an async provider abstraction.
4. Keep the current legacy scripts only as a behavioral reference for the "v0.1" logic.
