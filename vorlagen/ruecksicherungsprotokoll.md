# Vorlage für die erste Datei-Rücksicherung

## Die Ergebnisse der Rücksicherung

Für einen späteren Vergleich notieren Sie Beginn und Ende, Clientbetriebssystem, Serverversion sowie Quelle, Sicherungsmedium und Rücksicherungsziel. Zu den drei relativen Pfaden kommen Größe und Hashwert. Bewahren Sie auch eine Fehlermeldung aus einem ersten Versuch auf, wenn der zweite gelingt. Sie kann Ihnen erklären helfen, was zwischen beiden Versuchen anders war.

| Prüfpunkt | Erwartung | Ihr Ergebnis |
|---|---|---|
| Quelle zum Server | Drei Dateien, gleiche Inhalte | Mit eigenen Werten eintragen |
| Server zum externen Medium | Gleiche Pfade, Größen und Hashwerte | Tatsächlichen Zielort ergänzen |
| Rücksicherung ohne SMB-Verbindung | Neues lokales Verzeichnis vollständig lesbar | Beginn und Abschluss notieren |
| Absichtlich veränderte Testdatei | Abweichender Hash wird erkannt | Ergebnis festhalten |
| Zweite Rücksicherung | Ursprünglicher Hash wieder vorhanden | Ergebnis festhalten |

In der letzten Spalte ist Platz für Ihre Beobachtungen, auch für einen noch offenen Fehler. Falls beispielsweise ein Umlaut anders ankommt als erwartet, bleibt diese Abweichung dort sichtbar, bis ihre Ursache im Datenweg geklärt ist. Die Originale bleiben währenddessen unverändert. So dient die Tabelle beim nächsten Versuch als Erinnerung an das, was noch fehlt.
