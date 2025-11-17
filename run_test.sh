# If running on Windows PowerShell, run the PowerShell end-to-end tests
if [ "$(uname -s 2>/dev/null || echo MINGW)" = "MINGW" ] || [ "$OS" = "Windows_NT" ]; then
  powershell -File run_test.ps1
else
  python -m pytest -q
fi
