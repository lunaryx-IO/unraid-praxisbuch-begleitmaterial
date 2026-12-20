# Optionales Expertenwissen E6: Vom Anwendungsexport bis zur überwachten Sicherung

> **Optionales Expertenwissen.** Hier verbinden wir Anwendungsexport, externe Sicherung und Überwachung zu einem Ablauf. Das kann Ihnen wiederkehrende Handarbeit abnehmen, braucht aber Erfahrung mit Bash-Listings, Mountprüfungen und der Fehlersuche im Journal. Voraussetzungen sind ein erfolgreicher Jellyfin-Restore, der unabhängige Sicherungsrechner aus Kapitel 21 und die erprobte Alarmkette dieses Kapitels. Der erste Versuch findet an einer entbehrlichen Jellyfin-Lerninstallation statt. Wenn Ihr manueller Anwendungssatz und der Kurs-Timer Ihre Aufgaben bereits erfüllen, können Sie bei diesem Aufbau bleiben; Kapitel 28 setzt die Erweiterung nicht voraus.

## Wie frisch ist der gesicherte Anwendungsstand?

Ein täglicher Sicherungslauf kann erfolgreich aussehen und trotzdem einen veralteten Anwendungsstand bewahren. Wird jeden Morgen dasselbe zwei Wochen alte Archiv kopiert, entstehen neue Restic-Snapshots, aber die neueren Einstellungen fehlen weiterhin. Für diese Erweiterung verbinden wir deshalb die Erzeugung eines frischen, konsistenten Anwendungsstands mit seiner externen Sicherung und prüfen beide Zeitpunkte.

Unser Beispiel erzeugt täglich einen neuen Jellyfin-Satz. Ein Ordner mit der Endung `.partial` bleibt unfertig. Erst nach Archivprüfung und Wiederanlauf erhält er seinen endgültigen Namen. Eine kleine Zeigerdatei nennt den zuletzt abgeschlossenen Satz. Der unabhängige Rechner liest diesen Namen einmal, prüft Inhalt und Alter und sichert genau diesen Ordner. Ein bereits verarbeiteter Satz gilt beim nächsten geplanten Lauf als Fehler, nicht als neuer Erfolg. Medien bleiben eine eigene Datenklasse Ihrer Sicherungsmatrix.

Der Ablauf nutzt den Sicherungsweg des Jellyfin-Projekts. Für andere Anwendungen ändert sich mehr als der Containername: Immich braucht etwa einen zu den Dateien passenden Datenbankdump, VMs den vollständigen kalten Zustand. Ihre Konsistenzverfahren aus Kapitel 22 bleiben daher die Grundlage jeder späteren Anpassung.

<!-- W27E -->

Die folgende Übersicht hilft beim Wiedereinstieg: Beide Rechner bearbeiten unterschiedliche Zustände desselben Satzes.

![Erzeugung und externer Transport besitzen getrennte Zustände und Prüfungen.](../bilder/W27E.png)

## Den Erzeuger auf Unraid vorbereiten

Prüfen Sie die bisherigen Hostnamen, Pfade und Rechte. `export` muss weiterhin die private Array-Freigabe ohne Pool als sekundären Arbeitsbereich sein; `backup-leser` darf ausschließlich lesen. `/config` des Containers `jellyfin` muss auf `/mnt/apps/appdata/jellyfin/config` zeigen. Während des Wartungsfensters verändern weder Benutzer noch andere Jobs dieses Verzeichnis oder den Container. Automatische Containerupdates und konkurrierende Sicherungsplugins dürfen nicht gleichzeitig laufen.

Der Erzeuger arbeitet hier mit dem Btrfs-Pool `apps` des Referenzaufbaus. Seine UUID lesen Sie mit `findmnt -rn -M /mnt/apps -o UUID` aus und gleichen sie mit dem Inventar ab. Bei ZFS braucht diese Stelle eine passende andere Identitätsprüfung; ein leerer Wert oder ein entfernter Vergleich würde den Schutz aufheben. Auch die Tar-Optionen aus Kapitel 22 müssen vorhanden sein. Der Code verwendet die vorbereiteten Werkzeuge und installiert selbst keine.

Legen Sie als Administrator einen eigenen Ordner `/mnt/apps/appdata/experten-jobs` an, Eigentümer `root:root`, Modus `700`. Speichern Sie darin mit dem Editor aus Kapitel 14 das angepasste Listing als `jellyfin-export`, ebenfalls root-eigen, Modus `700`. `reserve_kib` ist die mindestens vor dem Lauf verlangte freie Reserve im Exportziel. Der Beispielwert entspricht 10 GiB und muss zur tatsächlich gemessenen Konfigurationsgröße und Ihrer Kapazitätsplanung passen. Er ist weder Speicherreservierung noch Garantie gegen ein während des Archivierens volllaufendes Dateisystem.

```bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
app=jellyfin
basis=/mnt/user/export
config=/mnt/apps/appdata/jellyfin/config
pool_uuid='HIER_DIE_GEPRUEFTE_APPS_UUID_EINTRAGEN'
reserve_kib=10485760
health_url=http://127.0.0.1:8096/health
restart_noetig=0

fehler() { printf 'ABBRUCH: %s\n' "$*" >&2; exit 1; }
case "${1:-}" in ''|--erzeugen) ;; *) fehler 'Argument unzulässig.' ;; esac
[[ $# -le 1 && $EUID -eq 0 ]] || fehler 'Root und höchstens ein Argument erforderlich.'
[[ "$(hostname)" == nas-lab ]] || fehler 'Anderer Host.'
for werkzeug in docker findmnt mountpoint flock tar sha256sum curl; do
  command -v "$werkzeug" >/dev/null || fehler "Werkzeug fehlt: $werkzeug"
done
pruefen() {
  mountpoint -q /mnt/apps || fehler 'Pool fehlt.'
  mountpoint -q /mnt/user || fehler 'User-Share-Mount fehlt.'
  [[ "$(findmnt -rn -M /mnt/apps -o FSTYPE)" == btrfs ]] || fehler 'Anderer Pooltyp.'
  [[ "$(findmnt -rn -M /mnt/apps -o UUID)" == "$pool_uuid" ]] || fehler 'Andere Pool-UUID.'
  [[ -d "$config" && -d "$basis" ]] || fehler 'Quell- oder Exportverzeichnis fehlt.'
  [[ "$(cat "$basis/.buch-quelle-export")" == \
     'nas-lab/export – fertige Anwendungssicherungen' ]] || fehler 'Exportmarker passt nicht.'
  [[ "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/config"}}{{.Source}}{{end}}{{end}}' "$app")" \
     == "$config" ]] || fehler 'Anderer Konfigurationsmount.'
  [[ "$(docker inspect -f '{{.State.Running}}' "$app")" == true ]] || fehler 'Anwendung läuft nicht.'
  [[ "$(curl --fail --silent --show-error --max-time 5 "$health_url")" == Healthy ]] \
    || fehler 'Anwendung noch nicht vollständig bereit.'
  frei=$(df -Pk "$basis" | awk 'END {print $4}')
  [[ "$frei" =~ ^[0-9]+$ ]] || fehler 'Freier Platz nicht bestimmbar.'
  (( frei >= reserve_kib )) || fehler 'Exportreserve unterschritten.'
}
pruefen
if [[ "${1:-}" != --erzeugen ]]; then
  printf 'Voraussetzungen geprüft; kein Stopp und kein Export.\n'
  exit 0
fi
exec 9>/var/lock/buch-jellyfin-export.lock
flock -n 9 || fehler 'Erzeuger läuft bereits.'
pruefen
satz="jellyfin-e6-$(date -u +%Y%m%dT%H%M%SZ)"
arbeit="$basis/$satz.partial"
[[ ! -e "$basis/$satz" && ! -L "$basis/$satz" ]] || fehler 'Zielname existiert.'
mkdir -- "$arbeit"
aufraeumen() {
  rc=$?
  trap - EXIT
  if (( restart_noetig )); then
    printf 'Wiederanlauf nach unterbrochenem Export wird versucht.\n' >&2
    if ! docker start "$app"; then
      printf 'FEHLER: Anwendung manuell prüfen und wieder starten.\n' >&2
      rc=1
    fi
  fi
  exit "$rc"
}
trap aufraeumen EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
restart_noetig=1
docker stop --timeout 60 "$app"
[[ "$(docker inspect -f '{{.State.Status}}:{{.State.ExitCode}}:{{.State.OOMKilled}}' "$app")" \
   == exited:0:false ]] || fehler 'Kein bestätigter regulärer Stopp.'
date -u +%s > "$arbeit/ERZEUGT_EPOCH"
docker inspect "$app" > "$arbeit/container.json"
image_id=$(docker inspect -f '{{.Image}}' "$app")
image_ref=$(docker inspect -f '{{.Config.Image}}' "$app")
tar --acls --xattrs --numeric-owner -cpf "$arbeit/config.tar" \
  -C /mnt/apps/appdata/jellyfin config
tar -tf "$arbeit/config.tar" >/dev/null
docker start "$app"
restart_noetig=0
gesund=0
for versuch in {1..30}; do
  if antwort=$(curl --fail --silent --show-error --max-time 5 "$health_url") \
      && [[ "$antwort" == Healthy ]]; then
    gesund=1
    break
  fi
  sleep 5
done
(( gesund == 1 )) || fehler 'Wiederanlauf nicht rechtzeitig bestätigt; Dienst prüfen.'
{
  printf '# Jellyfin-Sicherung %s\n\n' "$satz"
  printf 'Konsistenzzeitpunkt (UTC-Epoch): %s\n\n' "$(cat "$arbeit/ERZEUGT_EPOCH")"
  printf 'Image: %s\n\nImage-ID: %s\n\n' "$image_ref" "$image_id"
  printf 'Regulärer Stopp, Archivprüfung und HTTP-Healthcheck erfolgreich.\n'
  printf 'Externer Transport und funktionaler Restore sind noch offen.\n'
} > "$arbeit/PROTOKOLL.md"
(
  cd "$arbeit"
  sha256sum -- config.tar container.json ERZEUGT_EPOCH PROTOKOLL.md > SHA256SUMS
)
lesegruppe=$(id -g nobody)
chown "0:$lesegruppe" "$arbeit" "$arbeit/"*
chmod 750 "$arbeit"
chmod 640 "$arbeit/"*
mv -T -- "$arbeit" "$basis/$satz"
zeiger="$basis/jellyfin-e6-aktuell"
[[ ! -L "$zeiger" && ( ! -e "$zeiger" || -f "$zeiger" ) ]] || fehler 'Unzulässiger Zeiger.'
zeiger_neu="$basis/.$satz.zeiger"
( set -o noclobber; printf '%s\n' "$satz" > "$zeiger_neu" )
chown "0:$lesegruppe" "$zeiger_neu"
chmod 640 "$zeiger_neu"
mv -fT -- "$zeiger_neu" "$zeiger"
printf 'Abgeschlossener Satz: %s\n' "$satz"
```

Der Erzeuger hat eine klare Grenze zwischen Arbeit und Ergebnis: Solange Archivierung, Prüfungen oder Wiederanlauf nicht abgeschlossen sind, bleibt der Satz `.partial`. Erst danach bekommt er seinen endgültigen Namen und der Abschlusszeiger wird erneuert. Der Satz liegt damit zur Abholung auf Unraid bereit; außerhalb des Servers gesichert ist er noch nicht.

Wenn Sie im Grundprojekt einen anderen Hostport verwenden, muss `health_url` genau diesen lokalen Endpunkt erreichen. Der [Jellyfin-Healthcheck](https://jellyfin.org/docs/general/post-install/networking/advanced/monitoring/) prüft HTTP- und Datenbankverbindung, keinen vollständigen Restore und keine Medienwiedergabe. Während des Starts kann die Antwort trotz HTTP 200 noch `Degraded` lauten. Deshalb verlangt der Erzeuger vor dem Stopp und nach dem Neustart ausdrücklich den Antwortinhalt `Healthy`. Diese zusätzliche Prüfung verhindert, dass ein noch anlaufender Dienst bereits als bereit gilt. Ein längerer Start, etwa nach einer Migration, kann das begrenzte Wartefenster überschreiten. Dann bleibt der Satz unfertig; der Code beendet den laufenden Container nicht erneut. Prüfen Sie den Dienst und erzeugen Sie später einen neuen Satz.

Das Exit-Trap versucht nach einem abgebrochenen Export den zuvor laufenden Container wieder zu starten und erhält den Fehlerstatus. Es funktioniert nicht bei Stromausfall, Kernelabsturz oder `SIGKILL`. Nach solchen Ereignissen müssen Sie Anwendung und `.partial`-Ordner prüfen. Entfernen Sie einen unfertigen Ordner erst nach abgeschlossener Diagnose; veröffentlichen Sie ihn nicht durch manuelles Umbenennen. Ein vor Beginn absichtlich gestoppter Container wird vom Listing überhaupt nicht gestartet.

Ein [Docker-Stopp](https://docs.docker.com/reference/cli/docker/container/stop/) kann nach Ablauf der Frist ein hartes Beenden auslösen. Deshalb prüft das Beispiel zusätzlich zum Rückgabecode den regulären Containerexit ohne OOM-Kennzeichnung. Verhält sich Ihre Imageversion anders, muss ihr dokumentierter Stoppweg zuerst geklärt werden; die Prüfung bleibt bis dahin unverändert. Außerdem braucht es weiterhin das exklusive Wartungsfenster. Die Kontrollen verhindern nicht, dass ein anderer Benutzer oder Job die Anwendung währenddessen erneut startet oder verändert.

## Den Verbraucher auf dem unabhängigen Rechner vorbereiten

Nun übernimmt `backup-lab`: Der zweite Rechner liest nur den freigegebenen Satz, kontrolliert Alter und Inhalt und sichert ihn extern. Dafür benötigt er denselben lesenden CIFS-Mount `/mnt/nas-export` wie in Kapitel 22.

Für dessen Wiederkehr nach Neustarts ergänzen Sie die in diesem Kapitel erläuterte `fstab`-Konfiguration um **genau einen** Eintrag für `//nas-lab/export` und `/mnt/nas-export`, mit denselben Credentials- und Nur-Lesen-Optionen wie bei `kurs`. Prüfen Sie den Eintrag und den gezielten Mount vor dem nächsten Schritt. Der bestehende Kurs-Mount bleibt erhalten.

Legen Sie `/var/lib/unraid-jellyfin-backup` root-eigen mit Modus `700` an. Speichern Sie das nächste Listing auf `backup-lab` als `/usr/local/sbin/unraid-jellyfin-backup`, Eigentümer `root:root`, Modus `750`. Es verwendet dasselbe bestehende Repository und dieselbe geschützte Kennwortdatei wie der Kurs-Job. Die Ziel-UUID muss erneut aus dem Inventar übernommen werden.

```bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
quelle=/mnt/nas-export
ziel=/srv/backup-a
repo="$ziel/unraid-restic"
passwort=/root/.config/unraid-backup/repo-passwort
zustand=/var/lib/unraid-jellyfin-backup
ziel_uuid='HIER_DIE_GEPRUEFTE_UUID_EINTRAGEN'
fehler() { printf 'ABBRUCH: %s\n' "$*" >&2; exit 1; }
case "${1:-}" in ''|--sichern) ;; *) fehler 'Argument unzulässig.' ;; esac
[[ $# -le 1 && $EUID -eq 0 ]] || fehler 'Root und höchstens ein Argument erforderlich.'
pruefen() {
  mountpoint -q "$quelle" && mountpoint -q "$ziel" || fehler 'Mount fehlt.'
  [[ "$(findmnt -rn -M "$quelle" -o FSTYPE)" == cifs ]] || fehler 'Quelle ist nicht CIFS.'
  [[ "$(findmnt -rn -M "$quelle" -o SOURCE)" == '//nas-lab/export' ]] || fehler 'Andere Quelle.'
  case ",$(findmnt -rn -M "$quelle" -o OPTIONS)," in
    *,ro,*) ;; *) fehler 'Quelle ist nicht nur lesend.' ;;
  esac
  [[ "$(findmnt -rn -M "$ziel" -o UUID)" == "$ziel_uuid" ]] || fehler 'Andere Ziel-UUID.'
  [[ "$(cat "$quelle/.buch-quelle-export")" == \
     'nas-lab/export – fertige Anwendungssicherungen' ]] || fehler 'Quellmarker passt nicht.'
  [[ "$(cat "$ziel/.unraid-backup-a")" == unraid-backup-a ]] || fehler 'Zielmarker passt nicht.'
  [[ -f "$repo/config" ]] || fehler 'Repository fehlt.'
  [[ -f "$passwort" && "$(stat -c '%u:%a' "$passwort")" == 0:600 ]] || fehler 'Kennwortdatei prüfen.'
  [[ -d "$zustand" && "$(stat -c '%u:%a' "$zustand")" == 0:700 ]] || fehler 'Zustandsordner prüfen.'
}
satz_pruefen() {
  [[ "$satz" =~ ^jellyfin-e6-[0-9]{8}T[0-9]{6}Z$ ]] || fehler 'Unzulässiger Satzname.'
  [[ "$erzeugt" =~ ^[1-9][0-9]{9}$ ]] || fehler 'Zeitstempel unplausibel.'
  alter=$((jetzt - erzeugt))
  (( alter >= 0 && alter <= 129600 )) || fehler 'Satz liegt in der Zukunft oder ist älter als 36 Stunden.'
  [[ "$satz" != "$vorher" ]] || fehler 'Kein neuer Anwendungssatz.'
}
pruefen
if [[ "${1:-}" == --sichern ]]; then
  exec 9>/run/lock/unraid-jellyfin-backup.lock
  flock -n 9 || fehler 'Jellyfin-Sicherungsjob läuft bereits.'
  exec 8>/run/lock/unraid-kurs-backup.lock
  flock -w 300 8 || fehler 'Kurs-Job oder anderer kooperierender Job belegt das Ziel.'
  pruefen
fi
zeiger="$quelle/jellyfin-e6-aktuell"
[[ -f "$zeiger" && ! -L "$zeiger" ]] || fehler 'Abschlusszeiger fehlt.'
satz=$(cat "$zeiger")
[[ "$satz" =~ ^jellyfin-e6-[0-9]{8}T[0-9]{6}Z$ ]] || fehler 'Unzulässiger Satzname.'
paket="$quelle/$satz"
[[ -d "$paket" && ! -L "$paket" ]] || fehler 'Abgeschlossener Ordner fehlt.'
for datei in config.tar container.json ERZEUGT_EPOCH PROTOKOLL.md SHA256SUMS; do
  [[ -f "$paket/$datei" && -s "$paket/$datei" && ! -L "$paket/$datei" ]] || fehler "Pflichtdatei fehlt: $datei"
done
(
  cd "$paket"
  sha256sum -- config.tar container.json ERZEUGT_EPOCH PROTOKOLL.md | cmp - SHA256SUMS
) || fehler 'Prüfsummen stimmen nicht.'
erzeugt=$(cat "$paket/ERZEUGT_EPOCH")
jetzt=$(date -u +%s)
vorher=''
[[ ! -f "$zustand/letzter-satz" ]] || vorher=$(cat "$zustand/letzter-satz")
satz_pruefen
printf 'Neuer Anwendungssatz: %s; Alter: %s Sekunden\n' "$satz" "$alter"
df -Pk "$ziel"
if [[ "${1:-}" != --sichern ]]; then
  printf 'Nur geprüft; kein Restic-Lauf.\n'
  exit 0
fi
if restic -r "$repo" --password-file "$passwort" backup \
    --host nas-lab --tag jellyfin-e6 "$paket"; then
  printf '%s\n' "$satz" > "$zustand/letzter-satz.partial"
  mv -f -- "$zustand/letzter-satz.partial" "$zustand/letzter-satz"
  printf 'Neuer Anwendungssatz vollständig extern gesichert: %s\n' "$satz"
else
  rc=$?
  printf 'Kein vollständiger Sicherungserfolg; Restic-Exitcode %s\n' "$rc" >&2
  exit "$rc"
fi
```

Nach einem vollständigen Verbraucherlauf existiert zum freigegebenen NAS-Satz ein externer Restic-Snapshot. Der lokal gespeicherte Erfolgsstand hält fest, welcher Satz übernommen wurde. Die Meldung an die unabhängige Überwachung kommt erst im folgenden Anschluss hinzu; ein erzeugter Ordner auf Unraid genügt dafür nicht.

Die Hashprüfung bildet die Summentabelle aus vier fest benannten Dateien neu und vergleicht sie vollständig. Sie übernimmt keine zusätzlichen Dateipfade aus einer fremden Manifestdatei. Prüfsummen erkennen Änderungen, authentifizieren aber keinen kompromittierten NAS-Administrator. Nach Freigabe dürfen abgeschlossene Sätze nicht mehr verändert werden; der lesende SMB-Zugang erzwingt das für den Sicherungsrechner, nicht für root auf Unraid.

Die zweite Sperre benutzt absichtlich den bereits vorhandenen Namen `unraid-kurs-backup.lock`. Dadurch arbeiten beide Buchjobs am selben Rechner nicht gleichzeitig. Sie warten jedoch unterschiedlich: Jellyfin wartet höchstens fünf Minuten, der Kurs-Job bricht bei belegter Sperre ab. Planen Sie die Termine mit Abstand und behandeln Sie auch einen solchen Abbruch als Anlass zur Kontrolle. Weitere Writer, Prüf-/Prunejobs und andere Rechner kennen diese Sperre nicht automatisch. Restics eigene Repositorysperren bleiben zusätzlich wirksam. Grundlage für die lokale Sperre: [flock](https://man7.org/linux/man-pages/man1/flock.1.html).

Nur [Restic-Exitcode 0](https://restic.readthedocs.io/en/v0.20.0/040_backup.html#exit-status-codes) bestätigt den vollständigen Transport; auch ein Teilsnapshot mit Exitcode 3 bleibt ein Fehler. Der Zustand wird erst danach erneuert. Scheitert nur dieses lokale Speichern oder die spätere Erfolgsmeldung, kann bereits ein brauchbarer Snapshot vorliegen. Prüfen Sie deshalb Journal, Snapshot-ID und Meldung getrennt. Nach einem erfolgreichen Lauf ist ein erneuter Prüflauf ohne neuen Export absichtlich ein Fehler. Ein abgebrochener Transport darf dagegen denselben noch nicht als erfolgreich vermerkten Satz erneut sichern.

## Zwei Zeitpläne und eine eigene Meldung verbinden

Der erste Durchlauf bleibt betreut: Nach der Syntaxprüfung beider Listings mit `bash -n` starten Sie den Unraid-Aufruf zunächst ohne Argument und dann mit `--erzeugen`. Containerzustand, Abschlussordner, Zeiger und Prüfsummen müssen zusammenpassen; Anmeldung und Wiedergabe zeigen den Wiederanlauf der App. Auf `backup-lab` folgen ebenfalls der Aufruf ohne Argument und der manuelle Lauf mit `--sichern`. Mit dessen notierter Snapshot-ID prüfen Sie den Restore. Wenn auch er gelingt, sind die Voraussetzungen für den Zeitplan erfüllt.

Für Unraid können Sie das zusätzliche Community-Plugin [User Scripts des Maintainers](https://github.com/Squidly271/user.scripts) verwenden. Es ist eine optionale Erweiterung, keine Funktion des Linux-systemd-Beispiels. Prüfen Sie im App-Katalog Herausgeber, Kompatibilität und installierte Pluginversion. Legen Sie in dessen Einstellungsseite genau einen neuen Job an, dessen Skriptinhalt den geprüften Erzeuger aufruft:

```bash
#!/bin/bash
exec /bin/bash /mnt/apps/appdata/experten-jobs/jellyfin-export --erzeugen
```

Führen Sie den neuen Job zuerst manuell aus und lesen Sie sein Log. Danach wählen Sie einen täglichen Termin, beispielsweise den Cron-Ausdruck `30 1 * * *` für 01:30 Uhr in der NAS-Zeitzone. Gleichen Sie abweichende Bedienelemente Ihrer Pluginversion mit deren Hilfe ab. Prüfen Sie den gespeicherten Zeitplan und anschließend den nächsten tatsächlichen Lauf; erst daran erkennen Sie, ob die Einrichtung auf Ihrem System wie vorgesehen arbeitet.

Für den Verbraucher richten Sie auf `backup-lab` einen **eigenen** Healthchecks-Check `jellyfin-externe-sicherung` wie oben mit einem Tag plus zwölf Stunden Toleranz ein. Er erhält zwei neue root-eigene Dateien mit Modus `600`: `jellyfin-erfolg.conf` und `jellyfin-fehler.conf` unter `/root/.config/unraid-backup/`. Deren Aufbau entspricht den bereits erklärten curl-Dateien, aber mit der neuen Ping-URL beziehungsweise `/fail`. Ein Erfolg des Kurs-Jobs darf diesen Check nicht bedienen.

Speichern Sie drei neue Units unter `/etc/systemd/system/`. `unraid-jellyfin-backup.service` enthält:

```ini
[Unit]
Description=Externe Sicherung eines neuen Jellyfin-Anwendungssatzes
Wants=network-online.target
After=network-online.target
RequiresMountsFor=/mnt/nas-export /srv/backup-a
OnFailure=unraid-jellyfin-alarm.service

[Service]
Type=oneshot
User=root
ExecStart=/usr/local/sbin/unraid-jellyfin-backup --sichern
ExecStartPost=/usr/bin/curl --config /root/.config/unraid-backup/jellyfin-erfolg.conf
TimeoutStartSec=2h
```

`unraid-jellyfin-backup.timer` enthält:

```ini
[Unit]
Description=Taeglicher Transport des neuen Jellyfin-Satzes

[Timer]
OnCalendar=*-*-* 03:30:00
RandomizedDelaySec=10m
Persistent=true

[Install]
WantedBy=timers.target
```

`unraid-jellyfin-alarm.service` enthält:

```ini
[Unit]
Description=Fehlermeldung zur Jellyfin-Sicherung

[Service]
Type=oneshot
User=root
ExecStart=/usr/bin/curl --config /root/.config/unraid-backup/jellyfin-fehler.conf
```

Prüfen Sie alle drei Dateien mit `sudo systemd-analyze verify` und ihren vollständigen Pfaden, laden Sie die Units mit `sudo systemctl daemon-reload` neu und starten Sie zunächst nur `unraid-jellyfin-backup.service`. Dafür muss nach der ersten manuellen Sicherung ein **neuer** Erzeugerlauf vorliegen. Kontrollieren Sie `Result`, `ExecMainStatus`, Journal, Snapshot-ID und das Ereignis im eigenen Check nach demselben Verfahren wie beim Kurs-Dienst. Aktivieren Sie anschließend mit `sudo systemctl enable --now unraid-jellyfin-backup.timer` den Zeitplan. `list-timers` zeigt dessen nächsten Termin. Zum Pausieren dient `disable --now` mit genau diesem Timernamen; ein bereits laufender Dienst wird dadurch nicht gestoppt.

Die Laufzeitgrenze von zwei Stunden passen Sie an Ihre gemessene Datenmenge an. Wird sie überschritten, gilt der Lauf als fehlgeschlagen. Achten Sie auf synchronisierte Uhren und passende Zeitzonen; die Dateien verwenden UTC. Auch der Abstand von zwei Stunden zwischen Erzeugung und Transport ersetzt die Abschluss- und Altersprüfung nicht. Fehlt ein neuer Export, darf der alte Satz nicht erneut als Erfolg gelten. Fällt `backup-lab` ganz aus, übernimmt die externe Meldestelle die Ausbleibeprüfung.

Beachten Sie beim Festlegen der Fristen, dass die beiden 36-Stunden-Grenzen an verschiedenen Stellen beginnen. Die erste begrenzt das Satzalter beim Transport, die zweite die Wartezeit seit der letzten Erfolgsmeldung. Im ungünstigen Fall kann der gesicherte Datenstand beim Alarm deshalb schon bis zu rund 72 Stunden alt sein. Ein 36-Stunden-RPO ist damit nicht zugesichert. Wählen Sie beide Fristen enger, wenn Ihre Sicherungsmatrix einen geringeren möglichen Verlust verlangt.

## Den tatsächlichen Satz zurückholen und Fehler provozieren

Verwenden Sie für den Restore die gerade notierte Snapshot-ID, nicht unbesehen `latest`. Lassen Sie mit `restic ls` den exakten Pfad `/mnt/nas-export/jellyfin-e6-…` anzeigen und restaurieren Sie in ein neues, leeres Ziel auf dem unabhängigen Rechner. Prüfen Sie dort die fünf Pflichtdateien und bilden Sie die vier Hashes erneut. Übertragen Sie den vollständigen Satz mit einem neuen Namen auf das getrennte Restoreziel wie in Kapitel 22. Dessen allgemeiner Auswahlblock akzeptiert nur die dortigen vier Lernnamen: **Führen Sie ihn für diesen neuen E6-Satz nicht unverändert aus.** E6 hat Transport und Vollständigkeit bereits mit seinem eigenen Verbraucher definiert.

Ab dem Jellyfin-Restoreverfahren aus Kapitel 22 verwenden Sie das zurückgeholte `config.tar` dieses datierten Satzes statt des ersten `jellyfin-01`-Archivs. Archivinhalt bleibt das relative Verzeichnis `config`. Entpacken Sie ausschließlich in den dort neu angelegten Restore-App-Pfad, verwenden Sie die protokollierte Imageversion und den getrennten Port sowie eine eigene Testkopie der Medien. Prüfen Sie Anmeldung, Bibliothek und eine vor dem Export angelegte Testeinstellung. Erst diese Beobachtungen belegen den Anwendungswiederanlauf. Tragen Sie Snapshot-ID, Satzname, Konsistenzzeitpunkt und Testergebnis gemeinsam in Ihr Betriebsblatt ein.

Vor unbeaufsichtigtem Betrieb gehören Gegenproben dazu: falsche Ziel-UUID; fehlender Exportmount; unfertiger Satz ohne Abschlusszeiger; veränderte Archivbytes; zu alter oder zukünftiger Erzeugungszeitpunkt; zweimal derselbe fertige Satz; zwei gleichzeitig gestartete Verbraucher. Für manipulierte Zeitstempel verwenden Sie ausschließlich eine separate Laborkopie samt neu berechneter Summentabelle, damit tatsächlich die Altersprüfung erreicht wird. Ein Producer-Abbruch nach dem Stopp muss den Wiederanlauf versuchen und einen Fehler hinterlassen. Prüfen Sie Fehlerzustellung und anschließend bei ausgeschaltetem Sicherungsrechner den unabhängigen Ausbleibealarm. Erst nach diesen Gegenproben gehört der Zeitplan in den unbeaufsichtigten Betrieb.

Die Beispiele bewahren alte Sätze und Restic-Snapshots auf. Legen Sie nach der Beobachtung des Wachstums eine begrenzte Aufbewahrung fest und prüfen Sie zuvor die zweite unabhängige Kopie. Mindestens der letzte tatsächlich restaurierte Satz bleibt erhalten. Räumen Sie nur außerhalb laufender Erzeuger-, Transport- und Restorejobs auf. Bei einem Platzalarm hilft diese vorbereitete Regel, benötigte Rückkehrstände von entbehrlichen Ausgaben zu unterscheiden.

Für eine spätere Übertragung auf Immich tritt dessen abgestimmter Datenbankdump mit Dateibestand an die Stelle des Jellyfin-Archivs. Bei Paperless gehören Anwendungsexport und Konfiguration zusammen, bei VMs der dokumentierte kalte Gesamtzustand. Je Anwendung benötigen Sie eigene Pflichtdateien, Fristen, Zustände und einen unabhängig zugeordneten Check. Wiederverwendbar sind das Prinzip abgeschlossener Sätze, Identitätsprüfung, Sperre, Aktualitätskontrolle und Erfolg erst nach externem Transport.

**Ende des optionalen Expertenwissens E6.** Der manuelle Sicherungsweg bleibt weiterhin nutzbar. Die Automatisierung baut auf dessen erprobter Rücksicherung auf; für das folgende Leistungskapitel ist dieser Ausbau keine Voraussetzung.
