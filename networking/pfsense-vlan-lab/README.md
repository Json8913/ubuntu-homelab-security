# Segmented pfSense and VLAN Lab

A pfSense lab design with separate VLANs for management, trusted clients, servers and guests. Keep a console available when applying firewall changes.

## Topology

```text
                              [Simulated WAN / NAT uplink]
                                         |
                                    [pfSense VM]
                               WAN NIC       LAN trunk NIC
                                                |
                                        802.1Q trunk (tagged)
                                                |
                                    [Managed lab switch or
                                     VLAN-capable hypervisor]
                                      |    |    |    |
                                      10   20   30   40
                                     MGMT TRUST SRV  GUEST
                                      |    |    |    |
                                    Admin Workstation Ubuntu Jellyfin Test VM
                                      VM                VM
```

For a **virtual-only** topology, use separate port groups or virtual switches that support VLAN tagging; verify whether the hypervisor expects tagged frames or removes tags. A VLAN number in a VM label alone is **not** proof of L2 isolation. If using physical switching, tag VLANs 10/20/30/40 on the pfSense-facing trunk and put endpoint ports in the appropriate untagged access VLAN. Keep the physical/hypervisor management network independent from this experiment.

## Logical addressing plan (illustrative, private addresses)

| VLAN | Name | Subnet | Firewall gateway | Example node | DHCP |
| --- | --- | --- | --- | --- | --- |
| 10 | MGMT | 10.77.10.0/24 | 10.77.10.1 | Admin VM 10.77.10.10 | Optional/static preferred |
| 20 | TRUSTED | 10.77.20.0/24 | 10.77.20.1 | Client VM 10.77.20.20 | 10.77.20.100–199 |
| 30 | SERVERS | 10.77.30.0/24 | 10.77.30.1 | Ubuntu/Jellyfin 10.77.30.10 | Static/reservations |
| 40 | GUEST | 10.77.40.0/24 | 10.77.40.1 | Test VM 10.77.40.40 | 10.77.40.100–199 |

WAN is a **separate simulated uplink** from the private lab. No real public addresses, credentials, external services, or ISP-specific settings are provided. Reserve actual IPs and document lease exclusions before implementation.

## Design assumptions and prerequisites

1. A non-production pfSense CE/Plus VM with at least two distinct vNICs (one isolated WAN/uplink and one LAN VLAN trunk), or compatible physical hardware.
2. VLAN-aware hypervisor/switch; at least one client VM per network for testing. Do not bridge the isolated WAN to a production LAN without explicit approval.
3. VM snapshot, pfSense configuration backup, known console recovery path, and managed switch out-of-band access before changing interfaces.
4. Disable or remove unintended broad **LAN allow-any** policies and confirm the default pfSense anti-lockout behaviour. Use a dedicated MGMT interface and verify GUI/SSH access before removing default policies.
5. Plan IPv6 separately: either implement equivalent IPv6 isolation rules and DHCPv6/RA, or explicitly disable IPv6 on test interfaces when appropriate. IPv4-only rules do not automatically secure an active IPv6 network.
6. Treat pfSense DNS resolver/DHCP requests to the firewall itself separately from inter-VLAN traffic. Apply narrow service-access rules deliberately.

## Configuration procedure, after lab provisioning

**Step A: Backup.** Record pfSense release, NIC names, hypervisor tagging settings, existing rules and console route. Take a snapshot. Store the pfSense configuration backup privately; it may contain sensitive values.

**Step B: Create VLANs.** In pfSense navigate to **Interfaces → Assignments → VLANs**, create VLAN tags `10`, `20`, `30`, `40` on the intended LAN parent NIC, then assign each VLAN as an interface under **Interfaces → Assignments**. Enable interfaces and apply static IPv4 gateway addresses from the table. Use the actual interface names discovered by the VM; do not assume `em1`/`vtnet1`.

**Step C: Configure L2 port membership.** Tag all four VLANs along the switch-to-pfSense trunk. Endpoints should be untagged/access members in only their assigned VLAN unless the hypervisor adapter intentionally carries tags. Avoid relying on a shared untagged/native VLAN for sensitive management traffic.

**Step D: DHCP and DNS.** Enable pfSense DHCP on VLAN 20 and VLAN 40 with the proposed ranges; use static/reserved host IPs for MGMT/SERVERS. Configure clients to use approved DNS servers; when using the local pfSense resolver, add explicit per-interface firewall rules for TCP/UDP 53 to that interface gateway. DHCP requires the appropriate interface service configuration; do not mistake DHCP being a local firewall service for inter-VLAN permission.

**Step E: Create aliases and rules.** Build aliases for `INTERNAL_NETS = {10.77.10.0/24, 10.77.20.0/24, 10.77.30.0/24, 10.77.40.0/24}`, `JELLYFIN_HOST = 10.77.30.10`, and `MGMT_ADMIN = 10.77.10.10`. Add rules on the **inbound source interface** as ordered in [firewall-policy.md](firewall-policy.md). Use explicit block/log rules before general WAN egress permits. pfSense is stateful: permitted reply packets use connection state; do not create blanket reverse-direction permits.

**Step F: Services and logging.** Limit the pfSense WebGUI to MGMT where supported, restrict administrative credentials, keep NTP/DNS rules narrow, and enable logging on explicit deny rules. Use a firewall-filter log export for evidence only after redaction.

**Step G: Validate.** Follow the matrix in [validation.md](validation.md) from the actual source VLAN VMs, including expected allowed and blocked flows, failure analysis, and evidence capture.

## References

- [Netgate VLAN configuration](https://docs.netgate.com/pfsense/en/latest/vlan/configuration.html)
- [Netgate firewall fundamentals](https://docs.netgate.com/pfsense/en/latest/firewall/fundamentals.html)
- [Netgate firewall best practices](https://docs.netgate.com/pfsense/en/latest/firewall/best-practices.html)
- [Netgate packet capture](https://docs.netgate.com/pfsense/en/latest/diagnostics/packetcapture/index.html)

The linked vendor guidance should be reviewed for the pfSense version actually installed.
