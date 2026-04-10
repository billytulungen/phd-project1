import pdfplumber
import csv
import os

# --- PENGATURAN FILE ---
# Lokasi file PDF Anda (sesuai path yang Anda berikan)
pdf_path = r'/Users/billytulungen/Downloads/Kepmendagri 2025 Pemutahiran Data Wilayah Administrasi Pemerintahan_pages_0031-3877.pdf'

# Lokasi file Output (akan disimpan di folder yang sama dengan nama .csv)
output_csv = pdf_path.replace('.pdf', '.csv')

def convert_pdf_to_csv(input_file, output_file):
    print(f"Mulai memproses file: {input_file}")
    
    if not os.path.exists(input_file):
        print("Error: File tidak ditemukan. Pastikan path sudah benar.")
        return

    try:
        with pdfplumber.open(input_file) as pdf:
            total_pages = len(pdf.pages)
            print(f"Total halaman: {total_pages}")
            
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Variabel untuk header
                header_written = False
                
                for i, page in enumerate(pdf.pages):
                    # Tampilkan progres setiap 50 halaman
                    if (i + 1) % 50 == 0:
                        print(f"Memproses halaman {i + 1} dari {total_pages}...")
                    
                    # Ekstrak tabel dari halaman
                    # pdfplumber mencoba mendeteksi garis tabel secara otomatis
                    tables = page.extract_tables()
                    
                    for table in tables:
                        if not table:
                            continue
                        
                        # Logika sederhana untuk Header:
                        # Jika ini halaman pertama, tulis header.
                        # Untuk halaman berikutnya, kita bisa menyaring baris header jika berulang,
                        # tapi seringkali lebih aman mengambil semua lalu filter di Excel.
                        if not header_written:
                            # Opsional: Membersihkan baris kosong atau baris judul yang tidak relevan di awal
                            writer.writerows(table)
                            header_written = True
                        else:
                            # Tulis baris data saja
                            writer.writerows(table)
                            
        print(f"\nSukses! Data telah disimpan ke: {output_file}")
        print("Tips: Buka file CSV di Excel, lalu gunakan fitur 'Data -> Filter' untuk menghapus baris header yang berulang dari setiap halaman.")

    except Exception as e:
        print(f"Terjadi kesalahan: {e}")

# Jalankan fungsi
if __name__ == "__main__":
    convert_pdf_to_csv(pdf_path, output_csv)