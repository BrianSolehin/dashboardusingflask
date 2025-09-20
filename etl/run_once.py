# File: etl/run_once.py (Versi Final Paling Benar)

import pandas as pd
from sqlalchemy import create_engine
import os
import sys

# --- 1. KONFIGURASI ---
# GANTI SEMUA PATH INI DENGAN PATH DI LOKASI 'LENOVO'
FILE_EXCEL = r"C:\Users\LENOVO\Downloads\Tingkat Kegemaran Membaca Masyarakat dan Unsur Penyusunnya Menurut Provinsi, 2024.xlsx"
FILE_CSV = r"C:\Users\LENOVO\Downloads\Tingkat Kegemaran Membaca Masyarakat dan Unsur Penyusunnya Menurut Provinsi, 2024.csv"
FILE_JSON = r"C:\Users\LENOVO\Downloads\Tingkat Kegemaran Membaca Masyarakat dan Unsur Penyusunnya Menurut Provinsi, 2024.json"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'instance', 'local.db')
DB_ENGINE = create_engine(f'sqlite:///{DB_PATH}')
TABLE_NAME = 'laporan_kegemaran_membaca'

def main():
    print("Memulai proses ETL (versi final berdasarkan bukti)...")

    # --- 2. EXTRACT ---
    try:
        print("Membaca File Excel...")
        df_excel = pd.read_excel(FILE_EXCEL)
        
        print("Membaca File CSV (dengan pemisah ';')...")
        df_csv = pd.read_csv(FILE_CSV, sep=';')

        print("Membaca File JSON...")
        df_json = pd.read_json(FILE_JSON)
        print(">>> Ekstraksi data berhasil.")
    except Exception as e:
        print(f"!!! FATAL ERROR: Gagal membaca salah satu file! - {e}", file=sys.stderr)
        return

    # --- 3. TRANSFORM (INTEGRASI) ---
    print("Mengambil kolom spesifik dan menggabungkan data...")
    
    # Memilih kolom dari sumber yang benar sesuai hasil debug terakhir
    df1 = df_csv[['Provinsi', 'Tingkat Kegemaran Membaca']]
    df2 = df_excel[['Provinsi', 'Frekuensi Membaca', 'Durasi Membaca1', 'Jumlah Buku yang Dibaca']] 
    df3 = df_json[['Provinsi', 'Frekuensi Akses Internet', 'Durasi Akses Internet1']]

    # Menggabungkan ketiga DataFrame menjadi satu menggunakan 'Provinsi' sebagai kunci
    print("Menggabungkan CSV dan Excel...")
    df_gabungan_1 = pd.merge(df1, df2, on='Provinsi', how='inner')
    print("Menggabungkan dengan JSON...")
    df_final = pd.merge(df_gabungan_1, df3, on='Provinsi', how='inner')
    
    print(f">>> Penggabungan data berhasil. Total {len(df_final)} baris data.")
    
    print("Membersihkan data (rename kolom)...")
    
    df_final.rename(columns={
        'Provinsi': 'provinsi',
        'Tingkat Kegemaran Membaca': 'tingkat_kegemaran_membaca',
        'Frekuensi Membaca': 'frekuensi_membaca_kode',
        'Durasi Membaca1': 'durasi_membaca_kode',
        'Jumlah Buku yang Dibaca': 'jumlah_buku_dibaca_kode',
        'Frekuensi Akses Internet': 'frekuensi_akses_internet_kode',
        'Durasi Akses Internet1': 'durasi_akses_internet_kode'
    }, inplace=True)

    df_final['tahun'] = 2024
    df_final.fillna(0, inplace=True)
    
    print(">>> Transformasi data selesai.")
    print("Contoh data yang akan dimuat:")
    print(df_final.head())

    # --- 4. LOAD ---
    try:
        print(f"Memuat data ke tabel '{TABLE_NAME}'...")
        df_final.to_sql(TABLE_NAME, con=DB_ENGINE, if_exists='replace', index=False)
        print(">>> SUKSES! Data berhasil dimuat ke database!")
    except Exception as e:
        print(f"!!! FATAL ERROR saat memuat data ke database: {e}", file=sys.stderr)

    print("\nProses ETL Selesai.")

if __name__ == "__main__":
    main()