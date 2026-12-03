# Ubuntu Server Hardening Lab

This lab uses Lynis and Ubuntu Security Guide for baseline checks. It includes sample auditd rules and an SSH jail for fail2ban.

## 1. Prepare a safe lab

Use a **dedicated Ubuntu Server VM** with hypervisor console access and a snapshot/backup. Do not run unreviewed hardening over the only SSH connection. Record Ubuntu release, kernel, VM image, packages, network isolation, asset owner and whether `sshd` is actually installed. Keep test traffic on authorised local networks.

After checking availability, install tools through the normal Ubuntu package-management process on the lab VM as appropriate:

```sh
sudo apt update
sudo apt install lynis auditd audispd-plugins fail2ban python3-systemd
```

Availability and package names can vary by Ubuntu release. Installing packages modifies the VM; **do not** treat that as a read-only baseline. For a strict before state, provision tooling on a clean reference snapshot or record exactly what was added before the first audit.

Ubuntu Security Guide (USG) may require Ubuntu Pro or a supported benchmark installation. Follow [Ubuntu's USG installation documentation](https://documentation.ubuntu.com/security/compliance/usg/install-usg/) and record whether the `cis_level1_server` profile is available. Do not claim CIS coverage when it isn't.

## 2. Capture real baseline evidence

Use a private absolute directory outside this Git repository. The collector runs Lynis and gathers available auditd/fail2ban status **without changing hardening settings**. Lynis may create standard report/log files under `/var/log`; these are audit artifacts, not hardening changes.

```sh
bash hardening/scripts/collect-baseline.sh before "$HOME/private-ubuntu-audits"
```

The script requires `sudo` for the Lynis audit; it stores an output folder with restricted permissions. Review the report, warnings, suggestions and `hardening_index` (where present). Do not commit raw logs: they can contain usernames, hostnames, IPs and other sensitive host information.

An official CIS profile audit, if USG is available and configured:

```sh
sudo usg audit cis_level1_server
```

USG writes an HTML and XML report under `/var/lib/usg/`. Capture the generated files, profile version, tailoring and counts in the private evidence directory. There is **no** CIS score supplied by this repository. Lynis and CIS measure different sets of controls and must be reported separately.

## 3. Review optional auditd monitoring

The proposed rules are in [60-lab-monitor.rules](auditd/60-lab-monitor.rules). They watch identity files, sudoers and SSH configuration for write/attribute changes. They do **not** enable complete command execution auditing or constitute a complete CIS policy.

Check paths exist before installation. From a VM console, after recording an approved change:

```sh
sudo install -m 0640 hardening/auditd/60-lab-monitor.rules /etc/audit/rules.d/60-lab-monitor.rules
sudo augenrules --load
sudo auditctl -l
sudo systemctl status auditd --no-pager
```

Do not alter `/etc/passwd`, `/etc/shadow`, or production SSH settings merely to trigger a test. Instead, make an approved reversible edit to a *test-only* configuration when available, then check:

```sh
sudo ausearch -k lab_ssh_config -ts recent
sudo ausearch -k lab_privileges -ts recent
sudo auditctl -s
```

Rollback from the console after review:

```sh
sudo rm /etc/audit/rules.d/60-lab-monitor.rules
sudo augenrules --load
sudo auditctl -l
```

**Auditd caution:** A pre-existing immutable audit policy or existing rules can prevent rule modification. Do not force reboots or change immutable settings to get a screenshot. Follow the lab owner's approved change procedure.

## 4. Review optional fail2ban SSH protection

The sample [sshd-lab.local](fail2ban/jail.d/sshd-lab.local) configures the `sshd` jail for **5 failed attempts over 10 minutes**, with a **15-minute ban** and `systemd` journal backend. It deliberately inherits the Ubuntu package's ban action instead of assuming a particular firewall configuration.

**Before enabling:** verify console access, the real SSH port, firewall implementation, and administrator IP exclusions. Even a correct jail can block an administrator. Do not weaken a real host's existing SSH policy just to match this example.

```sh
sudo install -m 0644 hardening/fail2ban/jail.d/sshd-lab.local /etc/fail2ban/jail.d/sshd-lab.local
sudo fail2ban-client -t
sudo systemctl restart fail2ban
sudo fail2ban-client status sshd
sudo fail2ban-client get sshd bantime
```

Do not perform intentional failed-password attacks against any system. Review an existing authorised failed-login test record (if available) or inspect the running configuration without trying to trigger bans.

Rollback from the VM console:

```sh
sudo rm /etc/fail2ban/jail.d/sshd-lab.local
sudo fail2ban-client -t
sudo systemctl restart fail2ban
sudo fail2ban-client status sshd
```

Removing a drop-in **does not guarantee that existing bans are removed**. Check actual state and release only an approved, known-safe blocked administrator IP, if necessary.

## 5. Capture the after state

After approved changes and connectivity checks, run:

```sh
bash hardening/scripts/collect-baseline.sh after "$HOME/private-ubuntu-audits"
sudo usg audit cis_level1_server  # only if installed and supported
```

Complete [before-and-after.md](evidence/before-after.md) using actual observations. Always distinguish tool version changes from host configuration changes. Confirm auditd watches are loaded, fail2ban's SSH jail is active (if deployed), and access/rollback procedures remain functional.

## References

- [Lynis documentation](https://cisofy.com/documentation/lynis/)
- [Ubuntu Security Guide, CIS audit](https://documentation.ubuntu.com/security/compliance/usg/cis-audit/)
- [Ubuntu Security Guide, CIS profiles](https://documentation.ubuntu.com/security/compliance/usg/cis-benchmarks/)
- [Linux audit subsystem](https://man7.org/linux/man-pages/man8/auditctl.8.html)
- [fail2ban project documentation](https://www.fail2ban.org/wiki/index.php/Main_Page)
