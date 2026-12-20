# Gegenprobe zur ersten Datei-Rücksicherung

## Einen Fehler absichtlich im Testziel erkennen

Probieren Sie nun aus, ob Ihr Vergleich eine Änderung tatsächlich erkennt. Dazu verwenden Sie ausschließlich die eben erzeugte lokale Rücksicherung und ändern in deren `start.txt` einen Buchstaben. Nach dem Speichern berechnen Sie den Hash erneut. Er muss vom Ausgangswert abweichen. Quelle und externe Sicherung bleiben bei dieser kleinen Gegenprobe unverändert.

Für die zweite Rücksicherung kommt die Datei noch einmal aus der unveränderten externen Sicherung in ein weiteres frisches Verzeichnis. Dort sollte ihr Hash wieder dem Ausgangswert entsprechen. Sie haben damit beide Seiten des Vergleichs gesehen: Er erkennt die absichtliche Änderung, und nach dem erneuten Zurückholen erkennt er den ursprünglichen Inhalt.

Zu einem späteren automatisierten Manifestvergleich gehören außerdem fehlende und zusätzliche Dateien. Ein Werkzeug kann alle vorhandenen Dateien korrekt vergleichen und dabei trotzdem übersehen, dass eine erwartete Datei ganz fehlt. Deshalb wird neben den Hashwerten immer auch die Liste der erwarteten Pfade gebraucht.
