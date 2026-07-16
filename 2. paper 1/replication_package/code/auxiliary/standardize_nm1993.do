
foreach d in "A L E N" "B A Y U A" "S A R I A K" "J A M B A K" "S A D A R" ///
			 "B I L A" "S U M O" "O K H I M" "R E U D E U P" "R A N T O" ///
			 "S A W A" "M O R A MO" "N A M U" "L A M B O O" "B I R A" "B O N E" ///
			 "D A H U" "B I D O A" "" "" "" "" "" "" "" {
	replace nm1993 = subinstr(nm1993," ","",.) if nm1993 == "`d'"
}

foreach d in "PERS KAMPUNG BARU" "PERS ASAM JAWA" "PERS BERINGIN JAYA" ///
			 "PERS PINANG DAMAI" "PERS TORGAMBA" "PERS TORGANDA" ///
			 "PERS KAMPUNG BARU" "PERS BINA RAGA" "PERS CENDANA" "PERS KARTINI" ///
			 "PERS AEK PAING" "PERS PULO PADANG" "" "" ""  "" "" ""  "" "" ""  {
	replace nm1993 = subinstr(nm1993,"PERS ","",.) if nm1993 == "`d'"
}

foreach d in "PERS.PONGKO" "PERS.KARONDANG" "PERS.BUNGA PATI" "PERS.BANTIMURUNG" ///
			 "PERS.MUKTISARI" "PERS.POREANG" "PERS.BANYUURIP" "PERS.LUMBEWE" ///
			 "PERS.BONEPUTE" "PERS.KOROMBUA" "PERS.MABONTA" "PERS.LERA" ///
			 "PERS.BAHARI" "PERS.TADULAKO" "PERS.BALAI KEMBANG" ///
			 "PERS.PANCA KARSA" "PERS.NON BLOK" "PERS.ALAM BUANA" ///
			 "PERS.MANUNGGAL" "PERS.KASINTUWU" "PERS.PEKALOA" "PERS.SOROAKO" ///
			 "PERS.WASUPONDA" "PERS.MIALLO" {
	replace nm1993 = subinstr(nm1993,"PERS.","",.) if nm1993 == "`d'"
}


  

foreach v in nm1993 {

	replace `v' = subinstr(`v',"SEI ","SUNGAI ",1) ///
		if substr(`v',1,4) == "SEI "
		
	replace `v' = subinstr(`v',"SEI.","SUNGAI ",1) ///
		if substr(`v',1,4) == "SEI."
		
	replace `v' = subinstr(`v',"TG ","TANJUNG ",1) ///
		if substr(`v',1,3) == "TG "
		
	replace `v' = subinstr(`v',"TG.","TANJUNG ",1) ///
		if substr(`v',1,3) == "TG."	
		
	replace `v' = subinstr(`v',"TJ ","TANJUNG ",1) ///
		if substr(`v',1,3) == "TJ "
		
	replace `v' = subinstr(`v',"TJ.","TANJUNG ",1) ///
		if substr(`v',1,3) == "TJ."		
		
	replace `v' = subinstr(`v',"PERK ","PERKEBUNAN ",1) ///
		if substr(`v',1,5) == "PERK "
		
	replace `v' = subinstr(`v',"PERK.","PERKEBUNAN ",1) ///
		if substr(`v',1,5) == "PERK."
		
	replace `v' = subinstr(`v',"KAMP.","KAMPUNG ",1) ///
		if substr(`v',1,5) == "KAMP."
		
	replace `v' = subinstr(`v',"PEM.","PEMATANG ",1) ///
		if substr(`v',1,4) == "PEM."	
		
	replace `v' = subinstr(`v',"SEUNEUBOK ","SEUNEBOK ",1)		
		
	replace `v' = subinstr(`v',"  "," ",.)		
	
}	


replace nm1993 = "CIPAR PARE" if nm1993 == "SKP-B SP II/CIPAR PARE"
**# Bookmark #1
replace nm1993 = "MUKTI MAKMUR" if nm1993 == "SKP-B SP I"

//replace nm1993 = "SKP-B SP I/MUKTI MAKMUR" if nm1993 == "SKP-B SP I"


replace nm1993 = "SEPADAN" if nm1993 == "SKP-B SP IV"
replace nm1993 = "SUKAMULIA BD / S.IYU" if nm1993 == "SUKAMULIA/UPAH"
replace nm1993 = "GEULUMPANG PAYONG" if nm1993 == "GEULUMPANG PAYUNG"
replace nm1993 = "SEULEUMAK" if nm1993 == "SELEMAK"
replace nm1993 = "UJUNG TARING" if nm1993 == "UMAH TARING"
replace nm1993 = "AFD.II BUKET" if nm1993 == "AFD.II BUKIT"
replace nm1993 = "ALUE GADENG SATU" if nm1993 == "PERKEBUNAN ALUE GADING I"
replace nm1993 = "ALUE GADENG DUA" if nm1993 == "PERKEBUNAN ALUE GADING II"
replace nm1993 = "BAYEUN" if nm1993 == "GP. BAYEUM"
replace nm1993 = "DATA CUT" if nm1993 == "DATAI CUT"
replace nm1993 = "UPT II PANCA" if nm1993 == "UPT. II PANCA"
replace nm1993 = "SUKA TANI (EX UPT.III JALIN)" if nm1993 == "UPT.III JALIN"
replace nm1993 = "BAK AGHU" if nm1993 == "BAK AGU"
replace nm1993 = "LEUTEUNG" if nm1993 == "LEUTUENG"
replace nm1993 = "SEUNEBOK DRIEN" if nm1993 == "SEUNEUBOK DRIEN"
replace nm1993 = "SEUNEBOK PUNTI" if nm1993 == "SEUNEUBOK PUNTI"
replace nm1993 = "BABAH LUENG" if nm1993 == "BABAH LUENG BERHANG"
replace nm1993 = "BLANG PAOH SATU" if nm1993 == "BLANG PAUH I"
replace nm1993 = "BLANG PAOH DUA" if nm1993 == "BLANG PAUH II"
replace nm1993 = "PUTOH DUA" if nm1993 == "GAMPONG PUTOH II"
replace nm1993 = "RANTAU SELAMAT" if nm1993 == "UPT II LAMI/GAGAK/RANTO SLAMET"
replace nm1993 = "KRUENG ITAM" if nm1993 == "UPT I LAMI /GAGAK/KRUNG ITAM"
replace nm1993 = "SUMBER DAYA" if nm1993 == "UPT III SUMBER DAYA"
replace nm1993 = "SIMPANG JAYA" if nm1993 == "UPT I SIMPANG JAYA"
replace nm1993 = "BATU RAJA" if nm1993 == "UPT II BATU RAJA"
replace nm1993 = "BUMI SARI" if nm1993 == "UPT IV KR TADU/BUMI SARI"
replace nm1993 = "BLANG NEUANG" if nm1993 == "BLANG NEUNANG"
replace nm1993 = "RUNDENG" if nm1993 == "RUNDING"
replace nm1993 = "BUKIT JAYA" if nm1993 == "BUKIT JAYA TRANS SPI/BUKITJAYA"
replace nm1993 = "SUMBER BATU" if nm1993 == "SUMBER BATU SP.II/SUMBER BATU"
replace nm1993 = "BATU JAYA" if nm1993 == "BATU JAYA SP.III/BATU JAYA"
replace nm1993 = "BLANG RAMEE" if nm1993 == "UPT I TEUNOM / BLANG RAMEE"
replace nm1993 = "WEU GAJAH" if nm1993 == "U P T II TEUNOM / WEU GAJAH"
replace nm1993 = "LAMTEH DAYAH" if nm1993 == "LAMTEUDAYAH"
replace nm1993 = "JULI SEUPENG/LAMPOH" if nm1993 == "SEUPENG LAMPOH"
replace nm1993 = "TAMBOI TANJONG" if nm1993 == "JULI TAMBO TANJONG"
replace nm1993 = "ALUE GLUMPANG SBL.K" if nm1993 == "ALUE GLUMPANG SBL K."
replace nm1993 = "COT KEUMUNING" if nm1993 == "COT KEUMUNENG"
replace nm1993 = "MATANG TEUNGOH LS" if nm1993 == "MATANG TEUNGOH LS."
replace nm1993 = "ALUE BILI GEULUMPANG" if nm1993 == "ALUE BILI GLUMPANG"
replace nm1993 = "MATANG CEUBREK" if nm1993 == "MATANG CEUBREY"
replace nm1993 = "ALUE ABEE" if nm1993 == "ALUE ABEI"
replace nm1993 = "TANJONG KLENG" if nm1993 == "TANJUNG KLENG"
replace nm1993 = "TEUPIN BEULANGAN" if nm1993 == "TEUPIN BLANGAN"
replace nm1993 = "AWAAI" if nm1993 == "AWA'AI"
replace nm1993 = "SILENJENG" if nm1993 == "SILONJANG"
replace nm1993 = "SALESE" if nm1993 == "SALESE (SALOSO)"
replace nm1993 = "SAMPEAN" if nm1993 == "SAMPEAN (POLDUNG)"
replace nm1993 = "SUGA SUGA/HUTA GODANG" ///
	if nm1993 == "GAB SUGA SUGA HUTA GADANG"
replace nm1993 = "GORAT PALLOMBUAN" if nm1993 == "SATAHI PARLOMBUAN GORAT"
replace nm1993 = "PERKEBUNAN TOLAN I/II" if nm1993 == "TOLAN SATU/DUA"
replace nm1993 = "SIDOMULYO" if nm1993 == "PERS SIDOMULYO"
replace nm1993 = "SUNGAI TAROLAT" if nm1993 == "PERS SEI TAROLAT"
replace nm1993 = "SUNGAI KASIH" if nm1993 == "PERS SEI KASIH"
replace nm1993 = "MERANTI" if nm1993 == "PERS MERANTI"
replace nm1993 = "PERKEBUNAN HALIMBE" if nm1993 == "PERS PERK HALIMBE"
replace nm1993 = "AIR HITAM" if nm1993 == "PERS AIR HITAM"
replace nm1993 = "DANO BALE" if nm1993 == "PERS DANO BALE"
replace nm1993 = "SIDOREJO" if nm1993 == "PERS SIDOREJO"
replace nm1993 = "SIRANDORUNG" if nm1993 == "SIRANDURUNG (SIRONDANG)"
replace nm1993 = "BUNTU MARAJA" if nm1993 == "BUNTU MARAJA (BANDAR MARAJA)"
replace nm1993 = "MUNTEI" if nm1993 == "MUNTEI (SIBERUT ULU)"
replace nm1993 = "SILAGUMA" if nm1993 == "SILAGUMA (SILACINAN TNG"
replace nm1993 = "MATOTONAN" if nm1993 == "SARAREKET ULU/MATOTONAN"
replace nm1993 = "KAMULYAN" if nm1993 == "KEMULYAN"
replace nm1993 = "KEMAWI" if nm1993 == "KENAWI"
replace nm1993 = "PAKUNDEN" if nm1993 == "PEKUNDEN"
replace nm1993 = "PULAU BUNGIN" if nm1993 == "P BUNGIN"
replace nm1993 = "LABUAN AJI" if nm1993 == "LAB AJI"
replace nm1993 = "LABUAN KURIS" if nm1993 == "LB KURIS"
replace nm1993 = "TELUK SANTONG" if nm1993 == "TL SANTONG"
replace nm1993 = "LABUAN BONTONG" if nm1993 == "LB BONTONG"
replace nm1993 = "LABUAN AJI" if nm1993 == "LB AJI"
replace nm1993 = "LABUAN JAMBU" if nm1993 == "LB JAMBU"
replace nm1993 = "REDONTENA" if nm1993 == "RENDOTENA"
replace nm1993 = "KENAWAN" if nm1993 == "KANAWAN"
replace nm1993 = "LAYAP BARU" if nm1993 == "TATAH LAYAP BARU"
replace nm1993 = "RIMBAYU III (EX UPT KT BNG 3)" ///
	if nm1993 == "UPT KOTA BANGUN III"
replace nm1993 = "RIMBAYU I (EX.UPT KOTA BANGUN" ///
	if nm1993 == "UPT KOTA BANGUN I"
replace nm1993 = "RIMBAYU II (EX UPT KOTA BNG II" ///
	if nm1993 == "UPT KOTA BANGUN II"
replace nm1993 = "LABANAN JAYA ( EX UPT)" if nm1993 == "UPT LABANAN (JAYA)"
replace nm1993 = "LABANAN MAKMUR (EX UPT)" if nm1993 == "UPT LABANAN (MAKMUR)"
replace nm1993 = "LABANAN MAKARTI (EX UPT)" if nm1993 == "UPT LABANAN (MAKARTI)"
replace nm1993 = "BUKIT HARAPAN" if nm1993 == "UPT WONGGARASI I/BUKIT HARAPAN"
replace nm1993 = "BOHUSAMI" if nm1993 == "UPT WONGGARASI I/BOHUSAMI"
replace nm1993 = "MOMALIA" if nm1993 == "MAMALIA"
replace nm1993 = "DAYOW" if nm1993 == "ONGGUNOI (DAYOW)"
replace nm1993 = "ADOW" if nm1993 == "TOROSIK (ADOW)"
replace nm1993 = "DOLODUO" if nm1993 == "DOLUDUO"
replace nm1993 = "TRANS.MAYAYAP" if nm1993 == "UPT. MAYAYAP"
replace nm1993 = "BAHOMAKMUR" if nm1993 == "UPT BAHODOPI SP. I"
replace nm1993 = "MAYA SARI" if nm1993 == "UPT MAYOA I (MAYA SARI)"
replace nm1993 = "KEUNO" if nm1993 == "UPT PIR TRANS I KEUNO"
replace nm1993 = "SIMALILI" if nm1993 == "TRANS TONGGOLOBIBI/SIMALILI"
replace nm1993 = "MODO" if nm1993 == "UPT MODO"
replace nm1993 = "PANNANRANG" if nm1993 == "PANANRANG"
replace nm1993 = "KALITATA" if nm1993 == "MALANGKE I/KALITATA"
replace nm1993 = "GIRIKUSUMA" if nm1993 == "MALANGKE II/GIRIKUSUMA"
replace nm1993 = "POMBAKKA" if nm1993 == "PONBAKKA"
replace nm1993 = "BERINGIN JAYA" if nm1993 == "LARA I/BERINGIN JAYA"
replace nm1993 = "MUKTI JAYA" if nm1993 == "LARA II/MUKTI JAYA"
replace nm1993 = "MEKAR SARI JAYA" if nm1993 == "LARA III/MEKAR SARI JAYA"
replace nm1993 = "MUKTI UTAMA" if nm1993 == "LARA IV/MUKTI UTAMA"
replace nm1993 = "HARAPAN" if nm1993 == "HARAPAN/KAMPUNG BARU"
replace nm1993 = "SAMASUNDU" if nm1993 == "SAMANSUMDU"
replace nm1993 = "SALUTIWO" if nm1993 == "UPT. SALUTIWO"
replace nm1993 = "TOPOYO II/K A B U B U" if nm1993 == "TOPOYO II"
replace nm1993 = "PIR BARAS SP I/BALANTI" if nm1993 == "UPT PIR BARAS SP I"
replace nm1993 = "PIR BARAS SP II/MOTU" if nm1993 == "UPT PIR BARAS SP II"
replace nm1993 = "BONGAYA" if nm1993 == "BUNGAYA"
replace nm1993 = "TRI WACU-WACU" if nm1993 == "UPT LAMB.UNIT I/TRI WACU-WACU"
replace nm1993 = "DAMPALA JAYA" if nm1993 == "UPT LAMB.UNIT II/DAMPALA JAYA"
replace nm1993 = "KARYA BAKTI" if nm1993 == "UPT LAMB.UNIT III/KARYA BAKTI"
replace nm1993 = "MARGA KARYA" if nm1993 == "UPT LAMB.UNIT IV/MARGA KARYA"
replace nm1993 = "KESSILAMPE" if nm1993 == "KASILAMPE"
replace nm1993 = "MOIIONGSEL" if nm1993 == "MOHONGSEL"
replace nm1993 = "KOIRYAKAM" if nm1993 == "KORIAKAM"
replace nm1993 = "SEULEUMAK MUDA" if nm1993 == "SEUNEBOK MUDA"
replace nm1993 = "LEUBUK PEMPENG" if nm1993 == "LUBUK PIMPIENG"
replace nm1993 = "PAYA BJ. BERAMAU" if nm1993 == "PAAYA BJ. BERAMAU"
replace nm1993 = "BAROH LANGSA LAMA" if nm1993 == "BARROH LANGSA LAMA"
replace nm1993 = "GLEE GOGO" if nm1993 == "GL GOGO"
replace nm1993 = "GAMPONG SIMPANG LHEE" if nm1993 == "GSM ONG SIMPANG LHEE"
replace nm1993 = "DAYAH BARO" if nm1993 == "DATAH BARO"
replace nm1993 = "SNB. NALAN" if nm1993 == "SNB. DALAM"
replace nm1993 = "BEVAK" if nm1993 == "BEUAK"
replace nm1993 = "SUKADAMAI" if nm1993 == "SPI.PIRSUS KR.PASE"
replace nm1993 = "RHENG BLUK" if nm1993 == "MNS RHEING"
replace nm1993 = "MATANG TEUNGOH AB." if nm1993 == "MATANG TEUNGOH AB"
replace nm1993 = "MNS MATANG TEUNGOH LT." if nm1993 == "MNS MATANG TEUNGOH"
replace nm1993 = "MEUNASAH DRIEN LB." if nm1993 == "MEUNASAH DRIEN"
replace nm1993 = "STAMPA" if nm1993 == "SITAMPA"
replace nm1993 = "SIDOKAN" if nm1993 == "SIDOKAN PANOMPUAN"
replace nm1993 = "RAWA SARI" if nm1993 == "RAWA SERI"
replace nm1993 = "BAHUNG SIBATU-BATU" if nm1993 == "BAHUNG SIBATU BATU"
replace nm1993 = "BULAN-BULAN" if nm1993 == "BULAN BULAN"
replace nm1993 = "LUBUK CUIK" if nm1993 == "LUBUK CUEK"
replace nm1993 = "SIGENDERANG" if nm1993 == "SEGEDERANG"
replace nm1993 = "RINO KAYO" if nm1993 == "RIMOKAYU"
replace nm1993 = "KAMPUNG MERDEKA" if nm1993 == "KP MERDEKA"
replace nm1993 = "RUMAH KABAN JAHE" if nm1993 == "KABAN JAHE"
replace nm1993 = "BHAKTI KARYA" if nm1993 == "BAKTI KARYA"
replace nm1993 = "KUDO-KUDO" if nm1993 == "KOEDO KOEDO"
replace nm1993 = "HILALANG" if nm1993 == "HILALANG INDRAPURA"
replace nm1993 = "PALANGAI GADANG" if nm1993 == "PELANGGAIAGADANG"
replace nm1993 = "NYIUR MALAMBAI" if nm1993 == "NYIUR MELAMBAI"
replace nm1993 = "PASIA PALANGAI" if nm1993 == "PASIA PALAGAI"
replace nm1993 = "AIA HAJI BARAT" if nm1993 == "AIR HAJI BARAT"
replace nm1993 = "PASA BK. AIA HAJI" if nm1993 == "PASAR BUKIT AIR HAJI"
replace nm1993 = "AIA HAJI TANGAH" if nm1993 == "AIR HAJI TENGAH"
replace nm1993 = "AIA HAJI TENGGARA" if nm1993 == "AIR HAJI TENGGARA"
replace nm1993 = "PASA AIA HAJI" if nm1993 == "PASAR AIR HAJI"
replace nm1993 = "PASA PUNGGASAN" if nm1993 == "PASAR PUNGGASAN"
replace nm1993 = "LAGAN HILIA PUNGGASAN" if nm1993 == "LAGAN HILIR PUNGGASAN"
replace nm1993 = "LAGAN MUDIAK PUNGGASAN" if nm1993 == "LAGAN MUDIK PUNGGASAN"
replace nm1993 = "PULAKAT" if nm1993 == "PULAKEK" ///
	& inrange(id1993,1301030000,1301040000)
replace nm1993 = "KOTO NAN IV.I." if nm1993 == "KOTO NAN IV.1" ///
	& inrange(id1993,1301030000,1301040000)
replace nm1993 = "KOTO NAN IV.II." if nm1993 == "KOTO NAN IV.2" ///
	& inrange(id1993,1301030000,1301040000)
replace nm1993 = "KOTO BARAPAK" if nm1993 == "KOTO BERAPAK" ///
	& inrange(id1993,1301030000,1301040000)
replace nm1993 = "TABIANG TAN SAIDI" if nm1993 == "TABING TAN SAIDI" ///
	& inrange(id1993,1301030000,1301040000)
replace nm1993 = "TALANG RJ. PELANG" if nm1993 == "TALANG RAJO PELANG" ///
	& inrange(id1993,1301030000,1301040000)
replace nm1993 = "PASIA LAWEH" if nm1993 == "PASIR LAWAS" ///
	& inrange(id1993,1301030000,1301040000)	
replace nm1993 = "TRT. TAMPATIAH PDG. GALUNDI" ///
	if nm1993 == "TERATAK TEMPATIH P.GALUNDI"
replace nm1993 = "DAYOW" if nm1993 == "TRANSLOK ONGGUNOI(DAYOW)"
replace nm1993 = "ADOW" if nm1993 == "TRANSLOK TOROSIK(ADOW)"
replace nm1993 = "TUYAT" if nm1993 == "PERSIAPAN TUYAT"
replace nm1993 = "TOY-TOY" if nm1993 == "TOI TOI"
replace nm1993 = "DAMAI MAKMUR" if nm1993 == "DAMAI MAKMUR (UPT BUNTA IV)"
replace nm1993 = "HEK JAYA MAKMUR" if nm1993 == "HER JAYAMAKMUR (UPT BUNTA V)"
replace nm1993 = "SAITI" if nm1993 == "SPD. SAITI (UPT BUNTA VI)"
replace nm1993 = "SUMBER MULYA" if nm1993 == "SUMBER MULYA (UPT BUNTAA III)"
replace nm1993 = "RANTAU JAYA" if nm1993 == "RANTAU JAYA (UPT BUNTA II)"
replace nm1993 = "TRANS.MAYAYAP" if nm1993 == "UPT.MARAYAP"
replace nm1993 = "LEMBAH TOMPOTIKA/UPT SAMAKU" if nm1993 == "UPT.SAMAKA"
replace nm1993 = "JAMOR JAYA" if nm1993 == "UPT PIR LEMBO IV(JAMOR JAYA)"
replace nm1993 = "PONTANGOA" if nm1993 == "UPT PIR LEMBO III(PONTANGOA)"
replace nm1993 = "PAAWARU" if nm1993 == "UPT PIR LEMBO II(PAAWARU)"
replace nm1993 = "KOROBONIE" if nm1993 == "UPT PIR LEMBO I (KOROBONDE)"
replace nm1993 = "BANGUN JAYA" if nm1993 == "UPT MAYOA IV (BANGUN JAYA)"
replace nm1993 = "PANDA JAYA" if nm1993 == "UPT MAYOA II (PANDAN JAYA)"
replace nm1993 = "MAYA JAYA" if nm1993 == "UPT MAYOA III (MAYA JAYA)"
replace nm1993 = "MAWOMBA" if nm1993 == "MOWOMBA"
replace nm1993 = "BATANG MATA SAPO" if nm1993 == "BATANG MATASAPO"
replace nm1993 = "MATTEKO" if nm1993 == "METTEKO"
replace nm1993 = "MANNANGKOKI" if nm1993 == "MANNONGKOKI"
replace nm1993 = "TAMALLAENG" if nm1993 == "TAMALLAYANG"
replace nm1993 = "PARAN BANOA" if nm1993 == "PARANG BANOA"
replace nm1993 = "BONTO BONTOA" if nm1993 == "BONTO-BONTOA"
replace nm1993 = "PACCINONGAN" if nm1993 == "PACINONGAN"
replace nm1993 = "PANDANG PANDANG" if nm1993 == "PANDANG-PANDANG"
replace nm1993 = "BAJI MANGNGAI" if nm1993 == "BAJI MANGAI"
replace nm1993 = "A'BULOSIBATANG" if nm1993 == "BULOSIBATANG"
replace nm1993 = "ADATONGENG" if nm1993 == "ADATONGANG"
replace nm1993 = "BORIMASUNGGU" if nm1993 == "BARIMASUNGGU"
replace nm1993 = "SOREANG" if nm1993 == "SAREANG"
replace nm1993 = "MAJANNANG" if nm1993 == "MAJAUNANG"
replace nm1993 = "MAGGENRANG" if nm1993 == "MANGGENRANG"
replace nm1993 = "LAMAKKABA" if nm1993 == "LAMAKKARABA"
replace nm1993 = "TANAH TENGA" if nm1993 == "TENGNGA-TENGNGA"
replace nm1993 = "LETTEKKO" if nm1993 == "LATTEKO"
replace nm1993 = "CARI GADING" if nm1993 == "CANRI GADING"
replace nm1993 = "PATANGNGA" if nm1993 == "PATANGA"
replace nm1993 = "AJALLASSE" if nm1993 == "AJALLESE"
replace nm1993 = "UNNYI" if nm1993 == "UNYI"
replace nm1993 = "TURUMAMAE" if nm1993 == "TURU MAME"
replace nm1993 = "WALENNAE" if nm1993 == "WALENNA"
replace nm1993 = "KEBO" if nm1993 == "KEBOPERS"
replace nm1993 = "SABBANG PARU" if nm1993 == "SABBAMPARU"
replace nm1993 = "DADEKO" if nm1993 == "PERS.DADEKO"
replace nm1993 = "BAUTU MATABBING" if nm1993 == "PERS.BUNTU MATABBING"
replace nm1993 = "RANTE ALANG" if nm1993 == "PERS.RANTE ALANG"
replace nm1993 = "RIWANG" if nm1993 == "PERS.RIWAN"
replace nm1993 = "LA'LOA" if nm1993 == "PERS LA'LOA"
replace nm1993 = "WARA" if nm1993 == "PERS.WARA"
replace nm1993 = "PADANGMA'BUD" if nm1993 == "MA'BUD"
replace nm1993 = "PADANG TUJU" if nm1993 == "PD TUJU"
replace nm1993 = "PADANG KAMBURI" if nm1993 == "PD KAMBURI"
replace nm1993 = "PADANG SUBUR" if nm1993 == "PD SUBUR"
replace nm1993 = "MARIO" if nm1993 == "PERS.MARIO"
replace nm1993 = "SASSA" if nm1993 == "PERS.SASSA"
replace nm1993 = "TAROBOK" if nm1993 == "PERS.TAROBOK"
replace nm1993 = "ROMPU" if nm1993 == "RAMPU"
replace nm1993 = "MULYASARI" if nm1993 == "MALYASARI"
replace nm1993 = "KADO" if nm1993 == "KA'DO"
replace nm1993 = "TABA" if nm1993 == "TA'BA"
replace nm1993 = "LELILEF WAIBULEN" if nm1993 == "LELILEF/WAIBULEN"
replace nm1993 = "LELILEF SAWAI" if nm1993 == "LELILEF/SAWAI"
replace nm1993 = "SEPOH/FRITU" if nm1993 == "SEPOH/FRITU SEPOH"
replace nm1993 = "PO EPE" if nm1993 == "POEPE"
replace nm1993 = "KULER (TUNAS BARU)" if nm1993 == "KULER"
replace nm1993 = "KAIZA" if nm1993 == "KEISA"
replace nm1993 = "SELIL" if nm1993 == "SEUL"
replace nm1993 = "KENYAM I" if nm1993 == "KENYAM SATU"
replace nm1993 = "KENYAM II" if nm1993 == "KENYAM DUA"
replace nm1993 = "PERIME" if nm1993 == "PIRIME"
replace nm1993 = "JOHSIRO" if nm1993 == "YOKSIRO"
replace nm1993 = "SALEWOK" if nm1993 == "SELEWOK"
replace nm1993 = "KOBEOSER" if nm1993 == "KOBO ESER"
replace nm1993 = "SKAMTO" if nm1993 == "SKANTO"
replace nm1993 = "MAKMUR" if nm1993 == "SUKA MAKMUR"
replace nm1993 = "KOPAS" if nm1993 == "SUNGAI KOPAS"
replace nm1993 = "NADORAS" if nm1993 == "SUNGAI NADORAS"
replace nm1993 = "SALOKAYU III" if nm1993 == "UPT SALOKAYU III"
replace nm1993 = "SALOKAYU IV" if nm1993 == "UPT SALOKAYU IV"
replace nm1993 = "BUNDE II" if nm1993 == "UPT BUNDE II"
replace nm1993 = "TOMMO IV" if nm1993 == "UPT TOMMO IV"
replace nm1993 = "POLO PANGALE II" if nm1993 == "UPT POLO PANGALE II"
replace nm1993 = "TINALI II" if nm1993 == "UPT TINALI II"
replace nm1993 = "" if nm1993 == ""
replace nm1993 = "" if nm1993 == ""
replace nm1993 = "" if nm1993 == ""
replace nm1993 = "" if nm1993 == ""




































































































































