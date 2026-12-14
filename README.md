# NetSentinel Desktop

NetSentinel is a native Windows desktop application for authorized TCP port checks. It opens as a standalone PySide6 window—no browser, website, or VS Code window is required. The dashboard includes scan activity, port-state distribution, recent history, local interface details, and PDF export.

## Open the app

Double-click `NetSentinel.exe` or `Open NetSentinel.vbs` to launch the desktop app without a console window or Python installation.

To run from source or rebuild the executable, double-click `Install NetSentinel.bat`. You can also launch from PowerShell:

```powershell
.\.venv\Scripts\python.exe app.py
```

To rebuild the standalone executable, double-click `Build NetSentinel EXE.bat`. The output is `NetSentinel.exe` in this folder.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## Demo account

- Email: `demo@example.com`
- Password: `demopassword`
- The desktop sign-in dialog also provides an **Open demo workspace** button.

## Detailed Project Documentation

The detailed Word report is at `documentation\NetSentinel_Detailed_Project_Report.docx`.

## Safety

By default, scanning is restricted to `localhost`, `127.0.0.1`, and `::1`. Additional explicitly authorized private lab targets can be provided through `NETSENTINEL_AUTHORIZED_TARGETS`. Public IP addresses are rejected.

Example:

```powershell
$env:NETSENTINEL_AUTHORIZED_TARGETS="localhost,127.0.0.1,::1,192.168.1.10"
.\.venv\Scripts\python.exe app.py
```

The SQLite database is stored at `database\netsentinel.db`. The packaged executable uses this project database, preserving scan history. Only scan systems you own or have explicit permission to test.
