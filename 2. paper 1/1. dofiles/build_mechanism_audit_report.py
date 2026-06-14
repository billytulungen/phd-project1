#!/usr/bin/env python3
"""
Build a concise audit report for Paper 1 mechanism variables.

Inputs are the MarkItDown questionnaire/literature audit artifacts already
generated in `5. output/drafts`. The output is an audited mechanism table and
a LaTeX/PDF report that separates empirically testable mechanisms from
literature-only channels.
"""

from __future__ import annotations

import csv
import subprocess
import textwrap
from pathlib import Path


ROOT = Path("/Users/billytulungen/PhD Project")
OUT_DRAFTS = ROOT / "2. paper 1/5. output/drafts"
OUT_TABLES = ROOT / "2. paper 1/5. output/tables"
AUDIT_DIR = OUT_DRAFTS / "questionnaire_audit_markitdown"
OUT_TABLES.mkdir(parents=True, exist_ok=True)

CSV_OUT = OUT_TABLES / "toc_mechanism_variables_audit_status.csv"
TEX_OUT = OUT_DRAFTS / "toc_mechanism_audit_report.tex"
PDF_OUT = OUT_DRAFTS / "toc_mechanism_audit_report.pdf"


VARIABLES = [
    {
        "cluster": "Treatment",
        "variable": "mmi_mean, D_mmi6, pga, pgv",
        "dataset": "USGS ShakeMap / ground-motion raster",
        "years": "event-year, aggregated to PODES/SUSENAS years",
        "question_or_source": "Bukan kuesioner. Exposure dibangun dari raster ground motion: MMI/PGA/PGV per event, mean within desa, then annual max.",
        "raw_variables": "mmi_mean, pga_mean, pgv_mean; D_mmi6 = 1[mmi_mean >= VI]",
        "generated_variable": "Lagged exposure: L1_mmi_mean, L1_D_mmi6, optional L1_pga_mean/L1_pgv_mean robustness.",
        "toc_position": "Treatment / intervention shock",
        "empirical_status": "Primary treatment; geophysical, not self-reported.",
        "panel_feasible": "Ya, desa-year jika exposure sudah di-spatial join ke desa.",
        "sign": "MMI/PGA/PGV -> mechanism: tergantung channel; direct reduced-form ke konflik bisa positif atau negatif.",
        "literature": "Worden et al. (2012) menunjukkan bahwa MMI berhubungan sistematis dengan parameter ground motion seperti PGA/PGV, sehingga MMI dapat dibaca sebagai ukuran intensitas guncangan yang lebih dekat dengan kerusakan yang dirasakan penduduk. Bai and Li (2021) memakai ukuran intensitas seismik/PGA-style untuk mengidentifikasi dampak sosial gempa. Dalam applied disaster literature, intensitas guncangan diperlakukan plausibly exogenous setelah mengontrol fixed effects lokasi, waktu, dan geografi karena variasi utamanya datang dari lokasi episenter, magnitudo, kedalaman, dan propagasi gelombang, bukan pilihan sosial desa.",
        "audit_note": "Gunakan MMI sebagai main karena dekat dengan kerusakan yang dirasakan; PGA/PGV sebagai robustness/sensitivity, bukan pengganti wajib.",
    },
    {
        "cluster": "Outcome",
        "variable": "conflict_any / mass_fight_any",
        "dataset": "PODES",
        "years": "2003, 2005/SE2005, 2008, 2011, 2014, 2018, 2021, 2024",
        "question_or_source": "PODES 2003 R1703 menanyakan konflik desa setahun terakhir; PODES 2005/2008 R1202/R1201 dan PODES 2018/2021/2024 R1301A menanyakan perkelahian massal setahun terakhir.",
        "raw_variables": "Verified examples: R1703, R1202/R1201, R1301A, R1301B*K2.",
        "generated_variable": "conflict_any = 1 jika konflik/perkelahian massal terjadi; conflict_count = sum jenis/jumlah kejadian jika tersedia.",
        "toc_position": "Final outcome",
        "empirical_status": "Feasible sebagai outcome utama; definisi 2003 lebih luas (konflik), 2005+ lebih dekat perkelahian massal.",
        "panel_feasible": "Ya, tetapi harmonisasi harus menandai perubahan wording 2003 vs 2005+.",
        "sign": "Reduced-form hasil riset saat ini negatif: gempa menurunkan konflik, sehingga channel pacifying perlu diuji eksplisit.",
        "literature": "De Juan et al. (2020) penting karena menunjukkan bahwa bencana alam tidak selalu menaikkan konflik; gempa Nepal justru dapat menurunkan social conflict ketika ancaman bersama memperkuat cooperation, tetapi efek damai itu melemah ketika distribusi bantuan memicu ketegangan. Murillo et al. (2024) menekankan bahwa crime/conflict setelah gempa memiliki channel berlawanan: disrupsi dan scarcity dapat menaikkan kekerasan, sementara cooperation, guardianship, dan perubahan opportunity cost dapat menurunkannya. Karena itu outcome PODES harus dibaca sebagai reduced-form dari beberapa channel, bukan bukti satu mekanisme tunggal.",
        "audit_note": "Jangan gunakan sebagai mediator. Ini outcome utama; mekanisme diuji dengan mengganti y menjadi variabel mekanisme.",
    },
    {
        "cluster": "Physical disruption",
        "variable": "disaster_earthquake_reported",
        "dataset": "PODES",
        "years": "2003, 2005/SE2005, 2008, 2011, 2014, 2018, 2021, 2024",
        "question_or_source": "Blok bencana alam. PODES 2003 R514/R515 memuat gempa; PODES 2005/2008 R512-R513 memuat rawan/kejadian bencana termasuk gempa; PODES 2024 R601 memuat kejadian/bencana alam.",
        "raw_variables": "Examples: R514/R515, R512/R513, R601*.",
        "generated_variable": "earthquake_reported = 1 jika item gempa bumi berkode ada/terjadi; missing jika jenis gempa tidak terpisah.",
        "toc_position": "Validation outcome / physical-disruption mechanism",
        "empirical_status": "Feasible sebagai first-stage style validation; hati-hati karena self-reported.",
        "panel_feasible": "Ya untuk indikator kasar; detail korban/kerugian berbeda antar wave.",
        "sign": "MMI -> reported earthquake/disaster: positif. Reported disruption -> conflict: ambigu.",
        "literature": "Gignoux and Menendez (2016) memberi konteks Indonesia bahwa gempa dapat memengaruhi kesejahteraan rumah tangga dan aset/infrastruktur, sehingga laporan bencana PODES berguna sebagai validasi bahwa MMI menangkap disrupsi fisik yang relevan secara ekonomi. Namun karena laporan bencana PODES bersifat self-reported dan dapat dipengaruhi kapasitas pelaporan desa, variabel ini lebih tepat sebagai validation outcome atau physical-disruption mechanism, bukan treatment utama.",
        "audit_note": "Bukan treatment utama. Gunakan untuk menunjukkan MMI berkorelasi dengan laporan dampak, bukan untuk mengganti MMI.",
    },
    {
        "cluster": "Opportunity cost: welfare",
        "variable": "ln_pc_exp",
        "dataset": "SUSENAS KP/KOR with confidential village id",
        "years": "2003/2002 module if usable, 2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023; match to PODES waves where possible",
        "question_or_source": "Modul konsumsi/pengeluaran: makanan mingguan, non-makanan bulanan/tahunan, total pengeluaran. Layout 2003 has b7r26-b7r28; 2022/2023 KP metadata has detailed expenditure items.",
        "raw_variables": "Examples: b7r26, b7r27, b7r28; KP expenditure item codes; household size from KOR.",
        "generated_variable": "pc_exp = total_pengeluaran_rt / jumlah_art; ln_pc_exp = ln(pc_exp), deflated by CPI if available.",
        "toc_position": "Mechanism outcome: household welfare / opportunity cost",
        "empirical_status": "Strongly feasible if SUSENAS village id and weights are available.",
        "panel_feasible": "Repeated cross-section desa-year/pseudo panel; not all desa observed every year, so analyze sample/weighted aggregates carefully.",
        "sign": "MMI -> ln_pc_exp dapat negatif jika loss dominan, tetapi dapat positif jika aid/reconstruction income dominan. ln_pc_exp -> conflict diprediksi negatif; food_share/food_insecurity -> conflict diprediksi positif.",
        "literature": "Becker (1968) memberi dasar opportunity-cost model: ketika return kegiatan legal turun, biaya relatif untuk terlibat dalam kekerasan turun; ketika return legal naik, biaya kekerasan naik. Dube and Vargas (2013) menunjukkan bahwa shock ekonomi dapat mengubah konflik lewat opportunity cost dan scarcity. Untuk gempa, prediksinya tidak satu arah: Gignoux and Menendez (2016) menunjukkan gempa berdampak pada welfare rumah tangga di Indonesia, sementara recovery, bantuan, dan rekonstruksi dapat mengangkat konsumsi. Karena itu ln pengeluaran per kapita, food_share, dan food_insecurity dari SUSENAS perlu dibaca bersama: konsumsi naik/food_share turun konsisten dengan recovery dan konflik turun; konsumsi turun/food_share naik konsisten dengan resource stress dan konflik naik.",
        "audit_note": "This is a core mechanism outcome. Do not add as post-treatment control in the main total-effect regression.",
    },
    {
        "cluster": "Opportunity cost: labor",
        "variable": "working_share, hours_worked, construction_labor_share",
        "dataset": "SUSENAS KOR; PODES as village-context supplement",
        "years": "SUSENAS 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023; PODES 2021/2024 layout verifies R403A livelihood sector",
        "question_or_source": "SUSENAS labor block asks whether working, temporarily not working, main industry, work status, and hours. PODES R403A asks main source of livelihood of most residents by industry including construction in recent waves.",
        "raw_variables": "Examples: b5r21a1/b5r22/b5r28; b5dr23a1/b5dr24/b5dr30; R702/R703 working; R705/R706 main industry; R707/R708 hours; PODES R403A.",
        "generated_variable": "working_share = weighted mean(working); construction_labor_share = weighted mean(main_industry == construction); hours_worked = weighted mean(total hours among working-age population).",
        "toc_position": "Mechanism outcome: reconstruction labor / opportunity cost",
        "empirical_status": "Strongly feasible in SUSENAS; PODES R403A is only majority livelihood context, not a worker share.",
        "panel_feasible": "Feasible as desa-year aggregates where SUSENAS samples desa; PODES R403A can be a time-varying context variable.",
        "sign": "MMI -> construction labor expected positive if reconstruction demand rises; construction labor/hours -> conflict expected negative via higher opportunity cost.",
        "literature": "Kirchberger (2017) sangat relevan karena menunjukkan bahwa gempa Yogyakarta menciptakan permintaan rekonstruksi, menggeser tenaga kerja ke sektor konstruksi, dan memengaruhi upah. Ini memperjelas bahwa channel opportunity cost tidak hanya menaikkan konflik melalui kehilangan pendapatan; ia juga dapat menurunkan konflik bila rekonstruksi menyerap tenaga kerja dan menaikkan return kerja legal. Karena itu working share, hours worked, construction_labor_share, dan wage/income bila tersedia adalah mechanism outcomes yang langsung menguji apakah MMI memicu labor-demand recovery yang konsisten dengan hasil konflik negatif.",
        "audit_note": "This directly addresses the user's point: opportunity cost can reduce conflict when reconstruction absorbs labor.",
    },
    {
        "cluster": "Social capital",
        "variable": "gotong_royong_index",
        "dataset": "PODES",
        "years": "2003, 2005/SE2005, 2008, 2011, 2014, 2018, 2021, 2024",
        "question_or_source": "PODES 2003 lists arisan, gotong royong, ZIS; PODES 2005/2008 R707 asks strong tradition of gotong royong for public facilities; PODES 2018 R809A/B and 2021/2024 R808A/B ask gotong royong for public interest and helping residents hit by misfortune.",
        "raw_variables": "Examples: PODES 2003 community activity items; R707; R809A/R809B; R808A/R808B.",
        "generated_variable": "Align categories so higher means stronger cooperation. Example: gotong_public_high = 1 if most residents involved; gotong_help_high = 1 if most involved; gotong_royong_index = mean(z components).",
        "toc_position": "Mechanism outcome: collective action / informal social control",
        "empirical_status": "Feasible, but wording changes require wave-specific harmonization. Treat as index, not exact identical item.",
        "panel_feasible": "Panel feasible as harmonized ordinal/binary index; exact comparability weaker than conflict outcome.",
        "sign": "MMI -> gotong can be positive through shared threat; gotong -> conflict expected negative.",
        "literature": "Bai and Li (2021) memberi template pengukuran social capital setelah seismic disasters: mereka tidak memakai satu item trust saja, tetapi membangun konstruk dari partisipasi komunitas seperti meeting, volunteering, arisan, political participation, dan kepadatan organisasi. Logika ini cocok untuk PODES karena item gotong royong dan aktivitas komunitas menangkap collective action di tingkat desa. De Juan et al. (2020) juga memberi alasan teoritis bahwa shared disaster dapat meningkatkan local cooperation. Maka gotong_royong_index adalah proksi mekanisme yang masuk akal, tetapi harus ditulis sebagai indeks collective action/social capital yang harmonized, bukan ukuran trust murni.",
        "audit_note": "Adopt Civelli-style index logic: align direction, standardize components by wave, average only verified comparable components.",
    },
    {
        "cluster": "Social order",
        "variable": "collective_security_index",
        "dataset": "PODES",
        "years": "2003, 2005/SE2005, 2008, 2011, 2014, 2018, 2021, 2024",
        "question_or_source": "PODES asks upaya warga menjaga keamanan: pos keamanan lingkungan, regu keamanan, hansip/linmas, checking/reporting outsiders/overnight guests in several waves.",
        "raw_variables": "Examples: R1707; R1206/R1208; R1304; R1305.",
        "generated_variable": "collective_security_index = mean(poskamling, regu_keamanan, hansip_linmas, guest_reporting), with higher values indicating stronger local guardianship.",
        "toc_position": "Mechanism outcome or social-capital-adjacent proxy",
        "empirical_status": "Feasible, but interpret as informal security capacity, not pure trust.",
        "panel_feasible": "Feasible with harmonized components; component set changes over time.",
        "sign": "MMI -> security mobilization can be positive; security mobilization -> conflict expected negative if deterrence/mediation improves.",
        "literature": "Murillo et al. (2024) menekankan bahwa setelah gempa, crime/conflict bisa turun bila komunitas meningkatkan guardianship dan cooperation. Dalam literatur social capital dan collective efficacy, organisasi lokal, pos keamanan, regu keamanan, hansip/linmas, dan pelaporan pendatang bukan trust psikologis, tetapi kapasitas koordinasi untuk monitoring dan deterrence. Karena itu collective_security_index sebaiknya diposisikan sebagai informal social control/local guardianship: secara teori ia menurunkan peluang eskalasi konflik massal melalui pengawasan, koordinasi, dan respons cepat warga.",
        "audit_note": "Do not call this social capital alone. Label as informal social control/local guardianship.",
    },
    {
        "cluster": "Social capital",
        "variable": "community_org_index",
        "dataset": "PODES; IFLS as external/individual support",
        "years": "PODES verified strongly in 2003, 2005/2008, 2018, 2021, 2024; IFLS waves depend on available coordinates and modules",
        "question_or_source": "PODES community organization items include farmer groups, religious/community organizations, youth/women groups in some waves. IFLS can support meeting, volunteering, arisan, and civic participation if modules are available.",
        "raw_variables": "PODES organization/facility items; IFLS raw variables require separate questionnaire mapping.",
        "generated_variable": "community_org_index = count/mean verified organization indicators; IFLS social capital index = mean(z meeting, volunteering, arisan, participation).",
        "toc_position": "Mechanism outcome / moderator",
        "empirical_status": "PODES feasible as village organization stock; IFLS feasible for supporting evidence/subsample, not full village panel.",
        "panel_feasible": "PODES partial panel; IFLS not full national village panel.",
        "sign": "MMI -> organization/participation can rise or fall; stronger organizations -> conflict expected negative, but aid competition may offset.",
        "literature": "Bai and Li (2021) menunjukkan bahwa social capital dapat diukur sebagai paket partisipasi dan kepadatan organisasi, bukan hanya sikap. Yamamura (2016) dan literatur disaster social capital ala Aldrich menekankan bahwa jaringan dan organisasi lokal membantu komunitas memobilisasi informasi, bantuan, dan koordinasi setelah bencana. Dengan basis itu, community_org_index dari PODES menangkap stok organisasi yang memungkinkan collective response. Namun karena organisasi juga dapat menjadi arena kompetisi bantuan atau cleavage, tanda MMI terhadap organisasi dan organisasi terhadap konflik harus diuji, bukan diasumsikan selalu damai.",
        "audit_note": "Use IFLS to validate construct, not as the main mechanism panel unless sample and geocoding are explicitly modeled.",
    },
    {
        "cluster": "Aid and redistribution",
        "variable": "social_assistance_any / aid_index",
        "dataset": "SUSENAS; PODES disaster aid in selected waves",
        "years": "SUSENAS: Raskin/Rastra/PKH/BPNT style items vary by year; PODES 2008+ has disaster aid/anticipation items in some waves",
        "question_or_source": "SUSENAS includes Raskin/Rastra/PKH/social assistance questions in several waves. PODES 2008 R514 asks source/type of disaster assistance after disaster; recent KOR asks PKH and assistance use.",
        "raw_variables": "Examples: Raskin in 2005 KOR; PKH variables R2201-R2204 in 2021-2023 metadata; PODES R514.",
        "generated_variable": "aid_any = max(program receipt indicators); aid_index = mean(z PKH/Rastra/BPNT/other aid), reported separately by program family.",
        "toc_position": "Mechanism outcome; also potential mediator that can pacify or inflame",
        "empirical_status": "Feasible but program names change; use broad family or separate program indicators.",
        "panel_feasible": "Partial; strong for post-2010 social protection, weaker as disaster-specific aid panel.",
        "sign": "MMI -> aid likely positive. Aid -> conflict negative if recovery/insurance; positive if distribution perceived unequal.",
        "literature": "De Juan et al. (2020) memberi peringatan penting: bantuan pascabencana dapat memperkuat pemulihan dan cooperation, tetapi distribusi yang dianggap tidak adil dapat melemahkan efek pacifying gempa dan memicu konflik. Barone and Mocetti (2014) menekankan bahwa dampak jangka panjang bencana sangat bergantung pada kualitas institusi dan recovery response. Karena itu aid_index dari SUSENAS/PODES harus diperlakukan sebagai channel ambigu: bantuan efektif dapat menurunkan konflik melalui insurance/recovery, sedangkan alokasi timpang dapat menaikkan konflik melalui grievance dan kompetisi sumber daya.",
        "audit_note": "Do not force all aid into one causal claim. Test as mechanism outcome and heterogeneity, and discuss distributional fairness as literature-backed if not directly measured.",
    },
    {
        "cluster": "Infrastructure/access",
        "variable": "road_access_index",
        "dataset": "PODES",
        "years": "2003, 2005/SE2005, 2008, 2011, 2014, 2018, 2021, 2024",
        "question_or_source": "PODES road/transport blocks ask road surface, passability by four-wheel vehicle all year, transport to subdistrict/city, and in recent waves transport from production center to main village road.",
        "raw_variables": "Examples: R1001; R901/R902; recent R501-style transport/access items depending on wave.",
        "generated_variable": "road_good = 1 if asphalt/concrete or hardened; road_passable = 1 if four-wheel passable all year; road_access_index = mean(road_good, road_passable, transport_available).",
        "toc_position": "Mechanism outcome: access/contact/state reach",
        "empirical_status": "Feasible and strongly traceable.",
        "panel_feasible": "Yes as harmonized coarse indicators; exact road question changes location/reference point over time.",
        "sign": "MMI -> access can worsen; access -> conflict ambiguous: lower contact may reduce mass fights, but weaker state/market access may increase grievance.",
        "literature": "Bergholt and Lujala (2012) membantu membaca ambiguitas akses: infrastruktur yang rusak dapat melemahkan state reach dan akses pasar sehingga grievance naik, tetapi juga dapat menurunkan kontak antarkelompok dan peluang mobilisasi konflik. De Juan et al. (2020) memasukkan ukuran akses dalam konteks konflik desa karena akses fisik menentukan interaksi, monitoring, dan penyaluran bantuan. Maka road_access_index adalah mechanism outcome yang penting tetapi tanda teorinya tidak tunggal; ia harus diuji sebagai channel yang dapat menekan atau menaikkan konflik.",
        "audit_note": "Best used as mechanism outcome with explicitly ambiguous sign, not as ex ante control if post-treatment.",
    },
    {
        "cluster": "Basic services",
        "variable": "electricity_water_sanitation_index",
        "dataset": "PODES and SUSENAS",
        "years": "PODES 2003-2024; SUSENAS 2003-2023",
        "question_or_source": "PODES asks number/share of families using electricity and public lighting. SUSENAS KOR asks household electricity, water, sanitation, and housing facilities.",
        "raw_variables": "Examples: PODES R501/R502; SUSENAS housing/perumahan variables; 2022/2023 metadata has R1802+ housing and expenditure/utilities items.",
        "generated_variable": "PODES service index = share households with electricity + lighting + village facilities. SUSENAS service index = household electricity + safe water + sanitation.",
        "toc_position": "Mechanism outcome: service disruption/recovery",
        "empirical_status": "Feasible, but keep PODES village service and SUSENAS household service as separate indexes.",
        "panel_feasible": "Yes as coarse comparable indicators.",
        "sign": "MMI -> services may fall initially but improve with reconstruction; services -> conflict expected negative through lower grievance/stress.",
        "literature": "Literatur disaster recovery mengaitkan pemulihan layanan dasar dengan penurunan stress rumah tangga dan percepatan normalisasi ekonomi. Gignoux and Menendez (2016) memberi alasan empiris di Indonesia bahwa gempa memengaruhi welfare dan aset/lingkungan rumah tangga. Listrik, air, sanitasi, dan penerangan publik karenanya bukan sekadar kontrol pembangunan, tetapi mechanism outcomes yang mengukur apakah MMI mengganggu atau justru mempercepat recovery layanan. Prediksi terhadap konflik cenderung negatif bila layanan membaik, tetapi dapat positif bila disrupsi layanan bertahan.",
        "audit_note": "Do not average PODES and SUSENAS components in one raw index unless both are first aggregated to a common desa-year construct.",
    },
    {
        "cluster": "Food security",
        "variable": "food_share / food_insecurity_index",
        "dataset": "SUSENAS KP/KOR",
        "years": "food_share broadly available from consumption modules; food insecurity items verified strongly in 2021-2023 metadata",
        "question_or_source": "Consumption module separates food/non-food expenditure. Recent KOR metadata includes R1701-R1708 food insecurity questions: worried about food, unable to eat healthy food, skipped meals, ran out of food, hungry but did not eat, etc.",
        "raw_variables": "Examples: b7r26-b7r28; R1701-R1708.",
        "generated_variable": "food_share = food_exp / total_exp; food_insecurity_index = mean(R1701-R1708 adverse indicators) where available.",
        "toc_position": "Mechanism outcome: resource stress",
        "empirical_status": "food_share feasible long panel; food insecurity direct but only recent.",
        "panel_feasible": "food_share yes; food_insecurity no for full 2003/2005 base.",
        "sign": "MMI -> food_share/insecurity dapat positif jika resource stress naik, tetapi dapat negatif jika bantuan/recovery memperbaiki welfare. food_share/insecurity -> conflict diprediksi positif.",
        "literature": "Dube and Vargas (2013) menunjukkan bahwa shock ekonomi dapat bekerja melalui opportunity cost dan contestable resources/scarcity. Dalam konteks gempa, kenaikan food_share atau food_insecurity berarti rumah tangga makin tertekan karena kebutuhan dasar mengambil porsi lebih besar atau akses pangan memburuk; ini memprediksi konflik naik lewat grievance dan kompetisi. Sebaliknya, jika setelah gempa food_share turun dan konsumsi non-makanan pulih, itu konsisten dengan bantuan, asuransi informal, atau pendapatan rekonstruksi yang menurunkan resource stress. Mengikuti prinsip Bellemare tentang mekanisme, item food_insecurity yang hanya tersedia pada wave terbaru harus diberi label suggestive evidence, sementara food_share lebih cocok untuk panel panjang.",
        "audit_note": "Use food_share for long mechanism panel; use food insecurity as recent robustness/descriptive evidence.",
    },
    {
        "cluster": "Institutions/state capacity",
        "variable": "bpd_musyawarah_index",
        "dataset": "PODES",
        "years": "Mostly 2018, 2021, 2024 verified; earlier waves require careful mapping",
        "question_or_source": "PODES recent waves include BPD/LMK and village meeting/musyawarah counts; earlier governance questions differ.",
        "raw_variables": "Examples: R1603-style BPD/LMK and meeting variables in recent PODES layouts.",
        "generated_variable": "bpd_active = 1 if BPD/LMK exists; meeting_intensity = number of meetings; governance_index = mean standardized components.",
        "toc_position": "Moderator/context; possible mechanism if clearly post-shock and time-varying",
        "empirical_status": "Feasible for recent waves; weak for full panel.",
        "panel_feasible": "Partial only.",
        "sign": "Better local governance -> conflict expected negative; MMI effect on governance ambiguous.",
        "literature": "Barone and Mocetti (2014) menunjukkan bahwa kualitas institusi dan recovery response menentukan apakah bencana menghasilkan pemulihan produktif atau dampak negatif jangka panjang. De Juan et al. (2020) menekankan bahwa aid delivery dan institusi lokal memengaruhi apakah gempa meredakan atau memicu konflik. Karena itu bpd_musyawarah_index lebih kuat sebagai moderator atau contextual variable: desa dengan tata kelola lebih aktif mungkin lebih mampu menyalurkan bantuan dan memediasi ketegangan. Ia hanya menjadi mechanism outcome bila perubahan BPD/musyawarah terukur jelas setelah shock.",
        "audit_note": "Position mainly as moderator/heterogeneity, not core mechanism, unless changes are clearly measured after earthquake.",
    },
    {
        "cluster": "Not directly feasible",
        "variable": "aid_fairness, trust, perceived grievance, mental stress",
        "dataset": "Mostly not directly in PODES/SUSENAS; IFLS may have some trust/social participation items",
        "years": "Depends on IFLS waves; not full PODES/SUSENAS panel",
        "question_or_source": "No fully verified PODES/SUSENAS long-panel question for fairness of aid, generalized trust, perceived grievance, or mental health in the current audit.",
        "raw_variables": "BELUM TERVERIFIKASI for PODES/SUSENAS long panel; IFLS separate mapping needed.",
        "generated_variable": "Do not generate for main panel unless raw questions are verified.",
        "toc_position": "Literature-backed mechanism / limitation",
        "empirical_status": "Not feasible as primary mechanism with current PODES/SUSENAS evidence.",
        "panel_feasible": "No for full village panel.",
        "sign": "Ambiguous; depends on construct.",
        "literature": "De Juan et al. (2020) menunjukkan pentingnya fairness bantuan dan cleavage sosial dalam menentukan konflik pascabencana, sedangkan literatur disaster social capital menekankan trust dan cohesion sebagai channel potensial. Tetapi tanpa pertanyaan raw yang traceable di PODES/SUSENAS long panel, fairness, trust, grievance, dan mental stress tidak boleh diklaim sebagai mekanisme yang diuji. Variabel ini sebaiknya ditulis sebagai literature-backed mechanisms atau diuji terpisah dengan IFLS/modul kesehatan bila item dan koordinatnya terverifikasi.",
        "audit_note": "Mention explicitly as untested mechanism rather than overclaim with weak proxies.",
    },
]


def write_csv() -> None:
    with CSV_OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(VARIABLES[0].keys()))
        writer.writeheader()
        writer.writerows({k: id_text(v) for k, v in row.items()} for row in VARIABLES)


def id_text(s: object) -> str:
    txt = "" if s is None else str(s)
    replacements = {
        "Treatment": "Treatment",
        "Outcome": "Outcome",
        "Physical disruption": "Disrupsi fisik",
        "Opportunity cost: welfare": "Opportunity cost: kesejahteraan",
        "Opportunity cost: labor": "Opportunity cost: tenaga kerja",
        "Social capital": "Social capital",
        "Social order": "Social order",
        "Aid and redistribution": "Bantuan dan redistribusi",
        "Infrastructure/access": "Infrastruktur/akses",
        "Basic services": "Layanan dasar",
        "Food security": "Ketahanan pangan",
        "Institutions/state capacity": "Institusi/kapasitas negara",
        "Not directly feasible": "Tidak feasible langsung",
        "USGS ShakeMap / ground-motion raster": "USGS ShakeMap / raster ground motion",
        "SUSENAS KP/KOR with confidential village id": "SUSENAS KP/KOR dengan ID desa confidential",
        "SUSENAS KOR; PODES as village-context supplement": "SUSENAS KOR; PODES sebagai pelengkap konteks desa",
        "PODES; IFLS as external/individual support": "PODES; IFLS sebagai dukungan eksternal/individual",
        "SUSENAS; PODES disaster aid in selected waves": "SUSENAS; bantuan bencana PODES pada wave tertentu",
        "Mostly not directly in PODES/SUSENAS; IFLS may have some trust/social participation items": "Sebagian besar tidak tersedia langsung di PODES/SUSENAS; IFLS mungkin memiliki item trust/social participation",
        "event-year, aggregated to PODES/SUSENAS years": "event-year, diagregasi ke tahun/wave PODES/SUSENAS",
        "Bukan kuesioner. Exposure dibangun dari raster ground motion": "Bukan kuesioner. Paparan dibangun dari raster ground motion",
        "per event, mean within desa, then annual max": "per event, rata-rata dalam desa, lalu maksimum tahunan",
        "Verified examples": "Contoh terverifikasi",
        "Examples": "Contoh",
        "Lagged exposure": "Paparan lagged",
        "optional": "opsional",
        "Primary treatment; geophysical, not self-reported.": "Treatment utama; berbasis geofisika, bukan laporan subjektif responden.",
        "Primary treatment; geophysical, not self-reported.": "Treatment utama; berbasis geofisika, bukan laporan subjektif responden.",
        "This is a core mechanism outcome. Do not add as post-treatment control in the main total-effect regression.": "Ini adalah outcome mekanisme inti. Jangan masukkan sebagai post-treatment control dalam regresi total effect utama.",
        "This directly addresses the user's point: opportunity cost can reduce conflict when reconstruction absorbs labor.": "Ini langsung menjawab poin penelitian: opportunity cost dapat menurunkan konflik ketika rekonstruksi menyerap tenaga kerja.",
        "Primary treatment": "Treatment utama",
        "geophysical, not self-reported": "berbasis geofisika, bukan self-reported",
        "Strongly feasible if SUSENAS village id and weights are available.": "Sangat feasible jika ID desa confidential dan bobot SUSENAS tersedia.",
        "Strongly feasible in SUSENAS; PODES R403A is only majority livelihood context, not a worker share.": "Sangat feasible di SUSENAS; PODES R403A hanya konteks sumber penghidupan mayoritas, bukan share pekerja.",
        "Feasible and strongly traceable.": "Feasible dan sangat traceable ke kuesioner/layout.",
        "Not feasible as primary mechanism with current PODES/SUSENAS evidence.": "Tidak feasible sebagai mekanisme utama dengan bukti PODES/SUSENAS saat ini.",
        "Mechanism outcome": "Outcome mekanisme",
        "Validation outcome": "Outcome validasi",
        "Final outcome": "Outcome akhir",
        "Treatment / intervention shock": "Treatment / shock intervensi alamiah",
        "Literature-backed mechanism / limitation": "Mekanisme berbasis literatur / keterbatasan data",
        "event-year, aggregated to PODES/SUSENAS years": "event-year, diagregasi ke tahun/wave PODES/SUSENAS",
        "Bukan kuesioner. Exposure": "Bukan kuesioner. Paparan",
        "mean within desa, then annual max": "rata-rata dalam desa, lalu maksimum tahunan",
        "robustness": "robustness",
        "sensitivity": "sensitivity",
        "not exact identical item": "bukan item yang identik sempurna",
        "Panel feasible as harmonized ordinal/binary index; exact comparability weaker than conflict outcome.": "Panel feasible sebagai indeks ordinal/biner harmonized; comparability persisnya lebih lemah daripada outcome konflik.",
        "Do not call this social capital alone. Label as informal social control/local guardianship.": "Jangan sebut ini social capital murni. Label yang lebih tepat adalah informal social control/local guardianship.",
        "Use food_share for long mechanism panel; use food insecurity as recent robustness/descriptive evidence.": "Gunakan food_share untuk panel mekanisme panjang; gunakan food insecurity sebagai robustness/descriptive evidence untuk periode terbaru.",
        "Do not generate for main panel unless raw questions are verified.": "Jangan generate untuk panel utama kecuali pertanyaan raw sudah terverifikasi.",
        "Mention explicitly as untested mechanism rather than overclaim with weak proxies.": "Sebutkan eksplisit sebagai mekanisme yang belum diuji, bukan overclaim memakai proksi lemah.",
        "PODES feasible as village organization stock; IFLS feasible for supporting evidence/subsample, not full village panel.": "PODES feasible sebagai stok organisasi desa; IFLS feasible sebagai evidence pendukung/subsample, bukan panel desa penuh.",
        "PODES partial panel; IFLS not full national village panel.": "PODES panel parsial; IFLS bukan panel desa nasional penuh.",
        "Mostly 2018, 2021, 2024 verified; earlier waves require careful mapping": "Terutama 2018, 2021, 2024 terverifikasi; wave lebih awal perlu mapping hati-hati",
        "Depends on IFLS waves; not full PODES/SUSENAS panel": "Tergantung wave IFLS; bukan panel penuh PODES/SUSENAS",
        "No fully verified PODES/SUSENAS long-panel question": "Belum ada pertanyaan long-panel PODES/SUSENAS yang terverifikasi penuh",
        "for fairness of aid, generalized trust, perceived grievance, or mental health in the current audit.": "untuk fairness bantuan, generalized trust, perceived grievance, atau mental health dalam audit saat ini.",
        "PODES organization/facility items; IFLS raw variables require separate questionnaire mapping.": "Item organisasi/fasilitas PODES; raw variable IFLS perlu mapping kuesioner terpisah.",
        "IFLS social capital index": "indeks social capital IFLS",
        "Use IFLS to validate construct, not as the main mechanism panel unless sample and geocoding are explicitly modeled.": "Gunakan IFLS untuk memvalidasi konstruk, bukan sebagai panel mekanisme utama kecuali sample dan geocoding dimodelkan eksplisit.",
        "if modules are available": "jika modul tersedia",
        "supporting evidence/subsample": "evidence pendukung/subsample",
        "not full village panel": "bukan panel desa penuh",
        "food_share broadly available from consumption modules; food insecurity items verified strongly in 2021-2023 metadata": "food_share tersedia luas dari modul konsumsi; item food insecurity terverifikasi kuat pada metadata 2021-2023",
        "food_share feasible long panel; food insecurity direct but only recent.": "food_share feasible untuk panel panjang; food insecurity lebih langsung tetapi hanya periode terbaru.",
        "food_share yes; food_insecurity no for full 2003/2005 base.": "food_share ya; food_insecurity tidak untuk base penuh 2003/2005.",
        "Partial only.": "Hanya parsial.",
        "Yes as harmonized coarse indicators; exact road question changes location/reference point over time.": "Ya sebagai indikator kasar yang diharmonisasi; pertanyaan jalan berubah titik acuan/lokasi antar waktu.",
        "Feasible with harmonized components; component set changes over time.": "Feasible dengan komponen harmonized; set komponen berubah antar waktu.",
        "Feasible, but interpret as informal security capacity, not pure trust.": "Feasible, tetapi interpretasikan sebagai kapasitas keamanan informal, bukan trust murni.",
        "Feasible, but wording changes require wave-specific harmonization. Treat as index, not exact identical item.": "Feasible, tetapi perubahan wording memerlukan harmonisasi per wave. Perlakukan sebagai indeks, bukan item identik sempurna.",
        "Feasible but program names change; use broad family or separate program indicators.": "Feasible tetapi nama program berubah; gunakan keluarga program luas atau indikator program terpisah.",
        "Feasible, but keep PODES village service and SUSENAS household service as separate indexes.": "Feasible, tetapi pisahkan indeks layanan desa PODES dan layanan rumah tangga SUSENAS.",
        "Feasible for recent waves; weak for full panel.": "Feasible untuk wave terbaru; lemah untuk panel penuh.",
        "MMI/PGA/PGV": "MMI/PGA/PGV",
        "direct reduced-form": "reduced form langsung",
        "channel pacifying": "channel pacifying",
        "ground-motion parameters": "parameter ground motion",
        "supports relation between MMI and ground-motion parameters": "mendukung relasi antara MMI dan parameter ground motion",
        "use seismic intensity/PGA style exposure": "menggunakan exposure bergaya seismic intensity/PGA",
        "applied disaster papers treat earthquake intensity as plausibly exogenous conditional on geography and fixed effects": "literatur applied disaster memperlakukan intensitas gempa sebagai plausibly exogenous setelah conditioning pada geografi dan fixed effects",
        "shows earthquake can reduce social conflict": "menunjukkan gempa dapat menurunkan social conflict",
        "emphasizes opposing crime/conflict channels after earthquakes": "menekankan adanya channel crime/conflict yang berlawanan setelah gempa",
        "motivate opportunity-cost logic": "memotivasi logika opportunity cost",
        "document welfare effects of Indonesian earthquakes": "mendokumentasikan dampak welfare gempa di Indonesia",
        "shows the Yogyakarta earthquake shifted labor toward construction and affected wages": "menunjukkan gempa Yogyakarta menggeser tenaga kerja ke konstruksi dan memengaruhi upah",
        "supports a conflict-reducing opportunity-cost pathway": "mendukung pathway opportunity cost yang menurunkan konflik",
        "measure social capital with community meeting, volunteering, arisan, political participation, and organization density": "mengukur social capital melalui community meeting, volunteering, arisan, political participation, dan kepadatan organisasi",
        "argues shared disaster can raise local cooperation": "berargumen bahwa bencana bersama dapat meningkatkan kerja sama lokal",
        "discusses guardianship/cooperation channels after earthquakes": "membahas channel guardianship/cooperation setelah gempa",
        "links local organization to collective response": "mengaitkan organisasi lokal dengan respons kolektif",
        "finds aid distribution weakened the pacifying effect of earthquake exposure in Nepal": "menemukan distribusi bantuan melemahkan efek pacifying paparan gempa di Nepal",
        "emphasize aid/institution quality": "menekankan kualitas bantuan/institusi",
        "stress institutional quality and aid delivery": "menekankan kualitas institusi dan penyaluran bantuan",
        "disaster consequences": "konsekuensi bencana",
        "resource stress": "tekanan sumber daya",
        "requires separate health module evidence": "memerlukan bukti dari modul kesehatan terpisah",
        "descriptive evidence": "descriptive evidence",
        "style items vary by year": "berubah antar tahun",
        "with confidential village id": "dengan ID desa confidential",
        "Layout 2003 has b7r26-b7r28; 2022/2023 KP metadata has detailed expenditure items.": "Layout 2003 memuat b7r26-b7r28; metadata KP 2022/2023 memuat item pengeluaran yang lebih rinci.",
        "SUSENAS labor block asks whether working, temporarily not working, main industry, work status, and hours.": "Blok ketenagakerjaan SUSENAS menanyakan apakah bekerja, sementara tidak bekerja, lapangan usaha utama, status pekerjaan, dan jam kerja.",
        "PODES R403A asks main source of livelihood of most residents by industry including construction in recent waves.": "PODES R403A menanyakan sumber penghidupan utama sebagian besar penduduk menurut lapangan usaha, termasuk konstruksi pada wave terbaru.",
        "PODES 2003 lists arisan, gotong royong, ZIS;": "PODES 2003 mencantumkan arisan, gotong royong, ZIS;",
        "asks strong tradition of gotong royong for public facilities": "menanyakan kuat/tidaknya tradisi gotong royong untuk fasilitas umum",
        "asks gotong royong for public interest and helping residents hit by misfortune": "menanyakan gotong royong untuk kepentingan umum dan membantu warga yang terkena musibah",
        "PODES asks upaya warga menjaga keamanan:": "PODES menanyakan upaya warga menjaga keamanan:",
        "checking/reporting outsiders/overnight guests in several waves.": "pemeriksaan/pelaporan pendatang atau tamu menginap pada beberapa wave.",
        "PODES community organization items include farmer groups, religious/community organizations, youth/women groups in some waves.": "Item organisasi komunitas PODES mencakup kelompok tani, organisasi keagamaan/kemasyarakatan, serta kelompok pemuda/perempuan pada beberapa wave.",
        "IFLS can support meeting, volunteering, arisan, and civic participation": "IFLS dapat mendukung pengukuran meeting, volunteering, arisan, dan civic participation",
        "SUSENAS includes Raskin/Rastra/PKH/social assistance questions in several waves.": "SUSENAS memuat pertanyaan Raskin/Rastra/PKH/bantuan sosial pada beberapa wave.",
        "asks source/type of disaster assistance after disaster": "menanyakan sumber/jenis bantuan bencana setelah bencana",
        "recent KOR asks PKH and assistance use.": "KOR terbaru menanyakan PKH dan penggunaan bantuan.",
        "PODES road/transport blocks ask road surface, passability by four-wheel vehicle all year, transport to subdistrict/city, and in recent waves transport from production center to main village road.": "Blok jalan/transportasi PODES menanyakan permukaan jalan, dapat dilalui kendaraan roda empat sepanjang tahun, transportasi ke kecamatan/kota, dan pada wave terbaru transportasi dari sentra produksi ke jalan utama desa.",
        "PODES asks number/share of families using electricity and public lighting.": "PODES menanyakan jumlah/share keluarga pengguna listrik dan penerangan jalan umum.",
        "SUSENAS KOR asks household electricity, water, sanitation, and housing facilities.": "SUSENAS KOR menanyakan listrik rumah tangga, air, sanitasi, dan fasilitas perumahan.",
        "Consumption module separates food/non-food expenditure.": "Modul konsumsi memisahkan pengeluaran makanan dan non-makanan.",
        "Recent KOR metadata includes": "Metadata KOR terbaru memuat",
        "food insecurity questions: worried about food, unable to eat healthy food, skipped meals, ran out of food, hungry but did not eat, etc.": "pertanyaan food insecurity: khawatir tidak punya makanan, tidak mampu makan sehat, melewatkan makan, kehabisan makanan, lapar tetapi tidak makan, dan seterusnya.",
        "PODES recent waves include BPD/LMK and village meeting/musyawarah counts; earlier governance questions differ.": "Wave PODES terbaru memuat BPD/LMK dan jumlah rapat/musyawarah desa; pertanyaan governance pada wave lebih awal berbeda.",
        "No fully verified": "Belum ada",
        "in the current audit": "dalam audit saat ini",
        "depends on construct": "tergantung konstruk",
        "Ambiguous": "Ambigu",
        "positive": "positif",
        "negative": "negatif",
        "expected": "diprediksi",
    }
    for old, new in replacements.items():
        txt = txt.replace(old, new)
    return txt


def esc(s: str) -> str:
    s = id_text(s)
    tokens = {
        r"\(\rightarrow\)": "@@ARROW@@",
        r"$\geq$": "@@GEQ@@",
        r"$\leq$": "@@LEQ@@",
    }
    s = s.replace(">=", r"$\geq$")
    s = s.replace("<=", r"$\leq$")
    s = s.replace("->", r"\(\rightarrow\)")
    for latex, token in tokens.items():
        s = s.replace(latex, token)
    replacements = {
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
        "/": r"/\allowbreak{}",
    }
    escaped = "".join(replacements.get(ch, ch) for ch in str(s))
    return (
        escaped.replace("@@ARROW@@", r"\(\rightarrow\)")
        .replace("@@GEQ@@", r"$\geq$")
        .replace("@@LEQ@@", r"$\leq$")
    )


def longcell(s: str) -> str:
    return r"\parbox[t]{0.44\linewidth}{" + esc(s) + "}"


def build_tex() -> str:
    rows = []
    for v in VARIABLES:
        rows.append(
            " & ".join(
                [
                    esc(v["cluster"]),
                    esc(v["variable"]),
                    esc(v["dataset"]),
                    esc(v["years"]),
                    esc(v["toc_position"]),
                    esc(v["empirical_status"]),
                ]
            )
            + r" \\"
        )

    details = []
    for i, v in enumerate(VARIABLES, 1):
        details.append(
            textwrap.dedent(
                rf"""
                \subsection*{{{i}. {esc(v["variable"])}}}
                \textbf{{Posisi TOC:}} {esc(v["toc_position"])}. \textbf{{Status empiris:}} {esc(v["empirical_status"])}

                \begin{{description}}[leftmargin=2.8cm, style=nextline]
                \item[Dataset/tahun] {esc(v["dataset"])}; {esc(v["years"])}.
                \item[Pertanyaan/sumber] {esc(v["question_or_source"])}
                \item[Raw variable] {esc(v["raw_variables"])}
                \item[Generate] {esc(v["generated_variable"])}
                \item[Panel] {esc(v["panel_feasible"])}
                \item[Arah ekspektasi] {esc(v["sign"])}
                \item[Argumen/literatur] {esc(v["literature"])}
                \item[Catatan audit] {esc(v["audit_note"])}
                \end{{description}}
                """
            )
        )

    template = r"""
    \documentclass[11pt]{article}
    \usepackage[a4paper,margin=0.8in]{geometry}
    \usepackage{booktabs,longtable,array,ragged2e}
    \usepackage{pdflscape}
    \usepackage{enumitem}
    \usepackage{tikz}
    \usetikzlibrary{arrows.meta,positioning,fit,calc,shapes.multipart}
    \usepackage{xcolor}
    \usepackage{hyperref}
    \definecolor{navy}{HTML}{1F3A5F}
    \definecolor{teal}{HTML}{087E8B}
    \definecolor{gold}{HTML}{D99A16}
    \definecolor{red}{HTML}{B23A48}
    \definecolor{green}{HTML}{2E7D32}
    \definecolor{light}{HTML}{F5F7FA}
    \hypersetup{colorlinks=true,linkcolor=navy,urlcolor=teal}
    \setlength{\parindent}{0pt}
    \setlength{\parskip}{6pt}

    \begin{document}

    \begin{center}
    {\Large\bfseries Audit Theory of Change dan Variabel Mekanisme}\\
    {\large Efek Gempa terhadap Perkelahian Massal/Konflik Komunal}\\
    \vspace{0.2cm}
    {\small PODES, SUSENAS, dan Literatur | Dibangun dari audit MarkItDown kuesioner/layout dan 55 PDF literatur terpilih}
    \end{center}

    \section*{Ringkasan Eksekutif}
    Audit ulang menunjukkan bahwa mekanisme Paper 1 sebaiknya ditulis sebagai \emph{competing channels}, bukan satu arah tunggal. Gempa dapat menaikkan konflik melalui tekanan konsumsi, kehilangan pekerjaan, kerusakan layanan, dan kontestasi bantuan. Namun gempa juga dapat menurunkan konflik melalui gotong royong, social cohesion, informal guardianship, bantuan efektif, dan terutama penyerapan tenaga kerja rekonstruksi. Dengan hasil reduced-form negatif, channel yang perlu diuji serius adalah channel pacifying: rekonstruksi-labor, social capital/gotong royong, keamanan kolektif, bantuan pemulihan, dan perubahan opportunity cost.

    Secara kausal, variabel mekanisme harus diperlakukan sebagai \emph{mechanism outcomes}:
    \[
        M_{v,t} = \theta\, \mathrm{MMI}_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t},
    \]
    lalu dibandingkan dengan estimasi utama:
    \[
        Y_{v,t} = \beta\, \mathrm{MMI}_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t},
    \]
    di mana \(Y_{v,t}\) adalah indikator perkelahian massal/konflik. Jangan memasukkan mediator pasca-gempa sebagai kontrol utama bila tujuan estimasi adalah total effect.

    \section*{Diagram TOC yang Direvisi}
    \begin{center}
    \begin{tikzpicture}[
        font=\sffamily\small,
        node distance=0.9cm and 0.9cm,
        box/.style={draw=navy!65, rounded corners=2pt, fill=light, line width=0.6pt, align=center, inner sep=6pt, minimum height=1.05cm},
        treat/.style={box, fill=navy!8, draw=navy, minimum width=3.0cm},
        mechpos/.style={box, fill=green!8, draw=green!70!black, minimum width=4.2cm},
        mechamb/.style={box, fill=gold!12, draw=gold!85!black, minimum width=4.2cm},
        outcome/.style={box, fill=red!8, draw=red!75!black, minimum width=3.4cm},
        arr/.style={-{Latex[length=3mm,width=2mm]}, line width=0.8pt, draw=navy!75},
        neg/.style={-{Latex[length=3mm,width=2mm]}, line width=0.8pt, draw=green!65!black},
        posarr/.style={-{Latex[length=3mm,width=2mm]}, line width=0.8pt, draw=red!70!black},
        amb/.style={-{Latex[length=3mm,width=2mm]}, line width=0.8pt, draw=gold!85!black, dashed}
    ]
    \node[treat] (mmi) {\bf Paparan gempa\\\(MMI/PGA/PGV\)\\lagged};
    \node[mechamb, right=1.3cm of mmi, yshift=2.6cm] (stress) {\bf Welfare/resource response\\\(\Delta\) konsumsi/pendapatan, food share,\\disrupsi atau pemulihan layanan};
    \node[mechpos, right=1.3cm of mmi, yshift=1.25cm] (labor) {\bf Tenaga kerja rekonstruksi\\pekerjaan konstruksi, jam kerja, upah\\opportunity cost lebih tinggi};
    \node[mechpos, right=1.3cm of mmi, yshift=-0.1cm] (sc) {\bf Social capital/order\\gotong royong, organisasi komunitas,\\keamanan kolektif};
    \node[mechamb, right=1.3cm of mmi, yshift=-1.45cm] (aid) {\bf Bantuan dan respons publik\\bantuan sosial, bantuan bencana,\\tata kelola lokal};
    \node[mechamb, right=1.3cm of mmi, yshift=-2.8cm] (access) {\bf Akses/kontak\\jalan, transportasi, listrik,\\jangkauan pasar/negara};
    \node[outcome, right=1.6cm of sc] (conflict) {\bf Outcome konflik\\PODES perkelahian massal\\/ konflik komunal};

    \draw[arr] (mmi.east) -- (stress.west);
    \draw[arr] (mmi.east) -- (labor.west);
    \draw[arr] (mmi.east) -- (sc.west);
    \draw[arr] (mmi.east) -- (aid.west);
    \draw[arr] (mmi.east) -- (access.west);

    \draw[amb] (stress.east) -- node[above,sloped] {\scriptsize \(\pm\)} (conflict.west);
    \draw[neg] (labor.east) -- node[above,sloped] {\scriptsize \(-\)} (conflict.west);
    \draw[neg] (sc.east) -- node[above,sloped] {\scriptsize \(-\)} (conflict.west);
    \draw[amb] (aid.east) -- node[above,sloped] {\scriptsize \(\pm\)} (conflict.west);
    \draw[amb] (access.east) -- node[above,sloped] {\scriptsize \(\pm\)} (conflict.west);

    \node[align=left, below=0.55cm of access, text width=11.2cm] (note) {\footnotesize \textbf{Interpretasi:} hasil negatif MMI terhadap konflik konsisten dengan dominasi channel pacifying: konsumsi/layanan pulih, rekonstruksi menyerap tenaga kerja, gotong royong/keamanan kolektif naik, atau akses fisik mengurangi peluang kontak konflik. Channel distress tetap diuji sebagai competing mechanism.};
    \end{tikzpicture}
    \end{center}

    \section*{Aturan Audit dan Harmonisasi}
    \begin{enumerate}[leftmargin=*]
    \item Jangan mengarang nomor pertanyaan atau raw variable. Semua variabel di bawah diberi status berdasarkan audit kuesioner/layout; bila belum penuh, dinyatakan parsial.
    \item Gunakan indeks ala Civelli-style hanya setelah arah komponen disejajarkan: nilai tinggi harus selalu berarti konsep yang sama, misalnya social capital lebih kuat atau opportunity cost lebih tinggi.
    \item Standardisasi komponen per wave sebelum dirata-ratakan bila skala berubah: \(Z_{kvt}=(X_{kvt}-\bar X_{kt})/s_{kt}\), lalu \(Index_{vt} = K^{-1}\sum_k Z_{kvt}\).
    \item Untuk SUSENAS dengan id desa tetapi tidak semua desa disampling, gunakan bobot survei dan agregasi desa-year hanya pada desa yang terobservasi; cek seleksi dan precision, jangan memaksa balanced panel desa.
    \item Mekanisme yang tidak terukur langsung, seperti fairness bantuan, trust, grievance, atau mental stress, harus ditulis sebagai literature-backed channel kecuali IFLS/SUSENAS/PODES raw question terverifikasi.
    \end{enumerate}

    \begin{landscape}
    \section*{Status Ringkas Variabel}
    \scriptsize
    \begin{longtable}{p{2.3cm}p{3.2cm}p{3.0cm}p{4.0cm}p{3.2cm}p{5.0cm}}
    \toprule
    Klaster & Variabel & Dataset & Periode & Posisi TOC & Status empiris \\
    \midrule
    \endfirsthead
    \toprule
    Klaster & Variabel & Dataset & Periode & Posisi TOC & Status empiris \\
    \midrule
    \endhead
    __ROWS__
    \bottomrule
    \end{longtable}
    \end{landscape}

    \section*{Detail Variabel dan Cara Generate}
    __DETAILS__

    \section*{Keputusan Audit}
    Variabel yang paling layak diuji secara empiris adalah: \(\ln\) pengeluaran per kapita, food share, status bekerja, jam kerja, construction labor share, gotong royong, collective security, road access, electricity/basic services, dan social assistance. Variabel yang sebaiknya tidak dipaksakan sebagai mekanisme utama adalah trust/perceived fairness/grievance/mental stress, kecuali IFLS atau modul khusus dapat dipetakan secara eksplisit.

    \section*{File Audit Sumber}
    Audit kuesioner/layout: \texttt{__AUDIT_DIR__}.\\
    CSV status variabel: \texttt{__CSV_OUT__}.\\
    Literatur: \texttt{2. paper 1/5. output/drafts/markitdown\_literature\_broad/}.

    \end{document}
    """
    return (
        textwrap.dedent(template)
        .replace("__ROWS__", "\n".join(rows))
        .replace("__DETAILS__", "\n".join(details))
        .replace("__AUDIT_DIR__", esc(str(AUDIT_DIR.relative_to(ROOT))))
        .replace("__CSV_OUT__", esc(str(CSV_OUT.relative_to(ROOT))))
    )


def build_pdf() -> None:
    TEX_OUT.write_text(build_tex(), encoding="utf-8")
    subprocess.run(
        ["xelatex", "-interaction=nonstopmode", "-halt-on-error", TEX_OUT.name],
        cwd=TEX_OUT.parent,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    subprocess.run(
        ["xelatex", "-interaction=nonstopmode", "-halt-on-error", TEX_OUT.name],
        cwd=TEX_OUT.parent,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def main() -> None:
    write_csv()
    build_pdf()
    print(f"Wrote {CSV_OUT}")
    print(f"Wrote {TEX_OUT}")
    print(f"Wrote {PDF_OUT}")


if __name__ == "__main__":
    main()
