from pathlib import Path


PROFILE_PATH = Path(__file__).parent / "personal_profile.md"


def load_personal_profile() -> str:
    """
    Charge le profil personnel de Jarvis.
    Retourne une chaîne vide si le fichier est absent.
    """

    try:
        return PROFILE_PATH.read_text(encoding="utf-8")

    except FileNotFoundError:
        print("[Profile] ⚠️ personal_profile.md introuvable.")
        return ""

    except Exception as e:
        print(f"[Profile] ❌ Erreur de lecture : {e}")
        return ""