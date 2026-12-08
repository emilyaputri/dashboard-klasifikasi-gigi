from pathlib import Path
import joblib
import xgboost
import sklearn

folder = Path("hasil_penelitian/Hasil_XGBoost_Final/Model")

print("Versi XGBoost:", xgboost.__version__)
print("Versi Scikit-learn:", sklearn.__version__)

files = [
    "model_xgboost_smotenc.pkl",
    "preprocessor.pkl",
    "label_encoder.pkl",
    "daftar_fitur.pkl"
]

for nama in files:
    path = folder / nama

    print("\nMemeriksa:", nama)

    if not path.exists():
        print("FILE TIDAK DITEMUKAN")
        continue

    print("Ukuran:", path.stat().st_size, "byte")

    with open(path, "rb") as f:
        print("Header:", f.read(16))

    try:
        obj = joblib.load(path)
        print("BERHASIL DIBACA:", type(obj))

    except Exception as e:
        print("GAGAL:", repr(e))