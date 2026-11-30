from actions.email_sender import send_email

result = send_email(
    recipient="rastarodge@gmail.com",
    subject="Contact d'urgence — JARVIS",
    body="""Bonjour,

Je suis JARVIS, l'assistant de Lény.

Je vous informe que vous avez été mis en contact d'urgence. Vous recevrez des messages de ma part lorsque Lény me le demandera. Vous pouvez également communiquer des informations par cette adresse mail et elles seront données à Lény.

Les informations personnelles sensibles ne doivent pas être transmises par ce mail.

Cordialement,

JARVIS
"""
)

print(result)