# Lambda-Wärmepumpe für Home Assistant

<img src="custom_components/lambda_heat_pump/brand/icon.png" alt="Lambda Heat Pump Logo" width="128">

<!-- ha-marketplace:exclude-start -->
[![Im Home Assistant Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Avarios&repository=lambdaheatpump_homeassistant_HACS&category=integration)

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Avarios&repository=lambdaheatpump_homeassistant_HACS&category=integration)

<!-- ha-marketplace:exclude-end -->

Verbinde deine Lambda-Wärmepumpe über Modbus TCP mit Home Assistant. Die Integration liest Betriebsdaten lokal aus und stellt sie als Geräte und Entitäten für Dashboards, Statistiken und Automationen bereit. Eine Cloud-Verbindung ist für den Datenabruf nicht erforderlich.

## Funktionen

- **Wärmepumpe überwachen:** Vor- und Rücklauftemperatur, Temperaturen und Volumenströme der Wärmequelle und Wärmesenke, Betriebs- und Fehlerzustände, Verdichterleistung, Heizleistung, Leistungsaufnahme und COP anzeigen.
- **Energie erfassen:** Elektrische und thermische Energiezähler der Wärmepumpe als Energie-Entitäten bereitstellen, sofern die Regelung die Register unterstützt.
- **Anlagenmodule einbinden:** Je nach Konfiguration Wärmepumpen, Heizkreise, Boiler, Pufferspeicher und Solarmodule sowie Umgebungs- und E-Manager-Daten einlesen. Die vorhandenen Module werden bei der Einrichtung ausgewählt.
- **Warmwasser jetzt aufheizen:** Pro Boiler steht ein Button zur Verfügung, der den einmaligen Start über Modbus-Register 2007 (bzw. 2107 für Boiler 2) anfordert. Der Button wird angezeigt, wenn der Boiler erreichbar ist; die Regelung muss den Schreibbefehl unterstützen. Lehnt sie ihn ab, zeigt Home Assistant einen Fehler.
- **Einstellungen ändern:** Je nach Modul ausgewählte Solltemperaturen, Betriebsarten und Anforderungen über Number- und Select-Entitäten setzen. Diese Entitäten schreiben Werte an die Regelung.
- **Anforderungstypen anzeigen:** Die Anforderungstypen von Wärmepumpe und Puffer werden als Statussensoren angezeigt und können in dieser Integration nicht über ein Dropdown geändert werden. Beim Heizkreis sind die Betriebsmodi „Manuell“ und „Estrichprogramm“ nur lesbar; die übrigen dokumentierten Modi können ausgewählt werden.
- **Lokal und regelmäßig aktualisieren:** Modbus TCP im lokalen Netzwerk verwenden; das Abfrageintervall ist zwischen 10 und 300 Sekunden einstellbar. Bei einem Verbindungsverlust versucht die Integration, die Verbindung wiederherzustellen.

Welche Werte verfügbar und sinnvoll sind, hängt von den installierten Modulen, der Konfiguration und dem Firmwarestand der Regelung ab. Die Warmwassertemperaturen oben und unten stammen aus den Boiler-Registern 2002 und 2003. Die Außentemperatur wird nur angezeigt, sofern die Regelung den aktuellen Wert über Register 2 bereitstellt. Eine zuvor angelegte schreibbare Außentemperatur-Entität wird nach dem Update nicht mehr verwendet und kann bei Bedarf in der Entitätenverwaltung entfernt werden. Die Registerbelegung orientiert sich an der Lambda-Modbus-Dokumentation vom 13.02.2025; andere Anlagenvarianten sind nicht garantiert kompatibel.

## Voraussetzungen

- Home Assistant 2026.12; die Kompatibilität mit älteren Versionen ist nicht zugesichert.
- Eine Lambda-Regelung mit aktivierter und im Netzwerk erreichbarer Modbus-TCP-Schnittstelle. IP-Adresse bzw. Hostname und Port (Standard: 502) bereithalten. Siehe `modbus.pdf` für die Konfiguration der Regelung und die Zuordnung der Modulnummern.
- Die Integration verwendet Modbus Unit ID 1, Lesefunktion 0x03 und Schreibfunktion 0x10. Die Kommunikation erfolgt lokal und benötigt Netzwerkzugriff zwischen Home Assistant und der Regelung.
- Die Anzahl der Module und ihre Reihenfolge müssen mit der Konfiguration der Regelung übereinstimmen. Maximal werden 5 Wärmepumpen, 10 Heizkreise, 5 Boiler, 5 Puffer und 2 Solarmodule angeboten. Optional können Umgebung und E-Manager aktiviert werden.

<!-- ha-marketplace:exclude-start -->
## Installation

### Über HACS / Marketplace als benutzerdefiniertes Repository

1. Oben auf den passenden Installationsbutton klicken. Der Button öffnet das Repository in deinem Home Assistant; gegebenenfalls zuerst die Adresse deiner Home-Assistant-Instanz bei My Home Assistant eintragen. Alternativ das Repository `https://github.com/Avarios/lambdaheatpump_homeassistant_HACS` in HACS bzw. im Marketplace als benutzerdefiniertes Repository der Kategorie **Integration** hinzufügen.
2. **Lambda Heat Pump** installieren und Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Lambda Heat Pump** suchen. Adresse, Port, Anzahl der Module und Abfrageintervall eingeben.

Die Integration ist damit nicht automatisch im öffentlichen Standardkatalog gelistet. Die Bezeichnung einzelner Menüpunkte kann sich mit der Home-Assistant-Version ändern.

### Manuell

Den gesamten Ordner `custom_components/lambda_heat_pump` nach `<Home-Assistant-Konfigurationsverzeichnis>/custom_components/lambda_heat_pump` kopieren. Home Assistant neu starten und anschließend wie oben über **Geräte & Dienste** einrichten. Home Assistant installiert die im Manifest aufgeführte Python-Abhängigkeit, sofern diese erreichbar ist.

<!-- ha-marketplace:exclude-end -->

## Funktionen und Bedienung

Die Integration erzeugt Geräte und Entitäten anhand der gewählten Module. Sie liest unter anderem Temperaturen, Betriebszustände, Leistung, COP und Energiezähler, soweit die jeweilige Regelung die definierten Register bereitstellt. Nicht alle Anlagen besitzen alle Module oder unterstützen alle Register. Adresse und Port werden über **Neu konfigurieren** geändert; Modulanzahlen und Abfrageintervall über die Integrationsoptionen. Die Werte werden standardmäßig alle 30 Sekunden aktualisiert; ein Intervall von 10 bis 300 Sekunden ist einstellbar. Bei einem Verbindungsverlust werden Daten vorübergehend als nicht verfügbar markiert und die Verbindung erneut aufgebaut.

**Schreibzugriffe:** Number- und Select-Entitäten können Einstellungen und Anforderungen an die Regelung schreiben. Datenpunkte 00–49 werden nach erfolgreichem Schreiben alle vier Minuten erneut geschrieben, solange die Integration läuft; die Regelung setzt diese laut Dokumentation nach fünf Minuten ohne Aktualisierung zurück. Werte ab 50 werden dauerhaft in der Regelung gespeichert. Nach einem Neustart werden die temporären Schreibwerte nicht wiederhergestellt. Einstellungen nur vornehmen, wenn ihre Bedeutung und die Konfiguration der Anlage bekannt sind. Das Freigabepasswort ist ebenfalls als schreibbare Entität verfügbar; keine Zugangsdaten veröffentlichen.

Beim Update auf 1.0.5 werden die bisherigen Select-Entitäten für die Anforderungstypen entfernt und durch Sensoren ersetzt. Dashboards und Automationen, die diese Select-Entitäten verwenden, müssen auf die neuen Sensoren angepasst werden.

## Fehlerbehebung

- Keine Verbindung: Netzwerk, Adresse, Port, aktivierten Modbus-TCP-Zugang und ggf. Firewall prüfen. Der Einrichtungsdialog prüft zunächst die TCP-Verbindung; der erste vollständige Registerabruf erfolgt beim Start der Integration.
- Integration nicht ladbar: Home Assistant neu starten und unter **Einstellungen → System → Protokolle** nach `lambda_heat_pump` suchen. Home Assistant muss die im Manifest angegebene Abhängigkeit installieren können.
- Entitäten nicht verfügbar: Modulanzahl und Reihenfolge prüfen. Lehnt die Regelung ein Register mit „Illegal Data Address“ ab, bleiben die betroffenen Entitäten nicht verfügbar; lesbare Register werden weiter aktualisiert. Nach einer Änderung der Regelung die Integration neu laden, um die Adressen erneut zu prüfen. Bei Verbindungsfehlern kann der gesamte Aktualisierungslauf fehlschlagen.
- Abweichende Werte: Registerbelegung und Firmwarestand mit der mitgelieferten Lambda-Dokumentation vergleichen. Die Integration wurde nicht mit jeder Anlagen- und Firmwarevariante validiert.

<!-- ha-marketplace:exclude-start -->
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

Der Smoke-Test verbindet einen echten Coordinator und die fünf Entitätsplattformen mit einem lokalen Modbus-Simulator. Er ersetzt keinen vollständigen Test der Home-Assistant-Oberfläche oder einer realen Wärmepumpe.
<!-- ha-marketplace:exclude-end -->
