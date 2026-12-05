# 05 · Shell, Python, Go, and automation design

[Index](../../README.md) · [← 04 Git](../04-git-collaboration/README.md) · [06 Builds and artifacts →](../06-builds-artifacts-dependencies/README.md)

> **In short:** Automation turns repeated manual work into reliable, reviewable code. This chapter teaches shell scripting properly (quoting, error handling, pipelines), Python and Go for operations tools, and the patterns that make automation safe: timeouts, retries, idempotency, locking, dry runs, and careful handling of secrets and deletions.

**Before you start:** Linux processes, files, and exit codes (chapter 02). Some programming experience helps but is not required for the shell sections.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [06 Builds and artifacts](../06-builds-artifacts-dependencies/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [39 Testing](../39-testing-quality/README.md) · [41 AI-assisted operations](../41-ai-assisted-operations/README.md) · [54 Operators and CRDs](../54-kubernetes-operators-crds/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Automating tasks safely in Bash, Python, and Go |
| SRE | Core | Writing tools that remove toil and are safe to run in production |
| Platform engineer | Core | CLIs and automation behind self-service |

## Contents

- [1. Choosing the right tool: shell, Python, or Go](#1-choosing-the-right-tool-shell-python-or-go)
- [2. Shell basics: commands, variables, and quoting](#2-shell-basics-commands-variables-and-quoting)
- [3. Parameter expansion and arrays](#3-parameter-expansion-and-arrays)
- [4. Conditions, loops, and functions](#4-conditions-loops-and-functions)
- [5. Exit codes and error handling](#5-exit-codes-and-error-handling)
- [6. Redirection, pipes, and here-documents](#6-redirection-pipes-and-here-documents)
- [7. Text processing in pipelines](#7-text-processing-in-pipelines)
- [8. A robust Bash script template](#8-a-robust-bash-script-template)
- [9. Common shell pitfalls and ShellCheck](#9-common-shell-pitfalls-and-shellcheck)
- [10. Python for operations: setup and structure](#10-python-for-operations-setup-and-structure)
- [11. Python: running commands and calling APIs safely](#11-python-running-commands-and-calling-apis-safely)
- [12. Python: concurrency and testing](#12-python-concurrency-and-testing)
- [13. Go for operations tools](#13-go-for-operations-tools)
- [14. Reliability patterns every automation needs](#14-reliability-patterns-every-automation-needs)
- [15. Safe destructive automation](#15-safe-destructive-automation)
- [16. Secrets in scripts](#16-secrets-in-scripts)
- [17. Testing and linting automation](#17-testing-and-linting-automation)
- [18. Automation as a product (for senior engineers)](#18-automation-as-a-product-for-senior-engineers)
- [19. Troubleshooting guide](#19-troubleshooting-guide)
- [20. Practice labs](#20-practice-labs)
- [21. Interview questions](#21-interview-questions)
- [22. Cheat sheet](#22-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–9 teach shell scripting from scratch to production quality. Sections 10–13 cover Python and Go for operations. Sections 14–17 are the reliability and safety patterns every automation needs. Section 18 is for senior engineers who own automation used by many teams. Sections 19–22 are for practice.

## 1. Choosing the right tool: shell, Python, or Go

| Tool | Best for | Avoid when |
|---|---|---|
| **Shell (Bash)** | Gluing existing commands together, short setup and glue scripts, CI steps, container entrypoints | Logic grows beyond ~100 lines, you need data structures, JSON-heavy work, or real error handling |
| **Python** | API calls, JSON/YAML processing, reports, data wrangling, anything needing tests and libraries | You need a single static binary or very fast startup on many machines |
| **Go** | CLI tools distributed to many machines, concurrent network tools, Kubernetes controllers and operators | A quick one-off task (more setup than a script) |

**Rule of thumb:** start in shell if you are mostly running commands; switch to Python when you start parsing output or adding conditions; use Go when the tool becomes a product others install.

Automation is software. Whatever you choose, it needs clear inputs, timeouts, error handling, logging, tests, and an owner. A script that worked once on your laptop is a demo, not an operational tool.

## 2. Shell basics: commands, variables, and quoting

### Variables

```bash
name="world"            # no spaces around '='
echo "hello $name"      # hello world
readonly ENV="prod"     # cannot be changed later
export REGION="eu-west-1"   # visible to child processes
today=$(date -u +%F)    # command substitution: capture output
```

### Quoting: the most important shell rule

| Quotes | Behavior | Example | Result |
|---|---|---|---|
| None | Variables expand, then the result is **split on spaces and expanded as wildcards** | `rm $file` with `file="my report.txt"` | Tries to delete `my` and `report.txt` |
| Double `"..."` | Variables expand; no splitting or wildcard expansion | `rm "$file"` | Deletes `my report.txt` |
| Single `'...'` | Nothing expands; completely literal | `echo '$HOME'` | Prints `$HOME` |

**Always put variables in double quotes:** `"$var"`, `"$@"`, `"$(command)"`. Unquoted variables are the cause of most shell bugs, and of some security holes.

`"$@"` passes every argument through unchanged, each as a separate word. `"$*"` joins them into one string. Use `"$@"` when forwarding arguments.

## 3. Parameter expansion and arrays

Bash can transform variables without calling external programs:

| Expression | Meaning | Example (`f=/var/log/app.log.gz`) |
|---|---|---|
| `${var:-default}` | Use `default` if unset or empty | `${PORT:-8080}` |
| `${var:?message}` | Exit with `message` if unset or empty | `${API_URL:?API_URL is required}` |
| `${#var}` | Length | `${#f}` → 20 |
| `${var##*/}` | Remove everything up to the last `/` (basename) | `app.log.gz` |
| `${var%/*}` | Remove from the last `/` on (dirname) | `/var/log` |
| `${var%.gz}` | Remove a suffix | `/var/log/app.log` |
| `${var#/var}` | Remove a prefix | `/log/app.log.gz` |
| `${var//log/LOG}` | Replace all matches | `/var/LOG/app.LOG.gz` |
| `${var^^}` / `${var,,}` | Uppercase / lowercase | |

**Arrays** hold lists safely, even with spaces in items:

```bash
files=("a.txt" "my report.txt" "c.txt")
echo "${#files[@]}"              # 3 items
for f in "${files[@]}"; do       # quoted [@] keeps each item intact
  echo "processing: $f"
done
files+=("d.txt")                 # append

declare -A owners=([api]="team-a" [web]="team-b")   # associative array (Bash 4+)
echo "${owners[api]}"
```

Use an array to build a command with optional arguments instead of a string:

```bash
args=(--fail --silent --max-time 10)
$verbose && args+=(--verbose)
curl "${args[@]}" -- "$url"
```

## 4. Conditions, loops, and functions

### Conditions

```bash
if [[ -f "$config" ]]; then echo "file exists"; fi
if [[ -z "$name" ]]; then echo "empty"; fi           # -n means non-empty
if [[ "$env" == prod* ]]; then echo "production"; fi  # pattern match
if (( count > 10 )); then echo "big"; fi              # arithmetic
if ! command -v jq >/dev/null; then echo "jq missing"; fi
```

| Test | True when |
|---|---|
| `-f path` / `-d path` / `-e path` | Regular file / directory / anything exists |
| `-r` / `-w` / `-x path` | Readable / writable / executable |
| `-s path` | File exists and is not empty |
| `-z str` / `-n str` | Empty / not empty |
| `a == b`, `a != b` | String comparison (`[[ ]]` allows patterns) |
| `a =~ regex` | Regular expression match |
| `(( a < b ))` | Integer comparison |

Prefer `[[ ... ]]` over the older `[ ... ]` in Bash: it handles empty variables safely and supports patterns.

### case

```bash
case "$1" in
  start) start_service ;;
  stop)  stop_service ;;
  -h|--help) usage ;;
  *) echo "unknown command: $1" >&2; exit 2 ;;
esac
```

### Loops

```bash
for host in web1 web2 web3; do ssh "$host" uptime; done
for i in {1..5}; do echo "$i"; done
for f in /var/log/*.log; do [[ -e "$f" ]] || continue; gzip -- "$f"; done

# Read a file line by line, safely:
while IFS= read -r line; do
  echo "line: $line"
done < hosts.txt
```

Never write `for line in $(cat file)`: it splits on every space, not on lines, and expands wildcards.

### Functions

```bash
backup_dir() {
  local src="$1" dest="$2"        # 'local' keeps variables inside the function
  tar -czf "$dest" -C "$src" . || return 1
}

if backup_dir /etc/app "/backups/app-$(date +%F).tgz"; then
  echo "backup ok"
fi
```

Functions return an exit status (0–255) with `return`; to return data, print it and capture with `$(...)`.

## 5. Exit codes and error handling

Every command returns an exit status: `0` means success, anything else means failure (chapter 02 lists common codes). `$?` holds the last one.

```bash
mkdir -p /tmp/work && cd /tmp/work      # run the second only if the first succeeds
grep -q ERROR app.log || echo "no errors"   # run the second only if the first fails
```

### Strict mode

Put this at the top of every Bash script:

```bash
set -Eeuo pipefail
```

| Option | Effect |
|---|---|
| `-e` | Exit when a command fails |
| `-u` | Treat use of an unset variable as an error |
| `-o pipefail` | A pipeline fails if *any* command in it fails, not only the last |
| `-E` | Make `ERR` traps work inside functions |

**`set -e` has surprising exceptions.** It does *not* exit when the failing command is:
- the condition of `if`, `while`, or `until`;
- any part of an `&&` or `||` list except the last;
- inside a function called from one of those places;
- hidden by `local var=$(failing_command)` (the `local` succeeds), so declare and assign on separate lines.

Also, `(( count++ ))` returns failure when `count` was 0, which kills a `set -e` script. Use `count=$(( count + 1 ))`.

So `set -e` is a safety net, not error handling. Check important commands explicitly.

### Cleanup and error reporting with trap

```bash
tmpdir=$(mktemp -d)
cleanup() { rm -rf -- "$tmpdir"; }
trap cleanup EXIT                                         # always runs, even on error or Ctrl-C
trap 'echo "error on line $LINENO: $BASH_COMMAND" >&2' ERR
```

## 6. Redirection, pipes, and here-documents

| Syntax | Meaning |
|---|---|
| `cmd > file` | Write standard output to a file (overwrite) |
| `cmd >> file` | Append |
| `cmd 2> errors.txt` | Write standard error to a file |
| `cmd > all.txt 2>&1` | Both outputs to one file (order matters: redirect stdout first) |
| `cmd &> all.txt` | Same, Bash shorthand |
| `cmd < input.txt` | Read standard input from a file |
| `cmd1 \| cmd2` | Pipe the output of cmd1 into cmd2 |
| `cmd > /dev/null 2>&1` | Discard all output |
| `cmd \| tee out.txt` | Show output and save it |
| `diff <(sort a.txt) <(sort b.txt)` | Process substitution: use command output as a file |

**Here-documents** write multi-line input:

```bash
cat > /tmp/app.conf <<EOF
host = $HOSTNAME
port = ${PORT:-8080}
EOF

cat <<'EOF'
Literal text: $HOME is not expanded because EOF is quoted.
EOF
```

**Writing a root-owned file with sudo:** `sudo echo x > /etc/file` fails, because the redirection happens in *your* shell, without root. Use `echo x | sudo tee /etc/file > /dev/null`.

## 7. Text processing in pipelines

| Tool | Use it to | Example |
|---|---|---|
| `grep` | Find lines | `grep -E 'ERROR\|WARN' app.log`, `grep -c 500 access.log`, `grep -rl TODO src/` |
| `sed` | Edit text | `sed -n '10,20p' file`, `sed 's/old/new/g'`, `sed -i.bak '/^#/d' conf` |
| `awk` | Work with columns and do math | `awk '{print $1}'`, `awk -F, '$3 > 100'`, `awk '{s+=$10} END {print s}'` |
| `cut` | Pick columns by delimiter | `cut -d: -f1 /etc/passwd` |
| `sort`, `uniq` | Sort, count duplicates | `sort \| uniq -c \| sort -rn \| head` |
| `tr` | Translate characters | `tr '[:upper:]' '[:lower:]'` |
| `xargs` | Turn input into arguments | `find . -name '*.tmp' -print0 \| xargs -0 rm -f` |
| `jq` | Query and transform JSON | see below |
| `yq` | The same for YAML | `yq '.spec.replicas' deploy.yaml` |

**jq essentials.** Most cloud and Kubernetes tools print JSON; jq turns it into exactly what you need.

```bash
echo '{"items":[{"name":"api","status":"Running"},{"name":"db","status":"Pending"}]}' > pods.json

jq '.items | length' pods.json                                  # 2
jq -r '.items[].name' pods.json                                 # api, db (raw strings)
jq -r '.items[] | select(.status != "Running") | .name' pods.json   # db
jq -r '.items[] | "\(.name)\t\(.status)"' pods.json             # tab-separated table
jq --arg n api '.items[] | select(.name == $n)' pods.json       # pass shell values safely

kubectl get pods -A -o json \
  | jq -r '.items[] | select(.status.phase != "Running") | "\(.metadata.namespace)/\(.metadata.name)"'
aws ec2 describe-instances --output json \
  | jq -r '.Reservations[].Instances[] | [.InstanceId, .State.Name] | @tsv'
```

**Prefer structured output** (`-o json`, `--output json`, `--format=json`) over parsing human-readable tables with `awk`. Table layouts change between versions; JSON fields rarely do.

## 8. A robust Bash script template

This template brings together everything above. It checks an HTTP endpoint with retries, supports a dry run, validates input, and always cleans up.

```bash
#!/usr/bin/env bash
# check-endpoint.sh: check that a URL responds successfully, with retries.
set -Eeuo pipefail

readonly SCRIPT_NAME="${0##*/}"

log() { printf '%s %-5s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "${*:2}" >&2; }
die() { log ERROR "$*"; exit 1; }

usage() {
  cat <<EOF
Usage: $SCRIPT_NAME [-n] [-t SECONDS] [-a ATTEMPTS] URL
  -n           dry run: show what would be checked
  -t SECONDS   timeout per attempt (default: 5)
  -a ATTEMPTS  maximum attempts (default: 3)
EOF
}

# Written with "if", so the function succeeds even when there is nothing to clean up.
cleanup() { if [[ -n "${tmpdir:-}" ]]; then rm -rf -- "$tmpdir"; fi; }
trap cleanup EXIT
trap 'log ERROR "line $LINENO: $BASH_COMMAND"' ERR

# Retry a command with exponential backoff: retry MAX_ATTEMPTS command [args...]
retry() {
  local max="$1"; shift
  local attempt=1 delay=1
  until "$@"; do
    if (( attempt >= max )); then
      return 1
    fi
    log WARN "attempt $attempt/$max failed; retrying in ${delay}s"
    sleep "$delay"
    attempt=$(( attempt + 1 ))
    delay=$(( delay * 2 ))
  done
}

dry_run=false
timeout=5
attempts=3
while getopts ":nt:a:h" opt; do
  case "$opt" in
    n) dry_run=true ;;
    t) timeout="$OPTARG" ;;
    a) attempts="$OPTARG" ;;
    h) usage; exit 0 ;;
    *) usage; exit 2 ;;
  esac
done
shift $(( OPTIND - 1 ))

url="${1:-}"
[[ -n "$url" ]] || { usage; exit 2; }
[[ "$url" =~ ^https?:// ]] || die "URL must start with http:// or https://"
[[ "$timeout" =~ ^[0-9]+$ && "$attempts" =~ ^[0-9]+$ ]] || die "timeout and attempts must be integers"
command -v curl >/dev/null || die "missing dependency: curl"

if "$dry_run"; then
  log INFO "dry run: would check $url (timeout ${timeout}s, $attempts attempts)"
  exit 0
fi

tmpdir=$(mktemp -d)
if retry "$attempts" curl --fail --silent --show-error --max-time "$timeout" \
     --output "$tmpdir/body" -- "$url"; then
  log INFO "healthy: $url ($(wc -c < "$tmpdir/body") bytes)"
else
  die "unhealthy after $attempts attempts: $url"
fi
```

This simple `retry` repeats every failure, including permanent ones such as HTTP 403. For HTTP checks, curl's built-in `--retry 3 --retry-max-time 30` retries only temporary errors (timeouts and responses such as 429, 502, and 503), which is usually what you want.

What makes it robust: strict mode, quoted variables, validated inputs, a usage message, exit code 2 for bad usage and 1 for failure, logs on standard error (so output can be piped), a timeout on every network call, bounded retries, `--` before the URL so it can never be read as an option, and cleanup that always runs.

## 9. Common shell pitfalls and ShellCheck

| Pitfall | Why it breaks | Fix |
|---|---|---|
| `rm -rf $dir/` | If `dir` is empty this becomes `rm -rf /` | `rm -rf -- "${dir:?}/"` |
| `cd $dir; rm *` | If `cd` fails, `rm` runs in the wrong folder | `cd "$dir" \|\| exit 1` |
| `for f in $(ls *.txt)` | Breaks on spaces; parsing `ls` is unreliable | `for f in ./*.txt` |
| `cat file \| while read line` | The loop runs in a subshell; variables set inside are lost | `while IFS= read -r line; do ...; done < file` |
| `local out=$(cmd)` | The exit status of `cmd` is hidden by `local` | `local out; out=$(cmd)` |
| `curl "$url"` | Returns 0 even for HTTP 500 | `curl --fail` |
| `echo -e` / `echo -n` | Behaves differently across shells | `printf '%s\n' "$x"` |
| Windows line endings | `bad interpreter: /bin/bash^M` | `dos2unix script.sh`; `.gitattributes` with `eol=lf` |
| `#!/bin/sh` with Bash syntax | `sh` may be dash, without `[[ ]]` or arrays | Use `#!/usr/bin/env bash` |
| Long `find -exec rm {} \;` | Starts one process per file | `find ... -exec rm {} +` or `-delete` |
| A function ending in `[[ test ]] && cmd` | When the test is false the function returns 1, which can trigger `set -e` or an `ERR` trap and change the script's exit code | End with an `if` block, or `return 0` |
| Waiting forever | A command waits for input or the network | `timeout 60 cmd`, `< /dev/null`, `--max-time` |

**ShellCheck** finds most of these automatically. Run it on every script, in your editor and in CI:

```bash
shellcheck check-endpoint.sh
```

Common warnings: SC2086 (unquoted variable), SC2164 (`cd` without error handling), SC2155 (declare and assign separately), SC2046 (unquoted command substitution).

## 10. Python for operations: setup and structure

### Project setup

```bash
python3 -m venv .venv                 # isolated environment per project
. .venv/bin/activate
pip install requests pyyaml
pip freeze > requirements.txt         # simple pinning; tools such as uv or pip-tools produce lock files with hashes
```

A minimal `pyproject.toml` for a small tool:

```toml
[project]
name = "opstool"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["requests>=2.31", "pyyaml>=6.0"]

[project.scripts]
opstool = "opstool.cli:main"
```

### A CLI skeleton

```python
"""opstool: report disk usage for a list of paths."""
import argparse
import json
import logging
import shutil
import sys
from pathlib import Path

log = logging.getLogger("opstool")


def usage_for(path: Path) -> dict:
    total, used, free = shutil.disk_usage(path)
    return {"path": str(path), "used_pct": round(used / total * 100, 1), "free_gb": round(free / 1e9, 1)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--threshold", type=float, default=90.0, help="alert above this percent")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", stream=sys.stderr)

    results, exit_code = [], 0
    for path in args.paths:
        if not path.exists():
            log.error("path does not exist: %s", path)
            exit_code = 2
            continue
        info = usage_for(path)
        info["alert"] = info["used_pct"] >= args.threshold
        exit_code = max(exit_code, 1 if info["alert"] else 0)
        results.append(info)

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"{r['path']:<20} {r['used_pct']:>5}% used  {r['free_gb']} GB free{'  ALERT' if r['alert'] else ''}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
```

Good habits shown here: `argparse` with help text, logging to standard error, a `--json` option for other tools, meaningful exit codes, and `pathlib` for paths. Use timezone-aware times (`datetime.now(timezone.utc)`) and pass `encoding="utf-8"` when opening text files.

## 11. Python: running commands and calling APIs safely

### Running commands

```python
import subprocess

result = subprocess.run(
    ["kubectl", "get", "pods", "-n", "shop", "-o", "json"],  # a list: no shell, no quoting problems
    check=True,            # raise CalledProcessError on non-zero exit
    capture_output=True,
    text=True,
    timeout=30,            # never wait forever
)
pods = json.loads(result.stdout)
```

Avoid `shell=True` with any value that comes from outside your program: a filename like `x; rm -rf ~` becomes a command. Handle `subprocess.CalledProcessError` and `subprocess.TimeoutExpired` explicitly.

### Calling HTTP APIs

```python
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retry = Retry(
    total=4,
    backoff_factor=0.5,                         # roughly 0.5 s, 1 s, 2 s, 4 s between attempts
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET", "HEAD", "PUT", "DELETE"],   # not POST unless the API supports idempotency keys
    respect_retry_after_header=True,
)
session.mount("https://", HTTPAdapter(max_retries=retry))

resp = session.get("https://api.example.com/v1/servers", timeout=(3.05, 10))   # (connect, read) seconds
resp.raise_for_status()
servers = resp.json()
```

Rules: **always set a timeout** (requests has none by default), retry only temporary failures and only safe operations, respect `Retry-After`, and check the status before using the body.

### Pagination

APIs return results in pages. Loop until there is no "next" token:

```python
def list_all(session, url):
    params = {}
    while True:
        resp = session.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        yield from data["items"]
        token = data.get("next_page_token")
        if not token:
            break
        params["page_token"] = token
```

Cloud SDKs provide paginators that do this for you, for example `boto3`'s `client.get_paginator("list_objects_v2")`. Forgetting pagination is a classic bug: the script works on a test account with 20 resources and silently misses most of them in production.

### Reading YAML safely

Use `yaml.safe_load()`. Plain `yaml.load()` with an unsafe loader can construct arbitrary Python objects from the input.

## 12. Python: concurrency and testing

### Doing many slow things at once

For network-bound work (API calls, health checks), threads work well; the global interpreter lock does not matter while threads wait on I/O.

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def check(url):
    return url, session.get(url, timeout=5).status_code

urls = [f"https://svc-{i}.example.com/healthz" for i in range(50)]
with ThreadPoolExecutor(max_workers=8) as pool:          # bounded: at most 8 requests in flight
    futures = [pool.submit(check, u) for u in urls]
    for future in as_completed(futures):
        try:
            print(*future.result())
        except Exception as exc:                          # one failure must not stop the others
            print("failed:", exc)
```

Always bound concurrency: 500 unbounded requests can trip rate limits or overload the service you are checking. For CPU-heavy work, use `ProcessPoolExecutor`.

### Testing

Keep decisions in pure functions and test them without the network:

```python
import unittest
from opstool.cli import main

class DiskReportTest(unittest.TestCase):
    def test_missing_path_returns_2(self):
        self.assertEqual(main(["/definitely/missing"]), 2)

    def test_threshold_zero_always_alerts(self):
        self.assertEqual(main(["/", "--threshold", "0"]), 1)

if __name__ == "__main__":
    unittest.main()
```

Use mocks for slow or dangerous calls, but keep at least one integration test against a real (or locally emulated) API so your understanding of its behavior is tested too. Run `ruff` for linting and formatting and `mypy` for type checks in CI.

## 13. Go for operations tools

**Why Go:** one static binary with no runtime to install, fast startup, easy concurrency, simple cross-compilation, and it is the language of Kubernetes, Docker, Terraform, and most cloud-native tools.

A concurrent health checker using only the standard library:

```go
// main.go: check many URLs concurrently with per-request and overall timeouts.
package main

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"net/http"
	"os"
	"sync"
	"time"
)

type result struct {
	URL    string `json:"url"`
	Status int    `json:"status,omitempty"`
	Error  string `json:"error,omitempty"`
	Millis int64  `json:"ms"`
}

func check(ctx context.Context, client *http.Client, url string) result {
	start := time.Now()
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return result{URL: url, Error: err.Error()}
	}
	resp, err := client.Do(req)
	ms := time.Since(start).Milliseconds()
	if err != nil {
		return result{URL: url, Error: err.Error(), Millis: ms}
	}
	defer resp.Body.Close()
	return result{URL: url, Status: resp.StatusCode, Millis: ms}
}

func main() {
	timeout := flag.Duration("timeout", 5*time.Second, "timeout per request")
	parallel := flag.Int("parallel", 4, "maximum concurrent requests")
	flag.Parse()
	urls := flag.Args()
	if len(urls) == 0 {
		fmt.Fprintln(os.Stderr, "usage: healthcheck [-timeout 5s] [-parallel 4] URL...")
		os.Exit(2)
	}

	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second) // overall deadline
	defer cancel()
	client := &http.Client{Timeout: *timeout}

	results := make([]result, len(urls))
	slots := make(chan struct{}, *parallel) // a semaphore limiting concurrency
	var wg sync.WaitGroup
	for i, u := range urls {
		wg.Add(1)
		go func(i int, u string) {
			defer wg.Done()
			slots <- struct{}{}
			defer func() { <-slots }()
			results[i] = check(ctx, client, u)
		}(i, u)
	}
	wg.Wait()

	failed := false
	out := json.NewEncoder(os.Stdout)
	for _, r := range results {
		if r.Error != "" || r.Status >= 400 {
			failed = true
		}
		_ = out.Encode(r)
	}
	if failed {
		os.Exit(1)
	}
}
```

```bash
go mod init example.com/healthcheck
go run . https://example.com https://example.org
go vet ./... && go test -race ./...
CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -trimpath -ldflags="-s -w" -o healthcheck-linux-arm64 .
```

Key Go ideas for operations code:
- **`context.Context`** carries deadlines and cancellation through every call; pass it as the first argument.
- **Errors are values:** check every `err`, add context with `fmt.Errorf("listing nodes: %w", err)`, test with `errors.Is`.
- **`defer`** for cleanup (closing files and response bodies).
- **Bound goroutines** with a semaphore (as above) or `errgroup` with `SetLimit` from `golang.org/x/sync`.
- **`go test -race`** finds data races in concurrent code.

## 14. Reliability patterns every automation needs

### Idempotency: safe to run twice

An operation is **idempotent** if running it twice has the same effect as running it once. Automation gets re-run: after timeouts, crashes, retries, or someone pressing the button again.

| Not idempotent | Idempotent |
|---|---|
| `mkdir /data` (fails the second time) | `mkdir -p /data` |
| `useradd app` | "Ensure user `app` exists": check first, or use a configuration tool |
| `kubectl create -f app.yaml` | `kubectl apply -f app.yaml` |
| `INSERT INTO payments ...` | `INSERT ... ON CONFLICT (payment_id) DO NOTHING` |
| "Charge the customer" | "Charge the customer for order 1234" with an idempotency key the provider deduplicates |

Describe the **desired state** ("there should be 3 replicas") rather than an action ("add a replica"); that is why declarative tools (Terraform, Kubernetes, Ansible) are naturally idempotent.

### Timeouts on everything

Every network call, external command, and lock wait needs a timeout. A script with no timeouts eventually hangs forever, holding locks and blocking the next run.

```bash
timeout 300 ./long-task.sh                  # kill after 5 minutes
curl --connect-timeout 3 --max-time 10 URL
```

### Retries with backoff and jitter

Retry only **temporary** failures (timeouts, connection resets, HTTP 429/503) and only **safe** operations. Wait longer after each attempt (**exponential backoff**) and add randomness (**jitter**) so thousands of clients do not retry in lockstep and overwhelm a recovering service.

```python
import random
import time

def retry(fn, attempts=5, base=0.5, cap=20.0, retry_on=(TimeoutError, ConnectionError)):
    for attempt in range(attempts):
        try:
            return fn()
        except retry_on:
            if attempt == attempts - 1:
                raise
            # "full jitter": sleep a random time between 0 and the exponential limit
            time.sleep(random.uniform(0, min(cap, base * 2 ** attempt)))
```

Also set a **total deadline**, and do not retry at several layers at once: three layers that each retry three times turn one failure into 27 requests.

### Rate limiting

APIs limit requests per second. Spread calls out, respect `429` responses and `Retry-After` headers, and keep concurrency bounded. A token bucket (allow N requests per second with small bursts) is the standard approach.

### Locking: one copy at a time

```bash
exec 9> /run/lock/nightly-report.lock
flock -n 9 || { echo "another run is in progress" >&2; exit 0; }
# ... the job runs here, holding the lock until the script exits
```

`flock` works on **one machine**. If the job could run on several machines, use a distributed lease (a Kubernetes `Lease`, a DynamoDB conditional write, an etcd or Consul lock). A lease can expire while a slow process still thinks it holds it, so protect important writes with a **fencing token** (a number that increases with every new lease holder, which the storage system checks). For business effects such as payments, a lock is not enough: use idempotency keys and database constraints (chapter 33).

### Resumability

Long jobs should record progress so a restart continues instead of starting over or repeating work: process in batches, record completed batch IDs in a durable place, and make each batch idempotent.

### Dry run and plan/apply

Give every change-making tool a mode that shows what it *would* do. Make dry run the default for destructive tools, and require an explicit `--apply`. A dry run can differ from the real run (permissions, races), so the real run must still check everything.

### Observability for scripts

- Log in a structured form (timestamps in UTC, clear event names) to standard error.
- Exit with meaningful codes.
- For scheduled jobs, alert when a job has **not succeeded** within its expected window (a "dead man's switch"), not only when it fails loudly. A job that silently stops running is the most common failure.

## 15. Safe destructive automation

Deleting resources automatically (old environments, unused volumes, stale branches) saves money and is one of the riskiest things automation does. Layer the protections:

1. **Scope**: run only in allowlisted accounts or projects (for example sandbox accounts), never "everything the credentials can see".
2. **Ownership metadata**: only touch resources with explicit tags such as `owner` and `expires-at`. Skip anything untagged and report it instead. Name prefixes are weak protection; names are easy to get wrong.
3. **Two phases**: first mark candidates (tag `pending-deletion` and notify owners); delete only after a grace period.
4. **Re-check right before deleting**: the resource may have changed since it was listed.
5. **Limits**: stop if a run would delete more than N resources or more than X% of the total (a circuit breaker against bugs).
6. **Least privilege**: the job's identity can delete only what it is meant to.
7. **Audit**: log every action with resource ID, owner, age, and reason; keep a report.
8. **Recoverability**: prefer actions that can be undone (snapshot before delete, soft delete) where cost allows.

```python
MAX_DELETIONS = 25

def cleanup(resources, now, apply=False):
    expired = [r for r in resources
               if r.tags.get("expires-at") and parse_time(r.tags["expires-at"]) < now
               and r.account in ALLOWED_ACCOUNTS]
    if len(expired) > MAX_DELETIONS:
        raise RuntimeError(f"refusing: {len(expired)} deletions exceeds limit {MAX_DELETIONS}")
    for r in expired:
        current = refresh(r)                       # re-check immediately before acting
        if not still_expired(current, now):
            log.info("skipping %s: changed since listing", r.id)
            continue
        log.info("%s %s owner=%s", "deleting" if apply else "would delete", r.id, r.tags.get("owner"))
        if apply:
            delete(current)
```

## 16. Secrets in scripts

- **Never pass secrets as command-line arguments.** Other users can read them with `ps`, and they end up in shell history and CI logs.
- Read them from a file with strict permissions, an environment variable injected by the platform, or a secret manager at runtime (chapter 22).
- Turn tracing off around secrets: `set -x` prints every command with its values.
- Create temporary files with private permissions (`umask 077` before `mktemp`) and delete them in a cleanup trap.
- For interactive input: `read -rs password` (no echo).
- Prefer short-lived credentials (cloud role sessions, OIDC tokens) over long-lived keys.

```bash
token=$(< /run/secrets/api-token)      # read from a mounted secret file
curl --fail -H @- https://api.example.com/v1/items <<< "Authorization: Bearer $token"   # header from stdin, not argv
```

## 17. Testing and linting automation

| Language | Lint and format | Test |
|---|---|---|
| Bash | `shellcheck`, `shfmt` | `bats-core` |
| Python | `ruff` (lint and format), `mypy` (types) | `unittest`, `pytest` |
| Go | `go vet`, `gofmt`, `golangci-lint` | `go test`, `go test -race` |

A `bats` test for the template in section 8:

```bash
#!/usr/bin/env bats

@test "missing URL prints usage and exits 2" {
  run ./check-endpoint.sh
  [ "$status" -eq 2 ]
  [[ "$output" == *"Usage:"* ]]
}

@test "dry run does not make a request" {
  run ./check-endpoint.sh -n https://example.invalid
  [ "$status" -eq 0 ]
  [[ "$output" == *"dry run"* ]]
}
```

Test the failure paths deliberately: bad input, timeouts, permanent errors (which must not retry forever), and partial failures.

## 18. Automation as a product (for senior engineers)

When a script is used by many people or runs against production, treat it like a product:

| Concern | What good looks like |
|---|---|
| Ownership | A named owning team, a repository, and a support channel |
| Interface | Stable flags, `--help`, `--json` output, documented exit codes |
| Distribution | Versioned releases (container image, package, or binary), not "copy this from the wiki" |
| Safety | Dry run by default for destructive actions, scoped credentials, deletion limits |
| Review | Changes go through pull requests and tests like application code |
| Observability | Structured logs, metrics or reports, alerts on missed runs |
| Documentation | What it does, prerequisites, examples, how to recover from a failed run |

**Know when a script should become something else.** Signs: it runs for hours, needs to resume after crashes, coordinates many steps with retries and waiting, or many teams trigger it. Then a workflow engine (Temporal, Argo Workflows, AWS Step Functions), a Kubernetes controller (chapter 54), or an internal platform API (chapter 34) is a better home than a growing Bash file.

**Measure value.** Track the toil hours an automation removed and the incidents it prevented or caused (chapter 01). Remove automation nobody uses; unused automation still breaks and still holds credentials.

## 19. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Works in my terminal, fails in cron, CI, or systemd | Different `PATH`, environment, working directory, or user | Absolute paths; set variables explicitly; log `env` once to compare |
| `bad interpreter: /bin/bash^M` | Windows line endings | `dos2unix`; `.gitattributes` with `*.sh text eol=lf` |
| `unbound variable` | `set -u` and a missing variable | Provide a default `${VAR:-}` or validate inputs early |
| A pipeline failed but the script continued | No `pipefail` | `set -o pipefail` |
| Script hangs | A command waiting for input or a network call without timeout | `timeout`, `--max-time`, `< /dev/null` |
| `Argument list too long` | Too many files expanded at once | `find ... -exec cmd {} +` or `xargs` |
| Script deleted the wrong thing | Empty variable in a path, glob matched too much | `${var:?}`, dry run, allowlists, `set -u` |
| `ModuleNotFoundError` in Python | Wrong interpreter or virtual environment not used | Run `.venv/bin/python`; check `which python3` |
| `CERTIFICATE_VERIFY_FAILED` in Python | Corporate TLS proxy or private CA not trusted | Point `REQUESTS_CA_BUNDLE` or `SSL_CERT_FILE` at the right CA bundle; never `verify=False` |
| `UnicodeDecodeError` | Wrong encoding assumed | Open files with `encoding="utf-8"` (and `errors="replace"` for messy logs) |
| Go binary: `exec format error` | Built for the wrong CPU or OS | Set `GOOS` and `GOARCH` for the target |
| `x509: certificate signed by unknown authority` in a minimal container | No CA certificates in the image | Copy CA certificates into the image (chapter 07) |
| HTTP 429 errors | Rate limit exceeded | Bound concurrency, back off, respect `Retry-After` |
| Job ran twice and did work twice | No lock and no idempotency | `flock` or a lease, plus idempotent operations |
| Job silently stopped running | Nothing alerts on missing runs | Alert on "no success in N hours" |

## 20. Practice labs

### Lab 1: quoting and parameter expansion (basic)

```bash
mkdir -p /tmp/quote-lab && cd /tmp/quote-lab && touch "my report.txt" b.txt
f="my report.txt"
ls $f        # fails: two words
ls "$f"      # works
path=/var/log/nginx/access.log.1
echo "${path##*/}" "${path%/*}" "${path%.1}"
unset maybe; echo "${maybe:-default value}"
```

Predict each output before running it.

### Lab 2: jq on real JSON (basic)

Run `kubectl get pods -A -o json` (if you have a cluster) or save the sample from section 7 and answer with jq: how many items are there, which names are not Running, and print a two-column table of name and status.

### Lab 3: harden a script (intermediate)

Save the template from section 8. Run it against a working URL, an unreachable one (`http://127.0.0.1:9/`), and with no arguments. Run `shellcheck` on it, then deliberately remove the quotes around `"$url"` and see what ShellCheck reports. Write the two `bats` tests from section 17 and make them pass.

### Lab 4: a paginating Python client (intermediate)

Start a tiny fake API that returns 3 pages:

```python
# fake_api.py
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

ITEMS = [f"server-{i}" for i in range(25)]

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        start = int(q.get("page_token", ["0"])[0])
        page = ITEMS[start:start + 10]
        nxt = str(start + 10) if start + 10 < len(ITEMS) else None
        body = json.dumps({"items": page, "next_page_token": nxt}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("127.0.0.1", 8099), Handler).serve_forever()
```

Write a client using the `list_all` pattern from section 11 (with `urllib.request` if you prefer no dependencies) and confirm it returns all 25 items. Then break pagination on purpose and observe how easily the bug hides.

### Lab 5: a concurrent checker in Go (advanced)

Build the program from section 13. Run it against 20 URLs with `-parallel 2` and `-parallel 10` and compare total time. Point one URL at a black-hole address (`http://10.255.255.1/`) and confirm the timeouts keep the tool from hanging.

### Lab 6: a safe cleanup job (advanced)

Write a script that cleans files older than 7 days from `/tmp/cleanup-lab`, following section 15: dry run by default, `--apply` to delete, refuse to run outside `/tmp/cleanup-lab`, refuse to delete more than 20 files, and log every action. Test it with 30 old files (create them with `touch -d '10 days ago'`).

### Lab 7: retries with jitter (advanced)

Implement the `retry` function from section 14 and wrap a function that fails randomly 70% of the time. Log the sleep durations, then simulate 100 clients and compare a histogram of retry times with and without jitter.

## 21. Interview questions

<details><summary><b>1. (Basic) Why should you quote variables in shell scripts?</b></summary>

Unquoted variables are split on whitespace and expanded as wildcards, so a filename with a space becomes two arguments and a `*` in a value matches files. Double quotes keep the value as a single argument. Most shell bugs, and some security problems, come from missing quotes.

</details>

<details><summary><b>2. (Basic) What does <code>set -euo pipefail</code> do?</b></summary>

`-e` exits when a command fails, `-u` makes unset variables an error, and `pipefail` makes a pipeline fail if any part fails instead of only the last command. It is a safety net with exceptions (conditions, `&&`/`||` lists, `local var=$(...)`), so important commands still need explicit checks.

</details>

<details><summary><b>3. (Basic) What is the difference between <code>"$@"</code> and <code>"$*"</code>?</b></summary>

`"$@"` expands to each argument as a separate word, preserving spaces inside arguments; use it to pass arguments on. `"$*"` joins all arguments into one string separated by the first character of IFS (normally a space).

</details>

<details><summary><b>4. (Basic) When would you choose Python over Bash?</b></summary>

When the task involves parsing JSON or YAML, calling APIs, non-trivial logic or data structures, real error handling, or tests. Bash is best for short glue scripts that mostly run other commands. A Bash script that keeps growing past about a hundred lines is usually a sign to switch.

</details>

<details><summary><b>5. (Intermediate) What is idempotency, and why does it matter for automation?</b></summary>

An idempotent operation has the same effect whether it runs once or many times. Automation is re-run after timeouts, crashes, and retries, so non-idempotent steps create duplicates or failures. Use desired-state operations (`mkdir -p`, `kubectl apply`, upserts) and idempotency keys for business actions.

</details>

<details><summary><b>6. (Intermediate) How should an automation retry a failed API call?</b></summary>

Only for temporary errors (timeouts, connection resets, 429, 503) and only for operations safe to repeat. Use exponential backoff with jitter, cap the number of attempts and the total time, respect `Retry-After`, and avoid retrying at several layers at once. Permanent errors like 400 or 403 should fail immediately.

</details>

<details><summary><b>7. (Intermediate) Why use <code>subprocess.run</code> with a list instead of <code>shell=True</code>?</b></summary>

With a list, arguments go straight to the program with no shell interpretation, so spaces and special characters in values are safe and cannot inject commands. With `shell=True` and outside input, a value such as `"; rm -rf ~"` runs as a command. Add `check=True` and a `timeout`.

</details>

<details><summary><b>8. (Intermediate) A script works when you run it but fails from cron. Why?</b></summary>

Cron runs with a minimal environment: a short `PATH`, no shell profile, a different working directory and often a different shell, and no terminal. Use absolute paths, set needed variables explicitly, redirect output to a log, and test with `env -i` to reproduce the clean environment.

</details>

<details><summary><b>9. (Intermediate) How do you stop a cron job from running twice at the same time?</b></summary>

On one machine, use `flock` (`flock -n /run/lock/job.lock cmd`). On several machines, use a distributed lease (Kubernetes Lease, DynamoDB conditional write, etcd). Make the job idempotent anyway, because leases can expire while a slow run continues.

</details>

<details><summary><b>10. (Advanced) A nightly billing job ran twice and charged customers twice. How do you prevent it?</b></summary>

Give each business operation a stable idempotency key (for example customer plus billing period), record it in the same database transaction as the charge with a unique constraint, and pass it to the payment provider so it deduplicates too. A cron lock alone is not enough: it does not survive multiple machines, retries after timeouts, or a lease expiring mid-run.

</details>

<details><summary><b>11. (Advanced) What is "exponential backoff with jitter", and why the jitter?</b></summary>

Each retry waits longer (for example 0.5 s, 1 s, 2 s, 4 s, up to a cap), and jitter randomizes each wait. Without jitter, many clients that failed together retry together in synchronized waves, overloading a recovering service. "Full jitter" picks a random wait between zero and the exponential limit.

</details>

<details><summary><b>12. (Advanced) How would you design a job that deletes unused cloud resources safely?</b></summary>

Limit it to allowlisted accounts, act only on resources with explicit ownership and expiry tags, run two phases (mark and notify, then delete after a grace period), re-check each resource right before deleting, cap deletions per run, use a narrowly scoped identity, log every action, and make dry run the default.

</details>

<details><summary><b>13. (Advanced) Why is <code>context.Context</code> important in Go operations code?</b></summary>

It carries deadlines and cancellation through every function and network call, so when a request times out or the program is stopped, all work started for it stops too instead of leaking goroutines and connections. Pass it as the first argument and use request functions that accept it, such as `http.NewRequestWithContext`.

</details>

<details><summary><b>14. (Senior) When should a script become a service or controller?</b></summary>

When it runs long enough to need resuming after failures, coordinates many steps with waits and retries, holds state between runs, is triggered by many people or systems, or needs strong access control and audit. A workflow engine, a Kubernetes controller, or a platform API then provides durability and safety that a script cannot.

</details>

<details><summary><b>15. (Senior) How do you keep secrets safe in automation?</b></summary>

Fetch them at runtime from a secret manager or use short-lived federated credentials; never put them in code, command-line arguments, or logs. Turn off command tracing around them, use private temporary files cleaned up on exit, scope each job's identity to what it needs, and rotate credentials when people or systems change.

</details>

## 22. Cheat sheet

| Bash | Meaning |
|---|---|
| `set -Eeuo pipefail` | Strict mode |
| `"${var:-default}"` / `"${var:?msg}"` | Default value / required value |
| `"${path##*/}"` / `"${path%/*}"` | Basename / dirname |
| `"${arr[@]}"` | All array items, each kept intact |
| `[[ -f f ]]`, `[[ -z s ]]`, `(( n > 3 ))` | File test, empty string, arithmetic |
| `while IFS= read -r line; do ...; done < f` | Read lines safely |
| `cmd > out 2>&1` | Both outputs to a file |
| `cmd \| sudo tee FILE > /dev/null` | Write a root-owned file |
| `trap cleanup EXIT` | Always clean up |
| `timeout 60 cmd` | Bound a command's run time |
| `flock -n /run/lock/x.lock cmd` | Single instance on one host |
| `find . -name '*.log' -print0 \| xargs -0 gzip` | Null-safe bulk action |
| `shellcheck script.sh` | Find common bugs |

| jq | Meaning |
|---|---|
| `jq '.items \| length'` | Count |
| `jq -r '.items[].name'` | Raw strings |
| `jq '.items[] \| select(.status=="Running")'` | Filter |
| `jq -r '.[] \| [.a, .b] \| @tsv'` | Table output |
| `jq --arg n "$name" '.[] \| select(.name==$n)'` | Pass shell values safely |

| Python | Meaning |
|---|---|
| `subprocess.run([...], check=True, timeout=30, capture_output=True, text=True)` | Run a command safely |
| `requests.get(url, timeout=(3, 10))` | HTTP with connect and read timeouts |
| `yaml.safe_load(text)` | Parse YAML safely |
| `ThreadPoolExecutor(max_workers=8)` | Bounded concurrent I/O |
| `datetime.now(timezone.utc)` | Timezone-aware time |

| Go | Meaning |
|---|---|
| `context.WithTimeout(ctx, 30*time.Second)` | Deadline for work |
| `fmt.Errorf("doing x: %w", err)` | Wrap an error |
| `go test -race ./...` | Find data races |
| `CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build` | Static cross-compile |

## References

- [GNU Bash manual](https://www.gnu.org/software/bash/manual/bash.html)
- [ShellCheck](https://www.shellcheck.net/)
- [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html)
- [jq manual](https://jqlang.github.io/jq/manual/)
- [bats-core testing framework](https://github.com/bats-core/bats-core)
- [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html)
- [Python logging HOWTO](https://docs.python.org/3/howto/logging.html)
- [Python packaging user guide](https://packaging.python.org/en/latest/)
- [Go context package](https://pkg.go.dev/context)
- [Effective Go](https://go.dev/doc/effective_go)
- [AWS Builders' Library: timeouts, retries, and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)

---

[Index](../../README.md) · [← 04 Git](../04-git-collaboration/README.md) · [06 Builds and artifacts →](../06-builds-artifacts-dependencies/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
