# Ubuntu Server Home Lab Security

[![Baseline demo](https://github.com/Json8913/ubuntu-homelab-security/actions/workflows/ubuntu-baseline-demo.yml/badge.svg?branch=main)](https://github.com/Json8913/ubuntu-homelab-security/actions/workflows/ubuntu-baseline-demo.yml) [![Hardening checks](https://github.com/Json8913/ubuntu-homelab-security/actions/workflows/hardening-static.yml/badge.svg?branch=main)](https://github.com/Json8913/ubuntu-homelab-security/actions/workflows/hardening-static.yml) [![Segmentation checks](https://github.com/Json8913/ubuntu-homelab-security/actions/workflows/network-segmentation-static.yml/badge.svg?branch=main)](https://github.com/Json8913/ubuntu-homelab-security/actions/workflows/network-segmentation-static.yml)

I keep my Ubuntu Server and Jellyfin security notes here. The baseline script reports listening ports and checks local service and firewall status.

## Run it

```sh
bash baseline_check.sh
```

Run `python3 gui.py` to view the same report in a Tkinter window. See the [hardening lab](hardening/README.md) and [VLAN design](networking/pfsense-vlan-lab/README.md) for the lab setup.

## Example

![Baseline report from a GitHub-hosted Ubuntu runner](screenshots/ubuntu-baseline-hosted-runner.png)

## What I'd improve

Make it clearer which checks were skipped when a command was missing.
