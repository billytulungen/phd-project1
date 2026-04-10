* 1. Buat ID Numerik menggunakan 'group' (Solusi untuk r(134))
* Ini akan memberi nomor urut 1 sampai 80.000+ untuk setiap desa unik
egen id_desa_num = group(id_desa)

* 2. Set Panel Data
xtset id_desa_num tahun

* Ubah semua nilai missing (.) menjadi 0
replace mmi_max = 0 if mmi_max == .
* Buat variabel dummy: 1 jika MMI >= 6, selain itu 0
gen dummy_mmi_6 = (mmi_max >= 6)

 
* 3. (Lanjut) Regresi TWFE
* Contoh 1: Dampak Contemporaneous (Tahun yang sama)
reghdfe conflict_count mmi_max if krb_mean > 2, ///
    absorb(id_desa_num tahun) vce(cluster id_desa_num)

* Contoh 2: Dampak Lagged (Gempa tahun lalu -> Konflik tahun ini)
* Ini biasanya lebih kuat secara teori (ada jeda waktu dampak ekonomi)
reghdfe conflict_count L.mmi_max if krb_mean > 2, ///
    absorb(id_desa_num tahun) vce(cluster id_desa_num)
	
	
reghdfe conflict_count L.dummy_mmi_6 if krb_mean > 2, ///
    absorb(id_desa_num tahun) ///
    vce(cluster id_desa_num)
	
	* Poisson Fixed Effects
xtpoisson conflict_count L.dummy_mmi_6 i.tahun if krb_mean > 2, fe vce(robust)

di ">>> NEGATIVE BINOMIAL (FE) - BINARY MMI"
xtnbreg conflict_count L.dummy_mmi_6 i.tahun if krb_mean > 2, fe




* 1. Set Survey Weights
svyset PSU [pweight=FWT], strata(URUT) // Check if strata is URUT or R101/R102 combo

* 2. Define Working Age Population (15+)
gen working_age = (R407 >= 15)

* 3. Define Employment Status
* Assuming Yes = 1, No = 2 (Check your codebook values)
gen is_employed = 0
replace is_employed = 1 if R703_A == 1 | R705 == 1

* 4. Define Construction Sector
* Assuming '5' is the code for Construction in R706 (Check codebook)
gen is_construction = 0
replace is_construction = 1 if is_employed == 1 & R706 == 5 

* --- CALCULATIONS ---

* A. Employment Rate (Share of working age individuals)
* We calculate the mean of 'is_employed' strictly within the working_age population
svy: mean is_employed, over(working_age)
* Look at the result for subpopulation '1' (True)

* B. Share of Employment in Construction
* We calculate the mean of 'is_construction' strictly within the employed population
svy: mean is_construction, over(is_employed)
* Look at the result for subpopulation '1' (True)



R1701 - R1708 (Food Insecurity Experience Scale / FIES): Ini adalah variabel emas di data Anda.

R1701: Khawatir tidak cukup makan.

R1706: Kehabisan makanan.

R1707: Lapar tapi tidak makan.

Penggunaan: Buat indeks FIES. Jika Gempa meningkatkan FIES, dan FIES berkorelasi dengan konflik, ini adalah strong mechanism.
