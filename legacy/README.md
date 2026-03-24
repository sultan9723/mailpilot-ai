# Legacy Prototypes (Reference Only)

> [!WARNING]
> These scripts are **legacy prototype code** and are **NOT production-ready**. They are preserved for reference only and should not be used for real customer outreach.

## Purpose
The prototype scripts were originally created as a proof-of-concept for the MailPilot AI core email engine. They demonstrated basic capability to:
1. Parse recipient lists from Excel spreadsheets.
2. Authenticate with SMTP servers.
3. Send mass-personalized plain-text emails.

## Scripts Overview

### `bulk_mailer_cli.py` (CLI Interface)
A command-line tool designed for bulk email automation.
- **Workflow**: `python bulk_mailer_cli.py --file your_data.xlsx --subject "Hello"`
- **Key Features**: Auto-deduplication, email validation, and `.env` based configuration.
- **Safeguard**: Includes a confirmation prompt for batches with >5 recipients.

### `bulk_mailer_desktop.py` (Desktop GUI)
A PyQt5-based GUI application for a more user-friendly interface.
- **Workflow**: Click "Upload Excel", preview recipients, then click "Send Bulk Email".
- **Key Features**: Visual feedback on SMTP configuration status and recipient count.
- **Logic**: Optimized to perform a single login per batch for improved speed and reliability.

## Security Notes
- **Hardcoded Creds**: All original hardcoded credentials have been removed.
- **Config**: Configuration must now be provided via a local `.env` file (see `.env.example`).
- **Data Protection**: Scripts perform basic email cleaning/stripping but do not encrypt data at rest or in transit beyond standard TLS/SSL.

## Current Limitations
- **No HTML Support**: Only handles plain text messages.
- **No Unsubscribe Mechanism**: Not compliant for many regional anti-spam regulations (CAN-SPAM/GDPR).
- **Basic Auth**: Does not support OAuth2; requires "App Passwords" for providers like Gmail.
- **No Persistence**: No database; no tracking of who received which email or when.

## Future Migration Logic
While most of this code will be rewritten for the production SaaS, the following patterns are considered reusable:
- The Excel parsing logic in `load_recipients` (standardized for the MailPilot platform).
- The basic `EmailMessage` construction pattern for simple alerts/notifications.
- Portions of the SMTP fallback logic.
