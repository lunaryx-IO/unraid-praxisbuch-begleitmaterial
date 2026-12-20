# Buchversionen und damaliger Laborstand

Diese Tabelle hält den dokumentierten Stand der Fachrevision vom 10. Dezember 2026 fest. Zum späteren Abschluss der Kapitelaufträge siehe [Prüfstatus](pruefstatus.md).

## Der Versionsstand der Beispiele

Stand 10. Dezember 2026. Die erste Spalte nach dem Produkt nennt den Bezug dieser Ausgabe. Die nächste enthält nur tatsächlich eingesetzte Software. Die letzte hält fest, welchen Vergleich Sie bei einer neuen Installation oder einem Update wiederholen sollten.

| Bestandteil | Im Buch | Bisher praktisch belegt | Ziel der nächsten Praxisprobe |
|---|---|---|---|
| Unraid OS | 7.4.1 | 7.3.2, Update und Rückwechsel zwischen 7.3.2 und 7.3.3 | 7.4.1 mit Bootbackup, File Manager, Mover und Rückweg |
| Jellyfin | 12.4 | 12.1.0, Wiedergabe und Restore | 12.4 mit geladenem Digest, Wiedergabe und Restore |
| Immich | 3.4.2 | 3.2.4, separater Restore | 3.4.2 mit passender Vorlage, Bild und Bewegung eines Live Photos |
| Paperless-ngx | 3.5.1 | 3.2.1, Export und frischer Import | 3.5.1 mit Originalen, OCR und Benutzerrechten |
| restic | 0.20.0 | 0.16.4 im Ubuntu-Labor, zusätzlich 0.19.1 unter macOS für Datei- und Satz-Restore | 0.20.0 auf dem unabhängigen Sicherungsrechner mit den vorgesehenen Medien |
| Ubuntu | 24.04 LTS, Server als Gast und Desktop als Sicherungsrechner | Server 24.04.5 als VM, Ubuntu-Labor für den Sicherungsweg | ISO, Installation und Rücklesen auf dem tatsächlichen Zielrechner |
| Windows | Windows 11, Ziel 26H2 | Vollständiger Windows-Gast-Restore offen | Edition, Patchstand, VirtIO, Secure Boot, vTPM und BitLocker |
| macOS | Finder und getrennte Time-Machine-Übung über SMB | Finder-Dateitransfer unter 27.0.1 | Zwei Time-Machine-Stände und ältere Datei zurückholen |
| Compose Manager Plus | Community-Plugin auf Unraid 7.4 | Plugin 2026.09.13, Compose 5.5.0 | [2026.12.04 mit Compose 5.7.0](https://github.com/mstrhakr/compose_plugin/releases/tag/v2026.12.04) samt Projektzuordnung auf 7.4.1 prüfen |
| Tailscale | Host-Plugin und gesonderter Client, Upstream 1.106.4 | Lokaler HTTPS-Teilnachweis | Installierte Builds, Außenprobe und Verweigerung mit zweiter Identität |
| USV und Alarm | Lokal passender Dienst, unabhängiger Meldeweg | Physische NUT-Abschaltung auf Proxmox und externe Alarmzustellung | Direkt von Unraid gesteuerten Abschaltweg mit passender Hardware prüfen |

Die angegebenen Zielstände stammen aus den unten verlinkten Veröffentlichungen. Eigene Installationen können inzwischen weitere Korrekturen benötigen. Beim ersten Rücklesen eines Anwendungssatzes verwenden Sie die zum gesicherten Datenformat passende Version. Erst nach geprüfter Wiederherstellung planen Sie das Update.
