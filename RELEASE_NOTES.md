# BackupPilot AI v0.2.4

Experimentelle, kostenlose Vorabversion für Windows. Eigener Quellcode: MIT.

- Verschlüsselte lokale Backups, Integritätsprüfung und Wiederherstellung mit separat installiertem Restic.
- Browser-Dashboard nur über Loopback. Der Starter verwendet einen freien lokalen Port und bietet einen reinen Komponentencheck mit --check-only.
- Backup-Profile ohne gespeichertes Repository-Passwort, lokaler SQLite-Verlauf und Zeitplan bei laufender Anwendung.
- Windows-Starter, die Paketdateien und ihre SHA-256-Prüfsumme sind separat verfügbar. Python 3.10+ und Restic sind nicht enthalten.
- Kein Docker, kein integriertes LLM, keine automatische Retention. Keine historischen Logo-Dateien im Paket.
- Restic-Sperrfehler (Exitcode 11) erhalten eine separate, nicht destruktive Handlungsanleitung. Kein Entsperren oder Umgehen der Sperre.

## Abnahme dieser Vorabversion

Lokaler Windows-Prüfumfang: Regressionstests, Auswertung von Restic-Sperrfehlern, echtes Restic-Backup mit Integritätsprüfung, Restore und SHA-256-Vergleich. Ausschließlich synthetische Testdateien. Keine Cloud-CI-Abnahme oder Produktionsfreigabe. Vor produktivem Einsatz eigene Restore-Tests durchführen.
