import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def run(*command: str) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> None:
    if sys.version_info < (3, 11) or sys.version_info >= (3, 13):
        raise SystemExit(
            "JARVIS requires Python 3.11 or 3.12. "
            f"Detected: {sys.version.split()[0]}"
        )

    requirements = ROOT / "requirements.txt"
    if not requirements.is_file():
        raise SystemExit("requirements.txt is missing.")

    run(sys.executable, "-m", "pip", "install", "--upgrade", "pip")
    run(sys.executable, "-m", "pip", "install", "-r", str(requirements))
    run(sys.executable, "-m", "playwright", "install", "chromium")

    print("\nSetup complete. Start JARVIS with: python main.py")


if __name__ == "__main__":
    main()
