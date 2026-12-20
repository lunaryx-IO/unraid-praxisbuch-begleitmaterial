# Ergänzende Begriffe aus den optionalen Expertenabschnitten

| Begriff | Bedeutung im Expertenbeispiel |
|---|---|
| CA | Zertifizierungsstelle. Das Vertrauen in eine eigene Stamm-CA erweitert, welchen von ihr ausgestellten Zertifikaten ein Client vertraut; ihr privater Schlüssel muss geschützt bleiben. |
| Clone | Bei ZFS ein aus einem Snapshot abgeleitetes Dataset. Die Kopie teilt zunächst Speicherblöcke und ist keine unabhängige externe Sicherung. |
| CPU-Pinning | Beschränkung, auf welchen logischen Host-CPUs bestimmte VM-Threads laufen dürfen. Keine automatische Reservierung aller betroffenen Ressourcen. |
| CPU-Isolation | Gesonderte Einschränkung regulärer Hostplanung auf gewählten CPUs. Unterbrechungen und weitere Kernelarbeit verschwinden dadurch nicht pauschal. |
| Dataset | Eigenständig verwaltete ZFS-Einheit mit Eigenschaften und Snapshots, beispielsweise ein Dateisystem innerhalb eines Pools. |
| Inkrementeller Send | Übertragung der Änderungen zwischen passenden ZFS-Snapshots. Quelle und Ziel benötigen eine übereinstimmende Basis. |
| PSI | Pressure Stall Information: Linux-Zeitanteile, in denen Aufgaben wegen Ressourcenengpässen warten. Ergänzt Auslastungswerte, ersetzt keine Ursachenanalyse. |
| Render-Gerät | DRM-Geräteknoten wie `/dev/dri/renderD128`, über den geeignete Anwendungen GPU-Funktionen nutzen. Nummer und Berechtigung müssen zum konkreten Host passen. |
| Reverse Proxy | Dienst, der Clientverbindungen entgegennimmt und an ausgewählte interne Anwendungen weiterleitet. Er ersetzt deren Anmeldung und Rechteprüfung nicht. |
| SMT | Mehrere logische Ausführungskontexte eines physischen CPU-Kerns. Zwei SMT-Geschwister sind keine zwei vollständigen unabhängigen Kerne. |
| VLAN | Logische Netztrennung auf geeigneter Infrastruktur. Für Übergänge zwischen den Netzen sind Routing und passende Firewallregeln erforderlich; ihre Namen legen diese Zugriffe nicht fest. |
