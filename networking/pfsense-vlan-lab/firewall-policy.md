# Proposed VLAN Firewall Policy

Apply the proposed rules in order and check for existing floating rules and automatic system rules.

## Aliases

| Alias | Addresses | Purpose |
| --- | --- | --- |
| `INTERNAL_NETS` | 10.77.10.0/24, 10.77.20.0/24, 10.77.30.0/24, 10.77.40.0/24 | Guard against lateral inter-VLAN traffic |
| `MGMT_ADMIN` | 10.77.10.10 | Authorised administrator VM only |
| `JELLYFIN_HOST` | 10.77.30.10 | Example lab media server |
| `DNS_GW_20` | 10.77.20.1 | Local resolver on TRUSTED |
| `DNS_GW_40` | 10.77.40.1 | Local resolver on GUEST |

## Intended rule order by inbound interface

| Source interface | Order | Action | Source → destination | Protocol / port | Reason |
| --- | --- | --- | --- | --- | --- |
| MGMT | 1 | Pass | MGMT_ADMIN → firewall MGMT address | TCP 443 | Authorised GUI administration only |
| MGMT | 2 | Pass | MGMT_ADMIN → JELLYFIN_HOST | TCP 22 | Optional approved SSH maintenance; disable unless needed |
| MGMT | 3 | Block + log | MGMT network → INTERNAL_NETS | Any | Prevent all other lateral traffic |
| MGMT | 4 | Pass | MGMT network → WAN destinations only | TCP 80/443; DNS/NTP per explicit need | Limited updates |
| TRUSTED | 1 | Pass | TRUSTED network → DNS_GW_20 | TCP/UDP 53 | Local DNS resolver if enabled |
| TRUSTED | 2 | Pass | TRUSTED network → JELLYFIN_HOST | TCP 8096 | Lab Jellyfin HTTP only; use TLS for any sensitive data |
| TRUSTED | 3 | Block + log | TRUSTED network → INTERNAL_NETS | Any | Deny other inter-VLAN access |
| TRUSTED | 4 | Pass | TRUSTED network → WAN destinations only | TCP 80/443, NTP as required | Restricted egress |
| SERVERS | 1 | Pass | JELLYFIN_HOST → approved DNS/NTP update services | Explicit ports/hosts | Server updates and time if required |
| SERVERS | 2 | Block + log | SERVERS network → INTERNAL_NETS | Any | Prevent server-initiated lateral movement |
| SERVERS | 3 | Pass | SERVERS network → WAN destinations only | TCP 80/443 | Package updates as approved |
| GUEST | 1 | Pass | GUEST network → DNS_GW_40 | TCP/UDP 53 | Resolver for guest clients |
| GUEST | 2 | Block + log | GUEST network → INTERNAL_NETS | Any | Prevent lateral access |
| GUEST | 3 | Pass | GUEST network → WAN destinations only | TCP 80/443 | Limited web traffic |
| All interfaces | Last | Default block | Any not explicitly allowed | Any | Implicit deny |

**Caution:** pfSense interface rule destinations should be set to a positive explicit WAN-target policy, not a vague `any` rule that allows unintended routed subnets. For the example, `!INTERNAL_NETS` is useful only after accounting for connected/firewall addresses and any other protected/private destinations; a truly least-privilege implementation should use an approved external alias or an egress policy appropriate to the isolated uplink. Rules listed here are **conceptual**, not a copy-paste-ready ruleset.

Local DNS/NTP and DHCP need explicit server and interface configuration. The pfSense management GUI may have anti-lockout rules; confirm they are not unintentionally allowing TRUSTED/other hosts. If outbound IPv6 is enabled, replicate restrictions or document why it is disabled.

## Policy validation questions

- Can only the MGMT admin VM reach the pfSense administrative interface?
- Can TRUSTED connect to the intended Jellyfin port without obtaining SSH access to SERVERS?
- Are GUEST → MGMT/SERVERS/TRUSTED connections all denied and logged?
- Can a server initiate a connection back into TRUSTED without an existing permitted state? It should not.
- Is the LAN default allow-any rule removed from any interface expected to enforce the above?
- Is DNS egress restricted if clients could bypass the local resolver?

See [validation.md](validation.md) for the test matrix and record-keeping requirements.
