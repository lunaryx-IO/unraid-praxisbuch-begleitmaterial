# Quellen der optionalen Expertenabschnitte

Die Vertiefungen verwenden zusätzlich die folgenden Fachreferenzen (Stand: 26. September 2026). Bei OpenZFS, Docker/Compose, Caddy, Kernel und libvirt kommt es auch auf die tatsächlich installierten Ausgaben an. Eine aktuelle Handbuchseite kann Funktionen enthalten, die Ihr Host noch nicht bereitstellt.

| Abschnitt | Ergänzende Primärquellen |
|---|---|
| E1 | [Unraid ZFS](https://docs.unraid.net/unraid-os/advanced-configurations/optimize-storage/zfs-storage/), [zfs send](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-send.8.html), [zfs receive](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-receive.8.html), [zfs clone](https://openzfs.github.io/openzfs-docs/man/master/8/zfs-clone.8.html) |
| E2 | [Docker Bridge-Netze](https://docs.docker.com/engine/network/drivers/bridge/), [Compose-Dienste](https://docs.docker.com/reference/compose-file/services/), [Caddy in Docker](https://caddyserver.com/docs/running), [Caddy HTTPS](https://caddyserver.com/docs/automatic-https), [Jellyfin hinter einem Proxy](https://jellyfin.org/docs/general/post-install/networking/reverse-proxy/), [home.arpa, RFC 8375](https://www.rfc-editor.org/rfc/rfc8375.html) |
| E3 | [Jellyfin und Intel-GPUs](https://jellyfin.org/docs/general/post-install/transcoding/hardware-acceleration/intel/) |
| E4 | [Unraid VM-Einrichtung](https://docs.unraid.net/unraid-os/using-unraid-to/create-virtual-machines/vm-setup/), [CPU-Einstellungen in Unraid](https://docs.unraid.net/unraid-os/getting-started/set-up-unraid/customize-unraid-settings/), [libvirt CPU-Zuordnung](https://libvirt.org/formatdomain.html#cpu-tuning), [lscpu](https://man7.org/linux/man-pages/man1/lscpu.1.html) |
| E5 | [iostat](https://man7.org/linux/man-pages/man1/iostat.1.html), [vmstat](https://man7.org/linux/man-pages/man8/vmstat.8.html), [ethtool](https://man7.org/linux/man-pages/man8/ethtool.8.html), [Linux PSI](https://docs.kernel.org/accounting/psi.html), [CPU-Leerlaufzustände](https://docs.kernel.org/admin-guide/pm/cpuidle.html) |
| E6 | [User Scripts](https://github.com/Squidly271/user.scripts), [Docker Stopp](https://docs.docker.com/reference/cli/docker/container/stop/), [Jellyfin Healthcheck](https://jellyfin.org/docs/general/post-install/networking/advanced/monitoring/), [Bash einschließlich Trap-Semantik](https://man7.org/linux/man-pages/man1/bash.1.html), [flock](https://man7.org/linux/man-pages/man1/flock.1.html), [systemd-Dienste](https://manpages.debian.org/trixie/systemd/systemd.service.5.en.html) |

Weitere Detailreferenzen stehen direkt bei den Übungen. Wenn eine Option auf Ihrem System fehlt oder eine Anzeige abweicht, helfen die installierte Versionsnummer und deren passende Dokumentation bei der Einordnung.
