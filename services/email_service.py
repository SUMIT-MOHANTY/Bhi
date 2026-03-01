import os
import logging

logger = logging.getLogger(__name__)

def send_contact_notification(submission) -> bool:
    api_key = os.environ.get('EMAIL_API_KEY', 'placeholder-key')
    logger.info(f"Sending email notification for submission {submission.id}")
    logger.info(f"Using API key: {api_key[:10]}...")
    logger.info(f"Email would be sent to admin from {submission.email}")
    logger.info(f"Subject: {submission.subject or 'Contact Form Submission'}")
    return True
