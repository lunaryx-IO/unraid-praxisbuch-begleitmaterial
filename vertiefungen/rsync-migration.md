# Dateimigration mit rsync auf Linux

## Ein optionaler rsync-Weg auf Linux

Für größere gewöhnliche Dateibestände kann rsync wiederholbare Übertragungen erleichtern. Die folgenden Befehle führen Sie auf dem vorbereiteten Linux-Übertragungsrechner aus. Dort bezeichnet `/mnt/altquelle` den tatsächlich eingehängten, nur lesbaren Quellshare und `/mnt/neuziel` den tatsächlich eingehängten Zielshare. Die beiden Beispielpfade setzen diese Verbindungen voraus. Auf dem Unraid-Host nur Ordner mit denselben Namen anzulegen würde diesen Aufbau nicht herstellen.

Prüfen Sie beide Mounts und deren tatsächliche Serveradressen zuerst mit dem dafür vorgesehenen Systemwerkzeug. Ein bloßes `test -d` würde nur beweisen, dass ein Verzeichnis existiert. Wenn eine Verbindung fehlt oder auf den falschen Server zeigt, wird nicht kopiert. Der Zielunterordner `migration-01` muss zu diesem Vorhaben gehören und darf keine fremden Daten enthalten.

Ein Probelauf zeigt geplante Änderungen, ohne sie anzuwenden:

```bash
rsync -rlt --dry-run --itemize-changes -- \
  /mnt/altquelle/ /mnt/neuziel/migration-01/
```

`-r` nimmt Unterverzeichnisse mit, `-l` behandelt symbolische Links nach rsync-Regeln, und `-t` versucht Änderungszeiten zu erhalten. Ein SMB-Ziel muss die gewünschte Linkbehandlung tatsächlich unterstützen; für unseren gewöhnlichen Dateibestand sind solche Links vorher ausgeschlossen oder gesondert behandelt. Wir verwenden bewusst keine pauschale vollständige POSIX-Archivkopie mit Eigentümern, Gruppen und Rechten. Der abschließende Schrägstrich an der Quelle bedeutet, dass deren Inhalt in das Ziel übertragen wird.

Lesen Sie den Probelauf vollständig. Erst wenn der angezeigte Umfang stimmt, erfolgt derselbe Aufruf ohne `--dry-run`. Der Befehl enthält kein `--delete`: Zusätzliche Zieldateien werden dadurch nicht automatisch entfernt. Ein Probelauf garantiert außerdem nicht, dass ein später veränderter Quellbestand gleich aussieht. Zwischen Prüfung und Ausführung gelten deshalb dieselben festen Pfade und der dokumentierte Arbeitszustand.

Für den abschließenden inhaltlichen Abgleich eines ruhenden Bestands ergänzen Sie die Prüfsummenoption in einem weiteren Probelauf:

```bash
rsync -rltc --dry-run --itemize-changes -- \
  /mnt/altquelle/ /mnt/neuziel/migration-01/
```

Dieser Vergleich liest viel Inhalt und kann lange dauern. Die Ausgabe muss fachlich interpretiert werden: Zeitstempel- oder Linkabweichungen sind andere Befunde als geänderte Dateiinhalte. Zusätzliche Dateien am Ziel benötigen zudem eine eigene Bestandsprüfung, da hier keine Löschsynchronisation angefordert wird. Die [offizielle rsync-Manpage](https://download.samba.org/pub/rsync/rsync.1) beschreibt die Optionen und Rückgabewerte.

Endet rsync mit einem Fehler, sehen Sie sich den Rückgabewert und die betroffenen Dateien an. Auch nach einer weitgehend gelungenen Übertragung können einzelne Dateien fehlen oder nur teilweise angekommen sein. Während des Laufs verschwundene Quelldateien weisen beispielsweise auf weitere Änderungen an der Quelle hin. Klären Sie die Ursache, dokumentieren Sie die betroffenen Stellen und wiederholen Sie danach nur die nötigen Schritte.

Wenn Sie zur Kontrolle den Unraid File Manager verwenden, achten Sie auf Share, Datenträger und Auswahl. Für das Löschen über **Location** ist mindestens der korrigierte Stand 7.4.1 erforderlich. Die Migrationsquelle bleibt erhalten, bis Pilotbestand und Rechte am Ziel geprüft sind. Bei einem Wechsel von TrueNAS dokumentieren Sie beispielsweise, welche Gruppe einen privaten Ordner öffnen darf. Prüfen Sie dies am Ziel mit einem berechtigten und einem unberechtigten Konto. Ein passender Datei-Hash sagt über die Übernahme einer NFSv4-ACL nichts aus. [Unraid-Korrektur](https://docs.unraid.net/unraid-os/release-notes/7.4.1/) · [TrueNAS-Berechtigungen](https://www.truenas.com/docs/scale/26/datasets/permissions/configuringacls/)
