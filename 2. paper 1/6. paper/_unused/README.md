# Berkas tak terpakai (dipindahkan 2026-08-25)

Dipindahkan ke sini, bukan dihapus, supaya bisa dikembalikan.

## fig_event_forest_nb2005.pdf
Duplikat byte-identical (md5 36bf606c...) dari
`5. output/figures/fig_event_forest_nb2005.pdf`, yang merupakan berkas yang
benar-benar dipakai karena `main.tex:45` menyetel
`\graphicspath{{../5. output/figures/}}`.

Salinan ini tidak pernah dikompilasi. Ia dipindahkan karena berkas kembar yang
tidak dipakai akan menyimpang begitu pipeline dijalankan ulang: yang di
`5. output/` diperbarui skrip, yang ini tidak. Siapa pun yang kelak mengubah
graphicspath atau menyalin folder ke paket replikasi akan diam-diam memakai
versi lama.

## stage7_figure*.svg (4 berkas)
Artefak laporan promotor tahap 7. Tidak dirujuk oleh main.tex maupun oleh
stage7_promoter_report_*.tex, yang ternyata tidak memuat \includegraphics sama
sekali. Bukan bagian dari paper.
