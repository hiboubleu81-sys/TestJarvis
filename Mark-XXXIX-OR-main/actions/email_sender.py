import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()


def send_email(
    subject: str,
    body: str,
    recipient: str | None = None,
) -> str:
    sender = os.getenv("JARVIS_EMAIL")
    app_password = os.getenv("JARVIS_APP_PASSWORD")
    default_recipient = os.getenv("JARVIS_RECIPIENT")

    recipient = recipient or default_recipient

    if not sender:
        return "Erreur : JARVIS_EMAIL est absent du fichier .env."

    if not app_password:
        return "Erreur : JARVIS_APP_PASSWORD est absent du fichier .env."

    if not recipient:
        return "Erreur : aucun destinataire n’a été défini."

    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender, app_password)
            smtp.send_message(message)

        return f"E-mail envoyé à {recipient}."

    except smtplib.SMTPAuthenticationError:
        return (
            "Erreur d'authentification Gmail. "
            "Vérifie la validation en deux étapes et le mot de passe d'application."
        )

    except Exception as e:
        return f"Erreur lors de l'envoi de l'e-mail : {e}"