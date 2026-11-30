from pathlib import Path


SCHEDULE_PATH = Path(__file__).parent / "emploi_du_temps.md"


def load_schedule() -> str:
    """
    Charge l'emploi du temps de Jarvis.
    Retourne une chaîne vide si le fichier est absent.
    """

    try:
        return SCHEDULE_PATH.read_text(encoding="utf-8")

    except FileNotFoundError:
        print("[Schedule] ⚠️ emploi_du_temps.md introuvable.")
        return ""

    except Exception as e:
        print(f"[Schedule] ❌ Erreur de lecture : {e}")
        return ""