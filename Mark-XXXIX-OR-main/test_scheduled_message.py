from actions.scheduled_message import schedule_message  # pyright: ignore[reportMissingImports]
from datetime import datetime, timedelta

target = datetime.now() + timedelta(minutes=2)

result = schedule_message(
    parameters={
        "date": target.strftime("%Y-%m-%d"),
        "time": target.strftime("%H:%M"),
        "message_text": "Ceci est un test de message programmé par Jarvis.",
        "subject": "Test message programmé"
    }
)

print(result)