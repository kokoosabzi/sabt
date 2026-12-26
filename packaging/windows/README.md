# SABT Windows installer

The installer is built on a Windows GitHub Actions runner. PyInstaller bundles the Python runtime and application dependencies; Inno Setup creates the per-user SABT-Setup.exe installer.

## Build

Run the SABT Windows installer workflow manually from GitHub Actions, or push a change to main that touches the application, migrations, packaging files, or this workflow.

The workflow builds the application directory, compiles the installer, silently installs it, checks migrations and first-admin status, verifies Health and Portal startup and stop/PID cleanup, uninstalls, and verifies that the user's SQLite database remains intact.

The resulting workflow artifact is named SABT-Windows-Setup-<run number> and contains SABT-Setup.exe.

## User data and security

- Program files: %LOCALAPPDATA%\Programs\SABT
- Database, logs, runtime PID, and backups: %LOCALAPPDATA%\SABT
- Uninstall deliberately preserves the database and backups.
- The server binds only to 127.0.0.1:8000; LAN access is not enabled.
- This build is not code-signed. Windows SmartScreen may show an unknown-publisher warning.
- Windows 10/11 x64 only. No separate Python installation or internet connection is required for normal local startup.

## First run

1. Run SABT-Setup.exe.
2. From the Start menu, run Create initial administrator and complete the interactive prompts. Use a strong password of at least 12 characters.
3. Run SABT to start the local server and open http://127.0.0.1:8000/portal/.
4. Use Stop SABT before maintenance or offline restore.

The administrator shortcut opens a terminal because the initial password is entered interactively and must not be stored in installer arguments or logs.
