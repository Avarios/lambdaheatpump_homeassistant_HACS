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
- **Alexa und Matter:** Der zusätzliche Schalter „Warmwasser Start“ sendet beim Einschalten denselben einmaligen Befehl und setzt sich anschließend selbst auf „Aus“. Er zeigt nicht an, ob die Warmwasserbereitung läuft; Ausschalten beendet keine laufende Ladung.
- **Einstellungen ändern:** Unterstützte Solltemperaturen und Heizkurven-Offsets über Number-Entitäten setzen. Diese Entitäten schreiben Werte an die Regelung.
- **Status anzeigen:** Betriebszustände und Anforderungstypen, einschließlich des Heizkreis-Betriebsmodus, werden als Sensoren angezeigt. Sie sind in dieser Integration nicht veränderbar.
- **Lokal und regelmäßig aktualisieren:** Modbus TCP im lokalen Netzwerk verwenden; neue Installationen fragen die Werte alle 30 Sekunden ab. Bei einem Verbindungsverlust versucht die Integration, die Verbindung wiederherzustellen.

Welche Werte verfügbar und sinnvoll sind, hängt von den installierten Modulen, der Konfiguration und dem Firmwarestand der Regelung ab. Die Warmwassertemperaturen oben und unten stammen aus den Boiler-Registern 2002 und 2003. Die Außentemperatur wird nur angezeigt, sofern die Regelung den aktuellen Wert über Register 2 bereitstellt. Eine zuvor angelegte schreibbare Außentemperatur-Entität wird nach dem Update nicht mehr verwendet und kann bei Bedarf in der Entitätenverwaltung entfernt werden. Die Zuordnung berücksichtigt das Lambda-Modbusprotokoll 1.2 sowie ältere Registerdefinitionen; andere Firmwarestände und Anlagenvarianten sind nicht garantiert kompatibel.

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
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Lambda Heat Pump** suchen. Adresse, Port und Anzahl der Module eingeben.

Die Integration ist damit nicht automatisch im öffentlichen Standardkatalog gelistet. Die Bezeichnung einzelner Menüpunkte kann sich mit der Home-Assistant-Version ändern.

### Manuell

Den gesamten Ordner `custom_components/lambda_heat_pump` nach `<Home-Assistant-Konfigurationsverzeichnis>/custom_components/lambda_heat_pump` kopieren. Home Assistant neu starten und anschließend wie oben über **Geräte & Dienste** einrichten. Home Assistant installiert die im Manifest aufgeführte Python-Abhängigkeit, sofern diese erreichbar ist.

<!-- ha-marketplace:exclude-end -->

### Parameter bei der Einrichtung

| Feld | Bedeutung und zulässige Werte | Standard |
| --- | --- | --- |
| IP-Adresse / Hostname | Netzwerkadresse der Lambda-Regelung. Die Modbus-TCP-Schnittstelle muss erreichbar und aktiviert sein. | Keine Vorgabe; erforderlich |
| Modbus-TCP-Port | TCP-Port der Regelung, von 1 bis 65535. | 502 |
| Anzahl Wärmepumpen | Anzahl der eingerichteten Wärmepumpenmodule, von 1 bis 5. | 1 |
| Anzahl Heizkreise | Anzahl der eingerichteten Heizkreismodule, von 0 bis 10. | 0 |
| Anzahl Boiler | Anzahl der Warmwasserspeichermodule, von 0 bis 5. | 0 |
| Anzahl Puffer | Anzahl der Pufferspeichermodule, von 0 bis 5. | 0 |
| Anzahl Solarmodule | Anzahl der Solarmodule, von 0 bis 2. | 0 |
| Umgebungssensor aktivieren | Allgemeine Umgebungsregister einschließlich Außentemperatur einlesen, sofern vorhanden. | Aus |
| E-Manager aktivieren | Register des E-Managers einlesen, sofern vorhanden. | Aus |

Die Anzahl und Reihenfolge der Module müssen der Lambda-Regelung entsprechen; die Module werden nicht automatisch erkannt. Der Einrichtungsdialog prüft Register 1000 per Modbus. Wird die Verbindung abgelehnt, Adresse, Port und Modbus-Freigabe an der Regelung prüfen. Nach der Einrichtung lassen sich Adresse und Port über **Neu konfigurieren** und die Modulanzahlen über die **Optionen** ändern.

## Funktionen und Bedienung

Die Integration erzeugt Geräte und Entitäten anhand der gewählten Module. Sie liest unter anderem Temperaturen, Betriebszustände, Leistung, COP und Energiezähler, soweit die jeweilige Regelung die definierten Register bereitstellt. Nicht alle Anlagen besitzen alle Module oder unterstützen alle Register. Adresse und Port werden über **Neu konfigurieren** geändert; Modulanzahlen über die Integrationsoptionen. Neue Installationen aktualisieren die Werte alle 30 Sekunden. Ein früher eingestelltes Abfrageintervall bleibt zunächst erhalten; für individuelle Intervalle kann die regelmäßige Abfrage in den Systemoptionen deaktiviert und eine Home-Assistant-Automation verwendet werden. Bei einem Verbindungsverlust werden Daten vorübergehend als nicht verfügbar markiert und die Verbindung erneut aufgebaut.

**Anzeigen und Bedienen:** Die Integration bietet bewusst nur die folgenden direkten Bedienelemente an. Die Verfügbarkeit hängt von Firmware und Ausstattung ab.

| Modul | Anzeige | Veränderbar |
| --- | --- | --- |
| Wärmepumpe | Betriebs- und Fehlerzustände, Temperaturen, Leistung, COP, Energie sowie gegebenenfalls ältere Anforderungsregister | Keine direkten Anforderungswerte oder Passwörter |
| Warmwasser | Betriebszustand, Fehler, Temperaturen, Zirkulationszustand | Warmwasser-Solltemperatur und Button für sofortige Bereitung |
| Puffer | Betriebszustand, Temperaturen und externe Anforderungsvorgaben | Puffer-Maximaltemperatur |
| Heizkreis | Betriebszustand und -modus, Temperaturen sowie externe Vorgaben | Heizkurven-Offset und Raum-Solltemperaturen für Heizen und Kühlen |
| Solar | Betriebszustand, Fehler und Temperaturen | Maximale Speicher- und Umschalttemperatur |
| Außentemperatur / E-Manager | Zustände, Temperaturen und Leistungswerte | Keine direkten Eingaben |

Einige externe Vorgaberegister sind laut Lambda-Protokoll technisch schreibbar. Sie dienen jedoch der externen Steuerung und sind hier bewusst nur als Anzeige umgesetzt. Insbesondere müssen Pufferregister 06–08 laut Hersteller gemeinsam beschrieben werden; einzelne Schreibfelder wären dafür ungeeignet. Das neuere Lambda-Protokoll bezeichnet die früheren Wärmepumpen-Register 14–18 als nicht definiert. Aus Kompatibilitätsgründen werden 15–18, soweit lesbar, nur angezeigt; das frühere Passwortregister 14 wird nicht mehr verwendet.

**Update auf 1.0.6:** Nicht mehr unterstützte Select- und Number-Entitäten werden entfernt und gegebenenfalls durch Sensoren ersetzt. Dashboards und Automationen, die die alten Entitäten verwenden, müssen angepasst werden. Der Warmwasser-Button und die oben genannten Sollwerte bleiben erhalten.

### Warmwasser über Matter und Alexa starten

1. Nach der Installation oder dem Update Home Assistant neu starten.
2. Im Home Assistant Matter Hub den Schalter **Warmwasser Start** in den Filter der gewünschten Bridge aufnehmen; ggf. anhand der tatsächlichen Entity-ID oder eines Labels. Der vorhandene Button kann je nach Matter-Hub-Version und Filter ebenfalls direkt unterstützt werden.
3. Die Bridge mit Alexa koppeln bzw. Alexa nach Geräten suchen lassen. Den gefundenen Schalter beispielsweise „Warmwasser“ nennen.
4. Mit „Alexa, schalte Warmwasser ein“ wird eine einmalige Ladung angefordert. Der Schalter geht nach dem Senden wieder aus; der Schalterzustand sagt nichts über den Heizvorgang aus. Ein Abschaltbefehl bricht die Ladung nicht ab.

## Entfernen

1. Unter **Einstellungen → Geräte & Dienste → Lambda Heat Pump** das Menü öffnen und die Integration löschen. Dadurch werden die zugehörigen Geräte und Entitäten entfernt; darauf verweisende Dashboards und Automationen gegebenenfalls anpassen.
2. In HACS beziehungsweise im Marketplace die Integration deinstallieren. Bei manueller Installation stattdessen den Ordner `custom_components/lambda_heat_pump` entfernen.
3. Home Assistant neu starten, damit der Integrationscode vollständig entladen wird.

## Fehlerbehebung

- Keine Verbindung: Netzwerk, Adresse, Port, aktivierten Modbus-TCP-Zugang und ggf. Firewall prüfen. Der Einrichtungsdialog prüft die Modbus-Verbindung mit einem Lesezugriff auf Register 1000; der erste vollständige Registerabruf erfolgt beim Start der Integration.
- Integration nicht ladbar: Home Assistant neu starten und unter **Einstellungen → System → Protokolle** nach `lambda_heat_pump` suchen. Home Assistant muss die im Manifest angegebene Abhängigkeit installieren können.
- Entitäten nicht verfügbar: Modulanzahl und Reihenfolge prüfen. Lehnt die Regelung ein Register mit „Illegal Data Address“ ab, bleiben die betroffenen Entitäten nicht verfügbar; lesbare Register werden weiter aktualisiert. Nach einer Änderung der Regelung die Integration neu laden, um die Adressen erneut zu prüfen. Bei Verbindungsfehlern kann der gesamte Aktualisierungslauf fehlschlagen.
- Warmwasserstart mit Modbus-Fehler 2: Die Regelung lehnt das Startregister ab. Das ältere, im Repository enthaltene Protokoll dokumentiert den Einmal-Start nicht; das neuere Lambda-Protokoll 1.2 nennt Register 2007. Mit Lambda bzw. dem Fachbetrieb anhand der Regler-Softwareversion klären, ob das Register unterstützt wird. Die Integration verändert die Solltemperatur nicht automatisch als Ersatz.
- Abweichende Werte: Registerbelegung und Firmwarestand mit der mitgelieferten Lambda-Dokumentation vergleichen. Die Integration wurde nicht mit jeder Anlagen- und Firmwarevariante validiert.

<!-- ha-marketplace:exclude-start -->
## Entwicklung und Tests

Der dokumentierte Abgleich mit den Bronze-Regeln steht in [QUALITY_SCALE.md](QUALITY_SCALE.md).

### Versionen veröffentlichen

Die Version in `custom_components/lambda_heat_pump/manifest.json` folgt dem Format `MAJOR.MINOR.PATCH`, zum Beispiel `1.0.6`. Für jede veröffentlichte Version wird ein GitHub-Release mit demselben Tag erstellt. Erst das veröffentlichte Release – nicht allein ein Git-Tag oder ein Commit – stellt dem Marketplace eine auswählbare Versionsnummer bereit. Änderungen am `main`-Branch erscheinen nach dem ersten Release erst mit einem neuen Release als stabiles Update.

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
