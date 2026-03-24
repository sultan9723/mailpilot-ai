import smtplib
import ssl
import time
import os
import re
import argparse
import pandas as pd
from email.message import EmailMessage
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# SMTP Configuration from Environment
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
FROM_EMAIL = os.getenv("FROM_EMAIL")

def validate_email(email):
    """Simple regex for email validation."""
    if not email or pd.isna(email):
        return False
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, str(email).strip()))

def load_recipients(file_path):
    """Load and clean recipients from and Excel file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Spreadsheet not found: {file_path}")

    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        raise ValueError(f"Failed to read spreadsheet: {e}")

    # Standardize column names to lowercase
    df.columns = [str(c).lower().strip() for c in df.columns]

    if 'email' not in df.columns:
        raise ValueError("Excel file must have an 'email' column.")

    raw_recipients = df.to_dict(orient='records')
    cleaned_recipients = []
    seen_emails = set()

    for person in raw_recipients:
        email = str(person.get('email', '')).strip().lower()
        
        if not email or email in seen_emails:
            continue
            
        if validate_email(email):
            person['email'] = email # Store cleaned email
            cleaned_recipients.append(person)
            seen_emails.add(email)
    
    return cleaned_recipients

def create_email(to_email, subject, body, name=None):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = FROM_EMAIL
    msg['To'] = to_email

    if name and isinstance(name, str):
        body = body.replace("{name}", name)

    msg.set_content(body)
    return msg

def send_bulk_emails(recipients, subject, body, delay=2):
    if not all([SMTP_SERVER, SMTP_USERNAME, SMTP_PASSWORD, FROM_EMAIL]):
        print("Error: Missing SMTP configuration in environment variables.")
        return

    print(f"Preparing to send {len(recipients)} emails...")
    
    # Safeguard: Confirmation for large batches
    if len(recipients) > 5:
        confirm = input(f"Confirm sending to {len(recipients)} recipients? (y/n): ")
        if confirm.lower() != 'y':
            print("Send cancelled.")
            return

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls(context=context)
            server.login(SMTP_USERNAME, SMTP_PASSWORD)

            for person in recipients:
                email = person.get('email')
                try:
                    name = person.get('name', None)
                    msg = create_email(email, subject, body, name)
                    server.send_message(msg)
                    print(f"Successfully sent to: {email[:3]}...@{email.split('@')[-1]}")
                    time.sleep(delay)
                except Exception as e:
                    print(f"Failed to send to {email[:3]}...: {e}")
    except Exception as e:
        print(f"SMTP Connection Error: {e}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="MailPilot AI Legacy CLI Mailer")
    parser.add_argument("--file", help="Path to the Excel spreadsheet", required=True)
    parser.add_argument("--subject", help="Email subject", default="Checking in")
    args = parser.parse_args()

    BODY = (
        "Dear {name},\n\n"
        "This is a message from the MailPilot AI legacy prototype.\n\n"
        "Best regards,\n"
        "MailPilot Team"
    )

    try:
        recipients = load_recipients(args.file)
        if not recipients:
            print("No valid recipients found in the spreadsheet.")
        else:
            send_bulk_emails(recipients, args.subject, BODY)
    except Exception as e:
        print(f"Critical Error: {e}")
