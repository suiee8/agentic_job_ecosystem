import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from pypdf import PdfReader
import io

class SMTPConfigError(Exception):
    pass

def extract_text_from_pdf(pdf_file_bytes: bytes) -> str:
    """
    Extracts text from a given PDF byte stream.
    """
    try:
        pdf_reader = PdfReader(io.BytesIO(pdf_file_bytes))
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {str(e)}")

def send_email(sender_email: str, app_password: str, to_email: str, subject: str, body: str, attachment_bytes: bytes = None, attachment_name: str = "resume.pdf") -> bool:
    """
    Sends an email using Gmail's SMTP server with an optional PDF attachment.
    """
    if not sender_email or not app_password:
        raise SMTPConfigError("Missing email credentials. Please check your configuration.")

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = to_email
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

    if attachment_bytes:
        try:
            part = MIMEApplication(attachment_bytes, Name=attachment_name)
            part['Content-Disposition'] = f'attachment; filename="{attachment_name}"'
            msg.attach(part)
        except Exception as e:
            print(f"Failed to attach file: {e}")

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, app_password)
        text = msg.as_string()
        server.sendmail(sender_email, to_email, text)
        server.quit()
        return True
    except smtplib.SMTPAuthenticationError:
        raise SMTPConfigError("SMTP Authentication Error: Invalid App Password or Email. User action required.")
    except Exception as e:
        raise Exception(f"Failed to send email: {str(e)}")
