*! _retry: ulangi perintah sampai 5 kali (import dbase kadang gagal r(691) fread I/O error)
program define _retry
	version 19
	local i 0
	local rc 1
	while `rc' & `i' < 5 {
		cap noi `0'
		local rc = _rc
		local ++i
		if `rc' {
			di as err "[port 2b] percobaan `i' gagal (rc `rc'); ulangi"
			sleep 3000
		}
	}
	if `rc' error `rc'
end
