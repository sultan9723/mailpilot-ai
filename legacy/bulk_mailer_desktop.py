import sys
import re
import os
import smtplib
import ssl
import pandas as pd
from email.message import EmailMessage
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QTextEdit, QPushButton,
    QFileDialog, QVBoxLayout, QHBoxLayout, QMessageBox
)
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def validate_email(email):
    """Basic regex for email validation."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, str(email).strip()))

def send_bulk_batch(recipients_list, subject, body, attachment=None):
    """Sends a batch of emails using environment configuration."""
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", 465))
    smtp_user = os.getenv("SMTP_USERNAME")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    from_email = os.getenv("FROM_EMAIL")

    if not all([smtp_server, smtp_user, smtp_pass, from_email]):
        raise ValueError("Missing SMTP configuration in environment variables.")

    # Determine if we should use SSL or STARTTLS based on port
    use_ssl = (smtp_port == 465)
    
    if use_ssl:
        server_class = smtplib.SMTP_SSL
        kwargs = {}
    else:
        server_class = smtplib.SMTP
        kwargs = {}

    with server_class(smtp_server, smtp_port, **kwargs) as server:
        if not use_ssl:
            server.starttls(context=ssl.create_default_context())
        
        server.login(smtp_user, smtp_pass)

        for to_email in recipients_list:
            msg = EmailMessage()
            msg['Subject'] = subject
            msg['From'] = from_email
            msg['To'] = to_email.strip()
            msg.set_content(body)

            if attachment and os.path.exists(attachment):
                with open(attachment, 'rb') as f:
                    file_data = f.read()
                    file_name = os.path.basename(attachment)
                msg.add_attachment(file_data, maintype='application', subtype='octet-stream', filename=file_name)

            server.send_message(msg)

class EmailApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MailPilot AI Legacy Desktop")
        self.setGeometry(100, 100, 500, 650)
        self.recipients = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # SMTP Config Status
        self.status_label = QLabel("SMTP Config: Checking .env...")
        self.update_config_status()
        layout.addWidget(self.status_label)

        layout.addWidget(QLabel("To Emails (loaded from Excel)"))
        self.to_emails_display = QTextEdit()
        self.to_emails_display.setReadOnly(True)
        self.to_emails_display.setMaximumHeight(100)
        layout.addWidget(self.to_emails_display)

        load_excel_btn = QPushButton("📂 Upload Excel Recipient List")
        load_excel_btn.clicked.connect(self.load_emails_from_excel)
        layout.addWidget(load_excel_btn)

        layout.addWidget(QLabel("Subject"))
        self.subject = QLineEdit()
        self.subject.setPlaceholderText("Enter email subject")
        layout.addWidget(self.subject)

        layout.addWidget(QLabel("Body"))
        self.body = QTextEdit()
        self.body.setPlaceholderText("Write your message here...")
        layout.addWidget(self.body)

        layout.addWidget(QLabel("Attachment (Optional)"))
        attach_layout = QHBoxLayout()
        self.attachment = QLineEdit()
        self.attachment.setReadOnly(True)
        attach_layout.addWidget(self.attachment)
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self.browse_file)
        attach_layout.addWidget(browse_button)
        layout.addLayout(attach_layout)

        send_button = QPushButton("🚀 Send Bulk Email")
        send_button.setStyleSheet("background-color: #007bff; color: white; font-weight: bold; padding: 10px;")
        send_button.clicked.connect(self.handle_send)
        layout.addWidget(send_button)

        self.setLayout(layout)

    def update_config_status(self):
        smtp_user = os.getenv("SMTP_USERNAME")
        if smtp_user:
            self.status_label.setText(f"✅ SMTP Configured: {smtp_user}")
            self.status_label.setStyleSheet("color: green;")
        else:
            self.status_label.setText("❌ SMTP NOT CONFIGURED (Check .env)")
            self.status_label.setStyleSheet("color: red;")

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Attachment")
        if file_path:
            self.attachment.setText(file_path)

    def load_emails_from_excel(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Excel File", "", "Excel Files (*.xlsx *.xls)")
        if file_path:
            try:
                df = pd.read_excel(file_path)
                df.columns = [str(c).lower().strip() for c in df.columns]
                
                if 'email' not in df.columns:
                    raise ValueError("Excel missing 'email' column.")
                
                emails = df['email'].dropna().astype(str).tolist()
                
                # Clean, validate, and deduplicate
                cleaned = []
                seen = set()
                for e in emails:
                    e_clean = e.strip().lower()
                    if e_clean and e_clean not in seen and validate_email(e_clean):
                        cleaned.append(e_clean)
                        seen.add(e_clean)
                
                self.recipients = cleaned
                self.to_emails_display.setText(", ".join(self.recipients))
                QMessageBox.information(self, "Success", f"Loaded {len(self.recipients)} unique, valid emails.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load: {str(e)}")

    def handle_send(self):
        if not self.recipients:
            QMessageBox.warning(self, "Error", "No valid recipients loaded.")
            return
        
        subject = self.subject.text().strip()
        body = self.body.toPlainText().strip()
        attachment = self.attachment.text()

        if not subject or not body:
            QMessageBox.warning(self, "Error", "Subject and Body are required.")
            return

        confirm = QMessageBox.question(self, "Confirm Send", 
                                     f"Are you sure you want to send this to {len(self.recipients)} recipients?",
                                     QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            try:
                send_bulk_batch(self.recipients, subject, body, attachment)
                QMessageBox.information(self, "Success", "Batch sent successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Batch Failed: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = EmailApp()
    window.show()
    sys.exit(app.exec_())
