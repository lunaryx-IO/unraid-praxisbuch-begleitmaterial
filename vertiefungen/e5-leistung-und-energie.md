# Optionales Expertenwissen E5: Engpässe und Energieverbrauch systematisch untersuchen

> **Optionales Expertenwissen.** Warum bleibt eine Dateikopie langsam, obwohl das Netzwerk schnell ist? Und was weckt eine eigentlich ruhende Festplatte? Vier Diagnosefälle helfen hier beim genaueren Hinsehen. Dafür brauchen Sie bekannte Datenpfade, einen eigenen Testclient und entbehrliche Testdateien. Die bisherigen Messgrundlagen reichen für den normalen Betrieb aus; das Wiederanlaufprojekt in Kapitel 29 lässt sich unabhängig von diesen Übungen durchführen.

Bei der genaueren Fehlersuche wählen Sie zu einer Beobachtung eine passende Gegenprobe. Eine langsame SMB-Kopie kann durch die Quelle, das Netzwerk, einen vollen Pool oder einen einzelnen ausgelasteten Prozess begrenzt sein. Wir betrachten im Folgenden vier solche Fälle und suchen jeweils nach Messungen, die zwischen den möglichen Ursachen unterscheiden. Dabei bleibt sichtbar, welche Erklärung schon gestützt wird und welche noch offen ist.

## Messplätze und Werkzeuge zuordnen

Notieren Sie bei jeder Ausgabe, ob sie vom Client, Unraid-Host oder Gast stammt. Eine Gastmessung sieht virtuelle Geräte und die dem Gast zugewiesenen Ressourcen. Eine CPU-Anzeige des Hosts zeigt wiederum nicht automatisch, welcher Thread im Gast wartet. Vergleichen Sie Zeitstempel und verwenden Sie denselben Zeitraum.

Mit `command -v iostat vmstat ethtool` sehen Sie auf dem Unraid-Host, welche Diagnoseprogramme vorhanden sind. Die folgenden Messungen verwenden diese Werkzeuge beziehungsweise die genannten Kerneldateien. Fehlt ein Programm, können Sie zunächst mit den vorhandenen Systemanzeigen arbeiten und die noch fehlende Messung festhalten. Eine Ergänzung braucht einen zur Unraid-Version passenden, gesondert geprüften Installationsweg; Ubuntu-Pakete sind dafür nicht geeignet.

Bei vorhandenem `iostat` erfasst `iostat -xz -y 1 10` kurze Geräteintervalle. `-y` lässt die anfängliche Statistik seit Systemstart weg. Ordnen Sie Geräte über `lsblk` und Ihr Inventar zu; raten Sie nicht, welche Disk hinter einem Namen steckt. `r_await` und `w_await` beinhalten mittlere Warte- und Bearbeitungszeit, `aqu-sz` beschreibt die mittlere Warteschlange. Eine hohe `%util`-Zahl beweist bei einer modernen SSD nicht für sich allein die maximale Leistungsgrenze. Die [iostat-Referenz](https://man7.org/linux/man-pages/man1/iostat.1.html) erklärt diese Messgrößen.

`vmstat 1 10` ergänzt Prozess-, Speicher- und CPU-Beobachtungen. Beachten Sie auch hier die besondere erste Zeile. Wartende Prozesse, dauerhaft wachsende Warteschlangen und Speicherdruck sind andere Signale als ein hoher, aber produktiver CPU-Anteil. Die [vmstat-Referenz](https://man7.org/linux/man-pages/man8/vmstat.8.html) erläutert die lokalen Spalten. Auf unterstützten Kerneln liefern `/proc/pressure/cpu`, `/proc/pressure/io` und `/proc/pressure/memory` zusätzlich Angaben über Ressourcenwartezeiten; ihr Vorhandensein und Format werden vor der Interpretation geprüft. [PSI](https://docs.kernel.org/accounting/psi.html) beschreibt Druck durch Warten, nicht schlicht den belegten RAM.

## Fall 1: Netzwerk schnell, Dateikopie langsam

Nehmen wir als **konstruiertes Beispiel** etwa 930 Mbit/s bei iperf und 18 MB/s beim Kopieren eines Ordners. Sie beschreiben einen möglichen Befund: Im iperf-Messfenster konnte der geprüfte virtuelle Netzwerkweg deutlich mehr übertragen als bei der Dateikopie. Nun lohnt sich der Blick auf die Unterschiede – Quelle, Dateiprotokoll, Dateimuster und Datenträger.

Vergleichen Sie zuerst einen Ordner mit vielen kleinen Dateien und eine einzelne große eigene Testdatei. Beide dürfen insgesamt ähnlich groß sein, erzeugen aber unterschiedliche Metadatenarbeit. Notieren Sie Dateianzahl und Größe. Wenn die große Datei deutlich besser läuft, untersuchen Sie Öffnen, Anlegen, Rechteprüfung und Clientverhalten, bevor Sie Jumbo Frames oder mehr parallele Verbindungen einschalten.

Für einen bewusst getrennten Speichervergleich können Sie zwei neue private Lernfreigaben anlegen: `experten-array` mit Primary Array/Secondary None und `experten-pool` mit Primary `apps`/Secondary None. Verwenden Sie den Anlege- und Rechteweg aus Kapitel 7 und 10. Der Testclient bekommt ausschließlich die benötigten Rechte. Die Dateien bleiben klein genug, dass die Mindestreserve beider Speicherbereiche einschließlich erwarteter Parallelbelegung erhalten bleibt. Der Mover ist für diese zwei Freigaben kein beteiligter Faktor.

Kopieren Sie denselben vorbereiteten Bestand zunächst in einen neuen Unterordner der einen, dann in einen neuen Unterordner der anderen Freigabe. Die Quelle bleibt unverändert auf demselben Clientlaufwerk. Messen Sie vollständige Laufzeit statt Spitzenanzeige, prüfen Sie die Hashwerte und wiederholen Sie jeden Fall unter vergleichbarer Last. Kopieren Sie nicht direkt zwischen `/mnt/user` und einer überlappenden Pool-/Diskansicht. Ein Datenbestand, der bereits komplett im RAM liegt, beantwortet eine andere Frage als ein erster Lauf; kennzeichnen Sie beide.

Beobachten Sie gleichzeitig Gerätewartezeiten und die tatsächliche Hostlast. Wenn beide Ziele gleich langsam sind und bereits das Lesen des Clientbestands begrenzt, ist der NAS-Pool nicht die naheliegende erste Baustelle. Wenn nur das Array während eines anderen Jobs wartet, prüfen Sie diesen Lastkonflikt. Wenn ein einzelner Dienstthread ausgelastet ist, kann die Gesamt-CPU trotzdem frei wirken. Erst nach dieser Eingrenzung lohnt eine gezielte zusätzliche Protokolluntersuchung.

Lesen Sie bei einer fraglichen Linkrate mit `ethtool` die identifizierte physische Schnittstelle und vergleichen Sie deren Statistik vor und nach dem Transfer. Fehlerraten werden als Zuwachs betrachtet, nicht als undatierte Gesamtsumme. Die [ethtool-Referenz](https://man7.org/linux/man-pages/man8/ethtool.8.html) unterscheidet lesende Anzeigen von verändernden Optionen. In diesem Versuch werden weder Offloads noch Ringgrößen noch Autonegotiation auf Verdacht umgestellt. Ein Gast-iperf-Lauf ersetzt außerdem keine getrennte Untersuchung der Hostschnittstelle.

## Fall 2: Der Pool wird trotz Mover immer voller

Die wichtige Rechnung ist hier eine Mengenbilanz. Notieren Sie freien Platz zur selben Tageszeit, neu eingegangene Daten, App-/VM-Wachstum und tatsächlich abgeflossenen Mover-Bestand. Ein Mover-Protokoll mit erfolgreichem Ende sagt allein nicht, dass er mehr entfernen konnte, als seit gestern dazugekommen ist.

Ordnen Sie zunächst jeden wachsenden Ordner einer Freigabe und einem Dienst zu. Dauerhafte `appdata`-, `domains`- und Datenbankdateien unseres Referenzwegs sollen auf dem Pool bleiben. Ihre Zunahme wird nicht durch einen häufigeren Mover beseitigt. Prüfen Sie bei einer für das Array vorgesehenen Freigabe dagegen Richtung, erlaubte Ziele, offene Dateien, Zielreserve und tatsächliche Ablage wie in Kapitel 8.

Bei Btrfs ergänzt `btrfs filesystem usage /mnt/apps` die Beobachtung, bei einem gewählten ZFS-Pool die Dataset- und Snapshotbelegung. Snapshots können alte Blöcke weiterhin benötigen, obwohl die aktuelle Datei kleiner geworden ist oder gelöscht wurde. Deshalb unterscheidet sich die logische Ordnersumme möglicherweise vom tatsächlich freigebbaren Platz. Vor dem Entfernen von Snapshots wird ihre Aufbewahrung mit dem Sicherungsbedarf abgeglichen.

Ein sinnvoller Gegenversuch verschiebt genau eine bekannte nicht notwendige Hintergrundaufgabe in ein anderes Zeitfenster oder korrigiert eine nachweislich falsche Freigaberichtung. Danach beobachten Sie mehrere ganze Tageszyklen. Sinkt die Zunahme nur während eines ungewöhnlich ruhigen Wochenendes, ist die Alltagsfrage noch nicht beantwortet. Bei unterschrittener Arbeitsreserve stoppen Sie neue nicht notwendige Importe, bevor Sie weitere Lasttests beginnen.

## Fall 3: Eine VM stockt bei scheinbar freier CPU

Beobachten Sie im Gast und auf dem Host denselben Vorgang. Unterscheiden Sie Rechenlast eines einzelnen Threads, Warten auf die virtuelle Disk, Speicherdruck und einen tatsächlich langsamen Netzwerkzugriff. Die Aussage „Gesamt-CPU 20 Prozent“ schließt einen ausgelasteten Kern nicht aus. Zusätzliche vCPUs lösen keine seriell arbeitende Anwendung und können die Planung anderer Lasten erschweren.

Vergleichen Sie die Aufgabe einmal ohne den zeitgleichen geplanten Medienimport und einmal mit demselben Import. Wenn in der zweiten Messung die Pool-Wartezeit steigt und beide Anwendungen dieselbe SSD-Gruppe beanspruchen, ist die Konkurrenz beim Speicher eine konkretere Hypothese als CPU-Pinning. Verschieben Sie testweise das Importfenster; verändern Sie zunächst keine QEMU-Caches, Dateisystemeigenschaften oder Gasttreiber.

Zeigt der Vergleich CPU-Konkurrenz, bietet E4 aus Kapitel 20 einen gezielten Pinning-Versuch. Dazu wird zuvor die tatsächliche SMT-/Kernzuordnung geprüft. Hybridprozessoren und Systeme mit mehreren NUMA-Knoten bringen weitere Eigenschaften mit, die im einfachen Beispiel nicht vorkommen. Die geeignete Zuordnung richtet sich deshalb nach dieser Topologie und der beobachteten Last.

Dokumentieren Sie nach jeder Veränderung auch die Auswirkungen auf Dateiserver und andere Container. Eine einzelne verbesserte Anwendung ist nur dann ein Gewinn, wenn die übrigen Anforderungen innerhalb ihrer festgelegten Grenzen bleiben. Bewahren Sie die alte Konfiguration als klar benannten Rückweg auf.

## Fall 4: Festplatten schlafen nicht oder der Leerlauf bleibt hoch

Beobachten Sie zunächst, **welches** Gerät wann aufwacht. Verknüpfen Sie den Zeitpunkt mit Bibliotheksscans, Dateizugriffen, Sicherungen, Mover, SMART-Abfragen und Verwaltungsanzeigen. Ein häufiges Abfragen eines Laufwerks kann die Beobachtung selbst verändern. Starten Sie während dieser Untersuchung keine vollständigen Verzeichnislisten oder Prüfsummenläufe über den betroffenen Bestand.

Die Kernelzähler unter `/proc/diskstats` lassen sich vergleichen, ohne Nutzdateien zu lesen. Zwei mit Uhrzeit festgehaltene Stichproben zeigen zusätzliche Ein-/Ausgaben des zugeordneten Blockgeräts. Den verursachenden Prozess nennen sie allein noch nicht. Ein zeitlich passender geplanter Job ist deshalb ein Ansatz für die nächste Gegenprobe: Nur diesen einen entbehrlichen Job pausieren Sie kurz zum Vergleich. Notwendige Sicherungen bleiben im Betriebsplan erhalten.

Bleibt ein System auch mit ruhenden HDDs verbrauchsstark, betrachten Sie CPU-Ruhezustände, PCIe-Geräte, Netzwerkkarten und die tatsächlich verwendete Stromrichtlinie. C-States betreffen CPU-Ruhephasen; ASPM betrifft Energieverwaltung von PCIe-Verbindungen. Beides ist nicht dasselbe wie Spindown. Die [Kernelbeschreibung der CPU-Ruhezustände](https://docs.kernel.org/admin-guide/pm/cpuidle.html) erklärt den Zusammenhang von Wartezeit, Aufwachlatenz und möglicher Einsparung.

Für einen ersten Vergleich dokumentieren Sie die bisherige Einstellung und messen den Gesamtverbrauch über dasselbe ruhige Zeitfenster. Ändern Sie danach genau eine offiziell unterstützte Stromoption Ihrer Hardware beziehungsweise der Unraid-Power-Mode-Seite. Keine erzwungenen ASPM-Kernelparameter und keine pauschale `powertop --auto-tune`-Übernahme. Prüfen Sie nach der Änderung Netzwerkstabilität, Gerätefehler, Gaststart, Dateiübertragung und erneute Ruhephase. Neue PCIe-/Linkfehler oder Hänger beenden den Versuch; stellen Sie den vorherigen Wert wieder her.

Ein Rechenbeispiel hilft, eine mögliche Energieeinsparung einzuordnen: 8 Watt weniger über 24 Stunden an 365 Tagen entsprechen etwa 70 kWh im Jahr. Mit Ihrem Tarif können Sie daraus einen Betrag ableiten. Ob sich diese Differenz am eigenen Server erreichen lässt, muss die Messung zeigen. Vergleichen Sie dafür gleichartige Zeiträume einschließlich zusätzlicher Arbeit und gegebenenfalls der USV-Verluste, bevor Sie die Rechnung für eine Kaufentscheidung verwenden.

## Aus Beobachtungen eine überprüfbare Entscheidung machen

Notieren Sie im Versuchsblatt Ihre Vermutung, die Ausgangskonfiguration, den einzeln veränderten Faktor und mehrere Messwerte. Ergänzen Sie Nebenwirkungen und Rückweg. Beschreiben Sie danach möglichst konkret, was die Gegenprobe eingegrenzt hat, etwa: „Die große Datei bleibt am Array langsam, am Pool nicht; Client und Verbindung waren gleich.“ Damit haben Sie einen brauchbaren Ansatz für den nächsten Schritt, auch wenn die endgültige Ursache noch nicht feststeht.

Nach der Inhaltsprüfung kehrt der Server in den normalen Betrieb zurück. Dazu gehören die vorgesehenen Sicherungs- und Wartungsjobs. Eigene Testdateien und zusätzliche Testfreigaben können nach Kontrolle ihres Inhalts entfernt werden. Die Messnotizen bleiben nützlich: Nach einem späteren Hardware- oder Softwarewechsel zeigen sie, unter welchen Bedingungen das frühere Ergebnis entstanden ist.

**Ende des optionalen Expertenwissens E5.** Im folgenden Kapitel führen wir den Wiederanlauf zusammen. Die Diagnoseübungen und ihre Messwerte sind dafür keine Voraussetzung.
