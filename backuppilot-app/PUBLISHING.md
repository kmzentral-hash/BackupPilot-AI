# Veröffentlichung als Portfolio-Projekt

Status: experimentelle Vorabversion, kein zugesicherter Produktionsbetrieb.

## Lizenz und Rechte
- Eigener Quellcode: MIT (LICENSE). Lizenz- und Urheberrechtshinweise müssen bei Weitergabe erhalten bleiben. Kommerzielle Nutzung ist gestattet.
- Original-Logo und Markenkennzeichen: nicht Teil der MIT-Freigabe. Nur veröffentlichen, wenn die erforderlichen Rechte vorliegen; Forks können das Logo ersetzen.
- Restic, Python und weitere Fremdkomponenten unter ihren jeweiligen Lizenzen. Restic wird nicht als Binärdatei mitgeliefert.
- Vor Veröffentlichung Rechte an sämtlichen Dateien einschließlich Medien und früheren Commits prüfen.

## GitHub-Einstellungen (manuell nach Prüfung)
- Settings > General: Sichtbarkeit Public erst nach Prüfung der gesamten Git-Historie, Branches, Tags und vorhandenen Releases.
- Root-README und Root-LICENSE ergänzen, ohne bestehende Inhalte oder Lizenzrechte ungeprüft zu ersetzen. Auf den vollständigen Quellcode in backuppilot-app verweisen.
- Security: Secret scanning, Push protection, CodeQL und Dependabot soweit verfügbar aktivieren.
- Rulesets: Hauptbranch schützen, Pull Requests und erfolgreiche CI-Prüfungen verlangen; Force-Push und Löschung blockieren.
- Actions: minimale Berechtigungen (contents: read), keine Zugangsdaten an fremde PRs, Actions-Referenzen vor Produktion auf geprüfte Commit-SHAs festlegen.
- Releases: Vorabversion markieren, Quellcode, ZIP und SHA256 bereitstellen. Prüfsumme getrennt authentifizieren; kein ungeprüftes automatisches Ausführen.
- Profil: GitHub-Noreply-Adresse für künftige Commits, 2FA, keine privaten Angaben in Screenshots oder Testprotokollen. Frühere Commit-Metadaten bleiben sichtbar.
- Issues optional; Sicherheitsmeldungen nach Möglichkeit über private vulnerability reporting. Keine garantierte Reaktionszeit versprechen.

## Vor öffentlicher Freigabe
- Keine persönlichen Dateien, Backup-Repositories, Zugangsdaten, Sitzungstoken, .env, lokale Datenbanken, Profile, Logs, Installer-Sicherungen oder Testberichte mit realen Pfaden veröffentlichen. .gitignore wirkt nicht rückwirkend.
- Git-Historie und alle Referenzen separat auf Geheimnisse und persönliche Daten prüfen. Bei Leaks Zugangsdaten widerrufen/rotieren; History-Bereinigung gesondert planen. Keine automatischen History-Rewrites.
- Alle lokalen Tests, Windows-Rundlauf und Cloud-CI abnehmen; nur verifizierte Ergebnisse nennen.
- Software ohne zugesicherte Eignung, Verfügbarkeit, Support oder Datensicherheit bereitstellen. Unabhängige Datensicherungen und regelmäßige Restore-Tests empfehlen.

## Rechtlicher Hinweis (Entwurf, keine Rechtsberatung)
Die Software wird unentgeltlich als experimentelles Portfolio-Projekt im vorhandenen Zustand bereitgestellt. Es werden keine Garantien für Fehlerfreiheit, Eignung für einen bestimmten Zweck, Datenwiederherstellung oder dauerhafte Wartung übernommen. Die MIT-Lizenz gilt für den freigegebenen Quellcode. Gewährleistung und Haftung richten sich nach der Lizenz und dem zwingend anwendbaren Recht. Zwingende gesetzliche Ansprüche bleiben unberührt. Keine Haftungsfreistellung für Vorsatz oder andere gesetzlich nicht ausschließbare Fälle. Vor Einsatz eigene Eignungsprüfung mit Testdaten durchführen.

Die Anwendbarkeit von Impressums-, Datenschutz-, Verbraucher- und Produktsicherheitsrecht sowie EU Cyber Resilience Act hängt insbesondere von der tatsächlichen Nutzung und wirtschaftlichen Tätigkeit ab. Ein Portfolio mit Kundenakquise ist nicht automatisch rein privat. Vor öffentlicher Freigabe bzw. kommerzieller Nutzung individuell juristisch prüfen lassen.

Quellen: https://www.gesetze-im-internet.de/bgb/__276.html ; https://www.gesetze-im-internet.de/bgb/__309.html ; https://eur-lex.europa.eu/eli/reg/2024/2847/oj ; https://docs.github.com/en/code-security/getting-started/quickstart-for-securing-your-repository

## Automatisierte Vorprüfung v0.1.9
`start.bat --publication-check` prüft lokale erreichbare Git-Historie, Index und sichtbare Arbeitsdateien (nicht ignorierte Dateien). Verdächtige Inhalte werden nur als Regel und Pfad gemeldet, nicht als gefundener Wert. Unbekannte Dateitypen, Binärdateien außer den bekannten Logo-Hashes, große Dateien und unvollständige Scans blockieren. Der Scanner ist heuristisch: kein Beweis für Geheimnisfreiheit; ignorierte, unerreichbare und entfernte Objekte, Commit-Metadaten, personenbezogene Texte und Bildmetadaten müssen zusätzlich geprüft werden. Keine automatische Bereinigung oder History-Rewrites. Vor Freigabe zusätzlich unabhängigen Secret-Scanner (z.B. Gitleaks) und manuelle Kontrolle verwenden. Prüfergebnis nicht öffentlich hochladen.

Root-README, LICENSE und .gitignore aus früheren Releases werden nicht automatisch überschrieben. Vor Veröffentlichung vorhandene Root-Lizenz prüfen, Root-README auf App-Dokumentation aktualisieren, Root-.gitignore um die Regeln aus backuppilot-app/.gitignore ergänzen. Keine pauschale Aufnahme per git add .; Dateien einzeln prüfen. Für eine Veröffentlichung mit GitHub Releases nur geprüften Quellcode und verifiziertes Installer-ZIP veröffentlichen, keine internen Protokolle oder Sicherungen. Release als Pre-release kennzeichnen. GitHub-Sichtbarkeit nicht automatisch ändern. Secret scanning, Push protection, CodeQL und Dependabot in Settings aktivieren und Main-Branch gegen Force-Push schützen. GitHub-Account und Sichtbarkeit manuell prüfen.

## Release-Freigabe 0.2.1
1. Gitleaks aus https://github.com/gitleaks/gitleaks/releases beziehen und die Prüfsumme aus vertrauenswürdiger Quelle prüfen. In PATH verfügbar machen.
2. `start.bat --release-check` ausführen. BLOCKED bedeutet keine Veröffentlichung.
3. Kandidatenliste und Git-Historie manuell auf personenbezogene Daten, Rechte Dritter und Metadaten überprüfen. Root-README, LICENSE, .gitignore und Marken-Ausnahme abgleichen. Vor öffentlicher Freigabe rechtliche Prüfung durchführen.
4. Nur ausdrücklich geprüfte Dateien committen, danach erneut prüfen. CI auf privatem Repository abwarten. Öffentlichschaltung separat bewusst bestätigen. Keine Garantie vollständiger Erkennung oder Haftungsfreiheit.
