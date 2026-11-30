import time

import numpy as np
import sounddevice as sd
from openwakeword.model import Model
from openwakeword.utils import download_models


class WakeWordDetector:
    """
    Détecteur local de mot-clé.
    Les modèles et l'inférence restent locaux ; Gemini n'est pas utilisé en veille.
    """

    SAMPLE_RATE = 16000
    CHANNELS = 1
    CHUNK_SIZE = 1280

    def __init__(self, wakeword="hey_jarvis", threshold=0.1):
        self.wakeword = wakeword
        self.threshold = threshold

        print("[WakeWord] Téléchargement/vérification du modèle...")
        # Les modèles pré-entraînés ne sont pas inclus dans le paquet pip.
        # Télécharger uniquement le modèle demandé évite un échec au premier lancement.
        download_models(model_names=[self.wakeword])

        print("[WakeWord] Chargement du modèle ONNX...")
        self.model = Model(
            wakeword_models=[self.wakeword],
            inference_framework="onnx",
        )

        print(f"[WakeWord] Modèle chargé : {self.wakeword}")
        print(f"[WakeWord] Seuil : {self.threshold}")

    def wait_for_wake_word(self):
        """Attend le mot-clé et retourne True lorsqu'il est détecté."""
        detected = False

        def callback(indata, frames, time_info, status):
            nonlocal detected

            if status:
                print(f"[WakeWord] Audio status : {status}")

            audio = indata[:, 0].astype(np.int16, copy=False)
            prediction = self.model.predict(audio)
            score = float(prediction.get(self.wakeword, 0.0))

            if score >= self.threshold:
                detected = True
                print(
                    f"[WakeWord] >>> HEY JARVIS DETECTED "
                    f"(score={score:.3f})"
                )

        print("[WakeWord] En attente de « Hey Jarvis »...")

        try:
            print("[WakeWord] >>> Ouverture du flux microphone...")
            with sd.InputStream(
                samplerate=self.SAMPLE_RATE,
                channels=self.CHANNELS,
                dtype="int16",
                blocksize=self.CHUNK_SIZE,
                callback=callback,
            ):
                while not detected:
                    time.sleep(0.05)

            print("[WakeWord] >>> Fermeture du flux microphone.")

        except KeyboardInterrupt:
            print("[WakeWord] Arrêt demandé.")
            return False

        except Exception as e:
            print(f"[WakeWord] ERREUR : {e}")
            return False

        return True


if __name__ == "__main__":
    detector = WakeWordDetector()

    if detector.wait_for_wake_word():
        print("\n>>> WAKE WORD OK — Mark pourrait maintenant se réveiller.\n")
    else:
        print("\n>>> Aucun wake word détecté.\n")
