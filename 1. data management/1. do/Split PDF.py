import os
import sys
import subprocess

def install_pymupdf():
    """Install PyMuPDF jika belum terinstall"""
    try:
        import fitz
        print("✅ PyMuPDF sudah terinstall")
        return True
    except ImportError:
        print("📦 Menginstall PyMuPDF...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "PyMuPDF"])
            import fitz
            print("✅ PyMuPDF berhasil diinstall")
            return True
        except:
            print("❌ Gagal menginstall PyMuPDF")
            return False

def install_python_docx():
    """Install python-docx untuk menulis ke Word"""
    try:
        from docx import Document
        print("✅ python-docx sudah terinstall")
        return True
    except ImportError:
        print("📦 Menginstall python-docx...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
            from docx import Document
            print("✅ python-docx berhasil diinstall")
            return True
        except:
            print("❌ Gagal menginstall python-docx")
            return False

def extract_text_safe(page):
    """
    Extract text dari halaman PDF dengan handling berbagai return type
    """
    try:
        text = page.get_text()
        
        # Handle jika get_text() mengembalikan dictionary
        if isinstance(text, dict):
            # Coba ambil dari key 'blocks' atau 'text'
            if 'blocks' in text:
                all_text = []
                for block in text['blocks']:
                    if 'lines' in block:
                        for line in block['lines']:
                            if 'spans' in line:
                                for span in line['spans']:
                                    if 'text' in span:
                                        all_text.append(span['text'])
                return ' '.join(all_text)
            elif 'text' in text:
                return text['text']
            else:
                return str(text)
        
        # Handle jika get_text() mengembalikan list
        elif isinstance(text, list):
            return ' '.join([str(item) for item in text])
        
        # Handle jika sudah string
        elif isinstance(text, str):
            return text
        
        # Untuk tipe lainnya, convert ke string
        else:
            return str(text)
            
    except Exception as e:
        return f"[Error extracting text: {str(e)}]"

def split_pdf(pdf_path, start_page, end_page, output_path=None):
    """
    Split PDF untuk mengambil halaman tertentu
    """
    if not install_pymupdf():
        return False
    
    import fitz
    
    if not os.path.exists(pdf_path):
        print(f"❌ File tidak ditemukan: {pdf_path}")
        return False
    
    try:
        doc = fitz.open(pdf_path)
        total_pages = doc.page_count
        
        if start_page < 1 or start_page > total_pages:
            print(f"❌ Halaman awal ({start_page}) diluar range (1-{total_pages})")
            doc.close()
            return False
            
        if end_page < 1 or end_page > total_pages:
            print(f"❌ Halaman akhir ({end_page}) diluar range (1-{total_pages})")
            doc.close()
            return False
            
        if start_page > end_page:
            print(f"❌ Halaman awal ({start_page}) lebih besar dari halaman akhir ({end_page})")
            doc.close()
            return False
        
        # Konversi ke zero-based index
        start_idx = start_page - 1
        end_idx = end_page  # PyMuPDF menggunakan exclusive end
        
        print(f"\n📄 INFORMASI FILE:")
        print(f"   File: {os.path.basename(pdf_path)}")
        print(f"   Total halaman: {total_pages:,}")
        print(f"   Halaman yang akan diambil: {start_page}-{end_page}")
        print(f"   Jumlah halaman yang akan disimpan: {end_page - start_page + 1:,}")
        
        # Tentukan output path
        if output_path is None:
            base_name = os.path.splitext(os.path.basename(pdf_path))[0]
            safe_name = "".join(c for c in base_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
            output_path = os.path.join(
                os.path.dirname(pdf_path), 
                f"{safe_name}_pages_{start_page:04d}-{end_page:04d}.pdf"
            )
        
        print(f"💾 Output: {output_path}")
        
        # Buat PDF baru
        print(f"\n🔄 Membuat PDF baru...")
        new_doc = fitz.open()
        
        # Tambahkan halaman yang dipilih
        total_to_save = end_page - start_page + 1
        for i, page_num in enumerate(range(start_idx, end_idx)):
            new_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)
            
            # Tampilkan progress setiap 100 halaman
            if (i + 1) % 100 == 0 or (i + 1) == total_to_save:
                print(f"   Progress: {i + 1:,}/{total_to_save:,} halaman")
        
        # Simpan PDF
        print(f"💾 Menyimpan PDF...")
        new_doc.save(output_path, garbage=4, deflate=True)
        new_doc.close()
        doc.close()
        
        # Verifikasi
        if os.path.exists(output_path):
            output_size = os.path.getsize(output_path)
            output_size_mb = output_size / (1024 * 1024)
            
            # Buka lagi untuk verifikasi
            verify_doc = fitz.open(output_path)
            saved_pages = verify_doc.page_count
            verify_doc.close()
            
            print(f"\n✅ SPLIT BERHASIL!")
            print(f"   File tersimpan: {output_path}")
            print(f"   Ukuran: {output_size_mb:.1f} MB")
            print(f"   Halaman tersimpan: {saved_pages:,}")
            print(f"   Halaman asli: {start_page}-{end_page}")
            
            return True
        else:
            print(f"❌ Gagal menyimpan file")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}: {str(e)}")
        if 'doc' in locals():
            doc.close()
        return False

def split_and_convert(pdf_path, start_page, end_page):
    """
    Split PDF dan langsung convert ke Word dengan handling text extraction yang aman
    """
    if not install_pymupdf() or not install_python_docx():
        return False
    
    import fitz
    from docx import Document
    
    try:
        # Buka PDF langsung tanpa split dulu (lebih efisien)
        doc = fitz.open(pdf_path)
        total_pages_in_range = end_page - start_page + 1
        
        print("="*60)
        print(f"🎯 KONVERSI Halaman {start_page}-{end_page} ke Word")
        print(f"📊 Total halaman: {total_pages_in_range:,}")
        print("="*60)
        
        # Buat dokumen Word
        word_doc = Document()
        
        # Add title
        title = word_doc.add_heading(f"Halaman {start_page}-{end_page} dari: {os.path.basename(pdf_path)}", 0)
        
        # Add metadata
        word_doc.add_paragraph(f"Dibuat pada: {subprocess.check_output(['date']).decode().strip()}")
        word_doc.add_paragraph(f"Total halaman dalam range: {total_pages_in_range:,}")
        word_doc.add_paragraph("="*80)
        
        # Ekstrak dan tambahkan teks per halaman
        print(f"\n🔄 Mengekstrak teks...")
        
        for i in range(total_pages_in_range):
            actual_page_num = start_page + i
            
            # Progress update
            if (i + 1) % 50 == 0 or (i + 1) == total_pages_in_range:
                print(f"   Progress: {i + 1:,}/{total_pages_in_range:,} halaman")
            
            try:
                # Load halaman
                page = doc.load_page(actual_page_num - 1)  # -1 karena zero-based
                
                # Extract text dengan method yang aman
                text = extract_text_safe(page)
                
                # Tambahkan ke Word hanya jika ada teks
                if text and text.strip():
                    # Tambahkan header halaman
                    word_doc.add_heading(f"Halaman {actual_page_num}", level=2)
                    
                    # Tambahkan teks - pastikan ini string
                    if isinstance(text, str):
                        word_doc.add_paragraph(text.strip())
                    else:
                        # Convert ke string jika bukan string
                        word_doc.add_paragraph(str(text).strip())
                    
                    # Tambahkan separator
                    word_doc.add_paragraph("-" * 80)
                else:
                    # Tambahkan placeholder untuk halaman kosong
                    word_doc.add_heading(f"Halaman {actual_page_num} [KOSONG]", level=2)
                    word_doc.add_paragraph("[Halaman ini tidak mengandung teks yang dapat diekstrak]")
                    word_doc.add_paragraph("-" * 80)
                    
            except Exception as e:
                # Tambahkan placeholder untuk halaman error
                word_doc.add_heading(f"Halaman {actual_page_num} [ERROR]", level=2)
                word_doc.add_paragraph(f"[Error mengekstrak halaman ini: {str(e)}]")
                word_doc.add_paragraph("-" * 80)
        
        doc.close()
        
        # Simpan Word
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        safe_name = "".join(c for c in base_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        output_word = os.path.join(
            os.path.dirname(pdf_path),
            f"Halaman_{start_page:04d}-{end_page:04d}_dari_{safe_name}.docx"
        )
        
        print(f"\n💾 Menyimpan ke Word...")
        word_doc.save(output_word)
        
        # Verifikasi
        if os.path.exists(output_word):
            file_size = os.path.getsize(output_word)
            file_size_mb = file_size / (1024 * 1024)
            
            print(f"\n✅ KONVERSI SELESAI!")
            print(f"   File Word: {output_word}")
            print(f"   Ukuran file: {file_size_mb:.1f} MB")
            print(f"   Halaman berhasil: {total_pages_in_range:,}")
            
            # Tampilkan sample
            try:
                print(f"\n📋 SAMPLE (5 baris pertama dari halaman pertama):")
                sample_doc = Document(output_word)
                for i, para in enumerate(sample_doc.paragraphs[:5]):
                    if para.text.strip():
                        print(f"   {para.text[:100]}...")
                print()
            except:
                pass
            
            return True
        else:
            print(f"❌ Gagal menyimpan file Word")
            return False
        
    except Exception as e:
        print(f"❌ Error konversi: {type(e).__name__}: {str(e)}")
        return False

def simple_split_and_convert(pdf_path, start_page, end_page):
    """
    Versi sederhana dan lebih stabil untuk split dan convert
    """
    print("="*60)
    print(f"🎯 SPLIT & CONVERT SEDERHANA")
    print(f"📄 File: {os.path.basename(pdf_path)}")
    print(f"📊 Halaman: {start_page}-{end_page} ({end_page-start_page+1:,} halaman)")
    print("="*60)
    
    # Langsung ekstrak tanpa split PDF terpisah
    try:
        if not install_pymupdf() or not install_python_docx():
            return False
        
        import fitz
        from docx import Document
        
        # Buka PDF
        doc = fitz.open(pdf_path)
        total_in_range = end_page - start_page + 1
        
        # Buat Word document
        word_doc = Document()
        word_doc.add_heading(f"Ekstrak Halaman {start_page}-{end_page}", 0)
        
        # Proses setiap halaman dalam range
        print(f"\n🔄 Memproses {total_in_range:,} halaman...")
        
        for i in range(total_in_range):
            page_num = start_page + i - 1  # -1 untuk zero-based index
            
            # Progress
            if (i + 1) % 100 == 0:
                print(f"   Progress: {i + 1:,}/{total_in_range:,}")
            
            try:
                page = doc.load_page(page_num)
                
                # Gunakan get_text() yang lebih sederhana
                text = page.get_text("text")  # Gunakan parameter "text" untuk format sederhana
                
                # Jika masih bukan string, convert
                if not isinstance(text, str):
                    text = str(text)
                
                # Tambahkan ke Word
                if text.strip():
                    word_doc.add_heading(f"Page {start_page + i}", level=3)
                    word_doc.add_paragraph(text.strip())
                    word_doc.add_paragraph("---")
                
            except Exception as e:
                print(f"   ⚠️  Error di halaman {start_page + i}: {str(e)[:50]}...")
                word_doc.add_heading(f"Page {start_page + i} [ERROR]", level=3)
                word_doc.add_paragraph(f"Error: {str(e)}")
                word_doc.add_paragraph("---")
        
        doc.close()
        
        # Save Word document
        output_file = os.path.join(
            os.path.dirname(pdf_path),
            f"Extracted_{start_page:04d}-{end_page:04d}.docx"
        )
        
        word_doc.save(output_file)
        
        print(f"\n✅ BERHASIL!")
        print(f"   File: {output_file}")
        print(f"   Ukuran: {os.path.getsize(output_file) / (1024*1024):.1f} MB")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def main():
    """Program utama"""
    print("🚀 PDF SPLIT & CONVERT TOOL")
    print("="*60)
    print("Pisahkan halaman 31-3877 dan convert ke Word")
    print("="*60)
    
    # File path Anda
    pdf_path = r'/Users/billytulungen/Downloads/Kepmendagri 2025 Pemutahiran Data Wilayah Administrasi Pemerintahan.pdf'
    
    # Validasi file
    if not os.path.exists(pdf_path):
        print(f"❌ File tidak ditemukan: {pdf_path}")
        print(f"💡 Pastikan file ada di: {pdf_path}")
        return
    
    # Install dependencies
    print("\n🔍 Mengecek dependencies...")
    install_pymupdf()
    install_python_docx()
    
    # Tampilkan informasi
    try:
        import fitz
        doc = fitz.open(pdf_path)
        total_pages = doc.page_count
        doc.close()
        print(f"\n📄 File: {os.path.basename(pdf_path)}")
        print(f"📊 Total halaman: {total_pages:,}")
    except:
        total_pages = 4428
        print(f"\n📄 File: {os.path.basename(pdf_path)}")
        print(f"📊 Total halaman: ≈{total_pages:,} (estimasi)")
    
    # Halaman yang diminta
    start_page = 31
    end_page = 3877
    pages_to_process = end_page - start_page + 1
    
    print(f"\n🎯 TARGET:")
    print(f"   Halaman: {start_page}-{end_page}")
    print(f"   Jumlah: {pages_to_process:,} halaman")
    print(f"   Persentase: {pages_to_process/total_pages*100:.1f}% dari total")
    
    # Tampilkan pilihan
    print("\n📝 PILIH METODE:")
    print("1. Hanya split PDF (31-3877)")
    print("2. Convert ke Word - metode canggih")
    print("3. Convert ke Word - metode sederhana (REKOMENDASI)")
    print("4. Preview halaman pertama")
    
    choice = input("\nPilih (1/2/3/4): ").strip()
    
    if choice == "1":
        print(f"\n🎯 SPLIT PDF Halaman 31-3877")
        split_pdf(pdf_path, start_page, end_page)
    
    elif choice == "2":
        print(f"\n🎯 CONVERT KE WORD (Metode Canggih)")
        split_and_convert(pdf_path, start_page, end_page)
    
    elif choice == "3":
        print(f"\n🎯 CONVERT KE WORD (Metode Sederhana)")
        print("⚠️  Metode ini lebih stabil untuk file besar")
        simple_split_and_convert(pdf_path, start_page, end_page)
    
    elif choice == "4":
        print(f"\n🎯 PREVIEW HALAMAN PERTAMA")
        try:
            import fitz
            doc = fitz.open(pdf_path)
            
            # Preview halaman 31
            page31 = doc.load_page(30)  # Zero-based index
            text = page31.get_text("text")
            
            if not isinstance(text, str):
                text = str(text)
            
            print(f"\n📋 Halaman 31 (500 karakter pertama):")
            print("="*60)
            print(text[:500])
            if len(text) > 500:
                print("...")
            print("="*60)
            
            # Juga preview halaman 3877
            if total_pages >= 3877:
                page3877 = doc.load_page(3876)
                text2 = page3877.get_text("text")
                if not isinstance(text2, str):
                    text2 = str(text2)
                
                print(f"\n📋 Halaman 3877 (300 karakter pertama):")
                print("="*60)
                print(text2[:300])
                if len(text2) > 300:
                    print("...")
                print("="*60)
            
            doc.close()
        except Exception as e:
            print(f"❌ Error preview: {e}")
    
    else:
        print("❌ Pilihan tidak valid")

if __name__ == "__main__":
    main()