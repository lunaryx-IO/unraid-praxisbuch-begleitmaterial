# Time Machine über SMB

## Optional: Time Machine auf eine eigene Freigabe sichern

Time Machine ist ein zusätzliches Mac-Backup-Projekt mit eigener Freigabe und eigener Rücksicherungsprobe. Ihr gewöhnlicher SMB-Zugang funktioniert auch ohne diesen Ausbau. Wenn Sie ihn nutzen möchten, richten Sie `timemachine-anna` und ein ausschließlich dafür bestimmtes SMB-Konto ein. Verwenden Sie `Array` als Primary und `None` als Secondary, exportieren Sie mit `Yes (Time Machine)` und wählen Sie `Private`. Nur das Sicherungskonto erhält Lesen und Schreiben. Unter `Settings → SMB` prüfen Sie `Enhanced macOS interoperability`. Der [Unraid-Leitfaden](https://docs.unraid.net/unraid-os/using-unraid-to/manage-storage/apple-time-machine/) beschreibt diese Felder; zur SMB-Anmeldung dient ein normales Freigabekonto aus Kapitel 10.

Tragen Sie bei `Time Machine volume size` eine zur Mac-Datenmenge passende Obergrenze ein. Die Anzeige reserviert keinen physischen Speicher. Kontrollieren Sie die Kapazität der tatsächlich beteiligten Array-Datenträger und lassen Sie Reserve für andere Freigaben; die Reserveplanung aus Kapitel 8 gilt weiterhin.

Verbinden Sie den Finder mit `smb://nas-lab/timemachine-anna`. Wählen Sie danach in den macOS-Systemeinstellungen bei Time Machine dieses Netzwerkziel als Backup-Volume. Aktivieren Sie bei vertraulichen Daten die angebotene Backupverschlüsselung und bewahren Sie deren Kennwort unabhängig auf. Warten Sie auf das vollständige erste Backup und notieren Sie dessen Zeitpunkt.

Für die Gegenprobe legen Sie auf dem Mac eine künstliche Textdatei an, sichern sie, ändern danach nur ihren Inhalt und sichern erneut. Holen Sie über Time Machine die ältere Fassung an einen getrennten Ort zurück und vergleichen Sie sie. Prüfen Sie außerdem, dass Ben keinen Zugriff auf die Freigabe erhält. Das ist eine Datei-Rücksicherung; ein vollständiger Mac-Wiederanlauf bleibt ein eigener Test. Die Mac-Sicherung auf Unraid ersetzt nicht die externe Sicherung der NAS-Originale.

Ab macOS 27 entfällt AFP als Time-Machine-Netzwerkweg. Verwenden Sie für das NAS eine per SMB angebotene Time-Machine-Freigabe. Der erfolgreiche Finder-Dateitransfer unter macOS 27.0.1 im Buchprojekt belegt den gewöhnlichen SMB-Zugang. Ob Time Machine auf Ihrem Stand auch eine ältere Datei zurückliefert, zeigt die eigene Probe mit zwei Sicherungen. [Apple zu geeigneten Backupzielen](https://support.apple.com/en-us/102423)
