# Optionales Expertenwissen E4: VM-Ressourcen und eine eigene Grafikzuweisung

> **Optionales Expertenwissen – zum späteren Wiederaufgreifen.** Hier untersuchen wir feste CPU-Zuordnung und eine eigene Grafikausgabe für den Linux-Gast als zwei getrennte Projekte. Zum Ausprobieren brauchen Sie eine funktionierende Linux-VM samt kaltem Restore aus Kapitel 22, eine gesicherte Konfiguration, Kenntnisse der IOMMU-Gruppen und einen lokal vorbereiteten Rückweg aus Kapitel 20. Beim ersten Durchgang geht es in Kapitel 21 mit der Sicherungsplanung weiter. Die bisherigen VMs und der weitere Grundweg setzen weder CPU-Isolation noch Grafik-Passthrough voraus.

Für die folgenden Versuche wählen Sie zunächst ein konkretes Ziel. Vielleicht soll eine Anwendung auch neben laufenden Containern gleichmäßiger reagieren, vielleicht braucht der Gast eine physische Grafikausgabe. Zusätzliche vCPUs, feste Kernzuweisung und GPU-Passthrough beeinflussen jeweils andere Teile des Systems. Wir verändern sie deshalb einzeln und behalten eine bekannte Ausgangskonfiguration zum Vergleichen.

## CPU-Nummern sind noch keine physischen Kerne

Lesen Sie auf dem Unraid-Host `lscpu -e=CPU,CORE,SOCKET,NODE,ONLINE`. Zusammen mit der Systemübersicht zeigt diese Tabelle, welche logischen CPUs zu einem physischen Kern gehören. Die [lscpu-Referenz](https://man7.org/linux/man-pages/man1/lscpu.1.html) erklärt die Spalten. Zwei SMT-Threads desselben Kerns teilen Ausführungsressourcen; sie sind nicht zwei vollständig unabhängige Kerne. Auf Hybridprozessoren kommen unterschiedliche Kerntypen hinzu. Übertragen Sie daher keine fremde Zahlenreihe als vermeintlich optimale Belegung.

Unser **konstruiertes Zuordnungsbeispiel** verwendet sechs gleichartige Kerne mit je zwei Threads. Die zuvor geprüften Paare lauten `0/6`, `1/7`, `2/8`, `3/9`, `4/10` und `5/11`. Nur wenn Ihre Tabelle genau diesen Aufbau zeigt, sind die folgenden Zahlen unmittelbar verwendbar. Andernfalls zeichnen Sie zunächst Ihre eigene Zuordnung.

| Aufgabe im Beispiel | Logische CPUs | Bedeutung |
|---|---|---|
| Host und übrige Dienste | 0/6, 1/7, 4/10, 5/11 | Genügend Reserve für Verwaltung, Netzwerk, Speicher und weitere Anwendungen |
| Vier vCPUs des Testgasts | 2, 8, 3, 9 | Zwei vollständige physische Kerne mit deren SMT-Threads |
| QEMU-Verwaltungsarbeit | zunächst Standard | Eigene spätere Messfrage; nicht gleichzeitig umstellen |

Diese Verteilung ist ein kontrollierter Versuch, kein empfohlenes Verhältnis für jeden Server. Ein Host mit viel Netzwerk- und Speicherarbeit kann mehr Reserve benötigen. Wenn beide SMT-Geschwister derselben VM zugeordnet sind, konkurriert auf diesem Kern zumindest nicht absichtlich der ausgewählte andere Container mit einem Geschwisterthread. Andere gemeinsame Ressourcen wie Cache, Speicherbandbreite und thermisches Budget bleiben bestehen.

<!-- W20E -->

Die Zuordnungsskizze zeigt das konstruierte Beispiel; Ihre reale Topologie bleibt maßgeblich.

![SMT-Geschwister eines physischen Kerns gemeinsam betrachten.](../bilder/W20E.png)

## Eine vergleichbare Ausgangslast herstellen

Verwenden Sie `linux-lernserver` mit einem künstlichen Datenbestand. Sichern Sie dessen ausgeschaltete Definition mit dem Verfahren aus Kapitel 22. Für den Vergleich muss die vCPU-Anzahl bereits vor dem ersten Messlauf feststehen. Falls Sie von zwei auf vier vCPUs erweitern, erledigen und prüfen Sie dies zuerst; erst danach beginnt der Vergleich mit unveränderten vier vCPUs. RAM, virtuelle Disk, Gastsoftware und Stromprofil bleiben während der Messreihe gleich.

Wählen Sie eine für Ihren Alltag passende Aufgabe, etwa das wiederholte Packen desselben künstlichen Projektordners im Gast. Verwenden Sie je Lauf ein neues Ausgabeverzeichnis, dasselbe Werkzeug und dieselben Optionen. Der Ordner liegt auf der Gastdisk, nicht wechselweise auf SMB und lokal. Erfassen Sie drei Durchläufe im ruhigen Zustand und drei mit einer klar begrenzten, stets gleichen Hintergrundlast eines anderen bereits bekannten Dienstes. Halten Sie Laufzeit und wahrnehmbare Reaktionsprobleme fest. Starten Sie dafür weder einen Rebuild noch eine Dateisystemreparatur als künstliche Last.

Ob CPU-Pinning helfen kann, hängt davon ab, worauf die Aufgabe wartet. Verbringt sie viel Zeit mit der Gastdisk, wird eine andere Kernzuordnung daran möglicherweise wenig ändern. Der gemeinsame Blick auf Gast-CPU und Datenträgerwartezeit hilft bei dieser Unterscheidung; Kapitel 28 geht näher darauf ein. Bei thermischer Drosselung oder neuen Hostfehlern halten Sie an, weil diese Bedingungen den Vergleich verfälschen.

## Pinning einstellen und tatsächlich kontrollieren

Stoppen Sie den Gast geordnet. Öffnen Sie `Settings → CPU Pinning` beziehungsweise die CPU-Zuordnung der VM-Konfiguration und weisen Sie der Test-VM ausschließlich die zuvor bestimmten logischen CPUs zu. Im konstruierten Beispiel sind das `2,8,3,9`. Achten Sie darauf, dass keine andere fest gebundene Last dieselben Kerne beansprucht. Speichern Sie die Definition und lesen Sie sie erneut, bevor Sie starten. Der konkrete Menüumfang ist mit der installierten Version abzugleichen; die [Unraid-Einstellungsdokumentation](https://docs.unraid.net/unraid-os/getting-started/set-up-unraid/customize-unraid-settings/) beschreibt Pinning und Isolation getrennt.

Nach dem Gaststart lesen Sie auf dem Host:

```bash
virsh vcpupin linux-lernserver
virsh vcpupin linux-lernserver --config
virsh emulatorpin linux-lernserver
virsh dumpxml linux-lernserver --inactive
```

Die ersten beiden Abfragen vergleichen aktive und gespeicherte Zuordnung. Die letzte zeigt die persistente Definition. Ein vorübergehend gesetzter Livewert wäre nach dem nächsten Gaststart möglicherweise verschwunden. Notieren Sie die tatsächlich erkennbaren Zuordnungen und korrigieren Sie Abweichungen über den zuständigen VM-Verwaltungsweg.

Im XML kann die beispielhafte Einzelzuordnung wie folgt aussehen. **Dieser Ausschnitt dient dem Lesen, nicht dem Ersetzen einer vollständigen VM-Datei.** Er setzt vier vorhandene vCPUs und genau die oben genannten Hostnummern voraus:

```xml
<cputune>
  <vcpupin vcpu="0" cpuset="2"/>
  <vcpupin vcpu="1" cpuset="8"/>
  <vcpupin vcpu="2" cpuset="3"/>
  <vcpupin vcpu="3" cpuset="9"/>
</cputune>
```

`emulatorpin` betrifft andere QEMU-Arbeit als die vCPU-Threads. I/O-Threads sind wiederum eine eigene, tatsächlich zu konfigurierende Größe. Das Einfügen beliebiger Threadnummern erzeugt keine sinnvolle Lastverteilung. Die [libvirt-Definition für CPU-Tuning](https://libvirt.org/formatdomain.html#cpu-tuning) und die [virsh-Abfragen](https://libvirt.org/manpages/virsh.html) geben die genaue Bedeutung an. Für diesen ersten Vergleich lassen Sie beide Zusatzbereiche unverändert.

Wiederholen Sie nun dieselben sechs Durchläufe und vergleichen Sie Median und Streuung der Laufzeiten. Der beste Einzelwert allein kann leicht täuschen. Beobachten Sie daneben den Host: Verwaltung, andere Dienste und Dateizugriffe sollen weiterhin angemessen reagieren. Erst wenn auch diese Aufgaben gut funktionieren, passt die Änderung zum gesamten Server.

## Isolation erst als zweite Entscheidung

Pinning beschränkt zunächst die möglichen CPUs des ausgewählten Prozesses. Daraus entsteht noch kein exklusiver Besitz des Kerns. Eine CPU-Isolation verändert zusätzlich die Verteilung gewöhnlicher Hostarbeit. Sie ist keine Sicherheitsgrenze zwischen Gästen und keine Garantie, dass keinerlei Interrupt- oder Kernelarbeit auftritt. Die genaue Wirkung hängt von Kernel und Konfiguration ab.

Wenn der erste Vergleich einen plausiblen Nutzen einer stärkeren Trennung erwarten lässt, sichern Sie die Bootkonfiguration und den aktuellen Stand der CPU-Seite. Halten Sie den lokalen Konsolenzugang bereit. Markieren Sie in `CPU Isolation` nur die bereits für den Gast vorgesehenen vollständigen Kernpaare. Lassen Sie ausreichend nicht isolierte Hostkerne frei. Speichern Sie, dokumentieren Sie die Änderung und starten Sie den Host im geplanten Wartungsfenster geordnet neu. Für diese Einstellung ist der Hostneustart relevant; ein bloßer Gastneustart genügt nicht.

Kontrollieren Sie nach dem Start zunächst Hostdienste und CPU-Einstellung, dann den Gast. Wiederholen Sie die unveränderte Messreihe. Nehmen Sie die Isolation bei fehlendem Nutzen über dieselbe Seite zurück und prüfen Sie nach dem nächsten geordneten Neustart den ursprünglichen Zustand. Falls bereits die Hostverwaltung nicht zuverlässig funktioniert, endet der Versuch; der vorbereitete lokale Zugang und die gesicherte Bootkonfiguration werden benötigt. Ändern Sie in diesem Fenster keine Gerätebindung und keine Netzwerkadresse.

## Eine eigene Linux-Grafik-VM vorbereiten

Das zweite Projekt verwendet eine **zusätzliche** entbehrliche PCIe-GPU, die vom vorgesehenen Linux-Gast unterstützt wird. Die Hostanzeige beziehungsweise Fernverwaltung bleibt bei einer anderen Grafikeinheit. Die Intel-iGPU aus E3 wird nicht zugleich an diesen Gast abgegeben. GPU-Modell, Revision, Gruppe und alle Kartenfunktionen müssen dokumentiert sein; eine universelle Kompatibilitätszusage für beliebige Karten wäre unzuverlässig.

Erstellen Sie nach dem VM-Grundverfahren einen neuen Gast `linux-grafiktest` mit einer neuen virtuellen Disk und einer eigenen Ubuntu-Desktop-24.04-Installation. Verwenden Sie ausschließlich eine entbehrliche virtuelle Zielplatte; das ist nicht die physische Installation des unabhängigen Sicherungsrechners. Beginnen Sie mit VNC, einer dokumentierten Q35-/OVMF-Konfiguration, deaktiviertem Autostart und dem Standard-CPU-Verhalten. Der Gast muss zunächst ohne physische GPU mehrfach starten, seine Testdatei lesen und ordentlich herunterfahren können. Speichern Sie dann seine ausgeschaltete Definition und den vollständigen kalten Zustand wie in Kapitel 22. Dieser Linux-Versuch benötigt kein Windows-vTPM.

Prüfen Sie bei eingeschaltetem Host anhand der Systemgeräteübersicht, dass die zusätzliche Karte und ihre mitzugebenden Funktionen keine benötigten Hostgeräte in derselben ungeeigneten Gruppe mitreißen. Bereiten Sie den oben beschriebenen selektiven VFIO-Rückweg vollständig vor. Wenn für Ihre Hardware ACS Override, ein fremdes vBIOS oder unbekannte Kernelmodule vorausgesetzt werden, gehört sie nicht zu diesem begrenzten Referenzversuch.

## GPU-Zuweisung als einzelne Änderung durchführen

1. Stoppen Sie `linux-grafiktest`, binden Sie nur die geprüften Funktionen der zusätzlichen Karte über `Tools → System Devices` an VFIO und starten Sie den Host geordnet neu.
2. Prüfen Sie zuerst Array, Pools, Netzwerk und Hostkonsole. Lesen Sie bei der betreffenden PCI-Adresse mit `lspci -nnk`, welcher Treiber tatsächlich zuständig ist. Erst bei erwarteter VFIO-Bindung geht es weiter.
3. Öffnen Sie die ausgeschaltete VM zur Bearbeitung. Wählen Sie unter Graphics Card die identifizierte zusätzliche GPU. Wählen Sie deren eigene Audiofunktion nur dann zusätzlich aus, wenn sie zur vorgesehenen Karte gehört. Kein anderer Hostcontroller wird hinzugefügt.
4. Belassen Sie Maschinentyp, Firmware, Diskcontroller und CPU-Zuordnung. Speichern Sie die Definition und vergleichen Sie die neuen Gerätezuweisungen mit den notierten PCI-Funktionen.
5. Verbinden Sie den Testmonitor mit der zusätzlichen Karte und wählen Sie am Monitor den richtigen Eingang. Die Unraid-VNC-Ansicht ist kein Ersatz für diesen physischen Bildausgang.
6. Starten Sie den Gast. Prüfen Sie im Linux-Gast `lspci -nnk`, den geladenen Gasttreiber, den Desktop und eine eigene Testdatei. Ein generischer Anzeigeweg ohne korrekt arbeitenden Gasttreiber belegt noch nicht das gewünschte Grafikverhalten.
7. Fahren Sie den Gast geordnet herunter und starten Sie ihn erneut. Wiederholen Sie diesen Wechsel dreimal; danach folgt ein geplanter Hostneustart mit erneutem Gaststart.

Dieser Weg folgt dem Prinzip der [Unraid-Gerätezuweisung](https://docs.unraid.net/unraid-os/using-unraid-to/create-virtual-machines/vm-setup/). Modellabhängige Treiberpakete beziehen Sie ausschließlich über die zum Gast passende Distribution beziehungsweise den Hardwarehersteller. Ein fehlendes Bild rechtfertigt keinen gleichzeitigen Wechsel von Firmware, Maschinenmodell und Bootdisk.

## Fehler nach Zeitpunkt unterscheiden

| Zeitpunkt des Fehlers | Was zuerst geprüft wird |
|---|---|
| Host verliert vor dem Gaststart Netzwerk oder Speicher | Falsche Gruppe/Funktion gebunden; lokalen VFIO-Rückweg verwenden |
| Gast läuft, physischer Monitor bleibt dunkel | Tatsächlicher Kartenanschluss, Eingang, gespeicherte Grafikauswahl, Gasttreiber und VM-Log |
| Erster Gaststart funktioniert, zweiter nicht | Rücksetzen des Geräts und Host-/Gastlogs; nicht als bestandene Abnahme werten |
| Bild vorhanden, Anwendung bleibt langsam | Gasttreiber, tatsächliche Rendernutzung und Last; CPU-/Disk-/Netzproblem getrennt prüfen |
| Verhalten ändert sich erst nach Hostneustart | Persistente Bindung und vollständige VM-Definition mit dem vorherigen Stand vergleichen |

Der Rückweg beginnt bei ausgeschaltetem Gast: Entfernen Sie ausschließlich die neue GPU-/Audiozuordnung aus seiner Definition und wählen Sie wieder die vorherige virtuelle Grafik. Stellen Sie die vorherige VFIO-Bindungsliste über den dokumentierten Weg wieder her, starten Sie den Host falls erforderlich neu und prüfen Sie erneut die VNC-VM. Bewahren Sie die Testdisk und das Protokoll, bis die ursprüngliche Funktion bestätigt ist.

**Ende des optionalen Expertenwissens E4.** Für Kapitel 21 werden weder CPU-Isolation noch GPU-Passthrough gebraucht. Dort wechseln wir auf einen unabhängigen Sicherungsrechner: Eine VM auf diesem Host würde bei dessen Ausfall ebenfalls fehlen.
