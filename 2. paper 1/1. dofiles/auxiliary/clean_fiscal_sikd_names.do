replace region = "Nanggroe Aceh Darussalam" ///
	if inlist(region,"Aceh","DI Aceh","Daerah Istimewa Aceh","NAD", ///
					 "Nanggroe Aceh Darusalam","Di Aceb","Di Aceh") ///
	   & region_type == "Prop."	   
	
replace region = "Kepulauan Bangka-Belitung" ///
	if region == "Bangka Belitung" & region_type == "Prop."

replace region = "Bukittinggi" ///
	if inlist(region,"Bukit Tinggi","B.Tinggi") & region_type == "Kota"

replace region = "Lubuklinggau" ///
	if region == "Lubuk Linggau" & region_type == "Kota"

replace region = "Palangkaraya" ///
	if region == "Palangka Raya" & region_type == "Kota"

replace region = "Parepare" ///
	if inlist(region,"Pare-Pare","Pare - Pare") & region_type == "Kota"

replace region = "Kep. Siau Tagulandang Biaro" ///
	if region == "Kepulauan Sitaro" & region_type == "Kab."

replace region = "Labuhan Batu" ///
	if region == "Labuhanbatu" & region_type == "Kab."

replace region = "Labuhan Batu Selatan" ///
	if region == "Labuhanbatu Selatan" & region_type == "Kab."

replace region = "Labuhan Batu Utara" ///
	if region == "Labuhanbatu Utara" & region_type == "Kab."
	
replace region = "Mahakam Hulu" ///
	if region == "Mahakam Ulu" & region_type == "Kab."

replace region = "Ogan Komering Ulu Selatan" ///
	if region == "OKU Selatan" & region_type == "Kab."

replace region = "Ogan Komering Ulu Timur" ///
	if region == "OKU Timur" & region_type == "Kab."
	
replace region = "Pangkajene Kepulauan" ///
	if region == "Pangkajene dan Kepulauan" & region_type == "Kab."

replace region = "Kepulauan Sangihe" ///
	if region == "Sangihe" & region_type == "Kab."

replace region = "Kepulauan Sangihe" ///
	if region == "Kep. Sangihe" & region_type == "Kab."	
	
replace region = "Karo" if region == "Tanah Karo" & region_type == "Kab."

replace region = "Tojo Una-Una" ///
	if region == "Tojo Una Una" & region_type == "Kab."

replace region = "Toli-Toli" if region == "Tolitoli" & region_type == "Kab."

replace region = "Kepulauan Tidore" ///
	if region == "Tidore Kepulauan" & region_type == "Kota"
	
replace region = "Pidie" ///
	if region == "Aceh Pidie" & region_type == "Kab."
	
replace region = "Banjarbaru" ///
	if region == "Banjar Baru" & region_type == "Kota"	
	
replace region = "Bau-bau" ///
	if region == "Bau-Bau" & region_type == "Kota"	
	
replace region = "Bintan" ///
	if inlist(region,"Bintan (Kepulauan Riau)","Kepulauan Riau","Riau. K" ///
					 "Riau Kepulauan","Riau. Kepulauan","Riau Kepulauan") ///
					 & region_type == "Kab."	
		
replace region = "Bolaang Mongondow" ///
	if region == "Bolaang Mangondow" & region_type == "Kab."	
	
replace region = "DI Yogyakarta" ///
	if inlist(region,"DI Jogjakarta","DI Jogyakarta","Yogyakarta","Di Yogya") ///
	& region_type == "Prop."
	
replace region = "DKI Jakarta" ///
	if region == "Dki Jakarta" & region_type == "Prop."
	
replace region = "Jawa Barat" ///
	if region == "Jabar" & region_type == "Prop."
	
replace region = "Jawa Tengah" ///
	if region == "Jateng" & region_type == "Prop."

replace region = "Jawa Timur" ///
	if region == "Jatim" & region_type == "Prop."
	
replace region = "Kalimantan Barat" ///
	if region == "Kalbar" & region_type == "Prop."

replace region = "Kalimantan Tengah" ///
	if region == "Kalteng" & region_type == "Prop."

replace region = "Kalimantan Selatan" ///
	if region == "Kalsel" & region_type == "Prop."

replace region = "Kalimantan Timur" ///
	if region == "Kaltim" & region_type == "Prop."
	
replace region = "Sulawesi Utara" ///
	if region == "Sulut" & region_type == "Prop."

replace region = "Sulawesi Tengah" ///
	if region == "Sulteng" & region_type == "Prop."

replace region = "Sulawesi Selatan" ///
	if region == "Sulsel" & region_type == "Prop."

replace region = "Sulawesi Tenggara" ///
	if region == "Sultra" & region_type == "Prop."
	
replace region = "Nusa Tenggara Barat" ///
	if region == "Ntb" & region_type == "Prop."

replace region = "Nusa Tenggara Timur" ///
	if region == "Ntt" & region_type == "Prop."
	
replace region = "Papua" ///
	if region == "Irja" & region_type == "Prop."
	
replace region = "Yogyakarta" if region == "Jogyakarta"	& region_type == "Kota"
	
replace region = "Dharmasraya" ///
	if region == "Dharmas Raya" & region_type == "Kab."		
	
replace region = "Fakfak" ///
	if inlist(region,"Fak Fak","Fak-Fak","Fak - Fak") & region_type == "Kab."	
	
replace region = "Gowa" ///
	if region == "G o w a" & region_type == "Kab."		

replace region = "Papua" if region == "Irian Jaya" & region_type == "Prop."	
	
replace region = "Papua Barat" ///
	if inlist(region,"Irian Jaya Barat","Irian JayaBarat") ///
	& region_type == "Prop."		
	
replace region_type = "Kab." if region == "Kab.Humbang Hasundutan"	
	
replace region = "Humbang Hasundutan" ///
	if region == "Kab.Humbang Hasundutan" & region_type == "Kab."		

replace region_type = "Kab." if region == "Kab.Seluma"
	
replace region = "Seluma" ///
	if region == "Kab.Seluma" & region_type == "Kab."		
	
replace region = "Konawe" ///
	if inlist(region,"Kendari","Konawe (Kendari)") & region_type == "Kab."			
	
replace region = "Kep. Siau Tagulandang Biaro" ///
	if region == "Kepulauan Siau Tagulandang Biaro" & region_type == "Kab."			
	
replace region = "Kotabaru" ///
	if region == "Kota Baru" & region_type == "Kab."		
	
replace region = "Kutai Kartanegara" ///
	if region == "Kutai" & region_type == "Kab."		
	
replace region = "Limapuluh Kota" ///
	if region == "Lima Puluh Kota" & region_type == "Kab."		
	
replace region = "Maros" ///
	if region == "M a r o s" & region_type == "Kab."		
	
replace region = "Halmahera Barat" ///
	if region == "Maluku Utara" & region_type == "Kab."		
	
replace region = "Kepulauan Meranti" ///
	if region == "Meranti" & region_type == "Kab."		
	
replace region = "Pakpak Bharat" ///
	if region == "Pakpak Barat" & region_type == "Kab."		
	
replace region = "Parepare" ///
	if region == "Pare-pare" & region_type == "Kota"	
	
replace region = "Parigi Moutong" ///
	if region == "Parigi Mautong" & region_type == "Kab."		
	
replace region = "Paser" ///
	if region == "Pasir" & region_type == "Kab."		
	
replace region = "Polewali Mandar" ///
	if inlist(region,"Polewali Mamasa","Polmas") & region_type == "Kab."	
	
replace region = "Probolinggo" ///
	if region == "Probollinggo" & region_type == "Kota"		
	
replace region = "Buru" ///
	if region == "Pulau Buru" & region_type == "Kab."			
	
replace region = "Kepulauan Riau" ///
	if region == "Riau Kepulauan" & region_type == "Prop."		
	
replace region = "Kepulauan Sangihe" ///
	if region == "Sangihe Talaud" & region_type == "Kab."		
	
replace region = "Sawahlunto" ///
	if region == "Sawah Lunto" & region_type == "Kota"	
	
replace region = "Sijunjung" ///
	if inlist(region,"Sawah Lunto Sijunjung","Sawahlunto Sijunjung", ///
		"S.Lunto Sij") ///
	 & region_type == "Kab."		
	
replace region = "Kepulauan Selayar" ///
	if region == "Selayar" & region_type == "Kab."		
	
replace region = "Serdang Bedagai" ///
	if region == "Serdang Berdagai" & region_type == "Kab."	
	
replace region = "Simeulue" ///
	if region == "Simeuleu" & region_type == "Kab."		
	
replace region_type = "Kota" ///
	if region == "Subulussalam"	& region_type == "Kab."		
	
replace region = "Sumatera Barat" ///
	if inlist(region,"Sumatra Barat","Sumbar") & region_type == "Prop."	
	
replace region = "Sumatera Selatan" ///
	if inlist(region,"Sumatra Selatan","Sumsel") & region_type == "Prop."		
	
replace region = "Sumatera Utara" ///
	if inlist(region,"Sumatra Utara","Sumut") & region_type == "Prop."		
	
replace region = "Toli-Toli" ///
	if inlist(region,"Toli-toli","Toli Toli","Buol Toli-Toli") ///
	& region_type == "Kab."		
	
replace region = "Kepulauan Yapen" ///
	if region == "Yapen Waropen" & region_type == "Kab."	
	
replace region = "Timor Tengah Selatan" ///
	if inlist(region,"Timtengsel","Timur Tengah Selatan") ///
	& region_type == "Kab."
	
replace region = "Timor Tengah Utara" ///
	if inlist(region,"Timtengut","Timur Tengah Utara") ///
	& region_type == "Kab."	
	
replace region = "Pangkajene Kepulauan" ///
	if region == "Pangkep" & region_type == "Kab."

replace region = "Sidenreng Rappang" ///
	if region == "Sidrap" & region_type == "Kab."

replace region = "Ogan Komering Ilir" ///
	if region == "Ogan Kemiling Ilir" & region_type == "Kab."

replace region = "Ogan Komering Ulu" ///
	if region == "Ogan Kemiling Ulu" & region_type == "Kab."	
	
replace region = "Makassar" ///
	if region == "Makasar" & region_type == "Kota"
	
replace region = "Limapuluh Kota" ///
	if inlist(region,"Limapuluh Koto","50 Kota") & region_type == "Kab."
	
replace region = "Makassar" ///
	if region == "Ujung Pandang" & region_type == "Kota"
	
replace region = "Banggai Kepulauan" ///
	if region == "Banggai Kep." & region_type == "Kab."
	
replace region = "Kotawaringin Barat" ///
	if region == "Kota Waringin Barat" & region_type == "Kab."
	
replace region = "Kotawaringin Timur" ///
	if region == "Kota Waringin Timur" & region_type == "Kab."	
	
replace region = "Boalemo" ///
	if region == "Bualemo" & region_type == "Kab."
	
replace region = "Bolaang Mongondow" ///
	if region == "Bolmong" & region_type == "Kab."
	
replace region = "Lhokseumawe" ///
	if region == "Loksumawe" & region_type == "Kota"
	
replace region = "Tanjung Jabung Barat" ///
	if inlist(region,"Tanjung Jabung","Tg.Jabung") & region_type == "Kab."
	
replace region = "Penajam Paser Utara" ///
	if region == "Penajem Paser Utara" & region_type == "Kab."	
	
replace region = "Paniai" ///
	if region == "Piniai" & region_type == "Kab."
	
replace region = "Rote Ndao" ///
	if region == "Rote-Ndao" & region_type == "Kab."
	
replace region = "Pontianak" ///
	if region == "Mempawah" & region_type == "Kab."
	* Name change: https://id.wikipedia.org/wiki/Kabupaten_Mempawah	
	
replace region_type = "Kota" if region == "Ambon" & region_type == "Kab."

replace region = "Bandar Lampung" ///
	if region == "B. Lampung" & region_type == "Kota"
	
replace region = "Bengkulu Selatan" ///
	if region == "B. Selatan" & region_type == "Kab."
	
replace region = "Bengkulu Utara" ///
	if region == "B. Utara" & region_type == "Kab."
	
replace region = "Banggai Kepulauan" ///
	if region == "Banggai Kep" & region_type == "Kab."
	
replace region = "Barito Selatan" ///
	if region == "Barito Sel" & region_type == "Kab."
	
replace region = "Barito Utara" ///
	if region == "Barito Ut" & region_type == "Kab."
	
replace region = "Bolaang Mongondow" ///
	if region == "Bolmang" & region_type == "Kab."
	
replace region = "Gunung Kidul" ///
	if region == "Gn.Kidul" & region_type == "Kab."
	
replace region = "Hulu Sungai Selatan" ///
	if region == "H.S. Selatan" & region_type == "Kab."
	
replace region = "Hulu Sungai Tengah" ///
	if region == "H.S. Tengah" & region_type == "Kab."
	
replace region = "Hulu Sungai Utara" ///
	if region == "H.S.Utara" & region_type == "Kab."
	
replace region = "Halmahera Tengah" ///
	if region == "Halteng" & region_type == "Kab."	
	
replace region = "Jembrana" ///
	if region == "Jemerana" & region_type == "Kab."
	
replace region = "Kotawaringin Barat" ///
	if region == "Kobar" & region_type == "Kab."
	
replace region = "Kotawaringin Timur" ///
	if region == "Kotim" & region_type == "Kab."
	
replace region = "Kuantan Singingi" ///
	if region == "Kuantan S." & region_type == "Kab."
	
replace region = "Lampung Barat" ///
	if region == "Lam Barat" & region_type == "Kab."
	
replace region = "Lampung Selatan" ///
	if region == "Lam Selatan" & region_type == "Kab."
	
replace region = "Lampung Tengah" ///
	if region == "Lam Tengah" & region_type == "Kab."
	
replace region = "Lampung Timur" ///
	if region == "Lam Timur" & region_type == "Kab."
	
replace region = "Lampung Utara" ///
	if region == "Lam Utara" & region_type == "Kab."
	
replace region = "Lembata" ///
	if region == "Lembata Tim" & region_type == "Kab."
	
replace region = "Musi Banyuasin" ///
	if region == "M. Banyuasin" & region_type == "Kab."

replace region = "Musi Rawas" ///
	if region == "M. Rawas" & region_type == "Kab."
	
replace region = "Bungo" ///
	if region == "M.Bungo" & region_type == "Kab."
	
replace region = "Halmahera Barat" ///
	if region == "Mal. Utara" & region_type == "Kab."
	
replace region = "Maluku Tengah" ///
	if region == "Mal. Tengah" & region_type == "Kab."
	
replace region = "Maluku Tenggara" ///
	if region == "Mal. Tenggara" & region_type == "Kab."
	
replace region = "Kepulauan Mentawai" ///
	if region == "Mentawai" & region_type == "Kab."
	
replace region_type = "Kota" if region == "Metro" & region_type == "Kab."	
	
replace region = "Muaro Jambi" ///
	if region == "Muara Jambi" & region_type == "Kab."
	
replace region = "Ogan Komering Ilir" ///
	if region == "Oki" & region_type == "Kab."
	
replace region = "Ogan Komering Ulu" ///
	if region == "Oku" & region_type == "Kab."
	
replace region = "Pangkal Pinang" ///
	if region == "P. Pinang" & region_type == "Kota"
	
replace region = "Padang Panjang" ///
	if region == "P.Panjang" & region_type == "Kota"
	
replace region = "Padang Pariaman" ///
	if region == "P.Pariaman" & region_type == "Kab."
	
replace region = "Pematang Siantar" ///
	if region == "P.Siantar" & region_type == "Kota"
	
replace region = "Pesisir Selatan" ///
	if region == "Pes.Selatan" & region_type == "Kab."
	
replace region = "Merangin" ///
	if region == "S.Bangko" & region_type == "Kab."
	
replace region = "Aceh Singkil" ///
	if region == "Singkil" & region_type == "Kab."
	
replace region = "Tanjung Balai" ///
	if region == "T.Balai" & region_type == "Kota"
	
replace region = "Tebing Tinggi" ///
	if region == "T.Tinggi" & region_type == "Kota"
	
replace region = "Tapanuli Selatan" ///
	if region == "Tapsel" & region_type == "Kab."
	
replace region = "Tapanuli Tengah" ///
	if region == "Tapteng" & region_type == "Kab."
	
replace region = "Tapanuli Utara" ///
	if region == "Taput" & region_type == "Kab."
	
replace region = "Karimun" ///
	if region == "Tb. Karimun" & region_type == "Kab."
	
replace region_type = "Kota" if region == "Ternate" & region_type == "Kab."	
	
replace region = "Tulang Bawang" ///
	if region == "Tlg Bawang" & region_type == "Kab."
	
replace region = "Yogyakarta" ///
	if region == "Yogya" & region_type == "Kota"
	
replace region = "Toba Samosir" ///
	if region == "Toba Simosir" & region_type == "Kab."

replace region = "Mandailing Natal" ///
	if region == "M.Natal" & region_type == "Kab."
	
replace region = "Gunung Sitoli" ///
	if region == "Gunungsitoli" & region_type == "Kota"	
	
replace region = "Maluku Tenggara Barat" ///
	if region == "Kepulauan Tanimbar" & region_type == "Kab."
	
replace region = "Mamuju Utara" ///
	if region == "Pasangkayu" & region_type == "Kab."
	
replace region = "Toli-Toli" ///
	if region == "Toli -Toli" & region_type == "Kab."
	
replace region = subinstr(region,"  "," ",.)	


	
 	
