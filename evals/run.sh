#!/usr/bin/env bash
# Run the eval suite from outside the plugin folder. Usage: evals/run.sh [claude plugin eval options]
# claude plugin eval refuses an evals link that points outside the plugin, so
# copy the suite in for the run and remove the copy afterwards.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
plugin="$root/plugins/bioinfo-lab"
[ -e "$plugin/evals" ] && { echo "refusing: $plugin/evals exists" >&2; exit 1; }
cp -R "$root/evals" "$plugin/evals"
# Keep the results (evals/results/, git-ignored) and remove the copy.
trap 'if [ -d "$plugin/evals/results" ]; then mkdir -p "$root/evals/results" && cp -R "$plugin/evals/results/." "$root/evals/results/"; fi; rm -rf "$plugin/evals"' EXIT
cd "$plugin"
claude plugin eval . --scaffold --trust-plugin "$@"
