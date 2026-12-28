# Linux hosts

Rules for servers and virtual machines: patching, access, services, logs, host firewall, storage and troubleshooting.

**Load when:** a task changes or diagnoses a Linux host, a systemd unit, a host firewall, SSH, SELinux, AppArmor or a web server behind Cloudflare.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

Make lasting changes through Ansible (`ansible.md`), so the host can be rebuilt. The rules in `shell.md`, `security.md` and `cloudflare.md` apply here too and aren't repeated.

## Releases and packages

### LNX-001 Run a release that still gets fixes

**Must:** Record each host's distribution and end of support date, and move before it. At December 2026, Ubuntu 22.04 has standard support to May 2027, 24.04 to May 2029 and 26.04 to May 2031. Debian 12 has long term support to June 2028, and 13 has full support to August 2028. Ubuntu interim releases get nine months. RHEL 8, 9 and 10 each get ten years.

- Why: After that date, new holes stay open.
- Check: Compare `/etc/os-release` with the vendor's page. Fedora also puts the date in `SUPPORT_END` there.
- Source: UBREL, DEBREL, RHELLIFE, OSREL

### LNX-002 Install security updates automatically

**Must:** Use `unattended-upgrades` on Debian and Ubuntu, or `dnf5-automatic` with `apply_updates` on where dnf5 is used. If a host can't take automatic updates, give it a dated patch schedule.

- Why: Known holes are attacked soon after the fix is published.
- Check: The timer is active, and its log shows a recent successful run.
- Source: UBAUTO, DNFAUTO

### LNX-003 Restart what an update replaced

**Must:** After updates, restart the services still using old libraries, and reboot for a new kernel in an agreed window.

- Why: A running process keeps the old code until it restarts, so the fix isn't in effect.
- Check: `dnf5 needs-restarting` and `dnf5 needs-restarting --services` exit 0. On Debian and Ubuntu, `needrestart -r l` lists nothing and `/var/run/reboot-required` is absent.
- Source: DNFRESTART, NEEDRESTART

### LNX-004 Tie each repository to its own signing key

**Must:** Set `Signed-By` on every third-party apt source, and keep package signature checks on for every dnf repository. Compare the key's fingerprint with the vendor's page first.

- Why: Without `Signed-By`, a key added for one vendor can sign packages for any repository.
- Check: Search the source files for a missing `Signed-By`, `allow-insecure`, `trusted=yes`, `gpgcheck=0` and `pkg_gpgcheck=0`.
- Source: APTSECURE, APTSOURCES, DNFCONF

### LNX-005 Install software through the package manager

**Should:** Prefer the distribution's package, then the vendor's repository. Record anything installed by hand with its version, checksum and who updates it.

- Why: Hand-installed files get no updates and nobody remembers them.
- Check: `rpm -qf <path>` or `dpkg -S <path>` names a package, or the file is on the list.
- Source: PRACTICE

## Accounts and SSH

### LNX-006 Give each person their own account

**Must:** Set `PermitRootLogin no`, share no logins, and remove access when someone leaves. Automation gets its own account.

- Why: A shared login hides who did what and can't be revoked for one person.
- Check: `sshd -T` shows `permitrootlogin no`, and each key in `authorized_keys` has a known owner.
- Source: SSHDCONF, MOZSSH

### LNX-007 Allow SSH keys only

**Must:** Set both `PasswordAuthentication no` and `KbdInteractiveAuthentication no`, unless the second one carries a second factor after a key.

- Why: Passwords get guessed. Turning off only the first can still leave a password prompt through the second, which is on by default.
- Check: `ssh -o PubkeyAuthentication=no <host>` is refused without a prompt.
- Source: SSHDCONF, MOZSSH

### LNX-008 Read the SSH settings in effect

**Must:** Check the result with `sudo sshd -T` after a change, not the file you edited.

- Why: The first value found wins, and included files are read in name order. A cloud image's drop-in can silently override yours.
- Check: The output shows the values you meant. Add `-C user=<name>` when there are `Match` blocks.
- Source: SSHDCONF, TESTED

### LNX-009 Limit who can reach SSH

**Must:** Name the allowed groups with `AllowGroups`, and accept connections only from an admin network, a VPN or Cloudflare Access.

- Why: An open port 22 is exposed to every scanner and every future OpenSSH fault.
- Check: Connecting from an outside address fails, and so does an account outside the group.
- Source: SSHDCONF, PRACTICE

### LNX-010 Keep sudo rules narrow

**Must:** Give full paths and exact arguments, use `sudoedit` for editing files, and avoid wildcards in arguments. Don't rely on `!` to block commands.

- Why: A wildcard matches spaces and slashes, and an editor or pager can start a root shell.
- Check: `sudo -l -U <user>` lists only what the job needs, and `visudo -c` passes.
- Source: SUDOERS, VISUDO

## Changing a host safely

### LNX-011 Keep a second way in

**Must:** Before changing SSH, the firewall, routes or the boot setup, confirm that the console or another path works. Keep one session open and test with a new one.

- Why: A wrong rule cuts off the session needed to fix it.
- Check: A fresh login works before the old session closes.
- Source: PRACTICE

### LNX-012 Arm an automatic rollback for remote network changes

**Must:** Save the current rules, schedule their return with `systemd-run --on-active=5m`, then make the change. Cancel the timer once a new session works. For one firewalld rule, use `--timeout`.

- Why: The host repairs itself if you lose it.
- Check: `systemctl list-timers` shows the rollback before the change, and the saved file was tested.
- Source: SDRUN, FWCMD

### LNX-013 Test configuration before loading it

**Must:** Run the program's own check first: `sshd -t`, `nginx -t`, `visudo -cf`, `nft -c -f` or `systemd-analyze verify --recursive-errors=yes`. Then reload instead of restarting where the service can.

- Why: A bad file can stop the service, or stop it at the next boot.
- Check: The check exits 0. Without that option, `systemd-analyze verify` exits 0 even when it warns about an ignored key.
- Source: SDANALYZE, NFTMAN, VISUDO, TESTED

## Services

### LNX-014 Change packaged units with a drop-in

**Must:** Put changes in `/etc/systemd/system/<unit>.d/`, then run `systemctl daemon-reload`. Never edit files under `/usr/lib/systemd`.

- Why: The next package update overwrites them.
- Check: `systemctl cat <unit>` shows the packaged file and your drop-in.
- Source: SDUNIT

### LNX-015 Sandbox each service

**Should:** Start with `NoNewPrivileges`, `ProtectSystem=strict`, `ProtectHome`, `PrivateTmp` and an empty `CapabilityBoundingSet`. Use `StateDirectory` for the paths it writes, and `DynamicUser` if it needs no fixed account. Loosen one setting at a time, with a comment.

- Why: A hole in the service then reaches little else on the host.
- Check: Compare `systemd-analyze security <unit>` before and after, then exercise the service.
- Source: SDEXEC, SDANALYZE, TESTED

### LNX-016 Set a restart policy that gives up

**Must:** Set `Restart=on-failure`, a `RestartSec` of seconds, and `StartLimitIntervalSec` and `StartLimitBurst` in `[Unit]`. The interval must be longer than the burst takes to use up.

- Why: The default delay is 100 ms. With a longer delay, the default limit of five starts in ten seconds may never trip, and the service loops for ever.
- Check: Make the service fail in a test, and confirm that it ends in `failed` and raises an alert.
- Source: SDSERVICE, SDUNIT, TESTED

### LNX-017 Declare what a service really waits for

**Should:** Use `RequiresMountsFor` for data on another filesystem. Use `Wants` and `After` on `network-online.target` only for clients that can't retry. A server that listens on all addresses doesn't need it.

- Why: Missing order fails only at some boots, and too much order slows every boot.
- Check: Reboot a test host and look for early failures with `journalctl -b -u <unit>`.
- Source: SDUNIT, SDNET

### LNX-018 Schedule jobs with timers

**Should:** Pair a `.timer` with a `Type=oneshot` service. Set `Persistent=true` for jobs that must catch up, and `RandomizedDelaySec` when many hosts run the same job.

- Why: Output goes to the journal, a run can't overlap itself, and limits apply as for any service.
- Check: `systemctl list-timers` shows the next run, and `systemd-analyze calendar` agrees with the schedule.
- Source: SDTIMER, SDANALYZE

### LNX-019 Cap memory and processes

**Should:** Set `MemoryMax` and `TasksMax` from measured use, with `MemoryHigh` a little lower.

- Why: One leaking service otherwise takes the whole host down, SSH included.
- Check: `systemctl show <unit> -p MemoryPeak,MemoryMax,TasksMax`.
- Source: SDRESOURCE, CGROUP2

### LNX-020 Pass secrets to services as credentials

**Must:** Use `LoadCredential` or `LoadCredentialEncrypted`, or a root-only file the program reads. Don't use `Environment` or `EnvironmentFile`.

- Why: Unprivileged users can read a unit's `Environment`, and child processes inherit the variables from both.
- Check: `systemctl show <unit> -p Environment` and `systemctl cat <unit>` hold no secret.
- Source: SDEXEC

## Logs

### LNX-021 Keep the journal across reboots, with a limit

**Must:** Make journal storage persistent, and set `SystemMaxUse` and, where a retention period applies, `MaxRetentionSec`. Rotate any log file a service writes itself.

- Why: The cause of a crash is in the last boot's log. Unlimited logs fill the disk.
- Check: `journalctl --list-boots` shows earlier boots, and `journalctl --disk-usage` is under the limit.
- Source: JOURNALD, LOGROTATE

## SELinux and AppArmor

### LNX-022 Leave SELinux and AppArmor enforcing

**Must:** Never disable either to make something work. To diagnose, make one SELinux domain permissive with `semanage permissive -a <type>`, or one profile complain with `aa-complain`, and set an end date.

- Why: They contain a service after it is broken into. Turning them off drops that for the whole host.
- Check: `getenforce` says `Enforcing`, or `aa-status` lists the expected profiles in enforce mode. `semanage permissive -l` lists no leftover custom types.
- Source: SELMODES, APPARMOR

### LNX-023 Fix the label before writing policy

**Must:** Read the denial, then try in order: a file label with `semanage fcontext` and `restorecon`, a port label, a boolean, and only then a small policy module you have read. Don't use `chcon` for a lasting fix.

- Why: Most denials are a wrong label. `audit2allow` output can allow far more than the service needs, and a relabel undoes `chcon`.
- Check: `ausearch -m avc -ts recent` is clean after a full run, and `restorecon -nRv <path>` lists nothing.
- Source: SEMANAGEF, AUDIT2ALLOW, RESTORECON

## Host firewall

### LNX-024 Drop inbound traffic by default, on IPv4 and IPv6

**Must:** Accept only named ports, and cover both address families with the same rules. In nftables, use an `inet` table.

- Why: A service on an open IPv6 address is reachable however strict the IPv4 rules are.
- Check: Scan both addresses from another host.
- Source: NFTMAN, PRACTICE

### LNX-025 Let through the ICMPv6 that IPv6 needs

**Must:** Accept neighbour discovery, router advertisements where they are used, destination unreachable, packet too big, time exceeded and parameter problem.

- Why: Without them, IPv6 fails or large transfers hang.
- Check: The rules name these types, and a large download over IPv6 finishes.
- Source: RFC4890

### LNX-026 Use one firewall tool, and save its rules

**Must:** Choose firewalld, ufw or plain nftables for each host, not a mix. Make the saved rules match the running ones, and check which rules a container engine adds.

- Why: Two tools undo each other. A rule that isn't saved is gone after a reload.
- Check: Reload or reboot a test host, then compare `nft list ruleset`.
- Source: FWPERM, PRACTICE

### LNX-027 Listen only where needed

**Must:** Bind databases, metrics and admin pages to loopback or a private address, and turn off services nobody uses.

- Why: The firewall is then a second barrier and not the only one.
- Check: `sudo ss -tulpn` shows no unexpected listener on `0.0.0.0`, `[::]` or `*`.
- Source: SSMAN, PRACTICE

## Behind Cloudflare

### LNX-028 Close the web ports to everyone but Cloudflare

**Must:** With a Tunnel, bind the site to loopback and open no inbound web port. Without one, accept web ports only from Cloudflare's published ranges, both IPv4 and IPv6, and update them on a schedule that keeps the last good list if the fetch fails. Add origin authentication as CF-045 says.

- Why: Direct visitors skip the WAF. The ranges are shared by all Cloudflare customers, so they don't prove a request came through your zone.
- Check: Connect to the origin's IPv4 and IPv6 addresses from outside, and expect no answer.
- Source: CFIPS, CFTUNFW

### LNX-029 Run cloudflared as a managed service

**Must:** Install it from Cloudflare's package repository, run it as a systemd service, and allow outbound port 7844 on TCP and UDP. Include it in patching, and restart one replica at a time.

- Why: A package install doesn't update itself, and a restart drops open connections on that replica.
- Check: `systemctl is-enabled cloudflared` and `cloudflared --version` on each host, then restart one while requesting the site.
- Source: CFUPD, CFTUNFW, CFTUNRUN, CFPKG

### LNX-030 Keep the tunnel token in a file

**Must:** Use `--token-file`, which needs cloudflared 2025.4.0 or later, or a credentials file. Make it readable only by the account that runs the service. Rotate the token if it was ever in a unit file or shell history.

- Why: Anyone with the token can run a connector for the tunnel. Any local user can read a process's arguments.
- Check: `systemctl cat cloudflared` shows no token.
- Source: CFTUNRUN, CFTUNTOK, CFDSVC

### LNX-031 Restore visitor addresses from Cloudflare only

**Must:** In nginx, set `real_ip_header CF-Connecting-IP` with `set_real_ip_from` for each Cloudflare range, or only for the loopback address when `cloudflared` runs on the same host. Never trust `0.0.0.0/0`.

- Why: Otherwise logs and rate limits see only Cloudflare, or anyone can fake an address.
- Check: Log `$remote_addr` beside `$realip_remote_addr`. A direct request with a made-up header keeps its real address.
- Source: CFVISITOR, NGXREALIP

### LNX-032 Answer unknown hostnames with nothing

**Should:** Give nginx a default server with `ssl_reject_handshake on` for TLS and `return 444` for plain HTTP.

- Why: Otherwise a scan of the bare address shows your certificate and site, and links the origin to your domain.
- Check: `curl -vk https://<address>/` fails the handshake.
- Source: NGXSSL, NGXREQ

## Names, time and certificates

### LNX-033 Let one program own the resolver settings

**Must:** Find out what manages `/etc/resolv.conf` and change it there. With systemd-resolved, link the file to `/run/systemd/resolve/stub-resolv.conf`.

- Why: Hand edits are overwritten, and names then fail long after the change.
- Check: `ls -l /etc/resolv.conf` and `resolvectl status` agree, and the setting survives a reboot.
- Source: SDRESOLVED

### LNX-034 Keep the clock in sync

**Must:** Run one time service with several sources, and alert when it loses sync. For your own chrony setup, name at least three.

- Why: Wrong time breaks TLS, tokens and the order of log lines. With three or more sources, a wrong one can be spotted.
- Check: `chronyc tracking` shows `Leap status : Normal` and a small offset, or `timedatectl` says it is synchronised.
- Source: CHRONY, CHRONYC

### LNX-035 Renew certificates without a person

**Must:** Automate renewal, reload the service from a deploy hook, and alert on the expiry date that clients see.

- Why: A renewed file does nothing until the service loads it.
- Check: `certbot renew --dry-run` passes, and `openssl s_client` shows the new date after a renewal.
- Source: CERTBOT

### LNX-036 Follow the system's cryptography policy

**Should:** On Fedora and RHEL, change ciphers and protocols with `update-crypto-policies` and a subpolicy, not in each program. Don't switch to `LEGACY` to fix one old client.

- Why: One setting covers most programs and improves with updates. `LEGACY` weakens every service on the host.
- Check: `update-crypto-policies --show`, then search service configs for their own cipher lists.
- Source: CRYPTOPOL

## Storage and backups

### LNX-037 Mount by UUID, and decide what a missing disk does

**Must:** Use `UUID=` or `LABEL=` in `/etc/fstab`. Add `nofail` to disks the host can start without, and make the services that need them use `RequiresMountsFor`.

- Why: Device names change between boots. A missing data disk can stop the whole boot, or a service can write to the empty folder below.
- Check: `findmnt --verify` passes, and a test host boots with the data disk detached.
- Source: FSTAB, SDMOUNT, SDUNIT

### LNX-038 Restrict what data filesystems can do

**Should:** Mount upload, data and temporary filesystems with `nodev` and `nosuid`, and with `noexec` where nothing there needs to run.

- Why: A planted file is then harder to turn into root access.
- Check: `findmnt -o TARGET,OPTIONS`.
- Source: MOUNT, PRACTICE

### LNX-039 Watch space and inodes

**Must:** Alert on both before they run out, and on the rate of growth. Keep logs and data off the root filesystem on busy hosts.

- Why: A disk with free space can still refuse new files. A full root filesystem can stop logins and updates.
- Check: `df -h` and `df -i` match the monitoring, and a test alert arrives.
- Source: PRACTICE

### LNX-040 Back up data in a form that restores

**Must:** Dump a database or use a consistent snapshot, never a plain copy of live files. Keep owners, ACLs and extended attributes, and list what a rebuild needs beyond code. OBS-036 to OBS-039 cover targets, restore tests and copies.

- Why: A copy of a running database may not start. Files restored without their labels are denied by SELinux.
- Check: Restore onto a clean host, start the service and compare the data.
- Source: PGFILE, RSYNC

## Kernel settings and diagnosis

### LNX-041 Give every sysctl change a reason and a measurement

**Must:** Put it in a named file under `/etc/sysctl.d/`, with a comment that says which problem it solves, the old value, and the number before and after. Remove it if the number doesn't move.

- Why: Copied tuning lists go stale and hide the real limit. Raising `somaxconn` does nothing if the program asks for a short queue, for example.
- Check: `sysctl <key>` matches the file after a reboot, and each line has its comment.
- Source: SYSCTLD, IPSYSCTL

### LNX-042 Measure before changing anything

**Must:** Write down the symptom, when it began and what changed. For CPU, memory, disk and network, check use, saturation and errors with read-only commands. Then change one thing, and measure again.

- Why: A restart or a guess destroys the evidence, and two changes at once prove nothing.
- Check: The notes hold a number before and after each change.
- Source: USELINUX, PSI

### LNX-043 Put limits on tracing and packet capture

**Must:** Give `perf`, `bpftrace`, `strace` and `tcpdump` a filter, a time limit and a size limit. Treat the output as private data and delete it when done.

- Why: Tracing can slow a busy host, a capture can fill its disk, and both can record secrets.
- Check: The command has a duration or a count, and no capture is left on the host.
- Source: PERFSEC, PRACTICE

## Sources

All checked 2026-12-26. Entries marked "man page" were read from the packages on Fedora 45.

| Key | Title | Location |
| --- | --- | --- |
| PRACTICE | Author's own project practice, restated in general terms | No public source |
| TESTED | Local runs on Fedora 45 with systemd 262, OpenSSH and nftables 1.1.6, without changing the host | No public source |
| UBREL | Ubuntu: release cycle | https://ubuntu.com/about/release-cycle |
| DEBREL | Debian: releases | https://www.debian.org/releases/ |
| RHELLIFE | Red Hat Enterprise Linux life cycle | https://access.redhat.com/support/policy/updates/errata |
| OSREL | systemd: os-release | https://www.freedesktop.org/software/systemd/man/latest/os-release.html |
| UBAUTO | Ubuntu Server: automatic updates | https://ubuntu.com/server/docs/how-to/software/automatic-updates/ |
| DNFAUTO | DNF5: automatic plugin | https://dnf5.readthedocs.io/en/latest/dnf5_plugins/automatic.8.html |
| DNFRESTART | DNF5: needs-restarting plugin | https://dnf5.readthedocs.io/en/latest/dnf5_plugins/needs_restarting.8.html |
| DNFCONF | DNF5: configuration | https://dnf5.readthedocs.io/en/latest/dnf5.conf.5.html |
| NEEDRESTART | Debian: needrestart | https://manpages.debian.org/trixie/needrestart/needrestart.1.en.html |
| APTSECURE | Debian: apt-secure | https://manpages.debian.org/trixie/apt/apt-secure.8.en.html |
| APTSOURCES | Debian: sources.list | https://manpages.debian.org/trixie/apt/sources.list.5.en.html |
| SSHDCONF | OpenBSD: sshd_config | https://man.openbsd.org/sshd_config |
| MOZSSH | Mozilla: OpenSSH guidelines | https://infosec.mozilla.org/guidelines/openssh |
| SUDOERS | Sudo: sudoers manual | https://www.sudo.ws/docs/man/sudoers.man/ |
| VISUDO | Sudo: visudo manual | https://www.sudo.ws/docs/man/visudo.man/ |
| SDRUN | systemd: systemd-run | https://www.freedesktop.org/software/systemd/man/latest/systemd-run.html |
| SDANALYZE | systemd: systemd-analyze | https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html |
| SDUNIT | systemd: unit configuration | https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html |
| SDSERVICE | systemd: service configuration | https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html |
| SDEXEC | systemd: execution environment | https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html |
| SDTIMER | systemd: timer configuration | https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html |
| SDRESOURCE | systemd: resource control | https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html |
| SDMOUNT | systemd: mount configuration | https://www.freedesktop.org/software/systemd/man/latest/systemd.mount.html |
| SDNET | systemd: running services after the network is up | https://systemd.io/NETWORK_ONLINE/ |
| SDRESOLVED | systemd: systemd-resolved | https://www.freedesktop.org/software/systemd/man/latest/systemd-resolved.service.html |
| JOURNALD | systemd: journald.conf | https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html |
| SYSCTLD | systemd: sysctl.d | https://www.freedesktop.org/software/systemd/man/latest/sysctl.d.html |
| CGROUP2 | Linux kernel: control group v2 | https://docs.kernel.org/admin-guide/cgroup-v2.html |
| LOGROTATE | logrotate manual | https://man7.org/linux/man-pages/man8/logrotate.8.html |
| SELMODES | SELinux Notebook: permissive and enforcing modes | https://github.com/SELinuxProject/selinux-notebook/blob/main/src/modes.md |
| SEMANAGEF | semanage-fcontext(8) | Man page |
| RESTORECON | restorecon(8) | Man page |
| AUDIT2ALLOW | audit2allow(1) | Man page |
| CRYPTOPOL | crypto-policies(7) | Man page |
| CHRONYC | chronyc(1) | Man page |
| APPARMOR | Ubuntu Server: AppArmor | https://ubuntu.com/server/docs/how-to/security/apparmor/ |
| NFTMAN | nftables manual | https://www.netfilter.org/projects/nftables/manpage.html |
| FWCMD | firewalld: firewall-cmd | https://firewalld.org/documentation/man-pages/firewall-cmd.html |
| FWPERM | firewalld: runtime versus permanent | https://firewalld.org/documentation/configuration/runtime-versus-permanent.html |
| RFC4890 | RFC 4890: filtering ICMPv6 in firewalls | https://www.rfc-editor.org/rfc/rfc4890.txt |
| SSMAN | ss manual | https://man7.org/linux/man-pages/man8/ss.8.html |
| CFIPS | Cloudflare: IP addresses | https://developers.cloudflare.com/fundamentals/concepts/cloudflare-ip-addresses/ |
| CFTUNFW | Cloudflare: Tunnel with firewall | https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-with-firewall/ |
| CFTUNRUN | Cloudflare Tunnel: run parameters | https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/run-parameters/ |
| CFTUNTOK | Cloudflare Tunnel: tunnel tokens | https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/remote-tunnel-permissions/ |
| CFUPD | Cloudflare Tunnel: update cloudflared | https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/update-cloudflared/ |
| CFPKG | Cloudflare: package repository | https://pkg.cloudflare.com/index.html |
| CFDSVC | cloudflared source: Linux service install | https://github.com/cloudflare/cloudflared/blob/master/cmd/cloudflared/linux_service.go |
| CFVISITOR | Cloudflare: restoring original visitor IPs | https://developers.cloudflare.com/support/troubleshooting/restoring-visitor-ips/restoring-original-visitor-ips/ |
| NGXREALIP | nginx: real IP module | https://nginx.org/en/docs/http/ngx_http_realip_module.html |
| NGXSSL | nginx: SSL module | https://nginx.org/en/docs/http/ngx_http_ssl_module.html |
| NGXREQ | nginx: how requests are processed | https://nginx.org/en/docs/http/request_processing.html |
| CHRONY | chrony: frequently asked questions | https://chrony-project.org/faq.html |
| CERTBOT | Certbot: user guide | https://eff-certbot.readthedocs.io/en/stable/using.html |
| FSTAB | fstab manual | https://man7.org/linux/man-pages/man5/fstab.5.html |
| MOUNT | mount manual | https://man7.org/linux/man-pages/man8/mount.8.html |
| PGFILE | PostgreSQL: file system level backup | https://www.postgresql.org/docs/current/backup-file.html |
| RSYNC | rsync manual | https://download.samba.org/pub/rsync/rsync.1 |
| IPSYSCTL | Linux kernel: IP sysctl | https://docs.kernel.org/networking/ip-sysctl.html |
| USELINUX | Brendan Gregg: USE method for Linux | https://www.brendangregg.com/USEmethod/use-linux.html |
| PSI | Linux kernel: pressure stall information | https://docs.kernel.org/accounting/psi.html |
| PERFSEC | Linux kernel: perf events and security | https://docs.kernel.org/admin-guide/perf-security.html |
