"""Guards for the local dev/capture PowerShell scripts.

PowerShell 5.1 reads BOM-less scripts as ANSI, so shipped .ps1 files
must stay pure ASCII. The dev server must default to loopback; LAN
mode (phone preview) must disable the Werkzeug debugger. The capture
script must fail loudly when the dev server is down instead of
screenshotting an error page, and must use a throwaway browser
profile so a running Chrome/Edge cannot hijack the capture.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _read(name):
    return (ROOT / 'scripts' / name).read_bytes()


def test_powershell_scripts_are_ascii():
    for name in ('dev.ps1', 'capture.ps1'):
        _read(name).decode('ascii')  # raises on any non-ASCII byte


def test_dev_script_defaults_to_loopback_and_lan_disables_debugger():
    text = _read('dev.ps1').decode('ascii')
    assert '--host 127.0.0.1' in text
    lan_line = next(line for line in text.splitlines() if '--host 0.0.0.0' in line)
    assert '--no-debugger' in lan_line


def test_capture_script_checks_server_and_isolates_profile():
    text = _read('capture.ps1').decode('ascii')
    assert 'Invoke-WebRequest' in text
    assert '--user-data-dir=' in text
    assert '--virtual-time-budget=' in text
    assert '--hide-scrollbars' in text
    assert '$LASTEXITCODE' in text
