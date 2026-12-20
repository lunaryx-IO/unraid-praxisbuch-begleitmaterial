# Einen Array-Ausfall im getrennten Labor durchspielen

## Den Laborfall vorbereiten

Ab hier beginnt eine gesonderte Laborübung. Wer gerade einen echten ungeklärten Ausfall untersucht, springt nicht in diese Simulation: Dessen Zustand muss zuerst eingeordnet und gesichert werden. Im vorbereiteten Labor nehmen wir dagegen die Zuweisung eines Datenlaufwerks gezielt zurück und beobachten die Emulation. Das erzeugt weder einen echten Hardwaredefekt noch einen Schreibfehler. Die folgenden Simulations-, Ersatz- und Abschlussabschnitte gelten nur für diesen bekannten Übungsaufbau.

Voraussetzungen sind ein separates entbehrliches Array, eine bekannte gültige Parität, gesunde übrige Laufwerke und eine unveränderte externe Kopie aller Testdaten. Der Beispielaufbau besitzt eine Paritätsdisk und zwei XFS-Datendisks. Das Ersatzmedium ist mindestens so groß wie das zu ersetzende Datenlaufwerk und nicht größer als die vorhandene Paritätsabdeckung. Vergleichen Sie die tatsächlichen Kapazitäten, nicht nur ähnlich lautende Verkaufsbezeichnungen.

Legen Sie vorab einen kleinen Satz unterschiedlicher Lerndateien auf dem ausgewählten Datenlaufwerk ab. Erfassen Sie dessen physische Zuordnung und die Hashwerte. Prüfen Sie die externe Kopie. Lassen Sie nach bestätigtem gesundem Ausgangszustand einen nicht korrigierenden Paritätscheck abschließen und protokollieren Sie das Ergebnis. Dieser vorbereitende Belastungslauf gehört zum gesunden Labor, nicht automatisch zum ersten Schritt an einer akut sterbenden Produktionsdisk.

Deaktivieren Sie für die Übung den automatischen Start von Anwendungen und VMs. Beenden Sie Dateizugriffe der Clients. Während des kontrollierten Emulationsversuchs soll niemand unbemerkt neue Daten erzeugen. Bereiten Sie eine lokale Hostkonsole vor und planen Sie genug Zeit für den vollständigen Wiederaufbau.

## Ein fehlendes Laufwerk kontrolliert simulieren

1. Stoppen Sie das Array geordnet und prüfen Sie den gestoppten Zustand.
2. Notieren Sie noch einmal Slot und Seriennummer des ausgewählten Datenlaufwerks.
3. Entfernen Sie dessen Zuweisung aus genau diesem Slot. Die übrigen Zuordnungen bleiben erhalten. Verwenden Sie dafür keine neue Gesamtkonfiguration.
4. Starten Sie das Array im vorgesehenen normalen Modus mit dem bewusst fehlenden Datenlaufwerk. Prüfen Sie jede angezeigte Warnung gegen den geplanten Fall.
5. Kontrollieren Sie, dass der erwartete Slot fehlt und dessen Inhalt emuliert wird.
6. Lesen Sie die bekannten Testdateien aus dieser Sicht und vergleichen Sie ihre Hashwerte.

Wenn das Array stattdessen eine unerwartete neue Initialisierung, mehrere fehlende Geräte oder eine Formatierung verlangt, fahren Sie nicht fort. Bewahren Sie die Diagnosedaten und prüfen Sie die Zuordnung. Die [Unraid-Anleitung zum Laufwerkstausch](https://docs.unraid.net/unraid-os/using-unraid-to/manage-storage/array/replacing-disks-in-array/) beschreibt die Unterscheidung von Emulation, Ersatz und Wiederaufbau.

Der physische Ausbau erfolgt erst danach im ausgeschalteten Server. Wir unterstellen keine Hot-Swap-Fähigkeit. Selbst ein Gehäuse mit Wechselrahmen beweist nicht, dass Controller, Stromversorgung und verwendeter Ablauf einen Austausch unter Spannung unterstützen.

## Das Ersatzlaufwerk zuweisen und wiederaufbauen

Stoppen Sie das Array erneut und fahren Sie den Server geordnet herunter. Bauen Sie das dokumentierte Ersatzmedium ein. Bewahren Sie das alte Medium unverändert und eindeutig beschriftet auf. Nach dem Start prüfen Sie zunächst sämtliche erwarteten Seriennummern und die Rolle des neuen Mediums.

Weisen Sie die Ersatzdisk ausschließlich dem freigewordenen Daten-Slot zu. Lesen Sie den angekündigten Vorgang: Er muss zur Rekonstruktion dieses Datenlaufwerks passen. Die Auswahlposition im Menü ist keine Identität. Bei jedem Widerspruch zwischen Slot, Seriennummer und Plan bleibt das Array gestoppt.

Starten Sie den dokumentierten Wiederaufbau. Für den Buchversuch verwenden wir den normalen Arraymodus bei gestoppten Anwendungen und ohne Client-Schreibzugriffe. So bleibt die spätere Datenprüfung unmittelbar nachvollziehbar. Andere Betriebsarten können anders bedient werden und werden nicht mitten in diesem Versuch vermischt.

Bestätigen Sie keine Formatierung. Das neue Laufwerk erhält seinen bisherigen Dateisysteminhalt durch den Rebuild. Ein neues leeres Dateisystem wäre ein anderer Schreibvorgang, dessen Ergebnis ebenfalls in die Paritätsinformationen eingehen kann.

Beobachten Sie während des Rebuilds Fortschritt, Meldungen und Temperaturen. Halten Sie Unterbrechungen und neue Lesefehler fest und prüfen Sie auch nach dem Ende der Fortschrittsanzeige den Abschlussbericht. Kommt ein weiteres Laufwerksproblem hinzu, muss die Lage neu bewertet werden. Beginnen Sie im Aufbau mit nur einer Paritätsdisk nicht zusätzlich einen zweiten Tausch.

## Den Abschluss am Inhalt prüfen

Nach dem technischen Abschluss kontrollieren Sie den Slotzustand, die neue Seriennummer und die Fehlerberichte aller beteiligten Laufwerke. Lesen Sie den gesamten überschaubaren Laborbestand erneut und vergleichen Sie seine gespeicherten Hashwerte mit dem Ausgangsstand.

Prüfen Sie anschließend die privaten Freigaben mit den vorgesehenen Konten. Ein korrekt rekonstruierter Datenträger soll dieselben Dateien und Zugriffsgrenzen liefern. Die Rechteprüfung beantwortet eine andere Frage als der Hashvergleich und gehört deshalb separat ins Protokoll.

Ein zusätzlicher nicht korrigierender Paritätscheck kann den wiederhergestellten Verbund prüfen, wenn Hardwarezustand und Wartungsfenster dies erlauben. Er ersetzt den Dateivergleich nicht. Halten Sie fest, ob dieser Check durchgeführt wurde oder als nächster geplanter Prüfschritt offen bleibt.

Das alte Laufwerk bleibt unverändert, bis der Wiederaufbau, die Inhaltsprüfung und eine aktualisierte unabhängige Sicherung abgeschlossen sind. Kennzeichnen Sie es als historischen Stand. Falls während der Emulation geschrieben wurde, enthält es möglicherweise nicht dieselben Daten wie der jetzt rekonstruierte Verbund.
