import os
import imaplib

from email import policy
from email.parser import BytesParser

from dotenv import load_dotenv


load_dotenv()


def connect_to_mailbox():
    """
    Se connecte à la boîte Gmail de Jarvis via IMAP.
    """

    email_address = os.getenv("JARVIS_EMAIL")
    app_password = os.getenv("JARVIS_APP_PASSWORD")

    if not email_address:
        raise RuntimeError("JARVIS_EMAIL est absent du fichier .env.")

    if not app_password:
        raise RuntimeError("JARVIS_APP_PASSWORD est absent du fichier .env.")

    mailbox = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    mailbox.login(email_address, app_password)

    return mailbox


def get_unread_emails(mailbox):
    """
    Récupère les e-mails non lus dans la boîte Gmail de Jarvis.
    """

    mailbox.select("INBOX")

    status, data = mailbox.search(None, "UNSEEN")

    if status != "OK":
        return []

    email_ids = data[0].split()

    emails = []

    for email_id in email_ids:
        status, message_data = mailbox.fetch(
            email_id,
            "(RFC822)"
        )

        if status != "OK":
            continue

        emails.append({
            "id": email_id,
            "raw": message_data[0][1]
        })

    return emails


def parse_email(raw_email):
    """
    Transforme un e-mail brut en informations exploitables.
    """

    message = BytesParser(
        policy=policy.default
    ).parsebytes(raw_email)

    sender = message.get("From", "")
    subject = message.get("Subject", "")
    date = message.get("Date", "")

    body = ""

    if message.is_multipart():
        for part in message.walk():
            if part.get_content_type() == "text/plain":
                try:
                    body = part.get_content()
                except Exception:
                    body = ""

                if body:
                    break
    else:
        try:
            body = message.get_content()
        except Exception:
            body = ""

    return {
        "sender": sender,
        "subject": subject,
        "date": date,
        "body": body.strip(),
    }
def check_new_emails():
    """
    Vérifie les e-mails non lus et retourne leur contenu parsé.
    """

    mailbox = None

    try:
        mailbox = connect_to_mailbox()

        emails = get_unread_emails(mailbox)

        parsed_emails = []

        for email in emails:
            parsed_emails.append(
                parse_email(email["raw"])
            )

        return parsed_emails

    except Exception as e:
        print(f"[Email] Erreur lors de la vérification : {e}")
        return []

    finally:
        if mailbox is not None:
            try:
                mailbox.logout()
            except Exception:
                pass

def format_email_notification(email):
    """
    Prépare un message simple que Jarvis pourra annoncer vocalement.
    """

    sender = email.get("sender", "un expéditeur inconnu")
    subject = email.get("subject", "")
    body = email.get("body", "").strip()

    if subject:
        return (
            f"Monsieur, j'ai reçu un message de la part de {sender}. "
            f"L'objet est : {subject}. "
            f"Le message dit : {body}"
        )

    return (
        f"Monsieur, j'ai reçu un message de la part de {sender}. "
        f"Le message dit : {body}"
    )