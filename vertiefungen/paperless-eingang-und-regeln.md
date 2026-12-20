# Paperless-Eingang, Regeln und KI

## Optionaler Ausbau: Eingangsordner verwenden

Der Consume-Ordner ist eine Übergabestelle. Paperless kann dort erfolgreich verarbeitete Eingangsdateien entfernen. Verwenden Sie ihn daher niemals als einzigen Ort eines ungesicherten Originals. Eine Kopie kommt in den Eingang; das ursprüngliche Dokument bleibt bis zum geprüften Import und der Sicherung erhalten.

Für einen Scanner planen Sie gegebenenfalls eine eigene, eng begrenzte Eingangsfreigabe und einen passenden Zugang. Das gesamte `appdata`-Verzeichnis wird dafür nicht exportiert. Der Scanner benötigt kein Leserecht auf die komplette Dokumentensammlung und keine Datenbankanmeldung. Prüfen Sie den Dateiabschluss: Eine noch unvollständig geschriebene Datei soll nicht voreilig konsumiert werden.

Wenn der manuelle Weg funktioniert, kann ein automatischer E-Mail-Abruf eine hilfreiche Erweiterung sein. Er bringt einen weiteren Zugang mit eigenem Geheimnis, Filter und Fehlermeldungen hinzu. Den Filter erproben Sie zunächst mit wenigen Testnachrichten: Eine zu breite Auswahl importiert unerwünschte Dokumente, eine zu enge übersieht möglicherweise wichtige Anhänge.

## Regeln und KI mit Gegenprobe einsetzen

Sobald Ihre Ordnung im manuellen Gebrauch funktioniert, kann eine Regel Ihnen wiederkehrende Arbeit abnehmen. Beginnen Sie mit einer einzigen Regel und künstlichen Belegen. Probieren Sie sowohl einen passenden als auch einen bewusst unpassenden Beleg aus. Notieren Sie, welche Angaben verändert werden und woran Sie eine falsche Zuordnung erkennen. Damit bleibt verständlich, was die Automatik entscheidet.

KI-Erweiterungen können später etwa bei Titeln oder Zuordnungen helfen. Für unser Projekt werden sie nicht gebraucht. Bei einer Erweiterung lohnt sich zunächst ein Versuch mit bereinigten Testbelegen, denn Dokumentinhalte können an weitere Systeme übertragen werden. Datenweg, Kosten, Geheimnisse und die weiterhin nutzbare normale Suche gehören zu dieser Prüfung. Auch ein treffend klingender Titel kann mit falsch erkannten Rechnungsdaten verbunden sein; die Werte vergleichen Sie weiterhin mit dem Beleg.

Für den ersten Berechtigungstest genügen künstliche Belege. Ein früherer Fehler in der KI-Klassifizierung konnte bei Dokumenten ohne Eigentümer private Metadaten anderer Benutzer offenlegen, darunter Tags und Korrespondenten. Prüfen Sie deshalb Benutzer, Eigentümer und Berechtigungen eines Workflows, bevor Sie ihn auf personenbezogene Belege anwenden. Wenn Sie einen externen KI-Anbieter eintragen, klären Sie außerdem, welche Belegdaten die Instanz verlassen. Für den Exporttest wählen Sie zwei erlaubte Testdateien mit gleichem Basisnamen und unterschiedlichen Endungen. Nach dem Import müssen beide Originale mit ihren jeweiligen Hashwerten zurückkehren. Dieser Fall deckt einen in 3.3.2 korrigierten Namenskonflikt ab. [Sicherheitshinweis](https://github.com/paperless-ngx/paperless-ngx/security/advisories/GHSA-c8f3-pqr2-rr24) · [Exportkorrektur](https://github.com/paperless-ngx/paperless-ngx/releases/tag/v3.3.2)
