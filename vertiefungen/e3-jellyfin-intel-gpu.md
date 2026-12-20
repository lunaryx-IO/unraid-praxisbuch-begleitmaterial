# Optionales Expertenwissen E3: Intel-GPU für Jellyfin nutzen und prüfen

> **Optionales Expertenwissen.** Wenn Sie wissen möchten, wann eine Intel-GPU Jellyfin beim Umwandeln von Videos entlastet, können Sie hier tiefer einsteigen. Das bisherige Medienprojekt und Direct Play kommen ohne diese Vertiefung aus; Kapitel 16 knüpft unabhängig davon an. Für den Versuch brauchen Sie die Containergrundlagen aus Kapitel 14, ein funktionierendes Jellyfin und eine eindeutig identifizierte, unterstützte Intel-GPU. Wir verwenden eine zusätzliche Testinstanz mit eigener Bibliothek.

Hardwarebeschleunigung wird interessant, sobald Jellyfin tatsächlich Video umwandeln muss. Spielt Ihr Fernseher die Originaldatei direkt ab, hat die GPU dabei möglicherweise nichts zu tun. Auch beim bloßen Neuverpacken in einen anderen Mediencontainer wird nicht zwingend ein Videoencoder gebraucht. Für einen aussagekräftigen Vergleich wählen wir deshalb einen Versuch, bei dem Jellyfin gezielt transcodiert, und verfolgen den benutzten Verarbeitungspfad.

Der konkrete Lernfall ist eine vom aktuellen Hostkernel und Jellyfin-Image unterstützte Intel-iGPU, beispielsweise eine UHD 730. Die Modellnennung ist keine pauschale Kauf- oder Kompatibilitätsfreigabe. Notieren Sie CPU-/GPU-Modell, PCI-Adresse, Unraid-Kernel, geladenen Treiber, Jellyfin-Version und Imagedigest. Prüfen Sie die zum tatsächlichen Modell passende [Intel-Anleitung von Jellyfin](https://jellyfin.org/docs/general/post-install/transcoding/hardware-acceleration/intel/). Für NVIDIA, AMD und ältere Intel-Generationen können Geräte-, Treiber- und Codecwege anders aussehen; deren Anleitungen sind keine austauschbaren Schalterlisten.

<!-- W15E -->

Die Abbildung zeigt die einzelnen Verarbeitungsschritte. An ihr lässt sich nachvollziehen, welche Arbeit tatsächlich von der GPU übernommen wird.

![Hardwarebeschleunigung muss entlang der tatsächlichen Transcoding-Kette geprüft werden.](../bilder/W15E.png)

## Die Hardware vom Host bis zum Container verfolgen

Öffnen Sie auf Unraid `Tools → System Devices` und vergleichen Sie die Grafikfunktion mit der Inventarliste. Ergänzend helfen `lspci -nnk` und `ls -l /dev/dri` bei der Zuordnung. Die GPU muss vom vorgesehenen Hosttreiber verwaltet werden. Ist sie an `vfio-pci` gebunden, steht sie für diesen Versuch nicht zur Verfügung. Die Bindung bleibt während des Transcodingversuchs bestehen; eine Änderung braucht die getrennte Geräteplanung aus Kapitel 20.

Ein Renderknoten wie `/dev/dri/renderD128` ist eine Schnittstelle zum Grafiktreiber. Die Nummer allein identifiziert kein Modell. Bei mehreren GPUs vergleichen Sie `readlink -f /sys/class/drm/renderD128/device` mit der PCI-Adresse. Wiederholen Sie die Zuordnung nach Hardware- oder Treiberänderungen. Fehlt der Renderknoten, beginnt die Fehlersuche beim Host und seiner Unterstützung; ein zusätzlicher Containerparameter erzeugt keinen fehlenden Hosttreiber.

Lesen Sie anschließend die numerische Gruppe und den Modus des tatsächlich ausgewählten Knotens:

```bash
stat -c 'Gerät=%n Eigentümer=%u Gruppe=%g Modus=%a' /dev/dri/renderD128
readlink -f /sys/class/drm/renderD128/device
```

Der Beispielpfad muss zuvor zu Ihrer GPU gepasst haben. Merken Sie sich die numerische Gruppe. Gruppennamen im Container und auf dem Host können unterschiedlich sein; für diesen Gerätezugriff ist die zugewiesene Nummer entscheidend. Ändern Sie weder globale Dateirechte auf `777` noch die Eigentümerschaft des Gerätedateisystems.

## Eine getrennte Testinstanz vorbereiten

Erstellen Sie nach dem Verfahren dieses Kapitels die drei neuen Verzeichnisse `/mnt/apps/appdata/jellyfin-experten`, dessen Unterordner `config` und `cache`. Prüfen Sie zuvor den Mount `/mnt/apps`, die Nichtexistenz des neuen Oberordners und die vorgesehenen UID/GID von `nobody`. Verwenden Sie dieselben engen Verzeichnisrechte wie beim ursprünglichen Aufbau. Kopieren Sie keine laufende Datenbank aus der ersten Instanz in diese Ordner.

Legen Sie in `Docker → Add Container` ein eigenes Template an. Name: `jellyfin-experten`; Image: dieselbe geprüfte Version wie im Hauptprojekt, möglichst mit dem notierten Digest; Netzwerk: `Bridge`; Hostport: ein nachweislich freier `18096`, Containerport `8096`. `/config` und `/cache` zeigen ausschließlich auf die gerade angelegten neuen Unterordner. `/media` erhält wieder den nur lesbaren Testmedienbestand. Autostart und Privileged bleiben aus.

Über `Add another Path, Port, Variable, Label or Device` ergänzen Sie einen Eintrag vom Typ **Device** für den identifizierten Renderknoten. Host- und Containerseite lauten in unserem Beispiel beide `/dev/dri/renderD128`. Das ist eine Gerätefreigabe, kein gewöhnlicher Verzeichnismount. In Advanced View behalten Sie die geprüfte `--user UID:GID`-Angabe und ergänzen `--group-add` mit der zuvor gelesenen numerischen Rendergruppe. Schreiben Sie beispielsweise `--user 99:100 --group-add 18` **nur dann**, wenn alle drei Zahlen auf Ihrem Host genau so geprüft wurden. Die 18 ist keine universelle Unraid-Vorgabe.

Geben Sie nur das benötigte Gerät frei. Weder der gesamte Host noch der Docker-Socket gehört in diesen Container. Die [Docker-Gerätereferenz](https://docs.docker.com/reference/compose-file/services/#devices) beschreibt die Zuordnung; [zusätzliche Gruppen](https://docs.docker.com/reference/compose-file/services/#group_add) ergänzen die Hauptidentität. In dieser Übung bleiben Containerverwaltung und Neustarts beim Unraid-Template; keine parallele Composeverwaltung anlegen.

Starten Sie die Testinstanz und richten Sie ein eigenes Testkonto sowie die kleine Bibliothek ein. Unter `http://nas-lab:18096` muss diese Instanz erreichbar sein. Die erste Jellyfin-Instanz behält ihre bisherigen Pfade und ihren Port. Lesen Sie nun die tatsächliche Identität und Gerätezuordnung:

```bash
docker exec jellyfin-experten id
docker inspect -f '{{json .HostConfig.Devices}}' jellyfin-experten
docker inspect -f '{{json .HostConfig.GroupAdd}}' jellyfin-experten
docker exec jellyfin-experten \
  /usr/lib/jellyfin-ffmpeg/vainfo --display drm --device /dev/dri/renderD128
```

`id` soll die geplante Prozesskennung und Zusatzgruppe ausweisen. Die Inspektionsausgaben müssen exakt den vorgesehenen Geräteknoten und die Gruppe enthalten. `vainfo` fragt die unterstützten Beschleunigungsprofile ab. Ein ausgegebenes Decodierprofil ist noch keine Zusage für jeden Encoder, jede Farbtiefe oder jeden Filter. Scheitert die Initialisierung, sichern Sie die Fehlermeldung und korrigieren zuerst Gerät, Zugriffsrecht oder Treiberstand. Wechseln Sie nicht als ersten Versuch zu einem privilegierten Container.

## Mit einem kurzen SDR-Video beginnen

Beginnen Sie mit einem eigenen kurzen SDR-Video in H.264 mit 8 Bit und ohne Untertitel. Es heißt im Beispiel `experten-sdr.mp4` und liegt unter `medien/jellyfin-test`. Das schließt zunächst HDR-Tonemapping und Untertitelrendering als zusätzliche Ursachen aus. Die Datei soll sich in der Testinstanz zuerst ohne Hardwarebeschleunigung korrekt wiedergeben lassen.

Lesen Sie den Videostream mit dem im offiziellen Image mitgelieferten Werkzeug:

```bash
docker exec jellyfin-experten /usr/lib/jellyfin-ffmpeg/ffprobe \
  -v error -select_streams v:0 \
  -show_entries stream=codec_name,profile,pix_fmt,width,height \
  -of default=noprint_wrappers=1 \
  /media/jellyfin-test/experten-sdr.mp4
```

Mit der tatsächlichen Ausgabe in Ihren Versuchsnotizen können Sie die Eigenschaften später nachsehen. Fehlt die Datei, führt der erste Weg zum Containerpfad und zur Bibliothek. Ein vorhandenes HEVC-/HDR-Video eignet sich für einen anderen Versuchsfall, bringt aber zusätzliche Anforderungen mit. Für den hier beschriebenen Vergleich brauchen Sie deshalb einen passenden eigenen SDR-Testbestand.

Für die erste Messung begrenzen Sie die Wiedergabequalität im Client so, dass Jellyfin das Video tatsächlich transcodiert. Wählen Sie eine niedrigere Auflösung beziehungsweise Videobitrate als die Ausgangsdatei. Prüfen Sie im aktiven Wiedergabestatus den angezeigten Grund und das Verfahren. „Direct Play“ ist ein erfolgreicher Wiedergabefall, aber kein Test des Encoders.

## Quick Sync gezielt aktivieren

Öffnen Sie in der Testinstanz die Transcoding-Einstellungen im Administrationsbereich. Wählen Sie Intel Quick Sync beziehungsweise QSV. Falls ein Gerätepfad abgefragt wird, verwenden Sie den zuvor identifizierten Renderknoten. Aktivieren Sie nur die tatsächlich unterstützten Decodierformate und die Hardwarecodierung. HDR-Tonemapping und besondere Low-Power-Optionen bleiben im ersten Versuch aus. Speichern Sie, beenden Sie die laufende Wiedergabe und starten Sie genau denselben Test erneut.

Vergleichen Sie drei Ebenen: Jellyfin meldet die gewünschte Umwandlung; das zugehörige FFmpeg-Transcodingprotokoll zeigt den verwendeten Hardwarepfad; die Ausgabe wird vollständig und mit korrektem Bild und Ton abgespielt. Ein Name wie `h264_qsv` kann den gewählten Encoder zeigen, reicht allein aber nicht als Nachweis für die Beschleunigung aller übrigen Stufen. Prüfen Sie ebenso Fehlermeldungen und einen möglichen Software-Rückfall. Die [Jellyfin-Übersicht zur Hardwarebeschleunigung](https://jellyfin.org/docs/general/post-install/transcoding/hardware-acceleration/) trennt vollständige und teilweise Beschleunigung.

Notieren Sie unter gleichen Bedingungen Startverzögerung, Abspielverhalten und CPU-Last. Vergleichen Sie dabei zusammengehörige aktive Abschnitte: Ein Transcoder kann zeitgesteuert pausieren, weshalb die GPU nicht während der gesamten Wiedergabe ausgelastet sein muss. Achten Sie neben der Last auch auf Bild und Ton; eine geringere CPU-Last ist nur dann hilfreich, wenn das Ergebnis korrekt bleibt. Bereinigen Sie Logs vor einer Weitergabe, da sie Dateipfade und Zugangsinformationen enthalten können.

## Schrittweise zu anspruchsvolleren Medien

Wenn der einfache Versuch funktioniert, wird es interessant, die Grenzen Ihrer Hardware genauer kennenzulernen. Dafür kommt jeweils **eine** neue Eigenschaft hinzu: etwa ein unterstütztes HEVC-10-Bit-Video ohne HDR, danach HDR nach SDR und schließlich ein ins Bild einzubrennender Untertitel. Codec, Profil, Farbtiefe, Auflösung, Client und Wiedergabeweg halten die Fälle unterscheidbar. Jede Kombination braucht ihren eigenen Versuch; der H.264-Erfolg beantwortet diese weiteren Fragen noch nicht.

| Beobachtung | Wahrscheinliche nächste Prüfebene | Ungeeignete Abkürzung |
|---|---|---|
| Kein Renderknoten auf dem Host | Modell, BIOS-Aktivierung, Kernel-/Treiberunterstützung | Container privilegieren |
| Gerät vorhanden, Zugriff im Container verweigert | Device-Zuordnung, numerische Gruppe und tatsächliche Prozessidentität | Gesamtes `/dev` freigeben |
| H.264 funktioniert, ein anderer Codec nicht | Modellfähigkeiten, Profil und Image-/FFmpeg-Stand | Alle Codec-Häkchen einschalten |
| CPU bleibt bei bestimmten Untertiteln hoch | Filter- und Untertitelpfad im Transcodinglog | Erfolgreiche Hardwarecodierung mit vollständiger GPU-Arbeit gleichsetzen |
| Wiedergabe stockt trotz schneller Codierung | Netzwerk, Client, Transcodecache, parallele Last | Weitere GPU zuweisen |

Für HDR vergleichen Sie zusätzlich Helligkeit, Farben und Suchsprünge mit einer geeigneten Referenzwiedergabe. Ein Bild mit falscher Helligkeit kann technisch übertragen werden und trotzdem das Ziel verfehlen. Modellspezifische Treiberprobleme prüfen Sie in den [bekannten Jellyfin-Grenzen](https://jellyfin.org/docs/general/post-install/transcoding/hardware-acceleration/known-issues/), bevor Sie Hostparameter ändern.

## Rückweg und Abschluss

Stoppen Sie bei neuen Hostfehlern, instabiler Wiedergabe oder ungeklärter Geräteteilung den Versuch. Deaktivieren Sie zunächst die Beschleunigung in der Testinstanz und wiederholen Sie die bekannte Software-Wiedergabe. Danach kann die Testinstanz gestoppt werden; entfernen Sie nur deren neue Geräte-/Gruppenzuordnung. Die normale Jellyfin-Instanz muss weiter mit ihren ursprünglichen Einstellungen funktionieren.

Für die Übernahme in den regulären Dienst gehören eine aktuelle Sicherung, ein Wartungsfenster und dieselben Nachtests dazu. Dabei werden nur die geprüften Geräteangaben übertragen; die übrigen Einstellungen des regulären Diensts bleiben erhalten. Die neue Host-/GPU-Abhängigkeit kommt auch in den Wiederanlaufplan: Ein Ersatzserver ohne diese GPU kann möglicherweise weiterhin Direct Play oder Softwaretranscoding anbieten, trägt aber nicht unbedingt dieselbe Last.

**Ende des optionalen Expertenwissens E3.** Die weiteren Kapitel setzen keine GPU-Beschleunigung voraus. Mit den Ergebnissen dieses Vergleichs können Sie bei Bedarf später entscheiden, ob sich die zusätzliche Einrichtung für Ihre Medien lohnt.
