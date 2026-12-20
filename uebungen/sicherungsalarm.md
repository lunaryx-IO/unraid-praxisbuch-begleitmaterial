# Fehler- und Ausbleibemeldung am Sicherungsjob prüfen

Diese Gegenproben ergänzen den Sicherungsjob und den Meldedienst aus Kapitel 27. Verwenden Sie einen isolierten Lernaufbau mit entbehrlichen Dateien. Kontrollieren Sie vor dem Start, dass Ihre Wiederherstellung aus dem Sicherungsziel funktioniert.

## Abbruch vor dem Schreiben prüfen

Hängen Sie den Lernmount nach dem Ende aller Zugriffe aus. In diesem Zustand muss der Sicherungslauf abbrechen, bevor Restic einen Snapshot schreibt. Binden Sie die Quelle anschließend wieder wie dokumentiert ein. Wiederholen Sie die Probe in einer getrennten Skriptkopie mit einer falschen erwarteten Ziel-UUID und in einem eigenen Lernziel ohne Markerdatei. Prüfen Sie nach jedem Lauf den Exitcode und die unveränderte Snapshotliste.

### Fehler- und Ausbleibemeldung ausprobieren

Für die Fehlermeldung verwenden Sie die bereits beschriebene Testkopie des Scripts mit einer absichtlich falschen erwarteten Ziel-UUID. Legen Sie dafür einen separaten Testdienst `unraid-kurs-backup-probe.service` mit `Type=oneshot`, dessen `ExecStart` ausschließlich auf diese Testkopie mit `--sichern` zeigt und dessen `OnFailure` denselben Meldedienst nennt. Er erhält keinen Timer. Lassen Sie Syntax und Unit prüfen und starten Sie genau diesen Testdienst: Die UUID-Prüfung muss vor Restic abbrechen, das Journal einen Fehler ausweisen und die Meldung am Empfänger ankommen. Eine absichtlich manuell ausgelöste Test-E-Mail allein prüft diese Kette nicht. Entfernen Sie nach Dokumentation nur den eigenen Testdienst und die eigene Scriptkopie; die echte Sicherungskonfiguration bleibt unverändert. Ein nachfolgender erfolgreicher echter Lauf muss den Check wieder auf Erfolg setzen.

Für die Ausbleibeprüfung verwenden Sie einen eigenen Laborcheck mit einer Minute Intervall und einer Minute Karenz. Senden Sie nach einem erfolgreichen Testlauf die Erfolgsmeldung an diesen Check und fahren Sie den Sicherungsrechner nach Abschluss aller Jobs im geplanten Laborfenster geordnet herunter. Die externe Stelle muss nach Ablauf der kurzen Frist eine Warnung zustellen, obwohl `backup-lab` keine Nachricht mehr senden kann. Starten Sie den Rechner danach wieder, prüfen Sie die Mounts und kontrollieren Sie den neuen Snapshot samt Probe-Restore und Rückkehr des Checks auf UP. Pausieren Sie den Laborcheck nach der Probe. Im Buchlabor ging die DOWN-Mail bei ausgeschalteter Sicherungs-VM ein. Die für den Tagesbetrieb vorgesehene 36-Stunden-Frist wurde dabei nicht vollständig abgewartet.

Pausieren Sie den Check bei einer geplanten längeren Wartung und notieren Sie zugleich, wann er wieder aktiviert werden soll. Solange er pausiert ist, kann er fehlende Sicherungen nicht melden. Bis Fehlerzustellung, Ausbleibealarm und Wiederaufnahme praktisch geprüft sind, kontrollieren Sie den Ablauf weiterhin täglich von Hand. App-Exporte und VM-Sätze brauchen eigene Fristen und Erfolgsmeldungen **nach deren externem Transport**; der Kurs-Check deckt diese Datenklassen nicht ab.
