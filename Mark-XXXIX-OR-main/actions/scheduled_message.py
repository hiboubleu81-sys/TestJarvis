# actions/scheduled_message.py

import os
import subprocess
import sys
from datetime import datetime


def schedule_message(
    parameters: dict,
    response=None,
    player=None,
    session_memory=None
) -> str:
    """
    Schedules an email reminder using Windows Task Scheduler.

    parameters:
        - date          (str) YYYY-MM-DD
        - time          (str) HH:MM
        - message_text  (str)
        - subject       (str, optional)
    """

    date_str = parameters.get("date")
    time_str = parameters.get("time")
    message_text = parameters.get("message_text", "").strip()
    subject = parameters.get("subject", "Rappel de Jarvis").strip()

    if not date_str or not time_str:
        return "I need both a date and a time to schedule the message."

    if not message_text:
        return "I need a message to schedule."

    try:
        target_dt = datetime.strptime(
            f"{date_str} {time_str}",
            "%Y-%m-%d %H:%M"
        )

        if target_dt <= datetime.now():
            return "That time is already in the past."

        task_name = f"MARKMessage_{target_dt.strftime('%Y%m%d_%H%M')}"

        # Limit values so they can safely be embedded in the temporary script.
        safe_message = message_text.replace("\\", "\\\\").replace('"', '\\"')[:500]
        safe_subject = subject.replace("\\", "\\\\").replace('"', '\\"')[:150]

        python_exe = sys.executable

        if python_exe.lower().endswith("python.exe"):
            pythonw = python_exe.replace("python.exe", "pythonw.exe")
            if os.path.exists(pythonw):
                python_exe = pythonw

        temp_dir = os.environ.get("TEMP", "C:\\Temp")

        send_script = os.path.join(
            temp_dir,
            f"{task_name}.pyw"
        )

        project_root = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..")
        )

        script_code = f'''import sys
import os

sys.path.insert(0, r"{project_root}")

try:
    from actions.email_sender import send_email

    result = send_email(
        subject="{safe_subject}",
        body="{safe_message}"
    )

    print(result)

except Exception as e:
    print(f"Scheduled message error: {{e}}")

finally:
    try:
        os.remove(__file__)
    except Exception:
        pass
'''

        with open(send_script, "w", encoding="utf-8") as f:
            f.write(script_code)

        xml_content = f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>MARK Scheduled Message: {safe_message}</Description>
  </RegistrationInfo>

  <Triggers>
    <TimeTrigger>
      <StartBoundary>{target_dt.strftime("%Y-%m-%dT%H:%M:%S")}</StartBoundary>
      <Enabled>true</Enabled>
    </TimeTrigger>
  </Triggers>

  <Actions>
    <Exec>
      <Command>{python_exe}</Command>
      <Arguments>"{send_script}"</Arguments>
    </Exec>
  </Actions>

  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <WakeToRun>true</WakeToRun>
    <ExecutionTimeLimit>PT5M</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>

  <Principals>
    <Principal>
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
</Task>'''

        xml_path = os.path.join(
            temp_dir,
            f"{task_name}.xml"
        )

        with open(xml_path, "w", encoding="utf-16") as f:
            f.write(xml_content)

        result = subprocess.run(
            f'schtasks /Create /TN "{task_name}" /XML "{xml_path}" /F',
            shell=True,
            capture_output=True,
            text=True
        )

        try:
            os.remove(xml_path)
        except Exception:
            pass

        if result.returncode != 0:
            err = result.stderr.strip() or result.stdout.strip()

            print(f"[ScheduledMessage] ❌ schtasks failed: {err}")

            try:
                os.remove(send_script)
            except Exception:
                pass

            return "I couldn't schedule the message due to a system error."

        if player:
            player.write_log(
                f"[scheduled message] set for {date_str} {time_str}"
            )

        return (
            f"Message scheduled for "
            f"{target_dt.strftime('%B %d at %I:%M %p')}."
        )

    except ValueError:
        return "I couldn't understand that date or time format."

    except Exception as e:
        return (
            f"Something went wrong while scheduling the message: "
            f"{str(e)[:80]}"
        )