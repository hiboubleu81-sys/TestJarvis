# J.A.R.V.I.S — MARK XXXIX-OR

Assistant vocal local avec interface PyQt6, Gemini Live, détection locale du mot-clé « Hey Jarvis » et outils de contrôle du PC.

## Prérequis

- Windows 10 ou 11 (cible principale de cette version)
- Python **3.11 ou 3.12** en 64 bits
- Microphone et haut-parleurs
- Une clé API Gemini
- Une clé API OpenRouter (utilisée par certaines fonctions de mémoire et d'agent)
- Connexion Internet pour l'installation et les services IA

## Installation sous Windows

1. Télécharge et décompresse le dépôt.
2. Ouvre PowerShell dans le dossier `Mark-XXXIX-OR-main`.
3. Lance les commandes suivantes :

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python setup.py
python main.py
```

Si PowerShell bloque l'activation de l'environnement, exécute dans la même fenêtre :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Au premier démarrage, l'interface demande les clés Gemini et OpenRouter. Elles sont enregistrées localement dans `config/api_keys.json`. Ce fichier est ignoré par Git : ne le partage jamais. `config/api_keys.example.json` est un modèle sans clé réelle.

## Démarrages suivants

```powershell
cd chemin\vers\Mark-XXXIX-OR-main
.\.venv\Scripts\Activate.ps1
python main.py
```

## Vérification de l'installation

```powershell
python -m compileall -q .
python -c "import PyQt6, sounddevice, openwakeword, google.genai, dotenv; print('Dépendances principales OK')"
```

Le premier lancement installe Chromium via Playwright. Si le microphone n'est pas accessible, vérifie les autorisations Windows et le périphérique d'entrée par défaut. Le mot-clé est détecté localement ; Gemini Live ne se connecte qu'après sa détection.

## Configuration e-mail (facultative)

Les fonctions d'e-mail utilisent un fichier `.env` local. Copie `.env.example` vers `.env` et renseigne seulement les comptes que tu souhaites utiliser. Ne publie jamais ce fichier.

## Limites à connaître

Certaines commandes dépendent de logiciels externes installés sur le PC (navigateur, WhatsApp, Steam, etc.). Les fonctions de messagerie universitaire nécessitent les identifiants IMAP de l'établissement. Une installation réussie ne peut pas garantir l'accès au microphone, aux clés API ou aux services réseau sur tous les ordinateurs.
