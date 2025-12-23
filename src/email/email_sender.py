import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def send_email(subject, body, to_email, attachment=None):
    """
    Function to send an email with or without an attachment
    :param subject: Subject of the email
    :param body: Body of the email
    :param to_email: Recipient email address
    :param attachment: Optional attachment (file path)
    """
    try:
        # Get email configuration from environment variables
        sender_email = os.getenv('EMAIL_USER')
        sender_password = os.getenv('EMAIL_PASSWORD')
        smtp_server = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
        smtp_port = int(os.getenv('EMAIL_PORT', '587'))

        # Validate required configuration
        if not all([sender_email, sender_password]):
            print("Error: Email configuration is missing. Please check your .env file")
            return False

        # Set up the MIME structure
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Attach the body with the msg instance
        msg.attach(MIMEText(body, 'plain'))
        
        # If there's an attachment, attach it to the email
        if attachment:
            if not os.path.exists(attachment):
                print(f"Error: Attachment file not found: {attachment}")
                return False
            filename = os.path.basename(attachment)
            attachment_part = MIMEBase('application', 'octet-stream')
            with open(attachment, 'rb') as file:
                attachment_part.set_payload(file.read())
            encoders.encode_base64(attachment_part)
            attachment_part.add_header('Content-Disposition', f"attachment; filename={filename}")
            msg.attach(attachment_part)
        
        # Connect to the SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Secure the connection
        
        # Login to the server
        try:
            server.login(sender_email, sender_password)
        except smtplib.SMTPAuthenticationError:
            print("Error: Authentication failed. Please check your email credentials")
            return False
        
        # Send the email
        server.sendmail(sender_email, to_email, msg.as_string())
        server.quit()  # Close the server connection
        
        print(f"Email successfully sent to {to_email}")
        return True
        
    except smtplib.SMTPException as e:
        print(f"SMTP Error: {e}")
        return False
    except Exception as e:
        print(f"Error sending email: {e}")
        return False 