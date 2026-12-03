# BackupPilot AI v0.2.3

Experimentelles Open-Source-Portfolio-Projekt von STUDIO M360°. Lokale verschlüsselte Datensicherung mit Restic, Browser-Dashboard, Backup-Profilen, SQLite-Verlauf und Wiederherstellung. Keine Cloud-Pflicht, keine Python-Drittanbieterpakete zur Laufzeit.

## Start unter Windows
Python 3.10+ und Restic erforderlich. `start.bat` prüft das System, erkennt Restic außerhalb des PATH und bietet bei Bedarf die Installation über WinGet nach Freigabe an. Tkinter wird für native Ordnerdialoge benötigt. Keine Administratorrechte oder Sicherheitsänderungen vorgesehen.

- `start.bat`: lokales Dashboard (Loopback, Sitzungsschutz).
- `start.bat --check`: Komponentenprüfung.
- `start.bat --self-test`: echtes Backup, Check, Restore, SHA256-Vergleich und Bereinigung mit synthetischen Testdaten.
- `start.bat --worker "Profil"`: sichtbarer Hintergrund-Worker nach Passworteingabe; `--once` für einen Lauf.
- `start.bat --enable-autostart "Profil"`: Benutzerautostart mit Passworteingabe; `--disable-autostart` entfernt diesen.
- `start.bat --archive`: Vorschau und Bestätigung für alte Installationspakete.
- `start.bat --publication-check`: lokale Prüfung vor Veröffentlichung (Details in PUBLISHING.md).
- `start.bat --git-sync`: origin prüfen, fetch, Status; kein Merge.
- `start.bat --git-push`: sauberer Arbeitsbaum, Veröffentlichungsscan und ausdrückliche Bestätigung; kein Force-Push.
- `start.bat --download-release TAG SHA256`: expliziter Download mit separat vertrauenswürdig beschaffter SHA256, keine automatische Ausführung.

Quell- und Zielordner trennen. Restore ausschließlich in einen separaten leeren Ordner. Passwort separat verwahren; ohne Passwort kein Restore. Profile und Verlauf liegen außerhalb des Repositories. Zeitplanung benötigt laufenden Server oder Worker; Autostart verlangt Passwort nach Anmeldung. Kein unbeaufsichtigter Start vor Anmeldung. Keine automatische Retention oder Löschung. Keine Ollama-Anbindung. Nur Backup meldet tatsächliche Restic-Prozentwerte, Restore zeigt Laufzeit.

## Aktualisierung und Lizenz
Lokales geprüftes ZIP außerhalb des Repository entpacken; Anwendung schließen und Installer starten. Konflikte blockieren, bekannte Dateien werden gesichert und bei abgefangenem Fehler zurückgerollt. Kein universeller AutoFix. Kein garantierter Schutz bei Stromausfall. MIT-Lizenz für eigenen Quellcode, Original-Logo/Markenkennzeichen ausgenommen. Restic separat installiert und lizenziert. Siehe LICENSE, DISCLAIMER.md, PRIVACY.md, SECURITY.md und PUBLISHING.md. Keine zugesicherte Eignung oder Supportleistung; zwingendes Recht bleibt unberührt. Vor produktivem Einsatz eigene Wiederherstellungstests durchführen.

## Release Candidate 0.2.3
Vor Veröffentlichung `start.bat --release-check` ausführen. Gitleaks (offizielles Release, lokal installiert und im PATH) ist erforderlich; ohne Scanner bleibt die Freigabe blockiert. Der Bericht enthält nur Status und Dateinamen, keine Scanner-Rohdaten. Manuelle Prüfung bleibt erforderlich. Keine automatische Veröffentlichung.

`start.bat --manual-review` prüft zusätzlich Root-Dokumente und zählt öffentlich sichtbare Commit-E-Mail-Adressen (ohne Werte auszugeben). Unterschiede müssen manuell bewertet werden.

`start.bat --final-review`: lokale Prüfübersicht mit SHA256 der Kandidaten, Lizenztext-Erkennung und Datenschutzstatus; keine Veröffentlichung.
