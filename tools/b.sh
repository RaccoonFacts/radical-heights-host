taskkill //F //IM RadicalHeights.exe >/dev/null 2>&1; sleep 7; rm -f mod/core.dll; cmd //c "mod\\build.bat core" 2>&1 | grep -E "error"; ls -la mod/core.dll; cp mod/core.dll guest/guest.dll
