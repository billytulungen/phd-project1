#!/usr/bin/env python3
"""
Create an Indonesian Theory of Change report for Paper 1:
earthquake exposure -> mechanisms -> communal conflict.

The report is intentionally conservative. It only states questionnaire
wording that has been found in the audit outputs; when raw variable names
or exact labels still need locking, the report says so explicitly.
"""

from __future__ import annotations

import csv
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "2. paper 1"
TABLES = PAPER / "5. output" / "tables"
DRAFTS = PAPER / "5. output" / "drafts"


def tex_escape(x: object) -> str:
    s = "" if x is None else str(x)
    repl = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_\allowbreak{}",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(repl.get(ch, ch) for ch in s)


def mechanism_rows() -> list[dict[str, str]]:
    return [
        {
            "cluster": "A. Kerusakan fisik dan disrupsi layanan",
            "variable": "disaster_earthquake_reported",
            "dataset": "PODES",
            "years": "2003, 2005/SE 2005, 2008, 2011, 2014, 2018, 2021, 2024",
            "question": "Blok bencana alam. Contoh terverifikasi: PODES 2003 R514 'Bencana alam dalam 3 tahun terakhir'; PODES 2014/2018/2024 R601 'Kejadian/bencana alam ... yang terjadi selama 3 tahun terakhir/terjadi', termasuk jenis bencana seperti gempa bumi pada wave yang menyediakan kategori tersebut.",
            "generated": "disaster_earthquake_reported = 1 jika item jenis bencana gempa bumi berkode ada/terjadi; 0 jika tidak. Untuk wave tanpa jenis gempa yang jelas, tandai missing dan jangan imputasi.",
            "expected_mmi_to_mechanism": "+",
            "expected_mechanism_to_conflict": "+/-",
            "interpretation": "MMI yang lebih tinggi seharusnya menaikkan laporan bencana/kerusakan. Dampaknya ke konflik bisa positif jika kerusakan menimbulkan tekanan, atau negatif jika shock menciptakan solidaritas/koordinasi bantuan.",
            "feasibility": "Feasible sebagai mekanisme/konteks PODES, tetapi bukan treatment utama karena self-reported dan dapat dipengaruhi kapasitas pelaporan.",
            "panel": "Panel panjang hanya untuk indikator kasar; detail kerusakan/korban berbeda antar wave.",
        },
        {
            "cluster": "A. Kerusakan fisik dan disrupsi layanan",
            "variable": "housing_quality_index",
            "dataset": "SUSENAS KOR/KP",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023; gunakan tahun yang dapat dicocokkan ke wave PODES",
            "question": "Blok perumahan/fasilitas rumah tangga. Contoh terverifikasi: 2005/2008/2011 R230-R260 'Perumahan dan Fasilitas Rumah Tangga'; 2014 B6R5 'Jenis atap terluas'; metadata 2022/2023 Blok 42 'Perumahan dan fasilitas rumah tangga'.",
            "generated": "Standarkan material atap/dinding/lantai ke indikator kualitas baik; housing_quality_index = rata-rata indikator material baik, listrik, air layak, sanitasi layak.",
            "expected_mmi_to_mechanism": "-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Gempa dapat menurunkan kualitas rumah/living conditions. Kondisi rumah yang lebih baik menurunkan tekanan ekonomi dan displacement, sehingga konflik cenderung turun.",
            "feasibility": "Feasible jika SUSENAS dengan ID desa tersedia; agregasikan berbobot ke desa-tahun.",
            "panel": "Comparable jika kategori material disederhanakan; detail kode bahan harus direcode per tahun.",
        },
        {
            "cluster": "A. Kerusakan fisik dan disrupsi layanan",
            "variable": "basic_services_index",
            "dataset": "SUSENAS dan PODES",
            "years": "SUSENAS: 2003, 2005, 2008, 2011, 2014, 2018, 2021+; PODES: 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024",
            "question": "SUSENAS: blok perumahan/fasilitas mencakup listrik, sumber air minum, sanitasi/jamban. PODES: audit menemukan item listrik, air minum, puskesmas, sekolah, jalan, pasar dalam domain infrastruktur dan layanan.",
            "generated": "basic_services_index = mean(electricity_access, safe_water_access, sanitation_access, health_access, education_access), setelah tiap komponen dibuat biner comparable.",
            "expected_mmi_to_mechanism": "-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Gempa bisa merusak akses layanan. Layanan yang lebih baik menurunkan grievance dan biaya pemulihan, sehingga konflik cenderung turun.",
            "feasibility": "Feasible parsial. Komponen rumah tangga lebih kuat di SUSENAS; fasilitas desa lebih kuat di PODES.",
            "panel": "Bisa dipanelkan sebagai indeks kasar; jangan bandingkan kategori rinci yang wording/kode berubah.",
        },
        {
            "cluster": "B. Opportunity cost ekonomi",
            "variable": "ln_pc_exp",
            "dataset": "SUSENAS KP/KOR",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023; cocokkan ke PODES 2003, 2005, 2008, 2011, 2014, 2018, 2021",
            "question": "Modul konsumsi/pengeluaran. Contoh terverifikasi: 2005 'Keterangan konsumsi/pengeluaran dan pendapatan rumah tangga'; 2011 'Pengeluaran konsumsi makanan-bukan makanan dan pendapatan/penerimaan rumah tangga'; 2014 B42K6 'Pengeluaran total selama 3 bulan'; 2022/2023 B41K5 'Banyaknya konsumsi seminggu ... dari pembelian (makanan)'.",
            "generated": "pc_exp = total_pengeluaran_rt / jumlah_art; ln_pc_exp = ln(pc_exp). Deflate dengan CPI regional/tahun bila tersedia.",
            "expected_mmi_to_mechanism": "+/-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Kerusakan awal dapat menurunkan konsumsi, tetapi bantuan dan rekonstruksi dapat menaikkannya. Secara teori opportunity-cost, konsumsi/pendapatan lebih tinggi menaikkan biaya ikut konflik, sehingga konflik turun.",
            "feasibility": "Sangat feasible dengan ID desa dan bobot SUSENAS; agregasikan ke desa-tahun.",
            "panel": "Feasible sebagai repeated cross-section/pseudo panel; item konsumsi rinci berubah, total pengeluaran lebih stabil.",
        },
        {
            "cluster": "B. Opportunity cost ekonomi",
            "variable": "food_share",
            "dataset": "SUSENAS KP/KOR",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023",
            "question": "Modul makanan dan bukan makanan; 2011 judul modul menyebut 'makanan-bukan makanan'; 2022/2023 B41K5 mencatat konsumsi makanan dari pembelian.",
            "generated": "food_share = food_exp / total_exp. Naik food_share dibaca sebagai tekanan kesejahteraan/Engel effect.",
            "expected_mmi_to_mechanism": "+/-",
            "expected_mechanism_to_conflict": "+",
            "interpretation": "Jika gempa memperburuk kesejahteraan, food_share naik. Food_share tinggi menunjukkan ruang konsumsi non-makanan menyempit, yang dapat meningkatkan tekanan sosial.",
            "feasibility": "Feasible dan kuat untuk mekanisme kesejahteraan.",
            "panel": "Comparable sebagai share besar; komponen rinci tidak perlu dipanelkan satu per satu.",
        },
        {
            "cluster": "B. Opportunity cost ekonomi",
            "variable": "employment_rate / working_share",
            "dataset": "SUSENAS KOR",
            "years": "2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023",
            "question": "Blok kegiatan/pekerjaan. Contoh terverifikasi: 2014 B2R5 'Banyaknya ART umur 10 tahun ke atas yang bekerja 3 bulan terakhir'; 2018 Pertanyaan 801 'Selama seminggu terakhir, apa saja kegiatan yang dilakukan (nama)?'; 2021 Pertanyaan 702 dengan wording serupa.",
            "generated": "working_share = jumlah_art_bekerja / jumlah_art_usia_kerja. Definisi usia dan recall period harus disamakan atau dibuat versi wave-specific.",
            "expected_mmi_to_mechanism": "+/-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Gempa dapat menurunkan kerja reguler, tetapi rekonstruksi dapat menaikkan kesempatan kerja. Working_share lebih tinggi meningkatkan opportunity cost konflik.",
            "feasibility": "Feasible, tetapi harmonisasi recall period sangat penting.",
            "panel": "Gunakan indikator agregat; jangan campur definisi 3 bulan dan seminggu terakhir tanpa dummy wave/robustness.",
        },
        {
            "cluster": "C. Bantuan, rekonstruksi, dan respons negara",
            "variable": "aid_any / food_aid_any / pkh_any",
            "dataset": "SUSENAS KOR dan PODES",
            "years": "SUSENAS: terutama 2011, 2014, 2018, 2021, 2022, 2023; PODES: item bantuan/bencana muncul di beberapa wave",
            "question": "SUSENAS contoh terverifikasi: 2014 B7R1A 'Apakah rumah tangga pernah menerima/membeli beras miskin (raskin)'; 2018/2021 memuat contoh pengisian Raskin/Rastra/Bantuan Pangan; audit menemukan item bantuan pada PODES di domain bencana/bantuan.",
            "generated": "aid_any = max(food_aid_any, pkh_any, health_aid_any, education_aid_any). Di tingkat desa: aid_share_village = weighted mean(aid_any).",
            "expected_mmi_to_mechanism": "+",
            "expected_mechanism_to_conflict": "+/-",
            "interpretation": "Gempa dapat memicu bantuan. Bantuan menurunkan konflik jika meredam kebutuhan; tetapi dapat menaikkan konflik jika distribusi dianggap tidak adil.",
            "feasibility": "Feasible untuk SUSENAS; PODES dipakai sebagai konteks jika item bantuan bencana tersedia.",
            "panel": "Tidak fully comparable karena nama program berubah; gunakan kategori luas bantuan sosial.",
        },
        {
            "cluster": "C. Bantuan, rekonstruksi, dan respons negara",
            "variable": "mitigation_any / preparedness_any",
            "dataset": "PODES",
            "years": "2005/SE 2005, 2008, 2011, 2014, 2018, 2021, 2024, tergantung item mitigasi",
            "question": "Blok bencana/mitigasi. Contoh terverifikasi: 2006 'VB. Antisipasi dan Kejadian Bencana Alam'; 2014/2018/2024 Blok VI 'Bencana Alam dan Mitigasi Bencana Alam'; 2021 kab/kota R801 menyebut fasilitas/upaya antisipasi/mitigasi bencana alam.",
            "generated": "mitigation_any = 1 jika ada pelatihan kesiapsiagaan, peringatan dini, jalur evakuasi, perlengkapan keselamatan, atau sistem mitigasi lain yang terverifikasi per wave.",
            "expected_mmi_to_mechanism": "+/-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Mitigasi dapat muncul karena risiko historis atau respons pascagempa. Jika efektif, mitigasi menurunkan chaos dan konflik.",
            "feasibility": "Feasible sebagai mekanisme/kesiapan, tetapi hati-hati karena bisa pre-existing risk atau post-treatment response.",
            "panel": "Panel parsial; komponen mitigasi berubah antar wave.",
        },
        {
            "cluster": "D. Modal sosial dan koordinasi komunitas",
            "variable": "sc_gotong_any / sc_gotong_high",
            "dataset": "PODES",
            "years": "2003, 2005/SE 2005, 2011, 2014, 2018, 2021, 2024",
            "question": "2003: 'Kegiatan Kemasyarakatan: Arisan; Gotong royong; Pengumpulan zakat/infak/sedekah' dengan kode Ada/Tidak. 2005 R707: 'Penduduk desa mempunyai tradisi gotong royong kuat'. 2011 layout: 'kegiatan kerja bakti'. 2014 R807a-b: 'Kebiasaan gotong royong' dan 'Kegiatan gotong royong warga'. 2018 R809/2021-2024 R808a: 'Kebiasaan dan keterlibatan warga dalam kegiatan gotong royong ... seperti kerja bakti, siskamling, pesta rakyat'.",
            "generated": "Panel panjang: sc_gotong_any = 1 jika ada kebiasaan/kegiatan gotong royong. Panel pendek 2018+: sc_gotong_high = 1 jika sebagian besar warga terlibat.",
            "expected_mmi_to_mechanism": "+/-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Gempa bisa menaikkan solidaritas/gotong royong, sehingga konflik turun. Namun jika gotong royong melemah karena displacement, konflik dapat naik.",
            "feasibility": "Paling cocok untuk channel social capital dari PODES.",
            "panel": "Binary any bisa dipanelkan dengan caveat; intensitas hanya kuat untuk 2018-2024.",
        },
        {
            "cluster": "D. Modal sosial dan koordinasi komunitas",
            "variable": "sc_security_collective",
            "dataset": "PODES",
            "years": "2003, 2005/SE 2005, 2008",
            "question": "2003 R1707, 2005/2008 R1206: 'Upaya warga menjaga keamanan selama setahun terakhir', termasuk membangun pos keamanan lingkungan dan membentuk regu penjaga keamanan lingkungan.",
            "generated": "sc_security_collective = max(pos_keamanan, regu_penjaga_keamanan), dengan komponen = 1 jika Ya/Ada.",
            "expected_mmi_to_mechanism": "+/-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Keamanan swadaya dapat meningkat sebagai respons atas shock dan menekan konflik; tetapi bisa juga meningkat karena ancaman sosial sudah naik.",
            "feasibility": "Feasible untuk base awal, tetapi bukan panel penuh sampai 2024.",
            "panel": "Hanya panel pendek 2003-2008; untuk wave baru perlu proksi state/security lain seperti linmas/BPD/LMK jika terverifikasi.",
        },
        {
            "cluster": "E. Contact opportunity dan mobilitas",
            "variable": "contact_opportunity_index",
            "dataset": "PODES",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024; komponen spesifik tergantung crosswalk per wave",
            "question": "PDF TOC lama menekankan channel 'Contact Opportunity Falls'. Audit PODES menemukan kandidat jalan, pasar, internet, sinyal telepon/komunikasi, jarak/akses ke ibu kota, dan jumlah penduduk/kepadatan. Nomor pertanyaan harus dikunci dari layout per wave sebelum estimasi.",
            "generated": "contact_opportunity_index = mean(z(connectivity), z(population_density/contact_scale), z(market_access), z(road_passable), z(internet_or_mobile_access)); versi stress memakai tanda berlawanan untuk isolation/no_access.",
            "expected_mmi_to_mechanism": "-",
            "expected_mechanism_to_conflict": "+",
            "interpretation": "Jika gempa menurunkan mobilitas dan kesempatan berkumpul/bertemu, peluang eskalasi menjadi perkelahian massal bisa turun. Ini channel mekanis yang berbeda dari social capital: konflik turun karena kesempatan kontak turun, bukan karena kohesi naik.",
            "feasibility": "Feasible sebagai mekanisme sekunder PODES setelah raw variable konektivitas dikunci. Jangan dicampur dengan opportunity-cost ekonomi.",
            "panel": "Kemungkinan panel panjang dengan indeks kasar; komponen digital lebih pendek karena internet/mobile tidak tersedia penuh di wave awal.",
        },
        {
            "cluster": "E. Contact opportunity dan mobilitas",
            "variable": "connectivity_stress_index",
            "dataset": "PODES",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024; tergantung komponen jalan/transportasi/digital",
            "question": "Kandidat dari PDF lama: no internet, no mobile signal, no asphalt road, road access disruption, distance-to-capital. Audit PODES menunjukkan item jalan, pasar, listrik, internet/sinyal, dan transportasi perlu dikunci per wave.",
            "generated": "connectivity_stress_index = mean(z(no_asphalt_or_bad_road), z(no_internet), z(no_mobile_signal), z(distance_to_capital), -z(road_passable)). Nilai tinggi berarti akses lebih buruk.",
            "expected_mmi_to_mechanism": "+",
            "expected_mechanism_to_conflict": "-/+",
            "interpretation": "Akses buruk bisa menurunkan realisasi mass fighting melalui contact disruption, tetapi juga bisa menaikkan grievance dan menghambat bantuan. Karena tanda ambigu, gunakan sebagai channel competing forces, bukan bukti tunggal.",
            "feasibility": "Feasible setelah harmonisasi PODES; sangat berguna untuk menjelaskan efek negatif bila MMI menaikkan isolation dan konflik turun.",
            "panel": "Panel parsial/panjang tergantung komponen. Pisahkan index akses fisik dari index akses digital.",
        },
        {
            "cluster": "E. Kapasitas negara dan akses institusi",
            "variable": "state_capacity_index",
            "dataset": "PODES",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024",
            "question": "PODES memuat kelembagaan dan keamanan. Contoh terverifikasi: 2014 R302 'Badan Permusyawaratan Desa/Lembaga Musyawarah Kelurahan'; 2018 R302a-b BPD/LMK dan jumlah anggota; 2011 layout memuat jumlah anggota linmas.",
            "generated": "state_capacity_index = mean(BPD/LMK ada, jumlah linmas per penduduk, kantor/pelayanan desa, pos keamanan/polisi terdekat), hanya komponen yang terverifikasi per wave.",
            "expected_mmi_to_mechanism": "+/-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Gempa dapat melemahkan kapasitas lokal atau memicu respons institusional. Kapasitas lebih kuat seharusnya meredam konflik.",
            "feasibility": "Feasible sebagai indeks parsial; komponen harus transparan per wave.",
            "panel": "Panel penuh hanya jika dibuat indeks dengan common denominator yang hati-hati; komponen rinci tidak selalu comparable.",
        },
        {
            "cluster": "F. Akses ekonomi dan pasar",
            "variable": "market_access / road_quality",
            "dataset": "PODES",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024",
            "question": "Audit PODES menemukan item pasar, jalan, dan transportasi dalam domain infrastruktur dan layanan. Nomor pertanyaan spesifik perlu dikunci dari layout per wave sebelum final.",
            "generated": "road_quality = indikator permukaan jalan utama baik/aspal; road_passable = dapat dilalui sepanjang tahun; market_access = ada pasar atau jarak/waktu ke pasar lebih rendah.",
            "expected_mmi_to_mechanism": "-",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Kerusakan akses jalan/pasar menurunkan aktivitas ekonomi dan bantuan. Akses lebih baik menurunkan tekanan dan konflik.",
            "feasibility": "Feasible setelah raw variable per wave dikunci; jangan klaim final sebelum crosswalk.",
            "panel": "Kemungkinan panel dengan harmonisasi kasar; wording/kategori jalan harus dicek per wave.",
        },
        {
            "cluster": "G. Benchmark social capital langsung",
            "variable": "ifls_social_capital_benchmark",
            "dataset": "IFLS / Bai and Li (2021); benchmark literatur, bukan panel utama PODES",
            "years": "IFLS2 1997/98, IFLS3 2000, IFLS4 2007/08, IFLS5 2014/15 bila geocode/linkage tersedia",
            "question": "PDF TOC lama mencatat Bai and Li (2021) memakai IFLS untuk community meetings, volunteering, voting, dan arisan. Civelli et al. (2023) memakai Susenas 2012 social capital module untuk trust, community participation, social insurance, dan intergroup tolerance.",
            "generated": "Benchmark index = mean standardized components: community meetings, volunteering, voting, arisan, civic organization density. Jika IFLS geocode tersedia, regresikan komponen/indeks pada PGA/MMI sebagai supplementary analysis.",
            "expected_mmi_to_mechanism": "+",
            "expected_mechanism_to_conflict": "-",
            "interpretation": "Ini sumber paling dekat untuk social capital langsung. Ia membantu menjustifikasi bahwa gempa dapat menaikkan keterlibatan sosial, tetapi tidak menggantikan PODES/SUSENAS untuk panel desa-tahun utama.",
            "feasibility": "Gunakan sebagai benchmark/literature bridge kecuali linkage IFLS-geocode ke exposure gempa sudah dibangun.",
            "panel": "Tidak menjadi panel utama PODES; cocok untuk supplementary or validation analysis.",
        },
    ]


def write_csv(rows: list[dict[str, str]], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def placement_decision(variable: str) -> tuple[str, str]:
    """Return conservative causal placement and recommendation."""
    if variable in {
        "ln_pc_exp",
        "food_share",
        "employment_rate / working_share",
        "aid_any / food_aid_any / pkh_any",
        "sc_gotong_any / sc_gotong_high",
        "housing_quality_index",
        "basic_services_index",
    }:
        return (
            "Mekanisme utama",
            "Layak diuji sebagai outcome mekanisme: regresikan variabel ini pada MMI lagged. Jangan masukkan sebagai kontrol utama ketika mengestimasi total effect konflik.",
        )
    if variable in {"market_access / road_quality", "disaster_earthquake_reported"}:
        return (
            "Mekanisme sekunder / validasi dampak",
            "Masuk akal sebagai jalur disrupsi fisik, tetapi rawan measurement error dan perubahan definisi. Gunakan sebagai uji tambahan atau validasi dampak, bukan klaim mekanisme inti.",
        )
    if variable in {"contact_opportunity_index", "connectivity_stress_index"}:
        return (
            "Mekanisme sekunder yang relevan untuk efek negatif",
            "Ini menguji apakah gempa menurunkan kesempatan kontak/mobilitas yang memungkinkan perkelahian massal. Jangan tafsirkan sebagai social capital atau welfare.",
        )
    if variable in {"ifls_social_capital_benchmark"}:
        return (
            "Benchmark literatur / supplementary",
            "Sumber ini paling dekat dengan social capital langsung, tetapi bukan panel utama PODES-SUSENAS. Gunakan untuk menambatkan interpretasi pada Bai and Li dan Civelli et al.",
        )
    if variable in {"mitigation_any / preparedness_any"}:
        return (
            "Moderator atau respons, bukan mekanisme inti",
            "Jika diukur sebelum gempa, ini moderator kesiapsiagaan. Jika diukur setelah gempa, bisa menjadi respons institusional. Karena timing PODES tidak selalu jelas, jangan jadikan mekanisme utama.",
        )
    if variable in {"state_capacity_index"}:
        return (
            "Moderator/konteks",
            "Lebih tepat sebagai kapasitas awal yang memoderasi efek gempa atau sebagai kontrol baseline. Hanya menjadi mekanisme jika dapat dibuktikan berubah karena gempa.",
        )
    if variable in {"sc_security_collective"}:
        return (
            "Mekanisme parsial / social order",
            "Bisa diuji untuk 2003-2008 sebagai keamanan swadaya, tetapi tidak cukup untuk panel panjang. Jangan menggantikannya dengan BPD/linmas tanpa justifikasi konsep.",
        )
    return ("Perlu evaluasi", "Belum cukup kuat untuk ditempatkan sebagai mekanisme utama.")


def argument_and_citation(row: dict[str, str]) -> str:
    variable = row["variable"]
    if variable == "ln_pc_exp":
        return (
            "Ini adalah proxy langsung untuk resource constraint rumah tangga. Dalam kerangka opportunity cost, "
            "pendapatan/konsumsi yang lebih tinggi menaikkan biaya relatif untuk terlibat dalam kekerasan; "
            "Dube and Vargas (2013) memakai logika opportunity-cost dalam konflik, sementara Gignoux and Menendez (2016) "
            "menunjukkan gempa dapat memengaruhi welfare di Indonesia. Karena itu ln_pc_exp adalah mekanisme utama, bukan sekadar kontrol."
        )
    if variable == "food_share":
        return (
            "Food share adalah proxy tekanan kesejahteraan ala Engel: ketika rumah tangga makin miskin, porsi pengeluaran makanan cenderung naik. "
            "Jika MMI menaikkan food_share, interpretasinya bukan 'modal sosial' tetapi welfare stress. Jalur ke konflik positif bila tekanan konsumsi "
            "meningkatkan grievance atau menurunkan opportunity cost."
        )
    if variable == "employment_rate / working_share":
        return (
            "Ini mengukur margin pasar kerja. Kirchberger (2017) menunjukkan bencana dapat mengubah permintaan tenaga kerja melalui destruksi dan rekonstruksi. "
            "Jika MMI menaikkan working_share karena rekonstruksi, tanda terhadap konflik diprediksi negatif; jika MMI menurunkan kerja reguler, tanda bisa positif."
        )
    if variable == "aid_any / food_aid_any / pkh_any":
        return (
            "Bantuan adalah jalur relief dan sekaligus potensi grievance. De Juan et al. (2020) menunjukkan distribusi bantuan pascabencana dapat berkaitan "
            "dengan konflik. Karena SUSENAS mencatat penerimaan bantuan rumah tangga, variabel ini layak sebagai outcome mekanisme; namun arah efek ke konflik "
            "ambiguous: relief menurunkan konflik, distribusi yang dipersepsikan tidak adil dapat menaikkannya."
        )
    if variable == "sc_gotong_any / sc_gotong_high":
        return (
            "Ini adalah proxy paling dekat untuk social cohesion di PODES. Civelli et al. (2023) mengukur social capital Indonesia melalui beberapa dimensi: "
            "trust in neighbours, community participation, social insurance, dan intergroup tolerance. PODES tidak punya trust/tolerance sebaik Susenas 2012, "
            "tetapi gotong royong menangkap community participation dan mutual assistance. Karena itu gunakan sebagai indeks parsial social cohesion, bukan social capital penuh."
        )
    if variable == "sc_security_collective":
        return (
            "Upaya warga menjaga keamanan menangkap kapasitas koordinasi lokal dan social order, bukan trust murni. Ia dekat dengan community collective action "
            "tetapi juga bisa reaktif terhadap ancaman. Maka posisinya parsial: cocok sebagai mekanisme social order pada 2003-2008, bukan indeks social capital umum."
        )
    if variable == "contact_opportunity_index":
        return (
            "PDF TOC lama benar menempatkan 'contact opportunity falls' sebagai jalur tersendiri. Untuk outcome perkelahian massal, kontak fisik, mobilitas, pasar, jalan, dan keramaian adalah prasyarat eskalasi. "
            "Jika MMI menurunkan contact opportunity, konflik dapat turun meskipun latent tension naik. Ini sangat relevan untuk menjelaskan reduced-form negatif."
        )
    if variable == "connectivity_stress_index":
        return (
            "Connectivity stress adalah versi negatif dari akses. Ia bukan opportunity cost dalam arti Becker/Dube-Vargas, melainkan friksi mobilitas dan akses bantuan. "
            "Tanda ke konflik ambiguous: isolasi dapat menurunkan kontak konfrontatif, tetapi juga dapat menaikkan keluhan dan memperlambat bantuan."
        )
    if variable == "ifls_social_capital_benchmark":
        return (
            "Bai and Li (2021) menjadi benchmark karena memakai data Indonesia dan PGA untuk menunjukkan peningkatan pertemuan komunitas, volunteering, voting, dan arisan. "
            "Civelli et al. (2023) membantu struktur multidimensi social capital. Gunakan IFLS untuk validasi konsep, bukan untuk mengganti panel PODES."
        )
    if variable == "housing_quality_index":
        return (
            "Kualitas rumah menangkap destruction/recovery channel. Gempa menurunkan kualitas tempat tinggal atau memicu perbaikan. Gignoux and Menendez (2016) "
            "menekankan konsekuensi welfare jangka panjang gempa di Indonesia; indeks ini menjadi proxy kondisi material yang menjembatani shock fisik ke tekanan sosial."
        )
    if variable == "basic_services_index":
        return (
            "Akses listrik, air, sanitasi, kesehatan, dan pendidikan mengukur public-service disruption. Jika layanan memburuk, biaya pemulihan dan grievance naik. "
            "Jika layanan membaik melalui rekonstruksi, konflik bisa turun. Ini mekanisme substantif, tetapi komponen PODES/SUSENAS harus dipisah agar tidak mencampur level rumah tangga dan fasilitas desa tanpa aturan agregasi."
        )
    if variable == "disaster_earthquake_reported":
        return (
            "Variabel ini bukan treatment karena treatment utama harus MMI/PGA berbasis geofisika. Namun ia berguna sebagai manipulation/first-stage style check: "
            "desa dengan MMI lebih tinggi seharusnya lebih mungkin melaporkan bencana/kerusakan. Karena self-reported, gunakan sebagai validasi dampak, bukan mekanisme inti."
        )
    if variable == "market_access / road_quality":
        return (
            "Jalan/pasar adalah jalur akses ekonomi. Ia masuk setelah shock jika gempa merusak konektivitas, lalu memengaruhi kesempatan kerja, harga, bantuan, dan mobilitas. "
            "Namun jika hanya mengukur akses baseline, posisinya moderator/kontrol. Karena PODES sering menanyakan kondisi akses desa, timing harus dikunci sebelum disebut mekanisme."
        )
    if variable == "mitigation_any / preparedness_any":
        return (
            "Mitigasi lebih tepat sebagai preparedness atau response. Jika diukur sebelum gempa, ia moderator yang menahan dampak shock. Jika diukur setelah gempa, ia outcome respons. "
            "Karena PODES memakai recall period berbeda dan beberapa item bisa mencerminkan risiko historis, jangan jadikan jalur utama tanpa timing yang jelas."
        )
    if variable == "state_capacity_index":
        return (
            "Kapasitas negara lokal dapat meredam konflik, tetapi sebagai variabel baseline ia bukan transmisi. Ia moderator: desa dengan BPD/LMK/linmas/layanan lebih kuat mungkin "
            "lebih mampu mengelola bantuan dan ketegangan. Ia baru menjadi mekanisme jika perubahan kapasitas setelah gempa dapat diukur secara eksplisit."
        )
    return "Argumen belum cukup kuat; perlu audit lanjutan."


def construction_guidance(row: dict[str, str]) -> str:
    variable = row["variable"]
    if variable == "sc_gotong_any / sc_gotong_high":
        return (
            "Adaptasi Civelli et al. (2023): buat indeks social cohesion per wave dengan komponen yang tersedia. "
            "Core PODES: gotong royong any/high. Tambahan jika terverifikasi: arisan/ZIS sebagai mutual insurance, keamanan swadaya sebagai collective action, "
            "kegiatan sosial/keagamaan sebagai participation. Standardisasi tiap komponen dalam wave: z_j=(x_j-mean_j)/sd_j; indeks = rata-rata z_j. "
            "Untuk panel panjang, gunakan common-components index; untuk 2018-2024, gunakan richer index dengan sc_gotong_high."
        )
    if variable in {"ln_pc_exp", "food_share", "employment_rate / working_share"}:
        return (
            "Ikuti prinsip indeks terstandardisasi bila menggabungkan beberapa komponen welfare/labor: arahkan semua komponen agar nilai tinggi berarti opportunity cost lebih tinggi, "
            "standardisasi per wave, lalu rata-rata. Contoh opportunity_cost_index = mean(z(ln_pc_exp), -z(food_share), z(working_share), z(wage_income_pc))."
        )
    if variable in {"contact_opportunity_index", "connectivity_stress_index"}:
        return (
            "Pisahkan dua indeks: physical_access_index untuk jalan/pasar/jarak, dan digital_access_index untuk internet/mobile signal. "
            "Untuk contact_opportunity, nilai tinggi berarti peluang kontak lebih tinggi; untuk connectivity_stress, nilai tinggi berarti isolasi lebih tinggi. Jangan mencampur keduanya dalam satu arah tanpa recoding."
        )
    if variable == "ifls_social_capital_benchmark":
        return (
            "Ikuti prinsip Civelli/Bai-Li: kelompokkan komponen menjadi participation, mutual assistance/arisan, political participation, dan organization density. "
            "Standardisasi komponen, lalu rata-rata. Laporkan sebagai supplementary benchmark karena coverage IFLS tidak sama dengan PODES."
        )
    if variable == "basic_services_index":
        return (
            "Buat komponen biner yang comparable: electricity_access, safe_water_access, sanitation_access, health_access, education_access. "
            "Standardisasi per wave atau gunakan share/mean komponen biner. Pisahkan indeks rumah tangga SUSENAS dari indeks fasilitas desa PODES, lalu bandingkan sebagai robustness."
        )
    if variable == "aid_any / food_aid_any / pkh_any":
        return (
            "Jangan gabung semua program sebagai satu indeks rinci lintas tahun. Gunakan family-level indicators: food_aid_any, cash_transfer_any, health_education_aid_any, aid_any. "
            "Di level desa: weighted mean rumah tangga penerima. Untuk mechanism sign, lihat apakah MMI menaikkan coverage bantuan."
        )
    if variable == "housing_quality_index":
        return (
            "Recode material atap/dinding/lantai ke durable=1, non-durable=0; tambahkan listrik, air, sanitasi bila ingin housing-services index. "
            "Jangan interpretasikan sebagai kerusakan gempa langsung kecuali timing mendukung; ini lebih aman sebagai living-condition recovery/stress proxy."
        )
    return (
        "Gunakan indeks hanya jika komponen mengukur konsep yang sama dan arah interpretasinya sama. Jika tidak, laporkan komponen terpisah."
    )


def evaluated_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    out = []
    for row in rows:
        row = dict(row)
        placement, recommendation = placement_decision(row["variable"])
        row["causal_placement"] = placement
        row["recommendation"] = recommendation
        row["argument_citation"] = argument_and_citation(row)
        row["construction_guidance"] = construction_guidance(row)
        out.append(row)
    return out


def longtable(rows: list[dict[str, str]]) -> str:
    cols = [
        ("Penempatan", r">{\RaggedRight\arraybackslash}p{0.085\linewidth}"),
        ("Variabel", r">{\RaggedRight\arraybackslash}p{0.095\linewidth}"),
        ("Data dan pertanyaan", r">{\RaggedRight\arraybackslash}p{0.19\linewidth}"),
        ("Generate/proxy", r">{\RaggedRight\arraybackslash}p{0.14\linewidth}"),
        ("Argumen dan citasi", r">{\RaggedRight\arraybackslash}p{0.24\linewidth}"),
        ("Evaluasi", r">{\RaggedRight\arraybackslash}p{0.16\linewidth}"),
    ]
    header = " & ".join(tex_escape(c[0]) for c in cols) + r" \\"
    body = []
    for r in rows:
        direction = f"MMI -> M: {r['expected_mmi_to_mechanism']}; M -> konflik: {r['expected_mechanism_to_conflict']}."
        data_question = f"{r['dataset']}; {r['years']}. Pertanyaan: {r['question']}"
        evaluation = f"{r['recommendation']} {r['feasibility']} {r['panel']}"
        vals = [
            r["causal_placement"],
            r["variable"],
            data_question,
            f"{r['generated']} {r['construction_guidance']} Arah: {direction}",
            r["argument_citation"],
            evaluation,
        ]
        body.append(" & ".join(tex_escape(v) for v in vals) + r" \\")
    return rf"""
\begin{{landscape}}
\tiny
\setlength{{\tabcolsep}}{{2.5pt}}
\renewcommand{{\arraystretch}}{{1.08}}
\begin{{longtable}}{{@{{}}{''.join(c[1] for c in cols)}@{{}}}}
\caption{{Katalog mekanisme yang dapat diuji dari PODES dan SUSENAS}}\label{{tab:mechanism-catalog}}\\
\toprule
{header}
\midrule
\endfirsthead
\caption[]{{Katalog mekanisme yang dapat diuji dari PODES dan SUSENAS (lanjutan)}}\\
\toprule
{header}
\midrule
\endhead
\midrule
\multicolumn{{6}}{{r}}{{Bersambung ke halaman berikutnya}}\\
\endfoot
\bottomrule
\endlastfoot
{chr(10).join(body)}
\end{{longtable}}
\normalsize
\end{{landscape}}
"""


def tex_document(rows: list[dict[str, str]]) -> str:
    template = r"""
\documentclass[11pt,a4paper]{{article}}
\usepackage[margin=0.75in]{{geometry}}
\usepackage{{pdflscape}}
\usepackage{{booktabs}}
\usepackage{{longtable}}
\usepackage{{array}}
\usepackage{{ragged2e}}
\usepackage{{xcolor}}
\usepackage{{tikz}}
\usepackage{{amsmath,amssymb}}
\usepackage{{hyperref}}
\usetikzlibrary{{arrows.meta,positioning,calc,fit,backgrounds,shapes.geometric}}
\hypersetup{{colorlinks=true,linkcolor=blue!45!black,urlcolor=blue!45!black}}
\definecolor{{navy}}{{HTML}}{{14365D}}
\definecolor{{teal}}{{HTML}}{{0B7285}}
\definecolor{{green}}{{HTML}}{{2B8A3E}}
\definecolor{{orange}}{{HTML}}{{E67700}}
\definecolor{{red}}{{HTML}}{{C92A2A}}
\definecolor{{graybox}}{{HTML}}{{F5F7FA}}
\newcommand{{\tight}}{{\setlength{{\parskip}}{{2pt}}\setlength{{\parindent}}{{0pt}}}}
\begin{{document}}
\tight
\begin{{center}}
{{\Large\bfseries Theory of Change: Efek Gempa terhadap Konflik Komunal}}\\[3pt]
{{\large Paper 1 - PODES dan SUSENAS sebagai sumber mekanisme empiris}}\\[2pt]
{{\small Dibuat dari audit kuesioner/layout PODES dan SUSENAS. Jika raw variable belum dikunci, tabel menandainya secara eksplisit.}}
\end{{center}}

\section*{{Pesan Utama}}
Penelitian ini menguji apakah paparan guncangan gempa, diukur dengan intensitas MMI lagged pada level desa, memengaruhi probabilitas konflik komunal yang diukur dari PODES. Efek total gempa terhadap konflik dapat bernilai positif atau negatif. Tanda negatif konsisten dengan mekanisme solidaritas, bantuan, rekonstruksi, dan peningkatan koordinasi komunitas setelah bencana. Tanda positif konsisten dengan mekanisme kerusakan aset, penurunan kesejahteraan, gangguan pekerjaan, melemahnya layanan publik, atau ketegangan distribusi bantuan.

Evaluasi ulang dilakukan dengan aturan ketat: sebuah variabel hanya ditempatkan sebagai \emph{mechanism variable} jika secara konseptual berada setelah paparan gempa dan dapat berubah sebagai akibat gempa. Variabel yang mencerminkan kondisi awal desa, seperti kapasitas negara awal, baseline modal sosial, remoteness, KRB/hazard zone, dan kepadatan penduduk, ditempatkan sebagai moderator/konteks atau kontrol baseline, bukan transmisi utama.

Secara empiris, mekanisme harus diuji sebagai outcome antara:
\[
M^k_{{v,t}} = \theta_k E_{{v,t-\ell}} + \mu_v + \lambda_t + X'_{{v,t-\ell}}\delta_k + u^k_{{v,t}},
\]
di mana \(M^k_{{v,t}}\) adalah mekanisme ke-\(k\), \(E_{{v,t-\ell}}\) adalah MMI atau indikator MMI \(\geq VI\) yang dilag, \(\mu_v\) adalah fixed effect desa, dan \(\lambda_t\) adalah fixed effect tahun/wave. Hubungan dengan konflik dibaca sebagai bukti mekanisme, bukan sebagai mediasi kausal penuh, kecuali desain dan timing datanya mendukung.

\section*{{Diagram Theory of Change}}
\begin{{landscape}}
\begin{{figure}}[p]
\centering
\resizebox{{1.35\textwidth}}{{!}}{{%
\begin{{tikzpicture}}[
  font=\sffamily,
  node distance=8mm and 10mm,
  box/.style={{draw=navy!70, rounded corners=3pt, fill=white, line width=0.8pt, align=center, inner sep=5pt, minimum width=35mm, minimum height=14mm}},
  input/.style={{box, fill=navy!8, draw=navy, minimum width=42mm}},
  mech/.style={{box, fill=graybox, draw=teal!80!black, minimum width=55mm}},
  outcome/.style={{box, fill=red!7, draw=red!80!black, minimum width=44mm}},
  data/.style={{font=\scriptsize\sffamily, align=center, text=black!75}},
  arr/.style={{-{{Latex[length=3mm,width=2mm]}}, line width=0.9pt, draw=navy!80}},
  darr/.style={{-{{Latex[length=2.4mm,width=1.8mm]}}, line width=0.75pt, draw=black!55, dashed}},
  sign/.style={{font=\scriptsize\sffamily, fill=white, inner sep=1.5pt, text=black!75}}
]
\node[input] (eq) {{\shortstack{{\textbf{{Earthquake exposure}}\\MMI mean/max, \(D(MMI\geq VI)\)\\\scriptsize USGS ShakeMap, desa-year\\\scriptsize lag \(t-1,t-2,t-3\)}}};

\node[mech, right=19mm of eq, yshift=40mm] (damage) {{\shortstack{{\textbf{{A. Disrupsi fisik \& layanan}}\\rumah, listrik, air, sanitasi,\\jalan/pasar, sekolah/puskesmas}}};
\node[mech, right=19mm of eq, yshift=20mm] (opp) {{\shortstack{{\textbf{{B. Opportunity cost}}\\konsumsi per kapita, food share,\\bekerja, upah/pendapatan}}};
\node[mech, right=19mm of eq, yshift=0mm] (aid) {{\shortstack{{\textbf{{C. Relief \& rekonstruksi}}\\bantuan pangan/PKH/KIS/KIP,\\pemulihan konsumsi/kerja}}};
\node[mech, right=19mm of eq, yshift=-20mm] (sc) {{\shortstack{{\textbf{{D. Social cohesion}}\\gotong royong, koordinasi warga,\\keamanan swadaya parsial}}};
\node[mech, right=19mm of eq, yshift=-40mm] (contact) {{\shortstack{{\textbf{{E. Contact opportunity}}\\mobilitas, jalan/pasar, keramaian,\\internet/sinyal sebagai akses}}};

\node[outcome, right=22mm of aid, yshift=0mm] (conflict) {{\shortstack{{\textbf{{Conflict outcome}}\\perkelahian massal\\antar warga/desa/suku\\\scriptsize PODES 2003-2024}}};

\node[box, fill=orange!8, draw=orange!90!black, below=21mm of conflict, minimum width=55mm] (moderator) {{\shortstack{{\textbf{{Moderator / konteks}}\\state capacity awal, baseline social capital,\\remoteness, KRB, population density}}};

\draw[arr] (eq.east) -- (damage.west);
\draw[arr] (eq.east) -- (opp.west);
\draw[arr] (eq.east) -- (aid.west);
\draw[arr] (eq.east) -- (sc.west);
\draw[arr] (eq.east) -- (contact.west);

\draw[arr] (damage.east) -- ([yshift=14mm]conflict.west);
\draw[arr] (opp.east) -- ([yshift=7mm]conflict.west);
\draw[arr] (aid.east) -- (conflict.west);
\draw[arr] (sc.east) -- ([yshift=-7mm]conflict.west);
\draw[arr] (contact.east) -- ([yshift=-14mm]conflict.west);

\draw[darr] (moderator.north) -- (conflict.south);
\node[box, fill=white, draw=black!25, align=left, font=\scriptsize\sffamily, below=7mm of contact, minimum width=126mm, inner sep=4pt] (legend) {{\textbf{{Ekspektasi arah:}} A konflik \(+\) jika disrupsi dominan. B konflik \(-\) jika pendapatan/kerja naik, tetapi \(+\) jika welfare jatuh.\\ C konflik \(-\) jika relief efektif, \(+\) jika grievance distribusi. D konflik \(-\) jika koordinasi naik. E konflik \(-\) jika kesempatan kontak/mobilitas turun.}};

\begin{{scope}}[on background layer]
\node[draw=teal!25, fill=teal!3, rounded corners=5pt, fit=(damage)(opp)(aid)(sc)(contact), inner sep=7pt, label={{[font=\bfseries\sffamily\small, text=teal!60!black]above:Mekanisme yang diuji sebagai outcome \(M^k_{{v,t}}\)}}] {{}};
\end{{scope}}
\end{{tikzpicture}}%
}
\caption{{Theory of Change efek gempa terhadap konflik. Diagram menekankan bahwa tanda total effect tidak harus positif: gempa dapat menaikkan konflik melalui kerusakan dan tekanan ekonomi, tetapi juga dapat menurunkan konflik melalui solidaritas, bantuan, rekonstruksi, dan koordinasi komunitas.}}
\end{{figure}}
\end{{landscape}}

\section*{{Variabel Utama dan Persamaan Empiris}}
Outcome konflik utama:
\[
Y_{{v,t}} = \mathbb{{1}}\{\text{{perkelahian massal antar warga/desa/suku di desa }}v\text{{ pada wave }}t\}.
\]
Spesifikasi total effect:
\[
Y_{{v,t}} = \beta E_{{v,t-\ell}} + \mu_v + \lambda_t + X'_{{v,t-\ell}}\gamma + \varepsilon_{{v,t}}.
\]
Spesifikasi mekanisme:
\[
M^k_{{v,t}} = \theta_k E_{{v,t-\ell}} + \mu_v + \lambda_t + X'_{{v,t-\ell}}\delta_k + u^k_{{v,t}}.
\]
Jika \(\beta<0\), mekanisme yang paling konsisten adalah: \(E\) menaikkan bantuan/rekonstruksi atau modal sosial, \(E\) menaikkan kesempatan kerja rekonstruksi/konsumsi sehingga opportunity cost konflik naik, atau \(E\) menurunkan kesempatan kontak/mobilitas sehingga peluang perkelahian massal turun. Channel terakhir penting karena ia menjelaskan konflik turun tanpa harus mengklaim bahwa latent tension juga turun.

\section*{{Aturan Penggunaan Jika Pertanyaan Berbeda antar Tahun}}
\begin{{enumerate}}
\item Jika wording berbeda tetapi konsep inti sama, gunakan variabel yang lebih kasar. Contoh: gotong royong 2003/2005/2014/2018+ lebih aman sebagai \(sc\_gotong\_any\), bukan intensitas.
\item Jika recall period berbeda, buat versi harmonisasi dan versi robustness. Contoh: bekerja 3 bulan terakhir versus seminggu terakhir tidak boleh dicampur tanpa dummy wave dan robustness.
\item Jika kategori program berubah, gunakan kategori luas. Contoh: Raskin/Rastra/Bantuan Pangan/PKH/KKS/KIP/KIS dibuat \(aid\_any\) atau subkategori bantuan pangan/kesehatan/pendidikan.
\item Jika item hanya ada pada sebagian wave, gunakan sebagai mekanisme parsial, bukan balanced panel. Contoh: \(sc\_security\_collective\) kuat untuk 2003-2008, tetapi tidak boleh dipaksa sampai 2024.
\item Jangan menggunakan variabel pascagempa sebagai kontrol utama dalam total effect karena berisiko menjadi bad control. Gunakan sebagai outcome mekanisme.
\end{{enumerate}}

\section*{{Adaptasi Civelli et al. (2023) untuk Konstruksi Indeks}}
Civelli et al. (2023) mengukur social capital Indonesia dengan beberapa dimensi, bukan satu item tunggal: \emph{trust in neighbours}, \emph{community participation}, \emph{social insurance}, dan \emph{intergroup tolerance}. Mereka menggunakan Susenas 2012 social capital module; pertanyaan yang mereka laporkan mencakup kepercayaan kepada tetangga untuk menjaga rumah/anak, partisipasi kegiatan komunitas dan keagamaan, kesediaan membantu tetangga, kemudahan memperoleh bantuan tetangga, serta penerimaan terhadap aktivitas agama/etnis lain.

Untuk Paper 1, prinsip Civelli et al. dapat diadopsi sebagai \textbf{{metode konstruksi indeks}}, tetapi tidak semua dimensinya tersedia dalam PODES/SUSENAS lintas tahun. Karena itu:
\begin{{enumerate}}
\item \textbf{{Jangan klaim PODES gotong royong sebagai social capital penuh.}} PODES terutama menangkap \emph{community participation} dan sebagian \emph{mutual assistance}; bukan trust/tolerance.
\item \textbf{{Buat indeks parsial per konsep.}} Untuk social cohesion: gotong royong, arisan/ZIS jika terverifikasi, kegiatan sosial/keagamaan, dan keamanan swadaya sebagai collective action parsial. Untuk opportunity cost: konsumsi, food share, working share, upah/pendapatan. Untuk layanan dasar: listrik, air, sanitasi, akses kesehatan, akses pendidikan.
\item \textbf{{Samakan arah interpretasi.}} Semua komponen harus dikodekan sehingga nilai tinggi berarti lebih banyak modal sosial, lebih tinggi opportunity cost, atau lebih baik layanan.
\item \textbf{{Standardisasi per wave.}} Untuk komponen \(x^j_{{v,t}}\), hitung
\[
z^j_{{v,t}}=\frac{{x^j_{{v,t}}-\bar x^j_t}}{{s^j_t}},
\qquad
Index^k_{{v,t}}=\frac{1}{J_k}\sum_{{j=1}}^{{J_k}} z^j_{{v,t}}.
\]
Standardisasi per wave mengurangi masalah perubahan skala/kode antar tahun, tetapi tidak menyelesaikan perubahan konsep. Jika konsep berubah, buat indeks pendek untuk periode yang comparable.
\item \textbf{{Laporkan dua versi.}} Versi \emph{common-components index} untuk panel panjang, dan versi \emph{rich-components index} untuk periode pendek seperti PODES 2018-2024.
\end{{enumerate}}

Formula ini juga bisa dipakai untuk variabel non-social-capital. Contoh:
\[
OpportunityCost_{{v,t}}=\frac{1}{4}\{z(\ln pc\_exp)_{{v,t}}-z(food\_share)_{{v,t}}+z(working\_share)_{{v,t}}+z(wage\_income\_pc)_{{v,t}}\}.
\]
Nilai tinggi berarti biaya peluang konflik lebih tinggi. Jika \(MMI\) menaikkan indeks ini, tanda negatif pada konflik menjadi lebih masuk akal.

\[
BasicServices_{{v,t}}=\frac{1}{J}\sum_j z(service^j_{{v,t}}),
\quad service^j \in \{\text{{listrik, air layak, sanitasi, kesehatan, pendidikan}}\}.
\]
Nilai tinggi berarti disrupsi layanan lebih rendah atau pemulihan lebih baik.

%%LONGTABLE%%

\section*{{Prioritas Variabel Mekanisme untuk Paper 1}}
\textbf{{Prioritas 1 - mekanisme utama paling feasible:}} \(ln\_pc\_exp\), \(food\_share\), \(working\_share\), \(aid\_any\), \(housing\_quality\_index\), \(basic\_services\_index\), dan \(sc\_gotong\_any/sc\_gotong\_high\). Ini adalah outcome antara yang dapat diregresikan langsung pada MMI lagged.

\textbf{{Prioritas 2 - mekanisme sekunder atau validasi dampak:}} \(contact\_opportunity\_index\), \(connectivity\_stress\_index\), \(market\_access/road\_quality\), \(disaster\_earthquake\_reported\), dan fasilitas desa PODES. Ini berguna untuk menunjukkan disrupsi fisik dan turunnya kesempatan kontak, tetapi raw variable dan perubahan wording harus dikunci.

\textbf{{Bukan mekanisme utama:}} \(state\_capacity\_index\), baseline social capital, remoteness, KRB/hazard zone, dan population density. Variabel ini lebih tepat sebagai moderator, konteks, heterogeneity variable, atau baseline control. Ia baru menjadi mekanisme jika dapat ditunjukkan berubah karena gempa.

\textbf{{Gunakan sebagai narasi/literatur atau robustness parsial:}} distribusi bantuan yang tidak adil, trauma/psikologis, trust interpersonal, religious coping, dan displacement individual jika tidak tersedia konsisten dalam PODES/SUSENAS.

\section*{{Interpretasi Tanda}}
\begin{{itemize}}
\item \(MMI \rightarrow konflik >0\): konsisten dengan kerusakan aset, shock pendapatan, gangguan layanan, dan grievance distribusi bantuan.
\item \(MMI \rightarrow konflik <0\): konsisten dengan solidaritas sosial, gotong royong, bantuan/rekonstruksi, peningkatan kerja rekonstruksi, dan koordinasi lokal yang lebih kuat.
\item Karena hasil utama Bapak menunjukkan tanda negatif, uji mekanisme yang paling penting adalah: apakah \(MMI\) menaikkan \(sc\_gotong\_any/sc\_gotong\_high\), \(aid\_any\), \(working\_share\), atau konsumsi; dan apakah \(MMI\) menurunkan \(contact\_opportunity\_index\) atau menaikkan \(connectivity\_stress\_index\). Mekanisme terakhir menjelaskan turunnya konflik melalui berkurangnya peluang konfrontasi massal.
\end{{itemize}}

\section*{{Rujukan Teoretis yang Mendukung Mekanisme}}
Opportunity cost mengikuti Becker (1968) dan Dube and Vargas (2013): ketika pendapatan atau kesempatan kerja naik, biaya ikut konflik naik. Jalur pasar kerja dan rekonstruksi mengikuti Kirchberger (2017) dan Gignoux and Menendez (2016): bencana dapat merusak aset tetapi juga memicu rekonstruksi dan pemulihan ekonomi. Jalur modal sosial mengikuti Bai and Li (2021): bencana dapat meningkatkan keterlibatan sosial. Jalur bantuan dan grievance mengikuti De Juan et al. (2020): bantuan pascabencana dapat menurunkan kebutuhan tetapi juga memicu konflik jika distribusinya dipersepsikan tidak adil.

\section*{{Catatan Audit}}
Dokumen ini menggunakan hasil audit kuesioner/layout PODES dan SUSENAS yang sudah dibuat di folder output. Pertanyaan yang telah terlihat dalam teks kuesioner disebutkan langsung. Jika nama raw variable atau kategori nilai belum dikunci dari microdata/layout, dokumen menandai kebutuhan tersebut dan tidak memaksakan status final.

\end{{document}}
"""
    template = template.replace("{{", "{").replace("}}", "}")
    return template.replace("%%LONGTABLE%%", longtable(rows))


def main() -> None:
    DRAFTS.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    rows = evaluated_rows(mechanism_rows())
    csv_path = TABLES / "toc_mechanism_variables_podes_susenas_id.csv"
    tex_path = DRAFTS / "toc_mechanism_earthquake_conflict_podes_susenas_id.tex"
    pdf_path = DRAFTS / "toc_mechanism_earthquake_conflict_podes_susenas_id.pdf"
    write_csv(rows, csv_path)
    tex_path.write_text(tex_document(rows), encoding="utf-8")
    for _ in range(2):
        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
            cwd=DRAFTS,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
    print(f"PDF: {pdf_path}")
    print(f"TeX: {tex_path}")
    print(f"CSV: {csv_path}")


if __name__ == "__main__":
    main()
