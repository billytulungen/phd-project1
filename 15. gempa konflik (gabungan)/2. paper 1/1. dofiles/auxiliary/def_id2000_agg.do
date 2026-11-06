local reg "1302"

	foreach kec in "010" "020" "030" "050" "060" "070" "080" "090" "100" "110" {
		qui replace id2000_agg = `reg'`kec'000 ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)		
		qui replace nm2000_agg = "Region-kec `reg'`kec'" ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)
	}
	
local reg "1303"

	foreach kec in "010" "020" "030" "040" "050" "060" "070" "080" "090" "100" ///
				   "110" "120" "130" "140" {
		qui replace id2000_agg = `reg'`kec'000 ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)		
		qui replace nm2000_agg = "Region-kec `reg'`kec'" ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)
	}
	
local reg "1304"

	foreach kec in "010" "020" "030" "040" "050" "060" "070" "080" "090" "100" ///
				   "110" {
		qui replace id2000_agg = `reg'`kec'000 ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)		
		qui replace nm2000_agg = "Region-kec `reg'`kec'" ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)
	}
	
local reg "1305"

	foreach kec in "010" "020" "030" "040" "050" "060" "070" "080" "090" "100" ///
				   "110" {
		qui replace id2000_agg = `reg'`kec'000 ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)		
		qui replace nm2000_agg = "Region-kec `reg'`kec'" ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)
	}	
	
* 1306 - none for now

local reg "1307"

	foreach kec in "010" "020" "040" "050" "080" "100" "110" {
		qui replace id2000_agg = `reg'`kec'000 ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)		
		qui replace nm2000_agg = "Region-kec `reg'`kec'" ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)
	}
	
local reg "1308"

	foreach kec in "030" {
		qui replace id2000_agg = `reg'`kec'000 ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)		
		qui replace nm2000_agg = "Region-kec `reg'`kec'" ///
			if inrange(id2000,`reg'`kec'001,`reg'`kec'999)
	}	