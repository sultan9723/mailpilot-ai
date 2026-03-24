# MailPilot AI

MailPilot AI is the new product direction for an AI-powered outreach and email campaign automation platform for modern businesses.

> [!IMPORTANT]
> **Status:** The current repository contains only a **legacy prototype**. The production architecture is not yet implemented. This code is preserved for reference only.

## Project Structure

```text
mailpilot-ai/
├── .env.example            # Environment variable template
├── .gitignore              # Git ignore rules
├── README.md               # This file
├── requirements-legacy.txt # Dependencies for legacy scripts
├── legacy/                 # Original prototypes (reference only)
│   ├── README.md
│   ├── bulk_mailer_cli.py
│   └── bulk_mailer_desktop.py
└── sample_data/            # Sample/test data (isolated from real PII)
    └── .gitkeep
```

## Getting Started

1. Clone the repo
2. Copy `.env.example` → `.env` and fill in your SMTP credentials
3. Install legacy dependencies (if testing old scripts): `pip install -r requirements-legacy.txt`

## Security Notes

- **Never commit real credentials.** Use `.env` for secrets (already in `.gitignore`).
- The `legacy/` scripts have had all hardcoded credentials redacted.
- Real contact data files (`.xlsx`, `.csv`) are excluded via `.gitignore`.
