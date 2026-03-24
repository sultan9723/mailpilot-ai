# MailPilot AI — Architecture Overview

## 1. High-Level Design
MailPilot AI is designed as a modular, asynchronous platform capable of scaling from simple batches to millions of emails.

## 2. Core Components

### `apps/web` (Frontend)
- **Tech Stack**: Next.js / React.
- **Purpose**: Admin dashboard, campaign configuration, analytics visualization.

### `apps/api` (Backend)
- **Tech Stack**: Node.js (Fastify/Express) or Python (FastAPI).
- **Purpose**: RESTful API for campaign management, auth, and data ingestion.

### `apps/worker` (Background Jobs)
- **Tech Stack**: Node.js or Python.
- **Purpose**: Large-scale email processing, AI content generation, and webhook handling.

### `packages/shared`
- **Purpose**: Shared types, validation schemas, and core utilities (e.g., email cleaning).

## 3. Infrastructure & Services

| Layer | Recommended Choice |
|:---|:---|
| **Database** | PostgreSQL (Relational data & persistence) |
| **Cache/Queue** | Redis (Job queuing with BullMQ or Celery) |
| **Email Provider** | Abstraction Layer (SendGrid, AWS SES, or custom SMTP) |
| **Storage** | S3-Compatible (Storing temporary list uploads) |

## 4. Email Provider Abstraction
The system will implement a "Provider Interface" to allow easy switching between delivery services without rewriting business logic, ensuring high deliverability and redundancy.
