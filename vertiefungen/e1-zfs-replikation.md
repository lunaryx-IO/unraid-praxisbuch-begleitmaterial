# Optionales Expertenwissen E1: ZFS-Snapshots und unabhängige Replikation

> **Optionales Expertenwissen – zum späteren Wiederaufgreifen.** Hier verfolgen wir einen ZFS-Dateistand bis auf einen zweiten Server. Zum Ausprobieren brauchen Sie erst die Sicherungsgrundlagen aus Kapitel 21 und den identitätsgeprüften SSH-Zugang aus Kapitel 22. Beim ersten Lesen geht der Aufbau in Kapitel 7 mit den Freigaben weiter; diese Vertiefung ist dafür nicht nötig. Für die spätere Übung verwenden wir zusätzliche ZFS-Lernmedien mit künstlichen Daten. Der Btrfs-Pool `apps` bleibt erhalten.

Bei einer versehentlich überschriebenen Datei ist ein Snapshot angenehm: Solange der Pool funktioniert, lässt sich der frühere Inhalt dort wiederfinden. Geht dagegen der ganze Pool verloren, brauchen Sie diesen Stand auf einem anderen System. Wir beginnen deshalb mit dem Zurücklesen einer einzelnen Datei und übertragen anschließend denselben Stand auf einen zweiten Rechner. So sehen Sie am eigenen kleinen Beispiel, wie Snapshot und unabhängige Replikation zusammenwirken.

## Zwei Lernpools und klare Zuständigkeiten

Verwenden Sie zwei eigene Testhosts mit passenden ZFS-Versionen und jeweils einem neu vorbereiteten, eindeutig identifizierten Lernpool: `zquelle` auf `nas-lab`, `zziel` auf `nas-ziel`. Die Namen sind Beispiele, keine vorhandenen Geräte. Der Zielhost ist unabhängig vom Quellhost und benötigt eine passende eigene Lizenz. Eine zweite VM auf derselben Maschine dient höchstens einer Funktionsprobe; sie belegt keinen getrennten Ausfallbereich.

Erstellen Sie die Pools über die Unraid-Poolverwaltung auf ausdrücklich entbehrlichen Testmedien. Halten Sie Seriennummern, Poolrollen und die komplette Formatierungsanzeige fest, bevor Sie bestätigen. Keines der Geräte aus `apps` oder dem Array wird dafür neu zugewiesen. Für diesen kleinen Versuch genügt je ein einzelnes Lernmedium, dessen fehlende Laufwerksredundanz Sie ausdrücklich notieren. Ein späterer produktiver ZFS-Pool braucht eine eigene Topologieentscheidung. Der [Unraid-ZFS-Überblick](https://docs.unraid.net/unraid-os/advanced-configurations/optimize-storage/zfs-storage/) beschreibt die Einbindung in Unraid.

Prüfen Sie auf beiden Hosts zunächst lesend `hostname`, `zfs version`, `zpool status` und `zfs list -o name,mountpoint,canmount,readonly`. Der Quellpool muss unter `/mnt/zquelle`, der Zielpool unter `/mnt/zziel` eingebunden sein. Stimmen Namen, Gesundheitszustand oder tatsächliche Medien nicht, bleibt die Übung stehen. Exportieren Sie die neuen Lernverzeichnisse nicht zusätzlich per SMB. Es soll keinen zweiten Schreiber geben.

## Datasets nach Lebensdauer trennen

Mit einem Dataset lässt sich ein Teil des ZFS-Bestands eigenständig verwalten. Wir legen hier unter einem nicht selbst eingehängten Elternknoten ein Dataset für Lerndokumente an. Später könnten langlebige Originale, häufig wechselnde Arbeitsdaten und neu erzeugbare Caches auf diese Weise eigene Eigenschaften und Sicherungsfristen erhalten. Wenige klar benannte Bereiche erleichtern den Überblick, weil zu jedem Dataset auch Rechte, Inventar und Wiederherstellung gehören.

Der folgende Block gehört ausschließlich auf den geprüften Quellhost. Vorhandene Namen gelten als Konflikt; der Block ist keine Wiederholungs- oder Reparaturanweisung:

```bash
(
  set -eu
  test "$(hostname)" = nas-lab
  test "$(findmnt -rn -M /mnt/zquelle -o FSTYPE)" = zfs
  test "$(findmnt -rn -M /mnt/zquelle -o SOURCE)" = zquelle
  if zfs list -H zquelle/experten >/dev/null 2>&1; then
    echo 'ABBRUCH: Lernbereich existiert bereits'; exit 1
  fi
  zfs create -o canmount=off zquelle/experten
  zfs create -o compression=lz4 -o quota=2G \
    zquelle/experten/dokumente
  test "$(findmnt -rn -M /mnt/zquelle/experten/dokumente -o SOURCE)" = \
    zquelle/experten/dokumente
  printf '%s\n' 'Lernstand eins: freigegebener Entwurf.' > \
    /mnt/zquelle/experten/dokumente/notiz.txt
  zfs get compression,quota,recordsize,mountpoint,canmount \
    zquelle/experten/dokumente
)
```

Die Quote von `2G` begrenzt hier den kleinen Lernbestand einschließlich des diesem Dataset zugerechneten Snapshotverbrauchs. Sie reserviert keinen physischen Platz. Der ganze Pool braucht weiterhin Reserve. `recordsize` belassen wir beim vorhandenen Standard und protokollieren ihn. Ein anderer Wert ist eine Entscheidung über das tatsächliche Zugriffsmuster, kein allgemeiner Geschwindigkeitsgewinn für „Datenbanken“. Änderungen betreffen nicht automatisch bereits geschriebene Dateien. Die [Dataset-Eigenschaften](https://openzfs.github.io/openzfs-docs/man/master/7/zfsprops.7.html) und [zfs create](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-create.8.html) erläutern diese Unterschiede.

## Einen alten Stand lesen, ohne den neuen zurückzusetzen

Schließen Sie den Editor und prüfen Sie den vollständigen Inhalt der Lerndatei. Erzeugen Sie anschließend den ersten Snapshot und lesen Sie die Datei aus genau diesem Stand:

```bash
(
  set -eu
  zfs snapshot zquelle/experten/dokumente@e1-01
  sha256sum /mnt/zquelle/experten/dokumente/notiz.txt
  sha256sum /mnt/zquelle/experten/dokumente/.zfs/snapshot/e1-01/notiz.txt
)
```

Beide Hashwerte müssen übereinstimmen. Vermerken Sie den Wert außerhalb des Quellhosts. Der versteckte `.zfs/snapshot`-Pfad kann direkt erreichbar sein, obwohl eine gewöhnliche Verzeichnisliste ihn nicht zeigt. Der Snapshot hält den Datasetzustand fest; er stoppt keine Anwendung. Für eine laufende Datenbank gelten weiterhin die Konsistenzregeln aus Kapitel 22. Die [Snapshot-Referenz](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-snapshot.8.html) beschreibt auch den ausdrücklich rekursiven Fall; unser Beispiel hat nur ein Daten-Dataset.

Ändern Sie ausschließlich die neue künstliche `notiz.txt` in „Lernstand zwei: später überarbeiteter Entwurf.“ und speichern Sie. Kontrollieren Sie, dass die aktuelle Datei einen anderen Hash hat, während die Snapshotdatei unverändert geblieben ist. Legen Sie mit `mkdir /mnt/zquelle/experten/ruecklese-01` einen noch unbenutzten Rückleseordner außerhalb des Quelldatasets an. Kopieren Sie die alte Datei dorthin mit `cp -n /mnt/zquelle/experten/dokumente/.zfs/snapshot/e1-01/notiz.txt /mnt/zquelle/experten/ruecklese-01/notiz-alt.txt`. Vergleichen Sie ihren Hash mit dem notierten ersten Wert.

Jetzt können Sie alten und aktuellen Dateiinhalt nebeneinander ansehen. Für diese einzelne Datei genügt das Zurückkopieren aus dem Snapshot. Ein `zfs rollback` würde dagegen das aktive Dataset zurücksetzen und könnte dabei neuere Arbeit betreffen. Ein schreibbarer Clone hat wieder eine andere Rolle: Er ist eine Arbeitskopie, die weiterhin von ihrem Ursprungssnapshot abhängt. Wir nutzen einen Clone später, um den empfangenen Bestand zu untersuchen; eine unabhängige Sicherung entsteht dadurch allein nicht. Diese Bindung erläutert die [Clone-Referenz](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-clone.8.html).

<!-- W06B -->

Die folgende Übersicht zeigt die Richtung der beiden Transfers und die anschließende Rückleseprobe.

![ZFS-Replikation mit gemeinsamer Snapshotbasis und Rücklesen am Ziel.](../bilder/W06B.png)

## Den ersten Stand auf den zweiten Host übertragen

Bereiten Sie auf `nas-ziel` über dessen lokale Konsole den neuen Elternknoten vor: Prüfen Sie Poolidentität und freien Platz, bestätigen Sie mit `zfs list`, dass `zziel/empfang` noch nicht existiert, und führen Sie dann `zfs create -o canmount=off zziel/empfang` aus. Das Kind `zziel/empfang/dokumente` wird nicht vorab angelegt; es entsteht beim Empfang. Verbinden Sie beide Hosts nur über Ihr vertrauenswürdiges Verwaltungsnetz. Prüfen Sie den SSH-Fingerabdruck unabhängig wie in Kapitel 22. In diesem betreuten Versuch erfolgt die Anmeldung interaktiv als Administrator; daraus entsteht kein unbeaufsichtigter Root-Schlüsselzugang.

Ermitteln Sie auf der Quelle zunächst mit `zfs send -nPv zquelle/experten/dokumente@e1-01` die vorgesehene Sendemenge. Das ist eine Schätzung, kein Platz- oder Kompatibilitätsnachweis des Empfängers. Vergleichen Sie Versionen, aktivierte Features und freien Zielraum. Beide Lern-Datasets sind unverschlüsselt und enthalten nur künstliche Texte. Verschlüsselte Raw-Streams, rekursive Replikation und ZVOLs sind ausdrücklich nicht Teil dieses ersten Wegs.

Der folgende vollständige Sendelauf geht vom Quellhost aus. Er prüft den Zielnamen und lässt einen bereits vorhandenen Zielbestand unangetastet:

```bash
(
  set -euo pipefail
  test "$(hostname)" = nas-lab
  zfs send -p zquelle/experten/dokumente@e1-01 |
    ssh -T -o StrictHostKeyChecking=yes root@nas-ziel '
      set -eu
      test "$(hostname)" = nas-ziel
      test "$(findmnt -rn -M /mnt/zziel -o SOURCE)" = zziel
      zfs list -H zziel/empfang >/dev/null
      if zfs list -H zziel/empfang/dokumente >/dev/null 2>&1; then
        echo "ABBRUCH: Empfangsziel existiert bereits" >&2; exit 1
      fi
      zfs receive -u -o readonly=on -o canmount=noauto \
        -o mountpoint=/mnt/zziel/empfang/dokumente \
        zziel/empfang/dokumente
    '
)
```

`pipefail` verhindert, dass ein Fehler auf der Sendeseite durch einen scheinbar erfolgreichen letzten Pipelineprozess verdeckt wird. `-p` nimmt Dataset-Eigenschaften mit; am Ziel setzen wir die genannten Eigenschaften bewusst lokal. Das empfangene Dataset wird noch nicht gemountet und bleibt für gewöhnliche Dateizugriffe schreibgeschützt. Die Grundlagen stehen in [zfs send](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-send.8.html) und [zfs receive](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-receive.8.html).

Kontrollieren Sie nach Exitcode 0 auf beiden Hosts die Snapshot-GUID mit `zfs get -Hp -o value guid DATASET@e1-01`, jeweils mit dem dortigen vollständigen Datasetnamen. Die Zahlen müssen identisch sein. Gleiche frei gewählte Snapshotnamen allein würden das nicht beweisen. Halten Sie zusätzlich Transferende und Zielhost fest. Ein Fehler führt zur Untersuchung des protokollierten Zwischenzustands, nicht zum Hinzufügen von `-F`.

## Inkrementell fortsetzen und den Zusammenhang erhalten

Erzeugen Sie nach der kontrollierten Dateiänderung auf der Quelle `zfs snapshot zquelle/experten/dokumente@e1-02`. Der Zielbestand bleibt bis zum zweiten Empfang unverändert und ungemountet. Prüfen Sie erneut die gemeinsame GUID von `e1-01` und lesen Sie mit `zfs list -t snapshot -o name,creation -s creation -r zziel/empfang/dokumente` am Ziel, dass dort kein unerwarteter neuerer Stand liegt.

Für den zweiten Lauf ersetzen Sie im vorigen Sendeblock die Sendeseite durch `zfs send -p -i zquelle/experten/dokumente@e1-01 zquelle/experten/dokumente@e1-02`. Auf der Empfangsseite ersetzen Sie **nur die Prüfung auf Nichtvorhandensein** durch `zfs list -H -t snapshot zziel/empfang/dokumente@e1-01 >/dev/null`; Host-/Poolkontrolle und der Empfangsbefehl bleiben erhalten. Lesen Sie den angepassten Block vor dem Start vollständig. Die Datenrichtung bleibt gleich.

Für das Inkrement müssen Quelle und Ziel denselben Ausgangssnapshot behalten. Ein Hold wie `zfs hold e1-basis zquelle/experten/dokumente@e1-01` schützt den Quellsnapshot vor gewöhnlichem Löschen. Mit `zfs holds` lässt sich später nachsehen, welche solche Bindungen bestehen; eine Notiz erleichtert deren gezielte Freigabe. Das [Hold-Handbuch](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-hold.8.html) beschreibt beide Schritte. Gegen einen vollständig kompromittierten Administrator bietet ein Hold allerdings keinen unabhängigen Schutz.

Bei fehlender Basis oder abweichendem Ziel stoppen Sie. Ein neuer vollständiger Transfer in einen **anderen neuen** Zielnamen ist oft leichter überprüfbar als ein erzwungenes Zurückrollen des vorhandenen Bestands. Der Empfang verwendet bewusst weder `-F` noch automatische Löschweitergabe. Für große Transfers kann ein eigener späterer Versuch mit Wiederaufnahme sinnvoll sein; aktivieren Sie diese zusätzliche Zustandsverwaltung erst, wenn Voll- und Inkrementallauf nachvollziehbar funktionieren.

## Einen früheren Stand auf dem zweiten Host öffnen

Prüfen Sie zunächst auch die GUID von `e1-02`. Öffnen Sie dann auf `nas-ziel` eine lokale Sitzung. Die folgenden Schritte benötigen keine Verbindung mehr zum Quellserver. Erstellen Sie nach Prüfung des noch freien Namens einen nur lesbaren Clone des ersten empfangenen Stands:

```bash
(
  set -eu
  test "$(hostname)" = nas-ziel
  if zfs list -H zziel/restore-e1 >/dev/null 2>&1; then
    echo 'ABBRUCH: Restore-Dataset existiert bereits'; exit 1
  fi
  zfs clone -o readonly=on -o canmount=noauto \
    -o mountpoint=/mnt/zziel/restore-e1 \
    zziel/empfang/dokumente@e1-01 zziel/restore-e1
  zfs mount zziel/restore-e1
  cat /mnt/zziel/restore-e1/notiz.txt
  sha256sum /mnt/zziel/restore-e1/notiz.txt
)
```

Die [Mount-Referenz](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-mount.8.html) beschreibt das ausdrückliche Einhängen. Inhalt und Hash müssen zum ersten Stand passen. Wiederholen Sie die Probe mit einem neuen Clonenamen für `e1-02`; dessen Text muss dem zweiten Stand entsprechen. Prüfen Sie außerdem mit `zfs get readonly` den Schreibschutz. Das ist eine gezielte Dateiwiederherstellung, noch keine Wiederherstellung einer Datenbank oder einer ganzen Anwendung.

Halten Sie beide Wiederleseergebnisse, GUIDs und Transfercodes getrennt fest. Die Clone-Abhängigkeiten und belegten Räume bleiben in Ihrem Inventar. Für die Bereinigung erst die ausschließlich dafür angelegten Restore-Clones aushängen und nach einer eigenen Namens-/Inhaltskontrolle gezielt entfernen; keine rekursive Löschzeile über den gesamten Pool verwenden. Quell- und Empfangssnapshots bleiben bis zum abgeschlossenen Nachweis erhalten. Schließen Sie den temporären SSH-Zugang entsprechend dem vorherigen Zustand.

Nach diesen Proben können Sie den gesamten Weg nachvollziehen: Sie haben lokal eine ältere Datei zurückgelesen, einen vollständigen Stand auf den zweiten Host übertragen und ihn um einen passenden Folgestand ergänzt. Für den Alltag kämen nun Zeitplan und unabhängige Aufbewahrung hinzu, bei verschlüsselten Beständen auch die sichere Ablage der Schlüssel. Der im Buch beschriebene Restic-Weg bleibt daneben bestehen. Ob ZFS-Replikation einen Teil Ihres Sicherungskonzepts übernehmen soll, entscheiden Sie anhand des gewünschten Umfangs.

**Ende des optionalen Expertenwissens E1.** Der Grundlernweg geht in Kapitel 7 weiter. Für dessen Freigaben ist kein ZFS-Pool und keine Replikation erforderlich.
