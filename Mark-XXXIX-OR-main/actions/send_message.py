# actions/send_message.py
# Envoi de rappels par e-mail via le compte Gmail configuré pour JARVIS.

def send_message(
    parameters: dict,
    response=None,
    player=None,
    session_memory=None
) -> str:
    """
    Envoie un rappel par e-mail.
    Le destinataire peut être fourni dans les paramètres ou défini
    par défaut avec JARVIS_RECIPIENT dans le fichier .env.
    """
    params = parameters or {}

    message_text = str(params.get("message_text") or "").strip()
    subject = str(params.get("subject") or "").strip() or "Rappel de Jarvis"
    recipient = str(params.get("recipient") or "").strip() or None

    if not message_text:
        return "Please specify what message to send, sir."

    try:
        from actions.email_sender import send_email

        if player:
            player.write_log("[msg] Sending reminder message by email...")

        result = send_email(
            subject=subject,
            body=message_text,
            recipient=recipient,
        )

        print(f"[SendMessage] {result}")

        if player:
            player.write_log(f"[msg] {result}")

        return result

    except Exception as e:
        error = f"Erreur lors de l'envoi du message : {e}"
        print(f"[SendMessage] {error}")

        if player:
            player.write_log(f"[msg] {error}")

        return error
