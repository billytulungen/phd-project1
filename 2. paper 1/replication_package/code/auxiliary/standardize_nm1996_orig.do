
foreach d in "A L E N" "B A Y U A" "S A R I A K" "J A M B A K" "S A D A R" ///
			 "B I L A" "S U M O" "O K H I M" "A R A" "S A W A" "B I R A" ///
			 "D A L K O" "" "" "" "" "" "" {
	replace nm1996_orig = subinstr(nm1996_orig," ","",.) if nm1996_orig == "`d'"
}

foreach d in "DANGBET/TINGGILBET" "GIMORIT/PUBET" "ALFALIN/JINDAK" "JAMBUL/BABE" ///
			 "YAURIA/WAMBRU" "NIKOAME/NIGOLOME" "KILUMRULU/KILULUMO" {
	replace nm1996_orig = substr(nm1996,strpos(nm1996,"/")+1,.) ///
		if nm1996_orig == "`d'"
}



foreach v in nm1996_orig {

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
	


replace nm1996_orig = "CIPAR PARE" if nm1996_orig == "SKP-B SP II/CIPAR PARE"
replace nm1996_orig = "MUKTI MAKMUR" if nm1996_orig == "SKP-B SP I/MUKTI MAKMUR"
replace nm1996_orig = "SEPADAN" if nm1996_orig == "SKP-B SP IV/SEPADAN"
replace nm1996_orig = "SUKAMULIA BD / S.IYU" if nm1996_orig == "SUKAMULIA/UPAH"
replace nm1996_orig = "GEULUMPANG PAYONG" if nm1996_orig == "GEULUMPANG PAYUNG"
replace nm1996_orig = "SEULEUMAK" if nm1996_orig == "SELEMAK"
replace nm1996_orig = "UJUNG TARING" if nm1996_orig == "UMAH TARING"
replace nm1996_orig = "AFD.II BUKET" if nm1996_orig == "AFD.II BUKIT"
replace nm1996_orig = "ALUE GADENG SATU" if nm1996_orig == "PERKEBUNAN ALUE GADING I"
replace nm1996_orig = "ALUE GADENG DUA" if nm1996_orig == "PERKEBUNAN ALUE GADING II"
replace nm1996_orig = "BAYEUN" if nm1996_orig == "GP. BAYEUM"
replace nm1996_orig = "DATA CUT" if nm1996_orig == "DATAI CUT"
replace nm1996_orig = "UPT II PANCA" if nm1996_orig == "UPT. II PANCA"
replace nm1996_orig = "SUKA TANI (EX UPT.III JALIN)" if nm1996_orig == "UPT.III JALIN"
replace nm1996_orig = "BAK AGHU" if nm1996_orig == "BAK AGU"
replace nm1996_orig = "LEUTEUNG" if nm1996_orig == "LEUTUENG"
replace nm1996_orig = "SEUNEBOK DRIEN" if nm1996_orig == "SEUNEUBOK DRIEN"
replace nm1996_orig = "SEUNEBOK PUNTI" if nm1996_orig == "SEUNEUBOK PUNTI"
replace nm1996_orig = "BABAH LUENG" if nm1996_orig == "BABAH LUENG BERHANG"
replace nm1996_orig = "BLANG PAOH SATU" if nm1996_orig == "BLANG PAUH I"
replace nm1996_orig = "BLANG PAOH DUA" if nm1996_orig == "BLANG PAUH II"
replace nm1996_orig = "PUTOH DUA" if nm1996_orig == "GAMPONG PUTOH II"
replace nm1996_orig = "RANTAU SELAMAT" if nm1996_orig == "UPT II LAMI/GAGAK/RANTO SLAMET"
replace nm1996_orig = "KRUENG ITAM" if nm1996_orig == "UPT I LAMI /GAGAK/KRUNG ITAM"
replace nm1996_orig = "SUMBER DAYA" if nm1996_orig == "UPT III SUMBER DAYA"
replace nm1996_orig = "SIMPANG JAYA" if nm1996_orig == "UPT I SIMPANG JAYA"
replace nm1996_orig = "BATU RAJA" if nm1996_orig == "UPT II BATU RAJA"
replace nm1996_orig = "BUMI SARI" if nm1996_orig == "UPT IV KR TADU/BUMI SARI"
replace nm1996_orig = "BLANG NEUANG" if nm1996_orig == "BLANG NEUNANG"
replace nm1996_orig = "RUNDENG" if nm1996_orig == "RUNDING"
replace nm1996_orig = "BUKIT JAYA" if nm1996_orig == "BUKIT JAYA TRANS SPI/BUKITJAYA"
replace nm1996_orig = "SUMBER BATU" if nm1996_orig == "SUMBER BATU SP.II/SUMBER BATU"
replace nm1996_orig = "BATU JAYA" if nm1996_orig == "BATU JAYA SP.III/BATU JAYA"
replace nm1996_orig = "BLANG RAMEE" if nm1996_orig == "UPT I TEUNOM / BLANG RAMEE"
replace nm1996_orig = "WEU GAJAH" if nm1996_orig == "U P T II TEUNOM / WEU GAJAH"
replace nm1996_orig = "LAMTEH DAYAH" if nm1996_orig == "LAMTEUDAYAH"
replace nm1996_orig = "JULI SEUPENG/LAMPOH" if nm1996_orig == "SEUPENG LAMPOH"
replace nm1996_orig = "TAMBOI TANJONG" if nm1996_orig == "JULI TAMBO TANJONG"
replace nm1996_orig = "ALUE GLUMPANG SBL.K" if nm1996_orig == "ALUE GLUMPANG SBL K."
replace nm1996_orig = "COT KEUMUNING" if nm1996_orig == "COT KEUMUNENG"
replace nm1996_orig = "MATANG TEUNGOH LS" if nm1996_orig == "MATANG TEUNGOH LS."
replace nm1996_orig = "ALUE BILI GEULUMPANG" if nm1996_orig == "ALUE BILI GLUMPANG"
replace nm1996_orig = "MATANG CEUBREK" if nm1996_orig == "MATANG CEUBREY"
replace nm1996_orig = "ALUE ABEE" if nm1996_orig == "ALUE ABEI"
replace nm1996_orig = "TANJONG KLENG" if nm1996_orig == "TANJUNG KLENG"
replace nm1996_orig = "TEUPIN BEULANGAN" if nm1996_orig == "TEUPIN BLANGAN"
replace nm1996_orig = "AWAAI" if nm1996_orig == "AWA'AI"
replace nm1996_orig = "SILENJENG" if nm1996_orig == "SILONJANG"
replace nm1996_orig = "SALESE" if nm1996_orig == "SALESE (SALOSO)"
replace nm1996_orig = "SAMPEAN" if nm1996_orig == "SAMPEAN (POLDUNG)"
replace nm1996_orig = "SUGA SUGA/HUTA GODANG" ///
	if nm1996_orig == "GAB SUGA SUGA HUTA GADANG"
replace nm1996_orig = "GORAT PALLOMBUAN" if nm1996_orig == "SATAHI PARLOMBUAN GORAT"
replace nm1996_orig = "PERKEBUNAN TOLAN I/II" if nm1996_orig == "TOLAN SATU/DUA"
replace nm1996_orig = "SIDOMULYO" if nm1996_orig == "PERS SIDOMULYO"
replace nm1996_orig = "SUNGAI TAROLAT" if nm1996_orig == "PERS SEI TAROLAT"
replace nm1996_orig = "SUNGAI KASIH" if nm1996_orig == "PERS SEI KASIH"
replace nm1996_orig = "MERANTI" if nm1996_orig == "PERS MERANTI"
replace nm1996_orig = "PERKEBUNAN HALIMBE" if nm1996_orig == "PERS PERK HALIMBE"
replace nm1996_orig = "AIR HITAM" if nm1996_orig == "PERS AIR HITAM"
replace nm1996_orig = "DANO BALE" if nm1996_orig == "PERS DANO BALE"
replace nm1996_orig = "SIDOREJO" if nm1996_orig == "PERS SIDOREJO"
replace nm1996_orig = "SIRANDORUNG" if nm1996_orig == "SIRANDURUNG (SIRONDANG)"
replace nm1996_orig = "BUNTU MARAJA" if nm1996_orig == "BUNTU MARAJA (BANDAR MARAJA)"
replace nm1996_orig = "MUNTEI" if nm1996_orig == "MUNTEI (SIBERUT ULU)"
replace nm1996_orig = "SILAGUMA" if nm1996_orig == "SILAGUMA (SILACINAN TNG"
replace nm1996_orig = "MATOTONAN" if nm1996_orig == "SARAREKET ULU/MATOTONAN"
replace nm1996_orig = "KAMULYAN" if nm1996_orig == "KEMULYAN"
replace nm1996_orig = "KEMAWI" if nm1996_orig == "KENAWI"
replace nm1996_orig = "PAKUNDEN" if nm1996_orig == "PEKUNDEN"
replace nm1996_orig = "PULAU BUNGIN" if nm1996_orig == "P BUNGIN"
replace nm1996_orig = "LABUAN AJI" if nm1996_orig == "LAB AJI"
replace nm1996_orig = "LABUAN KURIS" if nm1996_orig == "LB KURIS"
replace nm1996_orig = "TELUK SANTONG" if nm1996_orig == "TL SANTONG"
replace nm1996_orig = "LABUAN BONTONG" if nm1996_orig == "LB BONTONG"
replace nm1996_orig = "LABUAN AJI" if nm1996_orig == "LB AJI"
replace nm1996_orig = "LABUAN JAMBU" if nm1996_orig == "LB JAMBU"
replace nm1996_orig = "REDONTENA" if nm1996_orig == "RENDOTENA"
replace nm1996_orig = "KENAWAN" if nm1996_orig == "KANAWAN"
replace nm1996_orig = "LAYAP BARU" if nm1996_orig == "TATAH LAYAP BARU"
replace nm1996_orig = "RIMBAYU III (EX UPT KT BNG 3)" ///
	if nm1996_orig == "UPT KOTA BANGUN III"
replace nm1996_orig = "RIMBAYU I (EX.UPT KOTA BANGUN" ///
	if nm1996_orig == "UPT KOTA BANGUN I"
replace nm1996_orig = "RIMBAYU II (EX UPT KOTA BNG II" ///
	if nm1996_orig == "UPT KOTA BANGUN II"
replace nm1996_orig = "LABANAN JAYA ( EX UPT)" if nm1996_orig == "UPT LABANAN (JAYA)"
replace nm1996_orig = "LABANAN MAKMUR (EX UPT)" if nm1996_orig == "UPT LABANAN (MAKMUR)"
replace nm1996_orig = "LABANAN MAKARTI (EX UPT)" if nm1996_orig == "UPT LABANAN (MAKARTI)"
replace nm1996_orig = "BUKIT HARAPAN" if nm1996_orig == "UPT WONGGARASI I/BUKIT HARAPAN"
replace nm1996_orig = "BOHUSAMI" if nm1996_orig == "UPT WONGGARASI I/BOHUSAMI"
replace nm1996_orig = "MOMALIA" if nm1996_orig == "MAMALIA"
replace nm1996_orig = "DAYOW" if nm1996_orig == "ONGGUNOI (DAYOW)"
replace nm1996_orig = "ADOW" if nm1996_orig == "TOROSIK (ADOW)"
replace nm1996_orig = "DOLODUO" if nm1996_orig == "DOLUDUO"
replace nm1996_orig = "TRANS.MAYAYAP" if nm1996_orig == "UPT. MAYAYAP"
replace nm1996_orig = "BAHOMAKMUR" if nm1996_orig == "UPT BAHODOPI SP. I"
replace nm1996_orig = "MAYA SARI" if nm1996_orig == "UPT MAYOA I (MAYA SARI)"
replace nm1996_orig = "KEUNO" if nm1996_orig == "UPT PIR TRANS I KEUNO"
replace nm1996_orig = "SIMALILI" if nm1996_orig == "TRANS TONGGOLOBIBI/SIMALILI"
replace nm1996_orig = "MODO" if nm1996_orig == "UPT MODO"
replace nm1996_orig = "PANNANRANG" if nm1996_orig == "PANANRANG"
replace nm1996_orig = "KALITATA" if nm1996_orig == "MALANGKE I/KALITATA"
replace nm1996_orig = "GIRIKUSUMA" if nm1996_orig == "MALANGKE II/GIRIKUSUMA"
replace nm1996_orig = "POMBAKKA" if nm1996_orig == "PONBAKKA"
replace nm1996_orig = "BERINGIN JAYA" if nm1996_orig == "LARA I/BERINGIN JAYA"
replace nm1996_orig = "MUKTI JAYA" if nm1996_orig == "LARA II/MUKTI JAYA"
replace nm1996_orig = "MEKAR SARI JAYA" if nm1996_orig == "LARA III/MEKAR SARI JAYA"
replace nm1996_orig = "MUKTI UTAMA" if nm1996_orig == "LARA IV/MUKTI UTAMA"
replace nm1996_orig = "HARAPAN" if nm1996_orig == "HARAPAN/KAMPUNG BARU"
replace nm1996_orig = "SAMASUNDU" if nm1996_orig == "SAMANSUMDU"
replace nm1996_orig = "SALUTIWO" if nm1996_orig == "UPT. SALUTIWO"
replace nm1996_orig = "TOPOYO II/K A B U B U" if nm1996_orig == "TOPOYO II"
replace nm1996_orig = "PIR BARAS SP I/BALANTI" if nm1996_orig == "UPT PIR BARAS SP I"
replace nm1996_orig = "PIR BARAS SP II/MOTU" if nm1996_orig == "UPT PIR BARAS SP II"
replace nm1996_orig = "BONGAYA" if nm1996_orig == "BUNGAYA"
replace nm1996_orig = "TRI WACU-WACU" if nm1996_orig == "UPT LAMB.UNIT I/TRI WACU-WACU"
replace nm1996_orig = "DAMPALA JAYA" if nm1996_orig == "UPT LAMB.UNIT II/DAMPALA JAYA"
replace nm1996_orig = "KARYA BAKTI" if nm1996_orig == "UPT LAMB.UNIT III/KARYA BAKTI"
replace nm1996_orig = "MARGA KARYA" if nm1996_orig == "UPT LAMB.UNIT IV/MARGA KARYA"
replace nm1996_orig = "KESSILAMPE" if nm1996_orig == "KASILAMPE"
replace nm1996_orig = "MOIIONGSEL" if nm1996_orig == "MOHONGSEL"
replace nm1996_orig = "KOIRYAKAM" if nm1996_orig == "KORIAKAM"
replace nm1996_orig = "SEULEUMAK MUDA" if nm1996_orig == "SEUNEBOK MUDA"
replace nm1996_orig = "LEUBUK PEMPENG" if nm1996_orig == "LUBUK PIMPIENG"
replace nm1996_orig = "INDERAPURA TENGAH" if nm1996_orig == "INDERAPURA TANGAH"
replace nm1996_orig = "TALONTAM" if nm1996_orig == "TALONTAM /TALANTAN ?"
replace nm1996_orig = "" if nm1996_orig == ""
replace nm1996_orig = "" if nm1996_orig == ""
replace nm1996_orig = "" if nm1996_orig == ""
replace nm1996_orig = "" if nm1996_orig == ""
replace nm1996_orig = "" if nm1996_orig == ""
replace nm1996_orig = "" if nm1996_orig == ""
replace nm1996_orig = "" if nm1996_orig == ""





























































