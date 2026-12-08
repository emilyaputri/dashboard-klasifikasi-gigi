
from pathlib import Path
import pandas as pd

FOLDER = (
    Path(__file__).parent
    / "hasil_penelitian"
    / "Hasil_XGBoost_Final"
    / "Evaluasi"
)

daftar_excel = [
    "Metrik_Evaluasi.xlsx",
    "Classification_Report.xlsx",
    "Confusion_Matrix.xlsx",
    "Evaluasi_20_Pengulangan.xlsx",
    "Ringkasan_Evaluasi_20_Pengulangan.xlsx"
]

daftar_csv = [
    "Evaluasi_20_Pengulangan.csv",
    "Ringkasan_Evaluasi_20_Pengulangan.csv",
    "Hasil_Prediksi_Data_Uji.csv"
]

print("=" * 60)
print("PEMERIKSAAN FILE EVALUASI XGBOOST")
print("=" * 60)

# Memeriksa file Excel
for nama_file in daftar_excel:

    path = FOLDER / nama_file

    print("\n" + "=" * 60)
    print("FILE:", nama_file)

    if not path.exists():
        print("File tidak ditemukan")
        continue

    excel = pd.ExcelFile(path)

    print("Daftar Sheet:", excel.sheet_names)

    for sheet in excel.sheet_names:

        data = pd.read_excel(path, sheet_name=sheet)

        print("\nSheet:", sheet)
        print("Ukuran:", data.shape)
        print("Kolom:", data.columns.tolist())

        print("\nIsi Data:")
        print(data.to_string(index=False))

# Memeriksa file CSV
for nama_file in daftar_csv:

    path = FOLDER / nama_file

    print("\n" + "=" * 60)
    print("FILE:", nama_file)

    if not path.exists():
        print("File tidak ditemukan")
        continue

    data = pd.read_csv(path)

    print("Ukuran:", data.shape)
    print("Kolom:", data.columns.tolist())

    print("\nLima Baris Pertama:")
    print(data.head().to_string(index=False))

print("\n" + "=" * 60)
print("PEMERIKSAAN SELESAI")
print("=" * 60)
