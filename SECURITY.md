# Sicherheit
Keine Zugangsdaten oder Backup-Daten committen. Restic-Passwort nur im Arbeitsspeicher und Prozessumgebung. Keine automatischen Löschungen, keine Rechteerhöhung, keine Änderung von Sicherheitsrichtlinien. Fehler lokal prüfen. Vor produktivem Einsatz Restore mit Testdaten verifizieren.

## Lokale Web-API
Nur Loopback, zufälliger Port, Sitzungstoken, Host-/Origin-Prüfung, keine CORS-Freigabe. Sitzungstoken nicht teilen. Keine Fernzugriffe. Browser und lokale Benutzerkonten müssen vertrauenswürdig sein.

Sicherheitsmeldungen möglichst über GitHub Private Vulnerability Reporting, sofern aktiviert. Keine garantierte Reaktionszeit. Vor Push `start.bat --publication-check` ausführen und zusätzlich unabhängige Prüfung und manuelle Sichtung durchführen. Keine gefundenen Geheimnisse in Issues posten; kompromittierte Schlüssel widerrufen.
