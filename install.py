from pathlib import Path
import sys, subprocess
BASE = Path(__file__).resolve().parent
if sys.version_info < (3, 10):
    raise SystemExit("NEXO CODE necesita Python 3.10 o superior.")
for name in ("data", "workspace"):
    (BASE / name).mkdir(exist_ok=True)
print("\nNEXO CODE: instalación local verificada · versión 0.3.1.")
print("No necesita pip ni dependencias externas.")
print("Workspace:", BASE / "workspace")
print("Iniciando servidor local...\n")
subprocess.run([sys.executable, str(BASE / "server.py")], cwd=BASE)
