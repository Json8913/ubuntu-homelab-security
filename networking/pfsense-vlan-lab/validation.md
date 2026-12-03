# VLAN validation plan

Check each VM’s address, VLAN and gateway before testing. Use the client VM for each check and compare the result with the pfSense firewall log.

| ID | Source VM | Destination and probe | Expected outcome |
| --- | --- | --- | --- |
| V01 | MGMT 10.77.10.10 | https://10.77.10.1:443 | Allow WebGUI from approved admin |
| V02 | TRUSTED 10.77.20.20 | https://10.77.10.1:443 | Block WebGUI |
| V03 | TRUSTED | 10.77.30.10 TCP 8096 | Allow approved Jellyfin lab service |
| V04 | TRUSTED | 10.77.30.10 TCP 22 | Block lateral SSH |
| V05 | GUEST 10.77.40.40 | 10.77.30.10 TCP 8096 | Block lateral service |
| V06 | GUEST | 10.77.10.10 TCP 22 | Block management network |
| V07 | SERVERS 10.77.30.10 | 10.77.20.20 TCP 443 | Block new server-originated flow |
| V08 | TRUSTED | DNS on 10.77.20.1:53 | Allow resolver if configured |
| V09 | GUEST | DNS on 10.77.40.1:53 | Allow resolver if configured |
| V10 | GUEST | Approved external test endpoint TCP 443 | Allow if isolated uplink intentionally supports it |
| V11 | TRUSTED | Other internal subnet, e.g. 10.77.40.40 TCP 80 | Block inter-VLAN |
| V12 | Any client | IPv6 attempt to protected internal segment | Block or document deliberately disabled IPv6 |
| --- | --- | --- | --- |

## Findings

## What I learned
