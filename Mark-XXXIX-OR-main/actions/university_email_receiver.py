import os
import imaplib
import json
from pathlib import Path

from email import policy
from email.parser import BytesParser

from dotenv import load_dotenv
from google import genai

load_dotenv()


def connect_to_university_mailbox():
    """
    Se connecte à la boîte mail universitaire via IMAP.
    """

    username = os.getenv("UNIVERSITY_USERNAME")
    password = os.getenv("UNIVERSITY_PASSWORD")

    if not username:
        raise RuntimeError(
            "UNIVERSITY_USERNAME est absent du fichier .env."
        )

    if not password:
        raise RuntimeError(
            "UNIVERSITY_PASSWORD est absent du fichier .env."
        )

    mailbox = imaplib.IMAP4_SSL(
        "bm-etudiant.umpv.fr",
        993
    )

    mailbox.login(
        username,
        password
    )

    return mailbox
def get_unread_university_emails(mailbox):
    """
    Récupère les e-mails non lus de la boîte universitaire.
    """

    mailbox.select("INBOX")

    status, data = mailbox.search(
        None,
        "UNSEEN"
    )

    if status != "OK":
        return []

    email_ids = data[0].split()

    emails = []

    for email_id in email_ids:
        status, message_data = mailbox.fetch(
            email_id,
            "(BODY.PEEK[])"
        )

        if status != "OK":
            continue

        emails.append({
            "id": email_id,
            "raw": message_data[0][1]
        })

    return emails
def parse_university_email(raw_email):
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


def check_new_university_emails():
    """
    Vérifie les nouveaux e-mails universitaires
    et retourne leur contenu parsé.
    """

    mailbox = None

    try:
        mailbox = connect_to_university_mailbox()

        emails = get_unread_university_emails(
            mailbox
        )

        parsed_emails = []

        for email in emails:
            parsed = parse_university_email(
                email["raw"]
            )

            parsed["id"] = email["id"]

            parsed_emails.append(parsed)

        return parsed_emails

    except Exception as e:
        print(
            f"[University Email] "
            f"Erreur lors de la vérification : {e}"
        )

        return []

    finally:
        if mailbox is not None:
            try:
                mailbox.logout()
            except Exception:
                pass

def prepare_emails_for_analysis(emails):
    """
    Prépare les e-mails pour une future analyse par Gemini.
    """

    prepared = []

    for email in emails:
        body = email.get("body", "").strip()

        # Évite d'envoyer des contenus gigantesques à Gemini.
        if len(body) > 6000:
            body = body[:6000] + "\n[Contenu tronqué]"

        prepared.append(
            {
                "id": email.get("id"),
                "sender": email.get("sender", "").strip(),
                "subject": email.get("subject", "").strip(),
                "date": email.get("date", "").strip(),
                "body": body,
            }
        )

    return prepared

def build_email_analysis_prompt(emails):
    """
    Construit le prompt destiné à Gemini pour analyser
    et classer les e-mails universitaires.
    """

    sections = []

    for email in emails:
        sections.append(
            f"""
MAIL ID: {email['id']}
EXPÉDITEUR: {email['sender']}
OBJET: {email['subject']}
DATE: {email['date']}

CONTENU:
{email['body']}
"""
        )

    emails_text = "\n".join(sections)

    return f"""
Tu es l'assistant personnel de l'utilisateur.

Analyse les e-mails universitaires ci-dessous.

Pour CHAQUE e-mail, attribue :

1. importance :
   - "normal"
   - "important"
   - "urgent"

2. Une raison très courte expliquant la classification.

3. Un résumé de maximum 2 phrases.

Règles :

- "normal" : information générale ou message ne nécessitant
  pas d'action particulière.
- "important" : information pertinente pour les études ou la
  vie universitaire, nécessitant potentiellement une attention
  ou une action, mais sans échéance immédiate.
- "urgent" : action nécessaire rapidement ou échéance proche.
- Ne considère PAS automatiquement un message comme urgent
  simplement parce qu'il contient une date.
- Ne classe jamais un message comme urgent uniquement à cause
  d'un ton alarmiste ou promotionnel.
- Si le niveau est incertain, choisis le niveau inférieur.
- Ne modifie jamais les MAIL ID.

Retourne UNIQUEMENT un JSON valide sous cette forme :

{{
  "emails": [
    {{
      "id": "ID DU MAIL",
      "importance": "normal",
      "reason": "Raison courte",
      "summary": "Résumé du message"
    }}
  ]
}}

Voici les e-mails à analyser :

{emails_text}
"""
def analyze_university_emails(emails):
    """
    Envoie les e-mails à Gemini pour analyse et classification.
    """

    # La clé saisie dans l'écran de première configuration est prioritaire.
    # Le .env reste accepté pour les installations qui l'utilisent déjà.
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        config_path = Path(__file__).resolve().parent.parent / "config" / "api_keys.json"
        try:
            config = json.loads(config_path.read_text(encoding="utf-8"))
            api_key = str(config.get("gemini_api_key", "")).strip()
        except (OSError, json.JSONDecodeError):
            api_key = ""

    if not api_key:
        raise RuntimeError(
            "Clé Gemini absente : renseigne-la dans l'écran de configuration "
            "ou dans GEMINI_API_KEY du fichier .env."
        )

    client = genai.Client(
        api_key=api_key
    )

    prompt = build_email_analysis_prompt(
        emails
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text

def parse_analysis_result(raw_result):
    """
    Transforme la réponse JSON de Gemini en données Python.
    """

    if not raw_result:
        return {
            "emails": []
        }

    text = raw_result.strip()

    # Gemini peut parfois entourer le JSON avec ```json ... ```
    if text.startswith("```"):
        lines = text.splitlines()

        if lines:
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        text = "\n".join(lines).strip()

    try:
        result = json.loads(text)

    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Réponse Gemini invalide : {e}"
        )

    if not isinstance(result, dict):
        raise RuntimeError(
            "La réponse Gemini n'est pas un objet JSON."
        )

    if "emails" not in result:
        raise RuntimeError(
            "La réponse Gemini ne contient pas le champ 'emails'."
        )

    if not isinstance(result["emails"], list):
        raise RuntimeError(
            "Le champ 'emails' n'est pas une liste."
        )

    return result

def summarize_analysis(analysis):
    """
    Compte les e-mails par niveau d'importance.
    """

    emails = analysis.get("emails", [])

    normal = 0
    important = 0
    urgent = 0

    for email in emails:
        importance = email.get(
            "importance",
            "normal"
        ).lower()

        if importance == "urgent":
            urgent += 1

        elif importance == "important":
            important += 1

        else:
            normal += 1

    return {
        "total": len(emails),
        "normal": normal,
        "important": important,
        "urgent": urgent,
    }

def get_emails_by_importance(analysis, importance):
    """
    Retourne les e-mails correspondant à un niveau d'importance.
    """

    if not isinstance(analysis, dict) or not isinstance(importance, str):
        return []

    importance = importance.lower().strip()

    valid_levels = {
        "normal",
        "important",
        "urgent"
    }

    if importance not in valid_levels:
        return []

    emails = analysis.get("emails", [])

    if not isinstance(emails, list):
        return []

    return [
        email
        for email in emails
        if isinstance(email, dict)
        and isinstance(email.get("importance"), str)
        and email["importance"].lower().strip() == importance
    ]

def merge_email_analysis(original_emails, analysis):
    """
    Fusionne les informations originales des e-mails
    avec leur analyse Gemini.
    """

    analysis_by_id = {
        str(email["id"]): email
        for email in analysis.get("emails", [])
    }

    merged = []

    for email in original_emails:
        email_id = str(email.get("id"))

        analyzed = analysis_by_id.get(email_id)

        if not analyzed:
            continue

        merged.append({
            "id": email.get("id"),
            "sender": email.get("sender", ""),
            "subject": email.get("subject", ""),
            "date": email.get("date", ""),
            "body": email.get("body", ""),
            "importance": analyzed.get(
                "importance",
                "normal"
            ),
            "reason": analyzed.get(
                "reason",
                ""
            ),
            "summary": analyzed.get(
                "summary",
                ""
            ),
        })

    return merged

if __name__ == "__main__":
    emails = check_new_university_emails()

    print(
        f"\nNombre de mails universitaires : "
        f"{len(emails)}"
    )

    prepared_emails = prepare_emails_for_analysis(
        emails
    )

    print("\nEnvoi des mails à Gemini...")

    raw_result = analyze_university_emails(
        prepared_emails
    )

    analysis = parse_analysis_result(
        raw_result
    )

    merged_emails = merge_email_analysis(
        emails,
        analysis
    )

    summary = summarize_analysis(
        analysis
    )

    important_emails = get_emails_by_importance(
        analysis,
        "important"
    )

    urgent_emails = get_emails_by_importance(
        analysis,
        "urgent"
    )

    print("\n" + "=" * 60)
    print("MAILS FUSIONNÉS")
    print("=" * 60)

    for email in merged_emails:
        print(
            f"\nID : {email['id']}"
        )
        print(
            f"Objet : {email['subject']}"
        )
        print(
            f"Importance : {email['importance']}"
        )
        print(
            f"Résumé : {email['summary']}"
        )