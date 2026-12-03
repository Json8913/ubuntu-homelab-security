#!/usr/bin/env bash
# Capture a read-only baseline in a private directory. No package installation or hardening.
set -euo pipefail
if [[ $# -ne 2 || ! "$1" =~ ^(before|after)$ ]]; then
  echo "Usage: bash collect-baseline.sh before|after ABSOLUTE_PRIVATE_OUTPUT_DIRECTORY" >&2
  exit 2
fi
phase="$1"
case "$2" in /*) output="$2";; *) echo "Use an absolute output directory path" >&2; exit 2;; esac
umask 077
mkdir -p "$output"
[[ -d "$output" && ! -L "$output" ]] || { echo "Output directory must not be symlink" >&2; exit 2; }
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
folder="$output/$phase-$stamp"
mkdir -m 700 "$folder"
printf 'Phase: %s\nCaptured UTC: %s\n' "$phase" "$stamp" > "$folder/metadata.txt"
printf 'OS: ' >> "$folder/metadata.txt"
if [[ -r /etc/os-release ]]; then grep '^PRETTY_NAME=' /etc/os-release >> "$folder/metadata.txt" || true; fi
uname -r >> "$folder/metadata.txt"
command -v lynis >/dev/null || { echo "Lynis unavailable; nothing audited" | tee -a "$folder/metadata.txt"; exit 3; }
echo "Lynis may write its report and log to /var/log/; review contents before sharing."
sudo lynis audit system --quick --no-colors > "$folder/lynis-console.txt" 2>&1
if [[ -r /var/log/lynis-report.dat ]]; then
  cp /var/log/lynis-report.dat "$folder/lynis-report.dat"
else
  sudo cat /var/log/lynis-report.dat > "$folder/lynis-report.dat"
fi
lynis show version > "$folder/lynis-version.txt" 2>&1 || true
if command -v usg >/dev/null 2>&1; then
  printf 'USG available; run sudo usg audit cis_level1_server manually and copy dated /var/lib/usg reports into this private folder.\n' > "$folder/cis-next-steps.txt"
else
  printf 'USG unavailable; CIS compliance not assessed.\n' > "$folder/cis-next-steps.txt"
fi
if command -v auditctl >/dev/null 2>&1; then sudo auditctl -l > "$folder/auditd-rules.txt" 2>&1 || true; fi
if command -v fail2ban-client >/dev/null 2>&1; then sudo fail2ban-client status sshd > "$folder/fail2ban-status.txt" 2>&1 || true; fi
echo "Captured private evidence in: $folder"
echo "Review and redact files before using excerpts in hardening/evidence/before-after.md."
