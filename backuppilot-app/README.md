# BackupPilot AI v0.2.3

Experimentelles Open-Source-Portfolio-Projekt von STUDIO M360°. Lokale verschlüsselte Datensicherung mit Restic, Browser-Dashboard, Backup-Profilen, SQLite-Verlauf und Wiederherstellung. Keine Cloud-Pflicht, keine Python-Drittanbieterpakete zur Laufzeit.

## Start unter Windows
Python 3.10+ und Restic erforderlich. `start.bat` prüft das System, erkennt Restic außerhalb des PATH und bietet bei Bedarf die Installation über WinGet nach Freigabe an. Tkinter wird für native Ordnerdialoge benötigt. Keine Administratorrechte oder Sicherheitsänderungen vorgesehen.

- `start.bat`: lokales Dashboard (Loopback, Sitzungsschutz). Das Betriebssystem wählt automatisch einen freien Port auf `127.0.0.1`. Die tatsächlich gebundene Adresse wird im Terminal ausgegeben und im Browser geöffnet. Andere laufende Programme bleiben unverändert.
- `start.bat --check-only` (weiterhin auch `--check`): Nur lokale Komponentenprüfung ohne Browser, Server, Installation oder Sicherung.
- `start.bat --no-browser`: Dashboard lokal starten und die Sitzungsadresse im Terminal ausgeben, ohne den Standardbrowser zu öffnen.
- `start.bat --help`: Alle Starteroptionen anzeigen. Der Starter prüft vorhandenes Python ab 3.10, verwendet bei Bedarf `python.exe` statt `py.exe` und installiert Python nicht.
- `start.bat --self-test`: echtes Backup, Check, Restore, SHA256-Vergleich und Bereinigung mit synthetischen Testdaten.
- `start.bat --worker "Profil"`: sichtbarer Hintergrund-Worker nach Passworteingabe; `--once` für einen Lauf.
- `start.bat --enable-autostart "Profil"`: Benutzerautostart mit Passworteingabe; `--disable-autostart` entfernt diesen.
- `start.bat --archive`: Vorschau und Bestätigung für alte Installationspakete.
- `start.bat --publication-check`: lokale Prüfung vor Veröffentlichung (Details in PUBLISHING.md).
- `start.bat --git-sync`: origin prüfen, fetch, Status; kein Merge.
- `start.bat --git-push`: sauberer Arbeitsbaum, Veröffentlichungsscan und ausdrückliche Bestätigung; kein Force-Push.
- `start.bat --download-release TAG SHA256`: nur für einen tatsächlich veröffentlichten GitHub-Release mit separat vertrauenswürdig beschaffter SHA256, keine automatische Ausführung. Am 10.12.2026 steht kein Release-Tag zum Download bereit.

Quell- und Zielordner trennen. Restore ausschließlich in einen separaten leeren Ordner. Passwort separat verwahren; ohne Passwort kein Restore. Profile und Verlauf liegen außerhalb des Repositories. Zeitplanung benötigt laufenden Server oder Worker; Autostart verlangt Passwort nach Anmeldung. Kein unbeaufsichtigter Start vor Anmeldung. Keine automatische Retention oder Löschung. Keine Ollama-Anbindung. Nur Backup meldet tatsächliche Restic-Prozentwerte, Restore zeigt Laufzeit.

## Aktualisierung und Lizenz
Für ein lokales Update ein geprüftes Quellcode-ZIP vollständig in einen separaten lokalen Ordner entpacken, die laufende Anwendung schließen und dort `start.bat` ausführen. Ein separater Installer ist nicht Bestandteil dieses Checkouts. Profile bleiben außerhalb des Projektordners. Kein universeller AutoFix und kein garantierter Schutz bei Stromausfall. MIT-Lizenz für eigenen Quellcode, Original-Logo und Markenkennzeichen ausgenommen; historische Logo-Dateien sind nicht Bestandteil dieses Pakets. Restic separat installiert und lizenziert. Siehe LICENSE, DISCLAIMER.md, PRIVACY.md, SECURITY.md und PUBLISHING.md. Keine zugesicherte Eignung oder Supportleistung; zwingendes Recht bleibt unberührt. Vor produktivem Einsatz eigene Wiederherstellungstests durchführen.

## Release Candidate 0.2.3
Vor Veröffentlichung `start.bat --release-check` ausführen. Gitleaks (offizielles Release, lokal installiert und im PATH) ist erforderlich; ohne Scanner bleibt die Freigabe blockiert. Der Bericht enthält nur Status und Dateinamen, keine Scanner-Rohdaten. Manuelle Prüfung bleibt erforderlich. Keine automatische Veröffentlichung.

`start.bat --manual-review` prüft zusätzlich Root-Dokumente und zählt öffentlich sichtbare Commit-E-Mail-Adressen (ohne Werte auszugeben). Unterschiede müssen manuell bewertet werden.

`start.bat --final-review`: lokale Prüfübersicht mit SHA256 der Kandidaten, Lizenztext-Erkennung und Datenschutzstatus; keine Veröffentlichung.
