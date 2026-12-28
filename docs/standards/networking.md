# Networking

Addressing, routing, tunnels, DNS and the devices and services that join networks together. Rules for a single host's firewall, resolver and SSH are in `linux.md`.

**Load when:** a task touches IP addressing, firewalls between networks, BGP, GRE, IPsec or WireGuard tunnels, Magic Transit, Cloudflare WAN, DNS zones, load balancing, remote access or network devices.

## Addressing and records

### NET-001 Plan addresses so they never overlap

**Must:** Give every site, cloud network, VPN pool and container range its own block, recorded in one register before use. Check a new block against the register and against any network it will connect to.

- Why: Two networks with the same addresses can't route to each other without translation, and renumbering later is slow.
- Check: A script using a CIDR library finds no overlap across the register, and each live range is in it.
- Source: RFC9099, PRACTICE

### NET-002 Use the standard sizes for IPv6 and links

**Must:** Use a random global ID for private IPv6 (`fd00::/8`). **Should:** Use a /64 for each IPv6 LAN, /127 for IPv6 router links and /31 for IPv4 router links.

- Why: Made-up private prefixes such as `fd00::/48` collide when networks merge. A longer prefix on a link avoids forwarding loops and neighbour-cache attacks.
- Check: The register shows these sizes, and the private prefix came from a generator.
- Source: RFC4193, RFC6164, RFC3021

### NET-003 Give IPv6 the same policy as IPv4

**Must:** For every filter, route policy, monitor and test, cover both address families, or block the one you don't use and record that.

- Why: IPv6 is often on without anyone planning it, and it then goes around the IPv4 rules.
- Check: Compare the two rule sets, and run each reachability test over both.
- Source: RFC9099, SP80041

### NET-004 Keep the intended network in one source of truth

**Must:** Name one place (NetBox or files in Git) that holds the intended addresses, links, peers and tunnels. Change it first, then the device. Never overwrite it automatically with what the device has.

- Why: If live state feeds the record, a mistake on a device becomes the plan.
- Check: A comparison of the record with live state gives a short list of differences, each with an owner.
- Source: NETBOX, CISACOMM

## Segmentation and filtering

### NET-005 Separate networks by trust and deny between them

**Must:** Put users, servers, management, guests and partners in separate zones. Deny traffic between zones by default, allow named flows and log what is denied. An internal address or a VPN alone never counts as sign-in.

- Why: One compromised machine shouldn't reach everything else, and being on the network proves nothing about who is asking.
- Check: The last rule between each pair of zones denies and logs, and a test from the wrong zone fails.
- Source: SP80041, SP800207, CISACOMM

### NET-006 Filter what leaves

**Must:** At each edge, drop outbound packets whose source address isn't yours. Restrict server zones to the destinations they need. Use strict reverse-path checks only where replies take the same path.

- Why: This stops spoofed traffic and makes data theft harder. Strict checks drop valid packets where replies take another path.
- Check: The edge filter lists your own prefixes, and its drop counter is watched.
- Source: MANRS, RFC2827, RFC3704, RFC8704, SP80041

### NET-007 Give every firewall rule an owner and a reason

**Must:** Record the owner, purpose and ticket for each rule, and an end date for temporary ones. Review the set on a schedule and remove rules nobody claims.

- Why: Rules only pile up when no one knows whether they are still needed.
- Check: No rule lacks a comment, and no end date has passed.
- Source: SP80041, PRACTICE

### NET-008 Keep both directions on the same stateful firewall

**Must:** Draw the path each way before adding a second link, tunnel or firewall. If the two directions can differ, share state between the firewalls or use stateless filters there.

- Why: A stateful firewall that sees only half a connection drops it, often only after a failover.
- Check: A trace or flow record from each end shows the expected path, in normal running and after failover.
- Source: SP80041, PRACTICE

## Routing and BGP

### NET-009 Set import and export policy on every external session

**Must:** Attach an explicit policy in each direction for each address family, ending in deny. Don't rely on the platform's default.

- Why: Some platforms announce everything when no policy is set, which leaks routes.
- Check: Each external neighbour has both policies, and a session without them passes no routes.
- Source: RFC8212

### NET-010 Filter by prefix in both directions

**Must:** Announce only your own listed prefixes. Reject your own prefixes, private and reserved ranges, and anything longer than /24 (IPv4) or /48 (IPv6) from the internet. Agree any exception with the peer. AS-path filters alone aren't enough.

- Why: A missing prefix filter is a common cause of route leaks.
- Check: The routes advertised to each neighbour match the list exactly.
- Source: RFC7454, MANRS

### NET-011 Limit how many prefixes a peer can send

**Must:** Set a maximum per session and address family, a little above the normal count, with a warning before it. Decide whether the session recovers by itself.

- Why: A leak from a peer can fill the routing table or pull traffic to the wrong place.
- Check: The configuration shows each limit, and the current count is below the warning level.
- Source: RFC7454

### NET-012 Publish exact route origin authorisations

**Must:** Create a ROA for each prefix and origin AS you really announce, and avoid `maxLength`. Create ROAs for a DDoS provider's AS well before you need them.

- Why: A loose ROA lets someone else announce a smaller piece of your range and still look valid. New ROAs take time to spread, which is too slow during an attack.
- Check: A validator returns `valid` for every announcement, and no ROA covers a length you never announce, apart from those kept for DDoS protection.
- Source: RFC9319, CFRPKI

### NET-013 Keep registry records and contacts current

**Must:** Keep IRR route objects, and the contacts in your regional registry and PeeringDB, in step with what you announce. Remove old objects.

- Why: Providers build filters from these records. A wrong one gets your route dropped, and a stale contact slows every incident.
- Check: Compare the announced prefixes with the IRR objects, and send the contact address a test message each year.
- Source: MANRS, CFIRR

### NET-014 Drop routes that fail origin validation

**Should:** If you take routes from more than one network, validate origins and reject `invalid`. Accept `not found`. Watch the logs before turning rejection on.

- Why: Lowering the preference of an invalid route doesn't help, because a more specific route still wins.
- Check: The routing table holds no invalid routes, and the validators have a second instance.
- Source: RFC7115, MANRS

### NET-015 Protect the BGP session itself

**Must:** Accept TCP port 179 only from configured peers. **Should:** Use TTL security on directly connected peers, and TCP-AO where both sides support it, or MD5 where the provider needs it.

- Why: Someone who can reach the session can reset it or load the router.
- Check: The control-plane filter names the peers, and the neighbour details show TTL security.
- Source: RFC7454, RFC5082, RFC5925

### NET-016 Bring up the new path before withdrawing the old one

**Must:** Announce the same prefix length from the new place, wait for it to spread and for traffic to move, then withdraw the old route. Confirm both steps from outside your network.

- Why: Withdrawing first, or swapping a /24 for a larger block, leaves a gap where packets are lost.
- Check: A public looking glass shows the new origin, and traffic on the old path is near zero before the withdrawal.
- Source: CFWITHDRAW, CFDYNADV

### NET-017 Drain a session before maintenance

**Should:** Tag routes with the graceful shutdown community (65535:0) and lower their local preference to 0. Wait for traffic to move, then close the session.

- Why: Peers choose another path while the old one still works.
- Check: Traffic on the link falls to near zero before the session closes.
- Source: RFC8326

### NET-018 Watch your routes from outside

**Must:** Alert when one of your prefixes disappears, appears from another AS, or appears as a smaller piece.

- Why: Your own routers can't see a hijack or a leak elsewhere.
- Check: The alert covers every announced prefix, and a planned change triggered it.
- Source: CFLEAK, PRACTICE

## Tunnels

### NET-019 Encrypt tunnels with current settings

**Must:** Encrypt any tunnel that crosses a network you don't control, with WireGuard or IPsec. For IPsec, use IKEv2, AES-GCM, SHA-2 and Diffie-Hellman group 14 or higher, with 19 or 20 preferred. Turn off IKEv1, DES, 3DES, MD5 and groups 1, 2, 5 and 22 to 24. Use a different long random key or a certificate for each tunnel.

- Why: GRE neither encrypts packets nor proves who sent them. IKEv1 is retired, and the old algorithms are weak. A tunnel that offers them can be talked down to them.
- Check: The negotiated proposal on both ends matches the list, not only the configured one.
- Source: CFMTTUN, RFC8221, RFC8247, RFC9395, CISACOMM

### NET-020 Work out the tunnel MTU

**Must:** Subtract the overhead of every layer from the smallest link on the path, set the result on both ends and write down the sum. GRE over IPv4 on a 1500-byte path gives 1476. Keep IPv6 links at 1280 or more.

- Why: A wrong MTU lets small packets through and hangs large ones, so pings and sign-ins look fine.
- Check: A don't-fragment ping passes at the calculated size and fails one byte above it, in each direction.
- Source: CFMTU, RFC4459, RFC8900

### NET-021 Clamp MSS where it takes effect

**Must:** Clamp TCP MSS to the tunnel MTU less 40 bytes for IPv4 or 60 for IPv6. With Magic Transit and direct return, clamp on the interface where replies leave. Lower the MTU of any tunnel inside the tunnel, because clamping only helps TCP.

- Why: A clamp limits packets coming the other way, so one on the wrong interface does nothing.
- Check: The handshake, captured at the far end, shows the lower value.
- Source: CFMTU

### NET-022 Let the "packet too big" messages through

**Must:** Allow ICMPv4 "fragmentation needed" and ICMPv6 "packet too big" across every firewall and router on the path. Rate limit them if needed, but don't block ICMP as a whole.

- Why: Path MTU discovery depends on them, and IPv6 routers never fragment.
- Check: The firewall rules name both, and a large transfer finishes over the path.
- Source: RFC4890, RFC8900

### NET-023 Route tunnel endpoints outside the tunnel

**Must:** Pin a route to each remote tunnel endpoint through the physical link before sending a default route into the tunnel.

- Why: Otherwise the tunnel tries to carry itself, then flaps or stops.
- Check: The route to the endpoint uses the physical link while the tunnel is up.
- Source: CFMTEGRESS

### NET-024 Give WireGuard peers only their own addresses

**Must:** Set `AllowedIPs` for each peer to the exact addresses behind it, with no overlap, and give each device its own key. Use `PersistentKeepalive = 25` only for a peer behind NAT that must receive traffic.

- Why: `AllowedIPs` is both the routing table and the access list, so a wide range lets one peer pose as another.
- Check: `wg show` lists no shared key or overlapping range, and shows a recent handshake.
- Source: WGHOME, WGQUICK

### NET-025 Test the path that real traffic uses

**Must:** Run health checks through the tunnel in both directions when replies also use it. Alert on loss as well as on tunnel state.

- Why: A tunnel can be up and carry nothing, or work in one direction only.
- Check: Blocking the return path in a test marks the tunnel as down.
- Source: CFMTHC, CFMTALERT, CFMTEGRESS

## Resilience and load balancing

### NET-026 Prove failover on a schedule

**Must:** Fail each redundant link, tunnel, provider and load balancer pool at least once a year and after any design change. Record the time to recover. Check that what remains can carry the full load, and that the pair doesn't share a device, power feed, duct or provider.

- Why: A backup path nobody has used is often misconfigured or too small, and two circuits in one duct fail together.
- Check: The last test has a date, a measured recovery time and peak traffic below the remaining capacity.
- Source: PRACTICE

### NET-027 Health-check the service, not only the port

**Must:** Have the load balancer request a path that proves the endpoint can serve, and check the status or body. Require several failures before removal. Decide what happens when every endpoint is unhealthy.

- Why: An open port says little about the application behind it, and a check that is too sensitive removes healthy servers.
- Check: Stopping the application, but not the server, moves traffic away. The fallback pool has been tested.
- Source: CFLBMON, CFLBHEALTH

### NET-028 Order the idle timeouts along the path

**Must:** Write down the idle and response timeouts of each hop. Make each server keep idle connections longer than the proxy in front of it. Send keepalives more often than the shortest firewall or NAT timeout.

- Why: If the server closes first, the proxy reuses a dead connection and people see random 5xx errors.
- Check: The table of timeouts is in order, and a connection idle for longer than normal still works.
- Source: CFLIMITS, RFC5382, RFC4787

## DNS

### NET-029 Lower the TTL before a change

**Must:** Export the zone, lower the TTL at least one old TTL before the change, make the change, then raise it again. Keep the old target running until the old TTL has passed. Allow for the negative-cache time when adding a name.

- Why: Resolvers keep the old answer for as long as you told them to.
- Check: Each authoritative server shows the lower TTL before the change starts.
- Source: RFC9199, RFC2308, SP80081

### NET-030 Change a delegation in the right order

**Must:** Load the full zone on the new servers and compare answers first. Then change the name servers at the registrar, and keep the old ones answering until the parent's TTL has passed. Remove delegations nobody uses.

- Why: Resolvers use both sets for a day or more. A missing record or an abandoned delegation breaks names or lets someone else claim them.
- Check: Old and new servers return the same records, and the parent and the zone list the same name servers.
- Source: SP80081, RFC9199, PRACTICE

### NET-031 Sign public zones, and plan for DNSSEC in every move

**Should:** Sign public zones with DNSSEC. **Must:** Before changing DNS provider, either remove the DS record at the registrar and wait out its TTL, or use a multi-signer move. Never delete keys while a DS record points at them.

- Why: A DS record with no matching key makes the whole domain fail for validating resolvers.
- Check: A validating resolver returns the authenticated flag, and the DS record matches a live key.
- Source: RFC9364, RFC6781, CFDNSSEC, CFMULTISIGN

### NET-032 Say which authorities may issue certificates

**Must:** Publish CAA records for every authority in use, including the ones your CDN uses, and set `issuewild` if wildcards need a different answer. Watch Certificate Transparency logs for the rest.

- Why: Other authorities must then refuse. A forgotten one stops your own renewals.
- Check: The CAA records match the issuers of the live certificates.
- Source: RFC8659, CFCAA

### NET-033 Allow DNS over both UDP and TCP

**Must:** Open port 53 for both on the path to and from resolvers and authoritative servers.

- Why: Large and signed answers move to TCP. With it blocked, only some names fail.
- Check: The same query works with `dig +notcp` and `dig +tcp`.
- Source: RFC9210

### NET-034 Keep internal and public answers apart on purpose

**Must:** Use names under a domain you own for internal services. List each name that answers differently inside and outside, and keep private addresses out of the public zone.

- Why: Borrowed names clash with real ones, and an undocumented split makes faults depend on where you test.
- Check: Querying a public resolver for internal names returns nothing, and the list matches both views.
- Source: SP80081, PRACTICE

## The edge

### NET-035 Track every edge certificate and automate renewal

**Must:** List each certificate on a load balancer, VPN, proxy and device with its issuer, expiry and renewal method. Prefer TLS 1.3. Replace any renewal that needs a person.

- Why: New public certificates last at most 200 days, falling to 100 on 15 March 2027 and 47 on 15 March 2029.
- Check: An outside probe reports the days left for each name, and none relies on a calendar reminder.
- Source: CABBR, RFC9325, CISACOMM

### NET-036 Prepare for a DDoS attack before it comes

**Must:** Write down normal traffic levels, what is protected and by whom, who may turn protection on, the provider's contacts and the steps. Practise them. For on-demand protection, have the prefixes, ROAs and tunnels ready and tested.

- Why: Setting up routes and authorisations takes hours or days, and an attack doesn't wait.
- Check: The last exercise has a date, and an on-demand prefix was advertised and withdrawn in it.
- Source: CFDDOS, CFMTOD, RFC9319, SP800189

### NET-037 Remove clues to the origin's address

**Must:** After moving a service behind a proxy, change the origin's address. Look for the old and new ones in DNS-only records, SPF, mail headers and certificates. Send mail from another host.

- Why: Attackers use old DNS history to go around the proxy.
- Check: No public record for the domain contains the origin address.
- Source: CFORIGIN

## Access and management

### NET-038 Give remote access without opening a port

**Must:** Publish private services through an outbound tunnel or identity-aware proxy, one application at a time, with sign-in and logging. If a VPN gateway has to face the internet, expose only its own ports, patch it first and turn off unused features.

- Why: Gateways and remote desktop ports are among the first things attackers try. A full-network VPN gives a stolen account everything.
- Check: An approved outside scan shows no admin, SSH or remote desktop port.
- Source: BOD2302, CFINFRA, CISACOMM

### NET-039 Keep management off the internet and off the data path

**Must:** Reach device management only from a dedicated network or an access proxy that is separate from the device. Block management connections from one device to another. Keep an out-of-band way in, and test it.

- Why: An exposed admin page is a common way in, and you need another path when your own change cuts the network.
- Check: The management address doesn't answer from a user network or the internet, and the out-of-band login worked this quarter.
- Source: BOD2302, CISACOMM

### NET-040 Use only encrypted, named management access

**Must:** Use SSH, HTTPS and SNMPv3 with authentication and encryption. Turn off Telnet, HTTP, TFTP, SNMP v1 and v2c, and unused services. Sign in through a central service with MFA, and keep one local emergency account whose use raises an alert.

- Why: Older protocols send passwords in the clear, and a shared login hides who made a change.
- Check: The device configuration has none of the old services, and the login log shows people's names.
- Source: CISACOMM

## Change and automation

### NET-041 Write the checks before the change

**Must:** Record the state before (neighbours, route counts, tunnel state, errors, a test for each key service), the expected state after, and the result that triggers a rollback. Run the same checks afterwards and compare.

- Why: Without a before picture, you can't tell a new fault from an old one.
- Check: The change record holds both outputs and the comparison.
- Source: PRACTICE

### NET-042 Let the device undo a change by itself

**Must:** Use the platform's timed rollback, such as `commit confirmed` on Junos, for any change that could cut your own access. Confirm only from a new session after the checks pass. Where the platform has none, schedule a tested restore first.

- Why: The device recovers even when you can't reach it.
- Check: The change record shows the timer, and the procedure has been tried in a lab.
- Source: JUNOSCC

### NET-043 Generate configuration and read the difference

**Must:** Build device configuration from the source of truth with reviewed code. Render it offline, check it, show the difference and get approval before applying it. Use `replaced` or `overridden` states in Ansible only after reading what they would remove.

- Why: Hand edits drift, and a state that replaces configuration can delete the peer you connect through.
- Check: The approved difference is the one applied, and a second run changes nothing.
- Source: ANSNETRES, CISACOMM

### NET-044 Back up configuration and alert on drift

**Must:** Save each device's configuration daily and after every change, encrypted and away from the device. Compare it with the intended one, and alert on differences nobody planned. Remove secrets before sharing a copy.

- Why: You need it to rebuild a failed device, and an unexplained difference may be an intruder.
- Check: A restore to a spare or virtual device has been tried, and a test edit raised an alert.
- Source: CISACOMM, ANSNETBP

## Seeing and fixing

### NET-045 Collect flow data as well as counters

**Must:** Collect interface use, errors, drops, tunnel and neighbour state, and flow records at each edge. Record the sampling rate, send the records over an encrypted path and limit how long you keep them.

- Why: Counters show that a link is full, and flow records show who filled it. Flow records also reveal who talks to whom.
- Check: You can name the top talkers for yesterday's peak, scaled by the sampling rate.
- Source: CFFLOWRATE, CFFLOWENC, CISACOMM

### NET-046 Get approval before capturing packets

**Must:** Agree the purpose, filter, length and end time with the network's owner. Capture headers only unless the payload is needed. Store the file encrypted, share a trimmed copy, and delete it on the agreed date.

- Why: A capture can hold passwords, cookies and private messages of people who aren't part of the fault.
- Check: The record names the approver and the deletion date, and the shared file has a short snapshot length.
- Source: SP80086, TCPDUMP, CFPCAP

### NET-047 Troubleshoot in layers, from both ends

**Must:** State the source, destination, port, time and what changed. Then check in order: link, address, route each way, MTU, firewall, DNS, TLS, application. Change one thing at a time, and undo what didn't help.

- Why: Skipping ahead to a guess hides the cause and adds new faults.
- Check: The notes show the first layer that failed, with evidence from both ends.
- Source: PRACTICE

## Sources

All checked 2026-12-26.

| Key | Title | Location |
| --- | --- | --- |
| RFC9099 | RFC 9099: operational security for IPv6 networks | https://www.rfc-editor.org/rfc/rfc9099 |
| PRACTICE | Author's own project practice, restated in general terms | No public source |
| RFC4193 | RFC 4193: unique local IPv6 addresses | https://www.rfc-editor.org/rfc/rfc4193 |
| RFC6164 | RFC 6164: 127-bit IPv6 prefixes on router links | https://www.rfc-editor.org/rfc/rfc6164 |
| RFC3021 | RFC 3021: 31-bit prefixes on IPv4 point-to-point links | https://www.rfc-editor.org/rfc/rfc3021 |
| SP80041 | NIST SP 800-41 Rev. 1: firewalls and firewall policy | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf |
| NETBOX | NetBox: introduction | https://netboxlabs.com/docs/netbox/introduction/ |
| CISACOMM | CISA and partners: hardening guidance for communications infrastructure | https://www.cisa.gov/resources-tools/resources/enhanced-visibility-and-hardening-guidance-communications-infrastructure |
| SP800207 | NIST SP 800-207: zero trust architecture | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf |
| MANRS | MANRS: actions for network operators | https://manrs.org/netops/actions/ |
| RFC2827 | RFC 2827: network ingress filtering | https://www.rfc-editor.org/rfc/rfc2827 |
| RFC3704 | RFC 3704: ingress filtering for multihomed networks | https://www.rfc-editor.org/rfc/rfc3704 |
| RFC8704 | RFC 8704: enhanced feasible-path reverse path forwarding | https://www.rfc-editor.org/rfc/rfc8704 |
| CFMTEGRESS | Cloudflare Magic Transit: egress traffic | https://developers.cloudflare.com/magic-transit/reference/egress/ |
| RFC8212 | RFC 8212: default EBGP route propagation without policies | https://www.rfc-editor.org/rfc/rfc8212 |
| RFC7454 | RFC 7454: BGP operations and security | https://www.rfc-editor.org/rfc/rfc7454 |
| RFC9319 | RFC 9319: use of maxLength in the RPKI | https://www.rfc-editor.org/rfc/rfc9319 |
| CFRPKI | Cloudflare BYOIP: route filtering and RPKI | https://developers.cloudflare.com/byoip/concepts/route-filtering-rpki/ |
| CFIRR | Cloudflare BYOIP: IRR best practices | https://developers.cloudflare.com/byoip/concepts/irr-entries/best-practices/ |
| RFC7115 | RFC 7115: origin validation operation | https://www.rfc-editor.org/rfc/rfc7115 |
| RFC5082 | RFC 5082: TTL security mechanism | https://www.rfc-editor.org/rfc/rfc5082 |
| RFC5925 | RFC 5925: TCP authentication option | https://www.rfc-editor.org/rfc/rfc5925 |
| CFWITHDRAW | Cloudflare Magic Transit: safely withdraw a BYOIP prefix | https://developers.cloudflare.com/magic-transit/how-to/safely-withdraw-byoip-prefix/ |
| CFDYNADV | Cloudflare BYOIP: dynamic advertisement best practices | https://developers.cloudflare.com/byoip/concepts/dynamic-advertisement/best-practices/ |
| RFC8326 | RFC 8326: graceful BGP session shutdown | https://www.rfc-editor.org/rfc/rfc8326 |
| CFLEAK | Cloudflare BYOIP: route leak detection | https://developers.cloudflare.com/byoip/route-leak-detection/ |
| CFMTTUN | Cloudflare Magic Transit: GRE and IPsec tunnels | https://developers.cloudflare.com/magic-transit/reference/gre-ipsec-tunnels/ |
| RFC8221 | RFC 8221: algorithms for ESP and AH | https://www.rfc-editor.org/rfc/rfc8221 |
| RFC8247 | RFC 8247: algorithms for IKEv2 | https://www.rfc-editor.org/rfc/rfc8247 |
| RFC9395 | RFC 9395: deprecation of IKEv1 | https://www.rfc-editor.org/rfc/rfc9395 |
| CFMTU | Cloudflare Magic Transit: MTU and MSS | https://developers.cloudflare.com/magic-transit/reference/mtu-mss/ |
| RFC4459 | RFC 4459: MTU and fragmentation issues with tunnelling | https://www.rfc-editor.org/rfc/rfc4459 |
| RFC8900 | RFC 8900: IP fragmentation considered fragile | https://www.rfc-editor.org/rfc/rfc8900 |
| RFC4890 | RFC 4890: filtering ICMPv6 in firewalls | https://www.rfc-editor.org/rfc/rfc4890.txt |
| WGHOME | WireGuard: conceptual overview | https://www.wireguard.com/ |
| WGQUICK | WireGuard: quick start | https://www.wireguard.com/quickstart/ |
| CFMTHC | Cloudflare Magic Transit: tunnel health checks | https://developers.cloudflare.com/magic-transit/reference/tunnel-health-checks/ |
| CFMTALERT | Cloudflare Magic Transit: tunnel health alerts | https://developers.cloudflare.com/magic-transit/network-health/configure-tunnel-health-alerts/ |
| CFLBMON | Cloudflare Load Balancing: monitors | https://developers.cloudflare.com/load-balancing/monitors/ |
| CFLBHEALTH | Cloudflare Load Balancing: how pools become unhealthy | https://developers.cloudflare.com/load-balancing/understand-basics/health-details/ |
| CFLIMITS | Cloudflare: connection limits | https://developers.cloudflare.com/fundamentals/reference/connection-limits/ |
| RFC5382 | RFC 5382: NAT behaviour for TCP | https://www.rfc-editor.org/rfc/rfc5382 |
| RFC4787 | RFC 4787: NAT behaviour for UDP | https://www.rfc-editor.org/rfc/rfc4787 |
| RFC9199 | RFC 9199: considerations for large authoritative DNS operators | https://www.rfc-editor.org/rfc/rfc9199 |
| RFC2308 | RFC 2308: negative caching of DNS queries | https://www.rfc-editor.org/rfc/rfc2308 |
| SP80081 | NIST SP 800-81 Rev. 3: secure DNS deployment | https://csrc.nist.gov/pubs/sp/800/81/r3/final |
| RFC9364 | RFC 9364: DNS security extensions | https://www.rfc-editor.org/rfc/rfc9364 |
| RFC6781 | RFC 6781: DNSSEC operational practices | https://www.rfc-editor.org/rfc/rfc6781 |
| CFDNSSEC | Cloudflare DNS: DNSSEC | https://developers.cloudflare.com/dns/dnssec/ |
| CFMULTISIGN | Cloudflare DNS: migrate a zone with DNSSEC enabled | https://developers.cloudflare.com/dns/dnssec/dnssec-active-migration/ |
| RFC8659 | RFC 8659: DNS CAA records | https://www.rfc-editor.org/rfc/rfc8659 |
| CFCAA | Cloudflare SSL: CAA records | https://developers.cloudflare.com/ssl/edge-certificates/caa-records/ |
| RFC9210 | RFC 9210: DNS over TCP operational requirements | https://www.rfc-editor.org/rfc/rfc9210 |
| CABBR | CA/Browser Forum: TLS baseline requirements | https://cabforum.org/working-groups/server/baseline-requirements/requirements/ |
| RFC9325 | RFC 9325: recommendations for secure use of TLS | https://www.rfc-editor.org/rfc/rfc9325 |
| CFDDOS | Cloudflare: proactive DDoS defence | https://developers.cloudflare.com/ddos-protection/best-practices/proactive-defense/ |
| CFMTOD | Cloudflare Magic Transit: on demand | https://developers.cloudflare.com/magic-transit/on-demand/ |
| SP800189 | NIST SP 800-189: resilient interdomain traffic exchange (abstract) | https://csrc.nist.gov/pubs/sp/800/189/final |
| CFORIGIN | Cloudflare: protect your origin server | https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/ |
| BOD2302 | CISA: BOD 23-02, internet-exposed management interfaces | https://www.cisa.gov/news-events/directives/binding-operational-directive-23-02 |
| CFINFRA | Cloudflare Access: infrastructure applications | https://developers.cloudflare.com/cloudflare-one/access-controls/applications/non-http/infrastructure-apps/ |
| JUNOSCC | Junos: committing a configuration | https://www.juniper.net/documentation/us/en/software/junos/cli/topics/topic-map/junos-configuration-commit.html |
| ANSNETRES | Ansible: network resource modules | https://docs.ansible.com/projects/ansible/latest/network/user_guide/network_resource_modules.html |
| ANSNETBP | Ansible: network best practices | https://docs.ansible.com/projects/ansible/latest/network/user_guide/network_best_practices_2.5.html |
| CFFLOWRATE | Cloudflare Network Flow: recommended sampling rate | https://developers.cloudflare.com/network-flow/routers/recommended-sampling-rate/ |
| CFFLOWENC | Cloudflare Network Flow: encrypt flow data | https://developers.cloudflare.com/network-flow/tutorials/encrypt-network-flow-data/ |
| SP80086 | NIST SP 800-86: forensic techniques in incident response (abstract) | https://csrc.nist.gov/pubs/sp/800/86/final |
| TCPDUMP | tcpdump manual | https://www.tcpdump.org/manpages/tcpdump.1.html |
| CFPCAP | Cloudflare Network Firewall: packet captures | https://developers.cloudflare.com/cloudflare-network-firewall/packet-captures/ |
