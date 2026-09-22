# Paparan Paper 1 di Overleaf

Beamer, tema Metropolis, 16:9. Dibuat 22 September 2026.

## Cara memakai

1. Di Overleaf: **New Project → Upload Project**, pilih `paparan_overleaf.zip`.
2. **Menu → Compiler: pdfLaTeX**.
3. **Menu → Main document: `paparan_paper1.tex`**.
4. Recompile.

Berkas ini mandiri. Tidak ada figur, tidak ada bibliografi, tidak ada
`\input`. Jadi tidak ada yang bisa hilang.

## Dua keluaran

| Main document | Hasil |
|---|---|
| `paparan_paper1.tex` | 15 slide, untuk dipresentasikan |
| `paparan_paper1_notes.tex` | 30 halaman, slide diselingi catatan pembicara |

`paparan_paper1_notes.tex` adalah turunan otomatis: isinya sama persis
ditambah satu baris `\setbeameroption{show notes}`. **Sunting
`paparan_paper1.tex`, lalu salin perubahannya**, jangan sebaliknya.

## Catatan soal font

Metropolis dirancang untuk Fira Sans lewat XeLaTeX atau LuaLaTeX. Dengan
pdfLaTeX ia jatuh ke font bawaan dan tetap terkompilasi bersih. Kalau Anda
ingin tampilan Fira aslinya, ganti Compiler ke **XeLaTeX** di Overleaf; tidak
ada perubahan lain yang diperlukan.

## Sumber angka

Seluruh koefisien, standard error, dan p-value berasal dari tabel esttab di
`2. paper 1/5. output/tables/`, bukan dari naskah. Tanda `n.s.` ditulis
eksplisit di setiap koefisien yang tidak signifikan.

Slide yang memuat tabel regresi: Level effect, Composition of disorder,
Moderator, Capacity inputs yang gagal, dan Absorbing versus non-absorbing.
