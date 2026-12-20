# Optionales Expertenwissen E2: Getrennte Netze und ein interner Reverse Proxy

> **Optionales Expertenwissen.** Ein verständlicher HTTPS-Name für Jellyfin und ein getrenntes Netz für dessen Nutzer können den Ausbau interessant machen. Der private Tailscale-Zugang dieses Kapitels funktioniert auch ohne diese Vertiefung; Kapitel 26 schließt unabhängig davon an. Für den Proxy brauchen Sie sichere Verwaltung, die Docker-/Compose-Grundlagen aus Kapitel 14 und die getrennte Jellyfin-Testinstanz aus dem Restore in Kapitel 22. Dort liegt auch der spätere Wiedereinstieg, falls Sie bisher nur den Fernzugang eingerichtet haben. Für den zusätzlichen Segmentierungsversuch kommen VLAN-Router, verwaltbarer Switch und eine zweite freie Netzwerkschnittstelle hinzu. Ohne diese Hardware lässt sich der Proxy im vertrauenswürdigen LAN erproben; eine Netztrennung ist damit noch nicht geprüft.

Im folgenden Aufbau soll ein gewöhnlicher Client eine ausgewählte Medienanwendung unter einem verständlichen HTTPS-Namen erreichen. Die Unraid-Verwaltung, andere Container und SMB bleiben für ihn gesperrt. Dafür arbeiten mehrere Teile zusammen: Der Proxy nimmt den Webzugriff entgegen, Routerregeln begrenzen die Netzwege und Jellyfin prüft weiterhin die Benutzerrechte. Wir richten diese Teile nacheinander ein, damit ihre jeweilige Aufgabe sichtbar bleibt.

## Den Verwaltungsweg zuerst erhalten

Das folgende Adressschema ist ein **Planungsbeispiel für ein isoliertes Lernnetz**. Prüfen Sie vor jeder Übernahme Überschneidungen mit vorhandenen Netzen, VPN-Routen und Docker-Netzen. Behalten Sie den bisherigen Verwaltungsanschluss unverändert. Konfigurieren Sie nicht gleichzeitig eine neue Managementadresse, neue VLANs und einen neuen Standardrouter.

| Bereich | Beispiel | Rolle |
|---|---|---|
| Verwaltung | 192.168.10.0/24, Unraid 192.168.10.2 | Bestehender vertrauenswürdiger Verwaltungszugang |
| Gewöhnliche Testclients | VLAN 20, 192.168.20.0/24 | Ausschließlich freigegebene Dienste nutzen |
| Dienstnetz | VLAN 30, 192.168.30.0/24, Unraid 192.168.30.2 | Zusätzlicher Hostanschluss für den ausgewählten Dienst |
| Docker-intern | 172.30.60.0/24 | Nur Proxy und Jellyfin-Testinstanz |
| Interner Name | medien.home.arpa | Zeigt auf 192.168.30.2; HTTPS-Port 8443 |

Im Lernaufbau verbinden Sie den zweiten Unraid-Port mit einem **untagged Access-Port** des Switches in VLAN 30. Auf diesem Kabel bekommt der Host gewöhnliche ungetaggte Ethernet-Frames. Die VLAN-Zuordnung findet am Switch statt; ein VLAN-Trunk bis zum Host ist für diesen Versuch nicht nötig. Der Switch-Uplink zum VLAN-Router muss die vorgesehenen VLANs dagegen korrekt transportieren. Konfigurieren Sie den Testclient an einem separaten Access-Port in VLAN 20. Switch- und Routermenüs hängen vom Gerät ab; vergleichen Sie VLAN-ID, tagged/untagged-Rolle und PVID anhand des Herstellerhandbuchs.

Sichern Sie vorher die Konfigurationen von Router, Switch und Unraid. In `Settings → Network Settings` erhält ausschließlich die zweite identifizierte Hostschnittstelle die zusätzliche statische Adresse. Tragen Sie auf ihr keinen zweiten Standardgateway ein. Ein neues Bonding oder eine Bridge ist hierfür nicht erforderlich. Die tatsächlich angezeigten Schnittstellennamen werden über MAC-Adresse und Verkabelung ermittelt, nicht aus dem Wort „eth1“ geraten. Die [Unraid-Netzwerkeinstellungen](https://docs.unraid.net/unraid-os/getting-started/set-up-unraid/customize-unraid-settings/) bilden den Ausgangspunkt.

Nach einer erforderlichen geordneten Dienstunterbrechung prüfen Sie den bestehenden Verwaltungszugang und auf dem Host `ip -br address` sowie `ip route`. Die beiden verbundenen Netze müssen über die richtigen Schnittstellen erreichbar sein; die bisherige Standardroute bleibt erhalten. Stoppen Sie bei einer doppelten Adresse, unerwarteten Route oder verlorener Verwaltung. Der lokale Konsolenzugang bleibt während dieses Versuchs verfügbar.

Auch der **Rückweg zum Clientnetz** muss über den Dienstanschluss laufen. Sonst kann der Host Antworten über seinen Management-Standardrouter schicken; eine zustandsbehaftete Firewall sieht dann einen anderen Weg als beim Verbindungsaufbau. Im Beispiel besitzt der VLAN-Router im Dienstnetz die Adresse `192.168.30.1`. Prüfen Sie mit `ip route get 192.168.20.50 from 192.168.30.2` den Weg zu einem tatsächlich vorhandenen Testclient. Falls noch keine passende Route existiert, ergänzen Sie ausschließlich im abgegrenzten Lernaufbau:

```bash
(
  set -eu
  dienst_nic=HIER_GEPRUEFTE_SCHNITTSTELLE
  ip link show dev "$dienst_nic"
  ip route add 192.168.20.0/24 via 192.168.30.1 dev "$dienst_nic"
  ip route get 192.168.20.50 from 192.168.30.2
)
```

Schnittstelle und Beispieladressen werden vor dem Aufruf mit Ihrem Inventar abgeglichen. Scheitert `add` wegen einer vorhandenen widersprüchlichen Route, bleibt diese zunächst zur Prüfung erhalten. `replace` würde sie bereits verändern. Die anschließende Abfrage muss den Dienstanschluss und dessen Router zeigen. Bei einer Abweichung gehören zusätzliche Routingtabellen und VPN-Regeln zur Fehlersuche. Grundlage: [ip route](https://man7.org/linux/man-pages/man8/ip-route.8.html).

Diese manuell gesetzte Route ist **nicht dauerhaft gespeichert**. Nach Netzwerkneustart oder Hostreboot bleibt der Versuch angehalten, bis Identitäten und Routen erneut geprüft und die fehlende eigene Route gezielt wieder angelegt wurden. Für einen dauerhaften Ausbau benötigen Sie zusätzlich einen auf Ihrer Unraid-Version geprüften Persistenzweg samt Neustarttest; eine bloße CLI-Eingabe beweist ihn nicht. Für den Rückbau entfernen Sie nur diese eigene Route mit `ip route del 192.168.20.0/24 via 192.168.30.1 dev GEPRUEFTE_SCHNITTSTELLE`, nachdem Sie den aktuellen Eintrag verglichen haben. Die Standardroute wird nicht geändert.

<!-- W25E -->

Die Netzskizze fasst den gewählten Zugriffsweg und seine gesondert zu prüfenden Grenzen zusammen.

![Interner Proxyzugang, Rückroute und Management bleiben getrennte Netzaufgaben.](../bilder/W25E.png)

## Regeln vor der Dienstfreigabe festlegen

Legen Sie auf dem VLAN-Router eine standardmäßig verweigernde Regel für neue Verbindungen zwischen den Testnetzen an. Ergänzen Sie nur die benötigten Ausnahmen. Bereits erlaubte Antwortverbindungen werden über die Zustandsverfolgung behandelt; dafür wird nicht pauschal jede Gegenrichtung freigegeben. DNS und Zeitdienst benötigen eigene, begrenzte Regeln zu den tatsächlich verwendeten Servern.

| Quelle | Ziel | Gewünschter neuer Verbindungsaufbau |
|---|---|---|
| Bestimmter Verwaltungsclient | Unraid-Verwaltungsadresse, tatsächlicher HTTPS-Port | Erlaubt |
| Testclient VLAN 20 | Dienstadresse 192.168.30.2, TCP 8443 | Erlaubt |
| Testclient VLAN 20 | Unraid-Verwaltung, SMB, SSH und direkte Appports auf beiden Hostadressen | Verweigert |
| Testclient VLAN 20 | Vorgesehener DNS-/Zeitserver, benötigte Protokolle | Gezielt erlaubt |
| Internet | Beide Unraid-Adressen und Proxyport | Keine eingehende Freigabe |

Prüfen Sie bestehende umfassende Erlaubnisregeln, deren Reihenfolge und IPv6 gesondert. Eine IPv4-Regel begrenzt keinen unbeachteten IPv6-Weg. Das Dienst-VLAN enthält im Beispiel nur vertrauenswürdige Infrastruktur. Zwei Teilnehmer desselben VLANs sprechen gewöhnlich direkt miteinander; eine Regel für gerouteten Verkehr trennt sie nicht automatisch. Ebenso trennt dieser Aufbau den Unraid-Host nicht von seinen eigenen Containern wie eine physisch unabhängige Sicherheitsgrenze.

Docker kann für veröffentlichte Ports eigene Paketfilterregeln anlegen. Verlassen Sie sich nicht auf eine irgendwo aktivierte Hostfirewall, ohne den tatsächlichen Weg zu testen. Die [Docker-Firewalldokumentation](https://docs.docker.com/engine/network/packet-filtering-firewalls/) erklärt die Wechselwirkung. Unsere Gegenproben erfolgen vom echten Testclient über den Router, nicht nur vom Host gegen sich selbst.

## Das passende Containernetz wählen

Eine benutzerdefinierte Docker-Bridge gibt den beiden beteiligten Containern ein gemeinsames internes Netz und Namensauflösung. Hostports öffnen wir nur am Proxy. Der [Bridge-Treiber](https://docs.docker.com/engine/network/drivers/bridge/) erläutert diese Verbindung zwischen Containernamen und interner Erreichbarkeit.

Eine eigene LAN-Adresse über [macvlan](https://docs.docker.com/engine/network/drivers/macvlan/) oder [ipvlan](https://docs.docker.com/engine/network/drivers/ipvlan/) ist eine andere Architektur. Sie kann sinnvoll sein, wenn ein Dienst im LAN als eigenes Ziel auftreten muss. Dann sind Elternschnittstelle, Adressbereich, Hostzugriff und mögliche Unraid-/Kernelgrenzen gesondert zu prüfen. Sie brauchen keine solche LAN-Adresse allein deshalb, weil zwei Container miteinander sprechen sollen. Für unseren Proxy bleiben wir bei der benutzerdefinierten Bridge.

Lesen Sie zuerst `docker network ls` und die Subnetze der vorhandenen Netze. Nur wenn `172.30.60.0/24` mit keinem LAN-, VPN- oder Dockernetz überlappt und der neue Name frei ist, erstellen Sie:

```bash
docker network create --driver bridge \
  --subnet 172.30.60.0/24 experten-web
```

Prüfen Sie das Ergebnis mit `docker network inspect experten-web`. Wir verwenden eine bereits getrennte `jellyfin-restore`-Instanz aus Kapitel 22 oder richten sie mit den dort genannten neuen Konfigurations-/Cachepfaden zuerst ein. Ihre Medien sind nur eine lesbare Testkopie. In ihrem **zuständigen Unraid-Template** wählen Sie das neu angelegte benutzerdefinierte Netz. Entfernen Sie nach dem ersten Funktionstest die veröffentlichte Hostport-Zuordnung dieser Testinstanz, damit Clients den Proxy nicht umgehen. Die Hauptinstanz `jellyfin` bleibt unverändert. Eine bloße vorübergehende `docker network connect`-Änderung wäre beim späteren Neuerstellen des Containers nicht zuverlässig im Template hinterlegt.

## Caddy mit dauerhaften Daten vorbereiten

Für Caddy verwenden wir das offizielle Image. Vor dem Versuch wählen Sie anhand der aktuellen stabilen Release- und Sicherheitsinformationen einen konkreten vorhandenen Versionstag, laden ihn und halten den aufgelösten Digest fest. Genau diese vollständige Referenz `caddy@sha256:…` kommt anschließend in `.env`. So ist der verwendete Inhalt nachvollziehbar, auch wenn ein Tag später neu gebaut wird.

Erstellen Sie auf dem eingebundenen Pool einen neuen, geschützten Stackordner `/mnt/apps/appdata/compose/experten-proxy` mit den Unterordnern `conf`, `data` und `config`. Der Oberordner darf vorher nicht existieren. Verwenden Sie den Editorweg aus Kapitel 14 und anfangs nur Rootzugriff. In `.env` stehen zwei Zeilen: `CADDY_IMAGE=` mit der vollständigen geprüften Digestreferenz und `SERVICE_IP=192.168.30.2` mit der tatsächlich eingerichteten Dienstadresse. `data` enthält später auch private CA-Schlüssel und darf nicht per SMB freigegeben werden.

Die vollständige `compose.yml` lautet:

```yaml
services:
  caddy:
    image: ${CADDY_IMAGE:?Gepruefte Caddy-Referenz in .env eintragen}
    restart: "no"
    ports:
      - "${SERVICE_IP:?Gepruefte Dienstadresse eintragen}:8443:443/tcp"
    volumes:
      - type: bind
        source: ./conf
        target: /etc/caddy
        read_only: true
        bind:
          create_host_path: false
      - type: bind
        source: ./data
        target: /data
        bind:
          create_host_path: false
      - type: bind
        source: ./config
        target: /config
        bind:
          create_host_path: false
    networks:
      web:
        ipv4_address: 172.30.60.10
networks:
  web:
    external: true
    name: experten-web
```

Die feste interne Proxyadresse vereinfacht später die Vertrauensregel in Jellyfin. Prüfen Sie vor dem Start, dass sie im neuen Netz unbenutzt ist. An Port 8443 muss der Host ebenfalls frei sein. Die Unraid-Verwaltung auf ihrem bisherigen HTTPS-Port wird nicht verdrängt. Die [Caddy-Betriebsanleitung](https://caddyserver.com/docs/running) beschreibt die persistenten Verzeichnisse. Die langen Bind-Mount-Angaben verhindern, dass ein falsch geschriebener Quellpfad automatisch als leerer Ordner angelegt wird.

Speichern Sie unter `conf/Caddyfile`:

```caddyfile
https://medien.home.arpa {
    tls internal
    reverse_proxy jellyfin-restore:8096
}
```

`jellyfin-restore` ist der Name im gemeinsamen Dockernetz. `localhost` würde hier den Caddy-Container selbst meinen. Der Container nimmt HTTPS intern auf 443 an; der Client spricht den veröffentlichten Port 8443 an. Der vollständige Browseraufruf enthält daher `:8443`. Ein HTTP-Port und öffentliche Zertifikatsanforderungen sind für dieses interne Beispiel nicht nötig. Die Direktiven [reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy) und [tls](https://caddyserver.com/docs/caddyfile/directives/tls) sind die passenden Primärreferenzen.

Prüfen und starten Sie ausschließlich aus dem neuen Stackordner:

```bash
(
  set -eu
  mountpoint -q /mnt/apps
  cd /mnt/apps/appdata/compose/experten-proxy
  test -s .env
  test -s conf/Caddyfile
  docker compose --project-name experten-proxy config --quiet
  docker compose --project-name experten-proxy run --rm --no-deps \
    caddy caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
  docker compose --project-name experten-proxy up -d
)
```

Nach der Validierung folgen die Verbindungsprüfungen. Lesen Sie zunächst Status und begrenzte Logs des Stacks; DNS, Zertifikatsvertrauen und Jellyfin-Erreichbarkeit müssen anschließend ebenfalls passen. Bei einem 502-Fehler betrachten Sie zuerst den Weg vom Proxy zur Anwendung, also Netzwerkmitgliedschaft, Containername, internen Port und Dienstzustand. Änderungen am Browserzertifikat würden ein Problem auf diesem Abschnitt nicht beheben.

## Namen und Zertifikatsvertrauen sauber verbinden

Legen Sie im internen DNS einen A-Eintrag `medien.home.arpa` für die Dienstadresse an. Stellen Sie sicher, dass der Testclient genau diesen Resolver benutzt und kein anderer DNS-/VPN-Weg einen widersprüchlichen Eintrag liefert. Für diesen IPv4-Versuch wird kein ungeprüfter AAAA-Eintrag ergänzt. `home.arpa` ist für solche Heimnetz-Namen vorgesehen; es ist keine von Ihnen zu kaufende öffentliche Domain. Die Grundlage beschreibt [RFC 8375](https://www.rfc-editor.org/rfc/rfc8375.html).

Caddy erstellt mit `tls internal` eine lokale Zertifizierungsstelle. Deren Zertifikat wird auf anderen Clients nicht automatisch vertrauenswürdig. Kopieren Sie im Stackordner **nur das öffentliche Rootzertifikat** in eine neue Datei:

```bash
(
  set -eu
  cd /mnt/apps/appdata/compose/experten-proxy
  test ! -e experten-root.crt
  docker compose --project-name experten-proxy cp \
    caddy:/data/caddy/pki/authorities/local/root.crt experten-root.crt
  openssl x509 -in experten-root.crt -noout -subject -fingerprint -sha256
)
```

Übertragen Sie die Zertifikatsdatei über den bereits identitätsgeprüften Verwaltungsweg zum Testclient. Vergleichen Sie dort den vollständigen Fingerabdruck. Private Schlüssel bleiben auf dem Server. Ein Rootzertifikat erweitert das Vertrauen des Clients erheblich: Importieren Sie es nur bewusst auf dem eigenen Testgerät und notieren Sie, wie Sie es später gezielt entfernen. Caddy erläutert diese Aufgabe unter [lokalem HTTPS](https://caddyserver.com/docs/automatic-https).

Für eine zunächst eng begrenzte Prüfung genügt auf einem Linux-Testclient `curl --cacert ./experten-root.crt -I https://medien.home.arpa:8443/`. Das gibt diesem einzelnen Aufruf das geprüfte Vertrauen, ohne den ganzen Rechner umzustellen. Verwenden Sie kein `-k`. Für den anschließenden Browserversuch importieren Sie das geprüfte Zertifikat in dessen vorgesehenen Zertifikatsbereich beziehungsweise den benötigten Betriebssystem-Vertrauensspeicher. Browser unterscheiden sich darin, welchen Speicher sie verwenden. Prüfen Sie anschließend Namen, Zertifikatskette und Ablaufdatum in der Verbindung.

## Proxyvertrauen ist noch keine Benutzeranmeldung

Tragen Sie in den Netzwerkeinstellungen der Jellyfin-Testinstanz ausschließlich `172.30.60.10` als bekannten Proxy ein. Vertrauen Sie nicht pauschal allen privaten Netzen. Caddy übernimmt die Weiterleitung; Jellyfin muss die Herkunft seiner weitergegebenen Clientinformationen einordnen können. Die [Jellyfin-Proxyanleitung](https://jellyfin.org/docs/general/post-install/networking/reverse-proxy/) erklärt die Rolle dieser Einstellung und der WebSocket-Verbindungen.

Mit einem normalen Testkonto können Sie jetzt den gesamten Weg ausprobieren: HTTPS-Anmeldung, Wiedergabe, Suchsprünge und eine weitere Anmeldung in einer frischen Sitzung. Die bereinigten Logs zeigen zusätzlich die erfasste Clientadresse. So wird sichtbar, ob neben der Oberfläche auch Medienzugriff und Rechte funktionieren. Jellyfins eigene Anmeldung bleibt dabei aktiv; die Verschlüsselung des Verbindungswegs übernimmt diese Aufgabe nicht.

Vom Testclient in VLAN 20 muss der Proxyzugang funktionieren. Neue Zugriffe auf beide Hostadressen an den tatsächlichen Verwaltungs-, SMB-, SSH- und direkten Appports müssen dagegen scheitern. Prüfen Sie zeitgleich vom Verwaltungsclient, dass die Verwaltung noch funktioniert: Ein versehentlich gestoppter Dienst wäre kein Beweis einer wirksamen Firewallregel. Kontrollieren Sie auch, dass kein alter Jellyfin-Hostport mehr veröffentlicht ist. Wiederholen Sie relevante Gegenproben über vorhandene IPv6-Wege oder dokumentieren Sie, dass diese für den Versuch bewusst nicht eingerichtet sind.

## Betrieb, Rückweg und bewusst begrenzte Reichweite

Die CA-Daten, Caddy-Konfiguration, Digestreferenz, internen DNS-Einträge und Router-/Switchregeln gehören in ein geschütztes Betriebsblatt. Bei Verlust der CA-Daten erzeugt ein neuer Container eine andere Vertrauensbasis; alte Clients vertrauen dieser nicht automatisch. Ein Backup der Proxy-Konfiguration allein genügt deshalb nicht. Ein späterer öffentlicher Dienst benötigt einen eigenen Namens-, Zertifikats-, Authentifizierungs- und Veröffentlichungsplan. Diese Übung öffnet keinen Internetzugang.

Für den Rückweg stoppen Sie nur den Stack `experten-proxy`, stellen im Template der Jellyfin-Testinstanz die vorherigen Netzwerk-/Portwerte wieder her und prüfen diese Instanz über ihren ursprünglichen Testzugang. Entfernen Sie anschließend nur die eigene Rückroute, die neu angelegten DNS-/Firewall-/Switch-Zuordnungen und die zusätzliche Hostadresse. Das bestehende Managementnetz bleibt durchgehend erhalten. Entfernen Sie das Test-Rootzertifikat gezielt aus dem Clientvertrauen. Ein unbenutztes `experten-web` kann nach Kontrolle seiner Containerliste entfernt werden; führen Sie keine pauschale Netzwerkbereinigung aus.

**Ende des optionalen Expertenwissens E2.** Im Grundlernweg folgt Kapitel 26. Weder VLANs noch ein Reverse Proxy sind Voraussetzung für dessen Überwachung und USV-Grundlagen.
