# BackupPilot AI

### Intelligente lokale Datensicherung. Verschlüsselt. Unabhängig. Open Source.

**Ein Open-Source-Tool von MausOrbit** · Tool 03 von 5 · Automatisierte Datensicherung und Wiederherstellung

![Version](https://img.shields.io/badge/Version-0.2.4-yellow)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Backup Engine](https://img.shields.io/badge/Backup_Engine-Restic-orange)
![Architecture](https://img.shields.io/badge/Architecture-Local_First-green)
![Status](https://img.shields.io/badge/Status-Release_Candidate-yellow)

---

## 1. Über BackupPilot AI

BackupPilot AI ist eine lokal betriebene Open-Source-Anwendung zur verschlüsselten Datensicherung, Verwaltung von Backup-Profilen und kontrollierten Wiederherstellung persönlicher und geschäftlicher Daten.

Das Projekt verbindet eine übersichtliche browserbasierte Benutzeroberfläche mit der etablierten Open-Source-Backup-Engine Restic.

Im Mittelpunkt stehen Datenschutz, Datensouveränität, Benutzerfreundlichkeit und eine möglichst unabhängige Softwarearchitektur.

BackupPilot AI benötigt kein Cloud-Konto, keine kostenpflichtige Mitgliedschaft und keinen externen KI-Dienst.

Entwickelt als eines der fünf Open-Source-Tools von **MausOrbit** (vormals STUDIO M360°), demonstriert das Projekt moderne Local-First-Softwareentwicklung, sichere Prozessintegration und automatisierte Windows-Installationsabläufe.

> **Hinweis zum aktuellen Stand:** BackupPilot AI arbeitet in Version 0.2.3 ausschließlich deterministisch mit Restic. Eine lokale KI-Anbindung über Ollama ist geplant, aber noch nicht implementiert.

---

## 2. Projektphilosophie

**Maximal günstig. Maximal flexibel. Maximal datensicher.**

BackupPilot AI verfolgt folgende Grundprinzipien:

- Local First und Offline First
- Datenschutz durch technische Architektur
- Verschlüsselte Datensicherung
- Open-Source-Technologien
- Keine obligatorischen Cloud-Dienste
- Keine Abonnementpflicht
- Keine unnötigen Laufzeitabhängigkeiten
- Transparente und nachvollziehbare Prozesse
- Bewusste Benutzerfreigabe sicherheitsrelevanter Aktionen
- Wartbare und modulare Softwarearchitektur

Die Kontrolle über Daten, Speicherorte und Passwörter verbleibt beim Anwender.

### Gemeinsame Produktphilosophie von MausOrbit

Alle fünf MausOrbit-Tools folgen derselben Produktphilosophie. Der Umsetzungsstand in BackupPilot AI 0.2.3 ist jeweils ehrlich ausgewiesen:

| Grundsatz | Stand in BackupPilot AI 0.2.3 |
|---|---|
| Open Source unter MIT-Lizenz | Umgesetzt (siehe [LICENSE](LICENSE)) |
| Lokale KI mit Ollama | Geplant – derzeit deterministische Restic-Verarbeitung ohne KI |
| Datenschutz und Offline-First | Umgesetzt – lokaler Betrieb, keine integrierte Telemetrie |
| Intelligente, selbstheilende `start.bat` | Teilweise – Komponentenprüfung, Restic-Erkennung und Installation nur nach Freigabe |
| Keine Docker-Pflicht | Umgesetzt |
| Keine verpflichtenden Abonnements | Umgesetzt |
| Eigenständiges GitHub-Repository | Umgesetzt (`kmzentral-hash/BackupPilot-AI`) |
| Kostenfreie kommerzielle Nutzbarkeit des eigenen Quellcodes | Umgesetzt im Rahmen der MIT-Lizenz |

---

## 3. Funktionsumfang

| Funktion | Beschreibung |
|---|---|
| Backup-Dashboard | Zentrale browserbasierte Benutzeroberfläche |
| Backup-Profile | Wiederverwendbare Sicherungskonfigurationen |
| Verschlüsselung | Datensicherung über Restic |
| Lokale Speicherziele | Sicherungen auf geeigneten lokalen und externen Datenträgern |
| Inkrementelle Sicherungen | Effiziente Speicherung über Restic |
| Deduplizierung | Vermeidung redundanter Datenblöcke |
| Snapshot-Verwaltung | Zugriff auf verfügbare Sicherungsstände |
| Integritätsprüfung | Prüfung des Backup-Repositories |
| Wiederherstellung | Restore in einen separaten Zielordner |
| Backup-Verlauf | Lokale SQLite-basierte Verlaufsspeicherung |
| Fortschrittsanzeige | Tatsächliche Restic-Fortschrittswerte bei Backup-Vorgängen |
| Zeitplanung | Automatisierte Sicherungen bei laufendem Server oder Worker |
| Hintergrund-Worker | Sichtbare Ausführung von Sicherungsprofilen |
| Benutzerautostart | Optionaler Start nach Windows-Anmeldung |
| Systemdiagnose | Prüfung benötigter Systemkomponenten |
| Selbsttest | Echtes Testbackup mit Wiederherstellung und SHA-256-Vergleich |
| Aktualisierung | Manuelles Update aus geprüftem Quellcode-ZIP; optionaler SHA-256-geprüfter Release-Download, kein integrierter Installer |
| Release-Prüfung | Sicherheits- und Veröffentlichungsprüfungen |

---

## 4. Einsatzbereiche

BackupPilot AI richtet sich insbesondere an:

- Privatpersonen
- Selbstständige und Freelancer
- Kleine Unternehmen
- Homeoffice-Anwender
- Softwareentwickler
- Kreative und Medienschaffende
- Datenschutzbewusste Anwender
- Nutzer lokaler Open-Source-Infrastrukturen

Typische Sicherungsbereiche sind Dokumente, Projektordner, Fotos, Entwicklungsprojekte, persönliche Dateien und ausgewählte lokale Anwendungsdaten.

Geöffnete Datenbanken und laufende Anwendungen können besondere Sicherungsanforderungen besitzen. Für solche Daten müssen geeignete konsistente Sicherungsverfahren verwendet werden.

---

## 5. Systemanforderungen

| Komponente | Anforderung |
|---|---|
| Betriebssystem | Windows |
| Python | Python 3.10 oder neuer |
| Backup-Engine | Restic |
| Benutzeroberfläche | Moderner Webbrowser |
| Ordnerauswahl | Python Tkinter |
| Speicherplatz | Abhängig vom Sicherungsvolumen |
| Internetverbindung | Bei Bedarf zur Erstinstallation und Aktualisierung |
| Administratorrechte | Für den regulären Anwendungsbetrieb nicht vorgesehen |
| Docker | Nicht erforderlich |
| Cloud-Konto | Nicht erforderlich |
| Ollama | Nicht erforderlich |

Die Anwendung verwendet zur Laufzeit keine zusätzlichen Python-Drittanbieterbibliotheken.

> **Technische Pfade:** Aus Kompatibilitätsgründen verwendet die Anwendung weiterhin die bisherigen technischen Bezeichner, unter anderem `%LOCALAPPDATA%\STUDIO-M360\bin\restic.exe` (zusätzlicher Suchort für Restic), `%LOCALAPPDATA%\STUDIO-M360\BackupPilot\profiles.json` (Profile) und den Autostart-Eintrag `STUDIO-M360-BackupPilot.bat`. Die Umbenennung zu MausOrbit betrifft derzeit nur die Dokumentation.

---

## 6. Installation

### Variante A – ZIP-Download

1. Das GitHub-Repository öffnen.
2. Unter „Code“ die Option „Download ZIP“ auswählen.
3. Das Archiv vollständig in einen lokalen Ordner entpacken.
4. Python 3.10 oder neuer installieren, sofern noch nicht vorhanden.
5. `start.bat` ausführen.
6. Den Anweisungen der integrierten Komponentenprüfung folgen.

### Variante B – Git

```powershell
git clone https://github.com/kmzentral-hash/BackupPilot-AI.git

cd BackupPilot-AI

.\start.bat
```

### Restic installieren

BackupPilot AI überprüft, ob Restic bereits auf dem System verfügbar ist.

Falls erforderlich, bietet der Starter nach Benutzerfreigabe eine Installation über Windows Package Manager an.

Weitere Informationen:

- https://restic.net
- https://github.com/restic/restic
- https://www.python.org

Die Komponentenprüfung kann auch Restic-Installationen erkennen, deren ausführbare Datei nicht unmittelbar über die PATH-Umgebungsvariable erreichbar ist.

---

## 7. One-Click-Starter

Die Datei `start.bat` dient als zentraler Einstiegspunkt.

Sie delegiert die Ausführung an die eigentliche Anwendung im Unterverzeichnis `backuppilot-app`.

Der Starter unterstützt:

- Prüfung der Python-Installation
- Erkennung der Backup-Engine
- Kontrolle benötigter Komponenten
- Optionale Restic-Installation nach Freigabe
- Start des lokalen Anwendungsservers
- Diagnose- und Wartungsfunktionen
- Automatisierte Selbsttests
- Unterstützende Release-Prüfungen

Nach erfolgreichem Anwendungsstart wählt das Betriebssystem einen freien Port auf `127.0.0.1`. Der Starter zeigt die aktive Sitzungsadresse im Terminal und öffnet das Dashboard standardmäßig im Browser.

Der Starter verändert keine Windows-Sicherheitsrichtlinien und soll keine unnötigen Administratorrechte anfordern.

---

## 8. Bedienungsanleitung

### 8.1 Backup vorbereiten

Wähle die zu sichernden Dateien beziehungsweise Quellordner aus.

Bestimme anschließend einen separaten Speicherort für das Backup-Repository.

Geeignete Speicherziele können beispielsweise externe Festplatten oder andere lokale Datenträger sein.

Quell- und Zielverzeichnis müssen getrennt sein.

### 8.2 Backup-Profil konfigurieren

Ein Backup-Profil dient zur wiederholbaren Konfiguration einer Sicherungsaufgabe.

Damit können regelmäßig benötigte Sicherungen ohne erneute vollständige Konfiguration ausgeführt werden.

### 8.3 Backup-Passwort festlegen

Für das verschlüsselte Restic-Repository wird ein sicheres Passwort benötigt.

Das Passwort sollte:

- ausreichend lang und individuell sein,
- nicht für andere Dienste verwendet werden,
- getrennt vom Backup-Datenträger aufbewahrt werden,
- bei Bedarf in einem geeigneten Passwortmanager gespeichert werden.

**Ohne das korrekte Repository-Passwort ist eine Wiederherstellung nicht möglich.**

### 8.4 Datensicherung starten

Nach Auswahl des gewünschten Profils wird der Sicherungsvorgang gestartet.

Restic übernimmt die eigentliche Verarbeitung, Verschlüsselung und Speicherung.

Während der Sicherung können tatsächliche Fortschrittsinformationen angezeigt werden.

### 8.5 Integrität prüfen

Ein erfolgreich ausgeführtes Backup allein garantiert noch keine vollständige Wiederherstellbarkeit.

BackupPilot AI unterstützt deshalb die Integritätsprüfung des Restic-Repositories.

Zusätzlich sollten regelmäßig praktische Wiederherstellungstests durchgeführt werden.

### 8.6 Dateien wiederherstellen

Für eine Wiederherstellung wird ein verfügbarer Sicherungsstand ausgewählt.

Die Wiederherstellung erfolgt in einen separaten, leeren Zielordner.

Dadurch sollen unbeabsichtigte Überschreibungen bestehender Originaldateien vermieden werden.

Nach Abschluss müssen die wiederhergestellten Dateien kontrolliert werden.

---

## 9. Kommandozeilenfunktionen

BackupPilot AI unterstützt neben der grafischen Benutzeroberfläche verschiedene Diagnose- und Verwaltungsfunktionen.

### Anwendung starten

```powershell
.\start.bat
```

### Systemkomponenten prüfen

```powershell
.\start.bat --check-only
```

`--check` bleibt als Alias verfügbar. Beide Optionen prüfen nur lokale Komponenten, ohne Browserstart, Installation oder Sicherung.

### Lokalen Server ohne automatisches Browserfenster starten

```powershell
.\start.bat --no-browser
```

Die aktive Sitzungsadresse steht im Terminal. Weitere Optionen zeigt `./start.bat --help`.

### Automatisierten Backup-Selbsttest ausführen

```powershell
.\start.bat --self-test
```

Der Selbsttest arbeitet mit synthetischen Testdaten und überprüft einen tatsächlichen Backup- und Restore-Vorgang einschließlich SHA-256-Vergleich.

### Hintergrund-Worker starten

```powershell
.\start.bat --worker "MeinProfil"
```

### Profil einmalig ausführen

```powershell
.\start.bat --worker "MeinProfil" --once
```

### Benutzerautostart aktivieren

```powershell
.\start.bat --enable-autostart "MeinProfil"
```

### Benutzerautostart deaktivieren

```powershell
.\start.bat --disable-autostart
```

### Alte Installationspakete archivieren

```powershell
.\start.bat --archive
```

### Lokalen GitHub-Stand prüfen

```powershell
.\start.bat --git-sync
```

### Kontrollierte Veröffentlichung vorbereiten

```powershell
.\start.bat --publication-check
```

### Release-Sicherheitsprüfung

```powershell
.\start.bat --release-check
```

### Manuelle Freigabeprüfung

```powershell
.\start.bat --manual-review
```

### Abschließende Release-Übersicht

```powershell
.\start.bat --final-review
```

Für die Release-Sicherheitsprüfung wird Gitleaks benötigt.

Eine automatische Veröffentlichung ohne ausdrückliche Freigabe erfolgt nicht.

---

## 10. Softwarearchitektur

BackupPilot AI verwendet eine modular aufgebaute Local-First-Architektur.

```text
BackupPilot AI
│
├── Windows Starter
│   ├── Komponentenprüfung
│   ├── Startlogik
│   └── Diagnosefunktionen
│
├── Lokale Webanwendung
│   ├── Browser-Dashboard
│   ├── Backup-Profile
│   ├── Sitzungsverwaltung
│   └── Fortschrittsanzeige
│
├── Anwendungslogik
│   ├── Backup-Orchestrierung
│   ├── Integritätsprüfung
│   ├── Wiederherstellung
│   └── Hintergrund-Worker
│
├── Lokale Datenverwaltung
│   ├── Profilinformationen
│   └── SQLite-Verlauf
│
└── Restic-Integration
    ├── Verschlüsselung
    ├── Deduplizierung
    ├── Snapshots
    ├── Repository-Prüfung
    └── Restore
```

Die Darstellung beschreibt die logische Architektur, nicht den exakten Dateibaum des Repositories.

### Technologie-Stack

| Technologie | Aufgabe |
|---|---|
| Python | Backend und Anwendungslogik |
| HTML | Struktur der Benutzeroberfläche |
| CSS | Gestaltung |
| JavaScript | Interaktionen und dynamische Darstellung |
| SQLite | Lokale Verlaufsverwaltung |
| Restic | Backup- und Verschlüsselungsengine |
| Tkinter | Native Ordnerdialoge |
| Windows Batch | Zentraler Anwendungseinstieg |
| Git | Versionsverwaltung |
| SHA-256 | Integritätsvergleiche |
| Gitleaks | Unterstützende Geheimnisprüfung |

---

## 11. Sicherheit und Datenschutz

### Local-First-Verarbeitung

BackupPilot AI ist für den lokalen Betrieb konzipiert.

Die Anwendung benötigt keine obligatorische Übertragung von Backup-Daten an externe Server.

### Verschlüsselung

Die Verschlüsselung der Backup-Repositories erfolgt durch Restic.

BackupPilot AI entwickelt dafür keine eigene kryptografische Implementierung, sondern nutzt die vorhandenen Mechanismen der Backup-Engine.

### Lokale Webschnittstelle

Die Webanwendung verwendet:

- Loopback-Kommunikation
- Einen lokalen Serverport
- Sitzungsbezogenen Zugriffsschutz
- Host- und Origin-Prüfungen
- Keine allgemeine CORS-Freigabe
- Keine vorgesehene öffentliche Fernzugriffsschnittstelle

Der lokale Server sollte nicht öffentlich im Internet bereitgestellt werden.

### Passwortverwaltung

Restic-Passwörter werden für notwendige Operationen im Arbeitsspeicher und in der Prozessumgebung verarbeitet.

Sie gehören nicht in Git-Repositories, öffentliche Fehlerberichte oder ungeschützte Konfigurationsdateien.

### Schutz vor Datenverlust

BackupPilot AI verzichtet bewusst auf automatische Löschoperationen und automatische Retention-Regeln.

Wiederherstellungen sollen ausschließlich in separate leere Verzeichnisse erfolgen.

### Grenzen der Sicherheitsarchitektur

Auch eine verschlüsselte Backup-Anwendung kann keine absolute Sicherheit garantieren.

Ein kompromittiertes Betriebssystem, Schadsoftware, defekte Datenträger, verlorene Passwörter oder unzureichende Wiederherstellungstests können die Sicherheit beeinträchtigen.

Weitere Informationen:

- [Security Policy](SECURITY.md)
- [Anwendungssicherheit](backuppilot-app/SECURITY.md)
- [Datenschutzhinweise](backuppilot-app/PRIVACY.md)

---

## 12. Empfohlene Backup-Strategie

Für wichtige Daten empfiehlt sich eine Strategie nach dem 3-2-1-Prinzip:

- Drei Kopien wichtiger Daten einschließlich des Originals.
- Zwei unterschiedliche Speichermedien.
- Mindestens eine räumlich getrennte Sicherung.

BackupPilot AI kann als Bestandteil einer solchen Strategie verwendet werden.

Zusätzlich empfiehlt es sich, mindestens eine Sicherung zeitweise vom produktiven System zu trennen, um das Risiko durch Schadsoftware oder versehentliche Änderungen zu reduzieren.

Eine Backup-Strategie ist erst dann ausreichend erprobt, wenn eine tatsächliche Wiederherstellung erfolgreich durchgeführt wurde.

---

## 13. Automatisierung und Zeitplanung

BackupPilot AI unterstützt wiederkehrende Sicherungen über konfigurierte Profile.

Für zeitgesteuerte Aufgaben muss entweder der lokale Anwendungsserver oder ein entsprechender Worker ausgeführt werden.

Der optionale Windows-Benutzerautostart ermöglicht die Ausführung nach der Anmeldung.

Aus Sicherheitsgründen ist dabei eine Passworteingabe erforderlich.

Ein vollständig unbeaufsichtigter Start vor der Windows-Anmeldung wird gegenwärtig nicht unterstützt.

---

## 14. Aktualisierung und Wartung

Aktualisierungen sollten ausschließlich aus vertrauenswürdigen Projektquellen bezogen werden.

Die aktuelle Version enthält keinen integrierten Installer oder automatischen Updater. `--download-release TAG SHA256` lädt ausschließlich ein veröffentlichtes Quellcode-ZIP herunter und prüft dessen SHA-256; es installiert oder startet nichts. Dafür werden GitHub CLI (`gh`) und eine unabhängig bezogene, vertrauenswürdige Prüfsumme benötigt.

Für ein manuelles Update:

1. Laufende Backup-Vorgänge abschließen.
2. BackupPilot AI vollständig beenden.
3. Vorhandene Konfigurationen und wichtige Daten sichern.
4. Ein geprüftes Quellcode-ZIP beziehen und außerhalb des bestehenden Repository-Ordners entpacken.
5. Im neuen Ordner `start.bat` ausführen und Systemprüfung sowie Selbsttest wiederholen.

Es gibt keinen automatischen Dateiaustausch und keinen Updater-Rollback. Profile und Verlauf verbleiben außerhalb des Projektordners; lokale Änderungen am Quellcode müssen separat erhalten und geprüft werden.

---

## 15. Qualitätssicherung

Die Entwicklung orientiert sich an folgenden Software-Engineering-Prinzipien:

- Modulare Verantwortlichkeiten
- Nachvollziehbare Fehlerbehandlung
- Möglichst geringe Abhängigkeitskomplexität
- Kontrollierte externe Prozessaufrufe
- Lokale und isolierte Testdaten
- Explizite Bestätigung relevanter Operationen
- Versionsverwaltung
- Integritätskontrollen
- Datenschutzorientierte Entwicklung

Der integrierte Selbsttest ermöglicht die praktische Überprüfung der Backup-Kette.

```powershell
.\start.bat --self-test
```

Vor dem produktiven Einsatz sind eigene Tests mit repräsentativen Daten erforderlich.

---

## 16. Projektstruktur

```text
BackupPilot-AI/
│
├── backuppilot-app/
│   ├── README.md
│   ├── LICENSE
│   ├── SECURITY.md
│   ├── PRIVACY.md
│   ├── DISCLAIMER.md
│   ├── PUBLISHING.md
│   └── start.bat
│
├── README.md
├── LICENSE
├── SECURITY.md
├── CHANGELOG.md
└── start.bat
```

Der dargestellte Dateibaum ist eine vereinfachte Übersicht der zentralen Einstiegspunkte und Dokumentationsdateien.

---

## 17. Entwicklungsstatus und Roadmap

### Aktueller Stand: Version 0.2.4

BackupPilot AI befindet sich im Stadium eines experimentellen Release Candidates. `0.2.3` ist die lokale Versionsangabe, kein GitHub-Release-Tag. Das Repository stellt den Quellcode bereit; am 10.12.2026 waren keine GitHub-Releases oder Git-Tags vorhanden.

Der aktuelle Funktionsumfang konzentriert sich auf lokale verschlüsselte Datensicherung, Profile, Zeitplanung, Wiederherstellung und Systemdiagnose.

### Mögliche zukünftige Erweiterungen

- Erweiterte Sicherungsstrategien
- Flexible Retention-Regeln mit expliziter Benutzerfreigabe
- Umfangreichere Backup-Statistiken
- Erweiterte Benachrichtigungsfunktionen
- Automatisierte Repository-Zustandsberichte
- Zusätzliche Plattformunterstützung
- Optionale lokale KI-gestützte Backup-Analyse
- Optionale Ollama-Integration
- Empfehlungen zur Sicherungsstrategie
- Erweiterte Wiederherstellungsassistenten

Diese Punkte beschreiben mögliche Entwicklungsrichtungen und sind nicht Bestandteil des derzeit bestätigten Funktionsumfangs.

Insbesondere verfügt die aktuelle Version trotz des Projektnamens noch über keine integrierte LLM- oder Ollama-Anbindung.

---

## 18. Bekannte Einschränkungen

- Die Anwendung befindet sich im Release-Candidate-Stadium.
- Restic und Python müssen verfügbar sein.
- Zeitgesteuerte Aufgaben benötigen einen laufenden Server oder Worker.
- Der Benutzerautostart erfordert eine Passworteingabe.
- Automatische Retention und Löschung werden nicht unterstützt.
- Eine lokale KI-Anbindung ist noch nicht implementiert.
- Die Wiederherstellungsanzeige zeigt die Laufzeit statt eines verifizierten Prozentfortschritts.
- Ein universeller AutoFix für beliebige Systemfehler ist nicht vorhanden.
- Eine vollständig unbeaufsichtigte Wiederherstellung ist nicht vorgesehen.
- Die Anwendung ersetzt keine unternehmensweite Disaster-Recovery-Strategie.

---

### Wenn Restic das Repository nicht sperren kann

Restic ab 0.17.0 meldet diesen Fall mit Exitcode 11. Der Hinweis unterscheidet nicht,
ob gerade ein anderer Vorgang läuft oder nach einem Abbruch eine Sperre verblieben
ist. Warte, bis alle Restic-Vorgänge für das betroffene Repository beendet sind.
Prüfe nach einem Abbruch zunächst die Integrität. Bleibt die Sperre bestehen, nutze
die [offizielle Restic-Fehlerhilfe](https://restic.readthedocs.io/en/stable/077_troubleshooting.html)
oder hole Unterstützung. BackupPilot entfernt keine Sperren und umgeht keine
Sperrprüfung. Lösche keine Sperrdateien von Hand und erzwinge keine Freigabe,
wenn eine Nutzung durch andere Prozesse nicht ausgeschlossen ist.

## 19. Mitwirken

Beiträge zur Weiterentwicklung sind willkommen.

Mögliche Beiträge umfassen:

- Fehlerkorrekturen
- Verbesserungen der Benutzeroberfläche
- Sicherheitsverbesserungen
- Automatisierte Tests
- Dokumentation
- Performance-Optimierungen
- Verbesserung der Barrierefreiheit
- Unterstützung weiterer Betriebssysteme

Bitte verwende bei Fehlerberichten ausschließlich anonymisierte Informationen und synthetische Testdaten.

Keine Passwörter, Zugriffstoken, privaten Dateien oder Backup-Repositories in GitHub Issues veröffentlichen.

**Issues:**

https://github.com/kmzentral-hash/BackupPilot-AI/issues

---

## 20. Sicherheitsmeldungen

Sicherheitsrelevante Schwachstellen sollten möglichst über einen privaten Meldeweg an den Repository-Verantwortlichen übermittelt werden.

Sofern GitHub Private Vulnerability Reporting aktiviert ist, sollte diese Funktion bevorzugt werden.

Bitte keine vertraulichen Schwachstellendetails oder Zugangsdaten öffentlich veröffentlichen.

Siehe [SECURITY.md](SECURITY.md).

---

## 21. Lizenz

Der eigene Quellcode von BackupPilot AI steht unter der MIT-Lizenz.

Die MIT-Lizenz erlaubt grundsätzlich die private und kommerzielle Nutzung, Veränderung und Weiterverteilung unter Einhaltung der Lizenzbedingungen.

Separat lizenzierte Drittanbieterkomponenten behalten ihre jeweiligen Lizenzbedingungen.

Restic wird unabhängig vom Projekt bereitgestellt und verwendet eine eigene Open-Source-Lizenz.

Original-Logos und Markenkennzeichen von MausOrbit (vormals STUDIO M360°) sind von der allgemeinen Softwarelizenz ausgenommen.

Siehe [LICENSE](LICENSE).

---

## 22. Haftungs- und Nutzungshinweise

BackupPilot AI wird als Open-Source-Software ohne zugesicherte Eignung für einen bestimmten Verwendungszweck bereitgestellt.

Die Anwendung befindet sich derzeit in einer experimentellen Vorabversion.

Anwender sind dafür verantwortlich, ihre Sicherungsstrategie, Speicherziele und Wiederherstellungsmöglichkeiten eigenständig zu überprüfen.

Vor einem produktiven Einsatz sollten eigene Backup- und Restore-Tests durchgeführt werden.

Zwingende gesetzliche Rechte und Haftungsregelungen bleiben unberührt.

Weitere Informationen: [DISCLAIMER.md](backuppilot-app/DISCLAIMER.md).

---

## 23. Über MausOrbit

MausOrbit (vormals STUDIO M360°) entwickelt fünf eigenständige, lokal betreibbare und datenschutzorientierte Open-Source-Tools.

Alle Tools teilen dieselbe Produktphilosophie:

- Open Source unter MIT-Lizenz
- Lokale KI mit Ollama
- Datenschutz und Offline-First
- Intelligente, selbstheilende `start.bat`
- Keine Docker-Pflicht
- Keine verpflichtenden Abonnements
- Eigenständige GitHub-Repositories
- Kostenfreie kommerzielle Nutzbarkeit des eigenen Quellcodes

### Die 5 Open-Source-Tools von MausOrbit

| Nr. | Software | Funktion | Stand |
|---|---|---|---|
| 01 | UpdatePilot AI | Intelligente Software- und Systemupdates | `v1.0.0-rc1` |
| 02 | PerformancePilot AI | KI-gestützte PC- und Systemoptimierung | In Planung |
| 03 | BackupPilot AI | Automatisierte Datensicherung und Wiederherstellung | `v0.2.3` RC |
| 04 | LocalOffice AI | Lokale KI-Office-Suite mit Dokumenten- und Wissensmanagement | In Entwicklung |
| 05 | BelegFlow AI | Intelligente Belegverarbeitung, Buchhaltungsvorbereitung und Dokumentenarchivierung | `v1.0.0-rc2` |

Die Projekte befinden sich in unterschiedlichen Entwicklungsstadien. Die Produktphilosophie beschreibt die gemeinsame Zielarchitektur; nicht jeder Grundsatz ist in jedem Tool bereits vollständig umgesetzt.


**GitHub:** https://github.com/kmzentral-hash

---

## BackupPilot AI

**Deine Daten. Deine Kontrolle. Deine Infrastruktur.**

Local First · Open Source · Privacy by Design

Ein Open-Source-Tool von MausOrbit · © 2026 · Lizenztext siehe [LICENSE](LICENSE)

