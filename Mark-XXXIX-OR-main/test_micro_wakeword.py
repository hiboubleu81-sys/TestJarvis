import time
import numpy as np
import sounddevice as sd
from openwakeword.model import Model

SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SIZE = 1280

print("Chargement du modèle...")
model = Model(
    wakeword_models=["hey_jarvis"]
)

print("Modèle chargé.")
print("Parle normalement, puis dis : Hey Jarvis")
print("Appuie sur CTRL+C pour arrêter.\n")

def callback(indata, frames, time_info, status):
    if status:
        print("Audio status:", status)

    audio = indata[:, 0].astype(np.int16)

    prediction = model.predict(audio)

    score = prediction.get("hey_jarvis", 0)

    if score > 0.1:
        print(f"\n>>> WAKE WORD DETECTED ! Score : {score:.3f}")

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        blocksize=CHUNK_SIZE,
        callback=callback,
    ):
        print("Microphone actif.\n")

        while True:
            time.sleep(0.1)

except KeyboardInterrupt:
    print("\nTest arrêté.")

except Exception as e:
    print("\nERREUR :", e)