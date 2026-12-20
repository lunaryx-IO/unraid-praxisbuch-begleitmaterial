# Arbeitsblätter für Ihren Server

Diese Vorlagen sind zum Herausgreifen und Wiederverwenden gedacht. Für den Anfang genügt das Blatt, das zur aktuellen Aufgabe passt; später kommen weitere hinzu. Beobachtete Ergebnisse und offene Fragen haben darin nebeneinander Platz. Gerätepfade tragen Sie erst nach eindeutiger Zuordnung ein. Für Geheimnisse ist nur der geschützte Ablageort vorgesehen.

So knapp kann eine erste Notiz aussehen. Das folgende ausgefüllte Planungsbeispiel ist erfunden und beschreibt keinen tatsächlich eingerichteten Server:

| Feld | Beispiel: Annas erster Dateizugang |
|---|---|
| Zweck | Drei künstliche Texte zwischen Arbeitsplatz und `kurs` übertragen |
| Speicher | Primary `Array`, Secondary `None` |
| Zugang | SMB `Private`; Anna liest und schreibt, Ben erhält keinen Zugriff |
| Sicherung | Getrenntes Medium; Rücksicherung in einen neuen lokalen Ordner geplant |
| Stand | Einstellungen noch nicht am eigenen Server geprüft |
| Nächster Schritt | Mit Annas Anmeldung kopieren, danach Bens Zugriff gesondert versuchen |

Nach dem Versuch ersetzen Ihre tatsächlichen Beobachtungen den geplanten Stand. Die folgenden ausführlicheren Blätter nehmen weitere Details auf, sobald Sie sie brauchen.

## B1. Anforderungen und Grenzen

| Frage | Ihr Eintrag |
|---|---|
| Welche drei Aufgaben soll der Server zuerst übernehmen? | Auszufüllen |
| Welche Daten sind nicht wiederbeschaffbar? | Auszufüllen |
| Wie viel Datenverlust ist je Datenklasse akzeptabel? | Auszufüllen |
| Wie lange dürfen die wichtigsten Dienste fehlen? | Auszufüllen |
| Wer betreut Betrieb, Warnungen und Vertretung? | Auszufüllen |
| Welches Budget steht auch für unabhängige Sicherung bereit? | Auszufüllen |
| Welche Aufgaben bleiben bewusst außerhalb des ersten Aufbaus? | Auszufüllen |

## B2. Hardware und Zuordnung

| Rolle/Slot | Reale Seriennummer | Kapazität | Anschluss/physischer Ort | Dateisystem/Profil | Stand |
|---|---|---|---|---|---|
| Bootmedium | Auszufüllen | Auszufüllen | Auszufüllen | Auszufüllen | Auszufüllen |
| Parität | Auszufüllen | Auszufüllen | Auszufüllen | Paritätsrolle | Auszufüllen |
| Datenlaufwerk 1 | Auszufüllen | Auszufüllen | Auszufüllen | Auszufüllen | Auszufüllen |
| Datenlaufwerk 2 | Auszufüllen | Auszufüllen | Auszufüllen | Auszufüllen | Auszufüllen |
| Poolmitglied A | Auszufüllen | Auszufüllen | Auszufüllen | Daten und Metadaten getrennt | Auszufüllen |
| Poolmitglied B | Auszufüllen | Auszufüllen | Auszufüllen | Daten und Metadaten getrennt | Auszufüllen |

Ergänzen Sie Mainboard, Firmware, Controller und Netzwerkadapter. Schreiben Sie die tatsächliche Lizenzbindung separat zum Bootweg auf. Bei Passthrough kommen PCI-Adressen und IOMMU-Gruppen hinzu, jeweils mit Datum des geprüften Zustands.

| Zusatzangabe für den Wiederanlauf | Ihr Eintrag |
|---|---|
| Lizenzbindung und Ort des unabhängigen Registrierungsnachweises | Auszufüllen |
| Bootbackup lokal oder Connect, Datum und extern erreichbarer Ablageort | Auszufüllen |
| Aktion des Power-Knopfs und USV-Dienst auf dem steuernden Host | Auszufüllen |
| Alarmtransport, Empfänger und Zeitpunkt der letzten bestätigten Zustellung | Auszufüllen |

## B3. Freigabe und Rechte

| Eigenschaft | Ihr Eintrag |
|---|---|
| Freigabename und Zweck | Auszufüllen |
| Primary/Secondary Storage | Auszufüllen |
| Mover-Richtung und beabsichtigter Zeitpunkt | Auszufüllen |
| Share- und Pool-Mindestfreiraum, größte erwartete Datei | Auszufüllen |
| Split-/Include-/Exclude-Regeln | Auszufüllen |
| SMB-Export und zugelassene Konten | Auszufüllen |
| Erfolgreicher Lese-/Schreibtest | Auszufüllen |
| Nachgewiesene Schreibverweigerung | Auszufüllen |
| Sicherungsweg und letzter Restore | Auszufüllen |

## B4. Anwendung und Datenbestand

| Eigenschaft | Ihr Eintrag |
|---|---|
| Zweck, Maintainer und verantwortliche Person | Auszufüllen |
| Verwaltungsweg, Projektname und Konfigurationsort | Auszufüllen |
| Appversion, Image-Tags und geladene Digests | Auszufüllen |
| Alle Hostpfade, Containerpfade und benannten Volumes | Auszufüllen |
| Pluginbuild, Compose-Version und verwendete Docker-Netze | Auszufüllen |
| Ports und erlaubte Gegenstellen | Auszufüllen |
| Geheimnisse: nur geschützter Ablageort | Auszufüllen |
| Konsistenzverfahren vor der Sicherung | Auszufüllen |
| Version und Datum des letzten brauchbaren Sicherungssatzes | Auszufüllen |
| Funktionstest nach Installation/Update | Auszufüllen |
| Geprüfter Restore und Rückweg | Auszufüllen |

## B5. Sicherungs- und Wiederherstellungsprotokoll

| Eigenschaft | Ihr Eintrag |
|---|---|
| Zielpfad des Einzeldatei-Restores, Originalhash und zurückgelesener Hash | Auszufüllen |
| Quelle und definierter Umfang | Auszufüllen |
| Zielgerät/Repository und Identitätsnachweis | Auszufüllen |
| Start-/Endzeit und Softwareversion | Auszufüllen |
| Konsistenter Erzeugungszeitpunkt bei Anwendungen | Auszufüllen |
| Gewählter Satzname, erwartete Dateien und geprüfte SHA256SUMS | Auszufüllen |
| Externer Transportzeitpunkt dieses Satzes | Auszufüllen |
| Ergebniscode und Snapshot-ID | Auszufüllen |
| Struktur-/Datenprüfung des Repositories | Auszufüllen |
| Neues Restoreziel und dessen Isolation | Auszufüllen |
| Verglichene Pfade und Hashwerte | Auszufüllen |
| Geprüfte Anwendungsfunktionen beziehungsweise Gastdaten | Auszufüllen |
| Zweite Kopie: Datum, Kennung und getrennte Lagerung | Auszufüllen |
| Automatisierter Umfang, letzter vollständiger Lauf und Alterschwelle | Auszufüllen |
| Unabhängige Meldestelle, Empfänger, Verantwortlicher und Wartungspause | Auszufüllen |
| Empfang von Fehlermeldung und Ausbleibemeldung tatsächlich geprüft | Auszufüllen |
| Ergebnis: bestanden, fehlgeschlagen oder nicht getestet | Auszufüllen |

## B6. Wartungsänderung

Für eine Wartung helfen vorab Ausgangs- und Zielversion, Anlass, Sicherung, betroffene Nutzer und Rückweg. Danach ergänzen Sie die ausgeführten Schritte in ihrer Reihenfolge. Auch ein fehlgeschlagener erster Versuch ist eine nützliche Notiz: Er erklärt später möglicherweise, weshalb eine weitere Änderung nötig war.

| Prüfung nach der Änderung | Ergebnis und Beleg |
|---|---|
| Version, Registrierung und lokaler Zugang | Auszufüllen |
| Speicherzuordnung, Profile und Fehleranzeigen | Auszufüllen |
| Rechte einschließlich Verweigerung | Auszufüllen |
| Bekannte Dateiinhalte | Auszufüllen |
| Betroffene Anwendungen/VMs | Auszufüllen |
| Benachrichtigung und nächster Sicherungslauf | Auszufüllen |
| Noch aktive Ausnahmen oder temporäre Einstellungen | Auszufüllen |

## B7. Vorfallaufnahme

Ein Vorfall lässt sich mit dem genauen Wortlaut der Meldung, Zeitpunkt, letzten Änderungen und sichtbarem Zustand beschreiben. Dazu kommen die bereits ausgeführten Aktionen. Vermutete Ursachen stehen getrennt daneben, damit eine unterstützende Person beides auseinanderhalten kann. Ein Beispiel:

> Beobachtung: Der Daten-Slot zeigt seit dem genannten Zeitpunkt einen deaktivierten Zustand. Die Seriennummer ist dokumentiert. Zwei bekannte Dateien sind aus der emulierten Sicht lesbar; weitere Daten wurden noch nicht geprüft. Vermutung: Der Übertragungsweg könnte beteiligt sein. Bereits ausgeführt: Anwendungen geordnet gestoppt, Diagnosepaket unabhängig gespeichert. Noch nicht ausgeführt: Kabeltausch, Rebuild oder Dateisystemreparatur.

Das ist ein erfundenes Formulierungsbeispiel, kein echter Laborbericht. Für Ihren Vorfall ersetzen Sie jede Angabe durch den tatsächlich beobachteten Zustand.

## B8. Notfallübergabe

Bei einer Übergabe stehen meist einige praktische Fragen im Mittelpunkt: Wo liegt die unabhängige Sicherung? Wie ist der passende Schlüssel erreichbar? Welches Medium ist als Schreibziel vorgesehen? Welche Funktion wird zuerst gebraucht, und wer kann bei einem unklaren Speicherzustand helfen?

Ergänzen Sie die tatsächlichen Zuständigkeiten und Ablageorte so, dass auch eine vertretende Person damit arbeiten kann. Probieren Sie die Übergabe gelegentlich gemeinsam aus. Dabei merken Sie, welche Hinweise noch zu sehr von Ihrer eigenen Erinnerung abhängen, ohne Zugangsdaten unnötig offen verteilen zu müssen.

## B9. Kalter VM-Satz und Wiederstart

| Eigenschaft | Ihr Eintrag |
|---|---|
| Gastname, UUID, Maschinen- und Firmwareversion | Auszufüllen |
| Geordneter Stopp, keine RAM-/Snapshot-/Backing-Abhängigkeit im Referenzfall | Auszufüllen |
| Alle Diskquellen, Format, logische Größe und Belegung | Auszufüllen |
| XML, NVRAM, libvirt-Image und gegebenenfalls vTPM: tatsächliche Orte | Auszufüllen |
| Ursprüngliche Eigentümer, Gruppen und Attribute | Auszufüllen |
| Externer Satz und konkrete Snapshot-ID | Auszufüllen |
| Getrennter Zielhost, neue Pfade und Netzwerkisolation | Auszufüllen |
| Registrierung, Gastnotiz mit Hash und geordneter Neustart | Auszufüllen |
| Abweichungen und noch nicht geprüfte Zustände | Auszufüllen |

## B10. Gewählte Expertenvertiefung – freiwilliges Prüfblatt

Hier ist Platz für die Ergebnisse einer gewählten Expertenvertiefung. Wenn Sie keine dieser Erweiterungen nutzen, bleibt das Blatt einfach unbenutzt. Das Abschlussprojekt baut auf den regulären Kapiteln auf.

| Feld | Ihr Eintrag |
|---|---|
| Gewählte Kennung E1–E6 und konkretes Ziel | Auszufüllen |
| Erfüllte Voraussetzungen; abgegrenzte Testhardware/-daten | Auszufüllen |
| Versionsstand, Geräteidentitäten und Ausgangskonfiguration | Auszufüllen |
| Erwartetes Ergebnis und Vergleich vor/nach genau einer Änderung | Auszufüllen |
| Durchgeführte positive Prüfung mit Beobachtung und Datum | Auszufüllen |
| Durchgeführte Gegenprobe; Fehler tatsächlich erkannt | Auszufüllen |
| Geprüfter Rückweg und verbliebene Änderungen | Auszufüllen |
| Offene Fragen und Einschränkungen | Auszufüllen |
| Bei E6: neuer Satz, Konsistenzzeit, Snapshot-ID, Alarm- und Restorebeleg | Auszufüllen |

Welche Beobachtungen hilfreich sind, hängt vom Projekt ab. Bei E1 sind es Snapshot-GUIDs beider Hosts und die vom Ziel gelesene frühere Datei, bei E2 erlaubte und verweigerte Zugriffe aus den tatsächlichen Netzen. E3 verbindet Codec-/Transcoding-Log und Wiedergabe, E4 Gast- und Hostneustarts mit dem Rückweg. E5 hält Messbedingungen und Streuung fest. Bei E6 werden Erzeugung, Transport, Wiederanlauf und Meldung getrennt erfasst. Eine vorherige Syntaxprüfung lässt sich ebenfalls notieren; die praktischen Ergebnisfelder werden erst nach den jeweiligen Versuchen ausgefüllt.
