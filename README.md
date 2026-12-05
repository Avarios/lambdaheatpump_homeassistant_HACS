# Lambda-Wärmepumpe für Home Assistant

[![Im Home Assistant Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Avarios&repository=lambdaheatpump_homeassistant_HACS&category=integration)

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Avarios&repository=lambdaheatpump_homeassistant_HACS&category=integration)

Benutzerdefinierte Home-Assistant-Integration für den lokalen Zugriff auf eine Lambda-Regelung über Modbus TCP. Das Projekt ist eine Integration, keine Supervisor-App (früher Add-on). Die Registerbelegung orientiert sich an der im Repository enthaltenen Lambda-Dokumentation vom 13.02.2025; andere Firmwarestände oder Anlagenkonfigurationen sind nicht garantiert kompatibel.

## Voraussetzungen

- Home Assistant 2026.12; die Kompatibilität mit älteren Versionen ist nicht zugesichert.
- Eine Lambda-Regelung mit aktivierter und im Netzwerk erreichbarer Modbus-TCP-Schnittstelle. IP-Adresse bzw. Hostname und Port (Standard: 502) bereithalten. Siehe `modbus.pdf` für die Konfiguration der Regelung und die Zuordnung der Modulnummern.
- Die Integration verwendet Modbus Unit ID 1, Lesefunktion 0x03 und Schreibfunktion 0x10. Die Kommunikation erfolgt lokal und benötigt Netzwerkzugriff zwischen Home Assistant und der Regelung.
- Die Anzahl der Module und ihre Reihenfolge müssen mit der Konfiguration der Regelung übereinstimmen. Maximal werden 5 Wärmepumpen, 10 Heizkreise, 5 Boiler, 5 Puffer und 2 Solarmodule angeboten. Optional können Umgebung und E-Manager aktiviert werden.

## Installation

### Über HACS / Marketplace als benutzerdefiniertes Repository

1. Oben auf den passenden Installationsbutton klicken. Der Button öffnet das Repository in deinem Home Assistant; gegebenenfalls zuerst die Adresse deiner Home-Assistant-Instanz bei My Home Assistant eintragen. Alternativ das Repository `https://github.com/Avarios/lambdaheatpump_homeassistant_HACS` in HACS bzw. im Marketplace als benutzerdefiniertes Repository der Kategorie **Integration** hinzufügen.
2. **Lambda Heat Pump** installieren und Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Lambda Heat Pump** suchen. Adresse, Port, Anzahl der Module und Abfrageintervall eingeben.

Die Integration ist damit nicht automatisch im öffentlichen Standardkatalog gelistet. Die Bezeichnung einzelner Menüpunkte kann sich mit der Home-Assistant-Version ändern.

### Manuell

Den gesamten Ordner `custom_components/lambda_heat_pump` nach `<Home-Assistant-Konfigurationsverzeichnis>/custom_components/lambda_heat_pump` kopieren. Home Assistant neu starten und anschließend wie oben über **Geräte & Dienste** einrichten. Home Assistant installiert die im Manifest aufgeführte Python-Abhängigkeit, sofern diese erreichbar ist.

## Funktionen und Bedienung

Die Integration erzeugt Geräte und Entitäten anhand der gewählten Module. Sie liest unter anderem Temperaturen, Betriebszustände, Leistung, COP und Energiezähler, soweit die jeweilige Regelung die definierten Register bereitstellt. Nicht alle Anlagen besitzen alle Module oder unterstützen alle Register. Adresse und Port werden über **Neu konfigurieren** geändert; Modulanzahlen und Abfrageintervall über die Integrationsoptionen. Die Werte werden standardmäßig alle 30 Sekunden aktualisiert; ein Intervall von 10 bis 300 Sekunden ist einstellbar. Bei einem Verbindungsverlust werden Daten vorübergehend als nicht verfügbar markiert und die Verbindung erneut aufgebaut.

**Schreibzugriffe:** Number- und Select-Entitäten können Einstellungen und Anforderungen an die Regelung schreiben. Datenpunkte 00–49 werden nach erfolgreichem Schreiben alle vier Minuten erneut geschrieben, solange die Integration läuft; die Regelung setzt diese laut Dokumentation nach fünf Minuten ohne Aktualisierung zurück. Werte ab 50 werden dauerhaft in der Regelung gespeichert. Nach einem Neustart werden die temporären Schreibwerte nicht wiederhergestellt. Einstellungen nur vornehmen, wenn ihre Bedeutung und die Konfiguration der Anlage bekannt sind. Das Freigabepasswort ist ebenfalls als schreibbare Entität verfügbar; keine Zugangsdaten veröffentlichen.

## Fehlerbehebung

- Keine Verbindung: Netzwerk, Adresse, Port, aktivierten Modbus-TCP-Zugang und ggf. Firewall prüfen. Der Einrichtungsdialog prüft zunächst die TCP-Verbindung; der erste vollständige Registerabruf erfolgt beim Start der Integration.
- Integration nicht ladbar: Home Assistant neu starten und unter **Einstellungen → System → Protokolle** nach `lambda_heat_pump` suchen. Home Assistant muss die im Manifest angegebene Abhängigkeit installieren können.
- Entitäten nicht verfügbar: Modulanzahl und Reihenfolge prüfen. Ein nicht unterstützter oder nicht lesbarer Registerblock kann den gesamten Aktualisierungslauf fehlschlagen lassen.
- Abweichende Werte: Registerbelegung und Firmwarestand mit der mitgelieferten Lambda-Dokumentation vergleichen. Die Integration wurde nicht mit jeder Anlagen- und Firmwarevariante validiert.

## Entwicklung und Tests

Python 3.14 verwenden, eine virtuelle Umgebung erstellen und die Testabhängigkeiten installieren:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate; Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pytest -q
```

Die vorhandenen Unit-Tests verwenden Home-Assistant-Stubs. Ein zusätzlicher Test startet einen lokalen PyModbus-TCP-Server und prüft Lesen und Schreiben über echte Sockets. Diese Tests ersetzen keinen vollständigen Test in Home Assistant oder an einer realen Wärmepumpe. Die Testumgebung muss lokale Loopback-Verbindungen erlauben.

### Smoke-Test mit Home Assistant

Für einen zusätzlichen Test mit echten Home-Assistant-Klassen Python 3.14.2 oder neuer in einer separaten Umgebung verwenden:

```bash
python -m pip install homeassistant==2026.12.0 pymodbus==3.13.1
python -m integration_tests.smoke
```

Der Smoke-Test verbindet einen echten Coordinator und die vier Entitätsplattformen mit einem lokalen Modbus-Simulator. Er ersetzt keinen vollständigen Test der Home-Assistant-Oberfläche oder einer realen Wärmepumpe.
