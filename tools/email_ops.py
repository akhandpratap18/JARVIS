import smtplib
from email.message import EmailMessage
from config import SENDER_EMAIL, SENDER_PASSWORD
import os
import mimetypes

# A small dictionary mapping names to emails for convenience.
CONTACTS = {
    "boss": "boss@example.com",
    "myself": SENDER_EMAIL,
    "alice": "alice@example.com"
}

def send_email(recipient_name: str, subject: str, body: str, attachment_path: str = None) -> str:
    """
    Sends an email to a recipient. 
    recipient_name should be resolved to an email address; if not in contacts, it treats recipient_name as the raw email address.
    """
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        return "Failed: SENDER_EMAIL or SENDER_PASSWORD is not configured."
        
    recipient_email = CONTACTS.get(recipient_name.lower(), recipient_name)
    
    # Clean up voice dictation issues
    recipient_email = recipient_email.lower().replace(" at the rate ", "@").replace(" at ", "@").replace(" dot ", ".")
    recipient_email = recipient_email.replace(" ", "").replace('"', '').replace("'", "")
    

    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = recipient_email
    
    if attachment_path:
        if os.path.exists(attachment_path):
            ctype, encoding = mimetypes.guess_type(attachment_path)
            if ctype is None or encoding is not None:
                ctype = 'application/octet-stream'
            maintype, subtype = ctype.split('/', 1)
            try:
                with open(attachment_path, 'rb') as f:
                    msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=os.path.basename(attachment_path))
            except Exception as e:
                return f"Failed to attach file {attachment_path}: {str(e)}"
        else:
            return f"Failed: Attachment not found at {attachment_path}"

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD.replace(" ", ""))
        server.send_message(msg)
        server.quit()
        return f"Successfully sent email to {recipient_name} ({recipient_email})."
    except Exception as e:
        return f"Failed to send email: {str(e)}"
