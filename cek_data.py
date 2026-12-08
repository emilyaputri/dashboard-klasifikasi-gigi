
import json
import pandas as pd
from pathlib import Path

# =====================================
# 1. MENENTUKAN LOKASI DATA
# =====================================

FOLDER_DATA = Path("hasil_penelitian") / "Hasil_XGBoost_Final"

# =====================================
# 2. MEMBACA RINGKASAN EKSPOR
# =====================================

file_json = FOLDER_DATA / "Ringkasan_Ekspor.json"

with open(file_json, "r", encoding="utf-8") as file:
    informasi = json.load(file)

print("===== INFORMASI MODEL =====")
print("Status:", informasi["Status"])
print("Model:", informasi["Model"])
print("Jumlah dataset:", informasi["Jumlah_Dataset"])
print("Jumlah fitur:", informasi["Jumlah_Fitur"])
print("Jumlah kelas:", informasi["Jumlah_Kelas"])
print("Jumlah data uji:", informasi["Jumlah_Data_Uji"])

print("\nDaftar fitur:")
for fitur in informasi["Fitur"]:
    print("-", fitur)

print("\nDaftar kategori:")
for kategori in informasi["Kategori"]:
    print("-", kategori)

# =====================================
# 3. MEMBACA DATASET
# =====================================

file_dataset = (
    FOLDER_DATA / "Dataset" / "Dataset_Analisis.csv"
)

df = pd.read_csv(file_dataset)

print("\n===== DATASET PENELITIAN =====")
print("Jumlah baris:", len(df))
print("Jumlah kolom:", len(df.columns))

print("\nNama kolom:")
print(df.columns.tolist())

# =====================================
# 4. DISTRIBUSI KATEGORI
# =====================================

print("\n===== DISTRIBUSI KATEGORI =====")

distribusi = df["Kategori_Perawatan"].value_counts()

print(distribusi)

print("\n===== PEMERIKSAAN SELESAI =====")
