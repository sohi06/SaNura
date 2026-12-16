"""SaNura model check — double-click check-model.bat, ba:  python check_model.py

Model file ta thik jaygay, thik nam-e, thik format-e ache kina bole dey.
Server chalu thakle /health-o check kore. TensorFlow lage na (shudhu
--load dile ashol load test kore, ota somoy ney).
"""
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

BACKEND = Path(__file__).resolve().parent
MODELS = BACKEND / "models"
KERAS_PARTS = {"config.json", "metadata.json", "model.weights.h5"}


def mb(p: Path) -> str:
    return f"{p.stat().st_size / 1_000_000:.1f} MB"


def check_keras_zip(path: Path) -> bool:
    """True if path is a .keras archive with the 3 parts at its root."""
    try:
        names = zipfile.ZipFile(path).namelist()
    except zipfile.BadZipFile:
        print(f"  [X] {path.name} zip format-e na — file-ta noshto ba onno format.")
        print("      Kaggle theke abar download kore boshao.")
        return False
    root = {n for n in names if "/" not in n.rstrip("/")}
    if KERAS_PARTS <= root:
        print(f"  [OK] {path.name} ({mb(path)}) — bhitore config.json, "
              "metadata.json, model.weights.h5 sob ache.")
        return True
    nested = [n for n in names if n.rsplit("/", 1)[-1] in KERAS_PARTS]
    if nested:
        print(f"  [X] {path.name}-er bhitore filegulo extra folder-e ache:")
        for n in nested:
            print(f"        {n}")
        print("      .keras file-e 3-ta file ekdom root-e thakte hoy.")
        print("      Fix: folder-ta khule 3-ta file select kore zip koro,")
        print("      zip-tar nam dao cnn_best.keras")
    else:
        print(f"  [X] {path.name}-er bhitore dorkari file nai. Paoa geche: {names}")
    return False


def main() -> int:
    print("SaNura model check")
    print(f"Folder: {MODELS}\n")
    if not MODELS.is_dir():
        print("[X] models\\ folder-i nai. backend folder theke chalao.")
        return 1

    entries = sorted(p for p in MODELS.iterdir() if p.name != ".gitkeep")
    if entries:
        print("models\\-e ja ache:")
        for p in entries:
            print(f"  {p.name}{'/' if p.is_dir() else f'  ({mb(p)})'}")
        print()
    else:
        print("[X] models\\ khali. cnn_best.keras ekhane boshao:")
        print(f"      {MODELS}\\cnn_best.keras")
        return 1

    ok = False
    keras = MODELS / "cnn_best.keras"
    double_ext = MODELS / "cnn_best.keras.zip"
    folder = MODELS / "cnn_best"
    weights = MODELS / "model.weights.h5"

    if keras.is_file():
        ok = check_keras_zip(keras)
    elif double_ext.is_file():
        print("  [!] File-tar nam cnn_best.keras.zip hoye ache — ekta .zip beshi.")
        if check_keras_zip(double_ext):
            answer = input("      Ekhon-i rename kore cnn_best.keras baniye dibo? [y/N] ")
            if answer.strip().lower() == "y":
                double_ext.rename(keras)
                print("  [OK] Rename hoye geche: cnn_best.keras")
                ok = True
            else:
                print("      Tahole nije chalao:  ren models\\cnn_best.keras.zip cnn_best.keras")
    elif folder.is_dir() and KERAS_PARTS <= {p.name for p in folder.iterdir()}:
        print("  [OK] cnn_best\\ folder-e 3-ta file ache — backend eta nijei load korte pare.")
        ok = True
    elif weights.is_file() and (MODELS / "config.json").is_file():
        print("  [OK] model.weights.h5 + config.json ache — backend eta load korte pare.")
        ok = True
    elif weights.is_file():
        print("  [X] Shudhu model.weights.h5 ache, config.json nai — load hobe na.")
        print("      Download kora folder theke config.json ar metadata.json-o")
        print("      models\\-e boshao, ba puro cnn_best.keras file-ta boshao.")
    elif (MODELS / "cnn_best.h5").is_file():
        print("  [?] cnn_best.h5 ache. Weights-only hole backend architecture")
        print("      rebuild kore load korar chesta korbe — run.bat chaliye dekho.")
        ok = True
    else:
        print("  [X] Chena kono model file pai ni. Nam hote hobe thik:")
        print("        cnn_best.keras   (ba cnn_best.h5, ba cnn_best\\ folder)")

    # Server chalu thakle health check
    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2) as r:
            health = json.loads(r.read())
        print(f"\nServer chalu ache. /health: {health}")
        if health.get("model_loaded"):
            print("[OK] Model loaded! Browser-e http://127.0.0.1:8000/ khule scan koro.")
            return 0
        print("[X] Server chalu, kintu model load hoyni. Server bondho kore")
        print("    (Ctrl+C) uporer fix-ta kore run.bat abar chalao.")
        return 1
    except Exception:
        print("\nServer ekhon chalu nai (eta normal).")

    if ok and "--load" in sys.argv:
        print("\nTensorFlow diye ashol load test korchi (ektu somoy lagbe)...")
        sys.path.insert(0, str(BACKEND))
        from app.model_loader import get_model
        model = get_model()
        print("[OK] Model load hoyeche!" if model is not None
              else "[X] Load fail — upore error-ta dekho.")
        return 0 if model is not None else 1

    if ok:
        print("\n[OK] Model file thik ache. Ebar run.bat double-click koro,")
        print("     tarpor http://127.0.0.1:8000/ kholo — upore 'Model ready' dekhba.")
        return 0
    print("\nUporer [X] fix-ta kore abar check-model.bat chalao.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
