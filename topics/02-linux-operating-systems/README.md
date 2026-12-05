# 02 · Linux and operating-system fundamentals

[Index](../../README.md) · [← 01 DevOps culture](../01-devops-culture/README.md) · [03 Networking, DNS, TLS →](../03-networking-dns-tls/README.md)

> **In short:** Linux runs almost every server, container, and Kubernetes node. This chapter explains how it boots, stores files, controls access, runs processes and services, manages memory and CPU, and isolates containers, then shows how to troubleshoot it.

**Before you start:** A terminal and a disposable Linux virtual machine (Ubuntu, Debian, Fedora, or a cloud VM). Some labs need root inside that VM; never practice on a shared or production server.  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [05 Scripting and automation](../05-scripting-automation/README.md) · [07 Containers](../07-containers-docker/README.md) · [44 Troubleshooting method](../44-troubleshooting-method/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [59 Linux performance](../59-linux-performance-tuning/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Everyday administration: processes, services, files, packages, and logs |
| SRE | Core | Debugging hosts under pressure: resources, signals, systemd, and the kernel |
| Platform engineer | Core | Node baselines and images for shared infrastructure |

## Contents

- [1. The big picture: what Linux does](#1-the-big-picture-what-linux-does)
- [2. How Linux boots](#2-how-linux-boots)
- [3. The filesystem layout](#3-the-filesystem-layout)
- [4. Files, inodes, and links](#4-files-inodes-and-links)
- [5. Users, groups, and permissions](#5-users-groups-and-permissions)
- [6. Processes and threads](#6-processes-and-threads)
- [7. Signals and exit codes](#7-signals-and-exit-codes)
- [8. File descriptors and limits](#8-file-descriptors-and-limits)
- [9. Services with systemd](#9-services-with-systemd)
- [10. Scheduled jobs: cron and systemd timers](#10-scheduled-jobs-cron-and-systemd-timers)
- [11. Logs: journald, syslog, and logrotate](#11-logs-journald-syslog-and-logrotate)
- [12. Installing software: package managers](#12-installing-software-package-managers)
- [13. Disks, filesystems, and LVM](#13-disks-filesystems-and-lvm)
- [14. Memory: page cache, swap, and the OOM killer](#14-memory-page-cache-swap-and-the-oom-killer)
- [15. CPU: scheduling and load average](#15-cpu-scheduling-and-load-average)
- [16. cgroups: limiting CPU, memory, and I/O](#16-cgroups-limiting-cpu-memory-and-io)
- [17. Namespaces: how containers are built](#17-namespaces-how-containers-are-built)
- [18. Security controls: capabilities, seccomp, SELinux, AppArmor](#18-security-controls-capabilities-seccomp-selinux-apparmor)
- [19. Kernel settings: sysctl and modules](#19-kernel-settings-sysctl-and-modules)
- [20. Networking on the host](#20-networking-on-the-host)
- [21. SSH: secure remote access](#21-ssh-secure-remote-access)
- [22. Time and locale](#22-time-and-locale)
- [23. Looking inside a running process](#23-looking-inside-a-running-process)
- [24. Running Linux at scale (for senior engineers)](#24-running-linux-at-scale-for-senior-engineers)
- [25. Troubleshooting guide](#25-troubleshooting-guide)
- [26. Practice labs](#26-practice-labs)
- [27. Interview questions](#27-interview-questions)
- [28. Cheat sheet](#28-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–13 are everyday essentials. Sections 14–23 explain what happens underneath; this is what separates junior from senior engineers. Section 24 covers running many servers. Sections 25–28 are for practice and revision.

## 1. The big picture: what Linux does

**What it is.** Linux is a **kernel**, the one program that controls the hardware. Everything else (your shell, a web server, Docker) runs in **user space** and asks the kernel for help through **system calls**: "open this file", "send these bytes", "start a new process". A **distribution** (Ubuntu, Debian, RHEL, Fedora, Alpine) bundles the kernel with tools, libraries, a package manager, and default settings.

**Why it matters.** Almost every DevOps problem eventually becomes a Linux question: Why did the process die? Where did the disk space go? Why is it slow?

**How it works.**

```mermaid
flowchart LR
  A[Your program] --> B[C library: glibc or musl]
  B --> C[System calls]
  C --> D[Scheduler: who gets the CPU]
  C --> E[Memory manager]
  C --> F[Filesystems]
  C --> G[Network stack]
  C --> H[Security checks]
```

| Kernel part | Its job | Tools that show it |
|---|---|---|
| Scheduler | Decides which program runs on which CPU, and for how long | `top`, `vmstat` |
| Memory manager | Gives programs memory, caches files, swaps, kills programs when memory runs out | `free`, `/proc/meminfo` |
| Filesystems | Files, folders, mounts, permissions | `ls`, `df`, `mount` |
| Network stack | Interfaces, routing, TCP/UDP, firewall | `ip`, `ss` |
| Security | Users, permissions, capabilities, SELinux/AppArmor | `id`, `ls -l`, `getenforce` |

**Distribution families you will meet:**

| Family | Examples | Package tool | Note |
|---|---|---|---|
| Debian | Debian, Ubuntu | `apt` | Very common on cloud VMs |
| Red Hat | RHEL, Fedora, Rocky, AlmaLinux, Amazon Linux | `dnf` | SELinux is on by default |
| SUSE | SLES, openSUSE | `zypper` | Common in large enterprises |
| Alpine | Alpine | `apk` | Tiny container images; uses musl instead of glibc, which occasionally changes program behavior |

**Key idea: a container is not a small virtual machine.** It is a normal Linux process that the kernel isolates (namespaces), limits (cgroups), and restricts (capabilities, seccomp). All containers on a host share one kernel. Sections 16 and 17 show how.

## 2. How Linux boots

**What happens, step by step:**

| Step | What happens | Typical failure |
|---|---|---|
| 1. Firmware (UEFI or BIOS) | Checks hardware, finds the boot disk, verifies signatures if Secure Boot is on | Wrong boot order |
| 2. Bootloader (GRUB) | Loads the kernel and a small starter filesystem called the **initramfs** | Bad kernel option, missing kernel |
| 3. Kernel | Starts drivers, then runs the initramfs | Missing driver, kernel panic |
| 4. initramfs | Finds the real root disk (even if it uses LVM, RAID, or encryption) and switches to it | Disk not found, wrong UUID |
| 5. systemd (process ID 1) | Starts everything else: mounts disks, networking, SSH, your services | Bad `/etc/fstab` line, failed service |

**Commands to investigate a boot:**

```bash
systemd-analyze                      # how long boot took
systemd-analyze blame | head -15     # slowest services
systemctl --failed                   # what failed
journalctl -b -p warning             # warnings and errors from this boot
journalctl -b -1                     # the previous boot (needs a saved journal, see section 11)
dmesg -T | tail -40                  # kernel messages with readable timestamps
cat /proc/cmdline                    # options the kernel was started with
```

**Common mistakes**
- Editing `/etc/fstab` and rebooting without testing. One bad line can stop the server in "emergency mode". Always run `sudo findmnt --verify` and `sudo mount -a` first.
- Forgetting how to reach a broken cloud VM. Know where your provider's **serial console** is, and how to attach the disk to a rescue VM, before you need it.

## 3. The filesystem layout

Linux has one tree starting at `/`. Disks are attached ("mounted") somewhere in that tree.

| Folder | What lives there | Remember |
|---|---|---|
| `/etc` | Configuration files | Manage with configuration tools, not by hand on each server |
| `/var/log` | Log files | Fills up if logs are not rotated |
| `/var/lib` | Program state: databases, Docker images, kubelet data | Often the biggest folder on a server |
| `/usr` | Installed programs and libraries | Managed by the package manager |
| `/opt`, `/usr/local` | Software installed outside the package manager | Note who owns it |
| `/home`, `/root` | User home folders | Services should not keep data here |
| `/tmp` | Temporary files | Often in RAM and wiped at reboot; `/var/tmp` survives reboots |
| `/run` | Runtime files: PID files, sockets | Recreated at every boot |
| `/proc` | Live view of processes and the kernel (not real files) | `/proc/PID/...`, `/proc/meminfo` |
| `/sys` | Live view of devices and kernel objects | `/sys/fs/cgroup`, `/sys/block` |
| `/dev` | Devices: disks, `/dev/null`, terminals | Created automatically |
| `/boot` | Kernels and the bootloader | If full, kernel updates fail |

**Paths.** An absolute path starts with `/` (`/etc/hosts`). A relative path starts from your current folder (`logs/app.log`). `.` means "here", `..` means "the folder above", `~` means your home folder.

**How the shell finds commands.** When you type `nginx`, the shell searches each folder listed in `$PATH`. To see exactly which file will run:

```bash
echo $PATH
command -v nginx      # full path of what would run
type ls               # also shows aliases and shell built-ins
```

## 4. Files, inodes, and links

**What an inode is.** Every file has an **inode**: a record holding its size, owner, permissions, timestamps, and where its data sits on disk. The file **name** is stored separately, in the folder, and simply points to the inode. A file can therefore have several names, and a name can disappear while the data lives on.

```bash
stat /etc/hostname      # inode number, size, owner, permissions, timestamps
ls -li /etc             # first column is the inode number
df -i                   # how many inodes are used on each disk
```

**Hard links versus symbolic links:**

| | Hard link | Symbolic link (symlink) |
|---|---|---|
| What it is | A second name for the same inode | A tiny file containing a path |
| Created with | `ln target name` | `ln -s target name` |
| Works across disks | No | Yes |
| Can point to a folder | No | Yes |
| If the original is deleted | Data still exists through the other name | Link breaks ("dangling") |

**Why deleting a file may not free space.** Deleting removes a *name*. The kernel frees the data only when no names remain **and** no program still has the file open. If a service keeps writing to a log you deleted, the space stays used, and `du` cannot see it. Find such files with:

```bash
sudo lsof +L1           # open files that have been deleted
```

**Running out of inodes.** Each file uses one inode. A disk full of millions of tiny files (cache folders, mail queues, build output) can run out of inodes while `df -h` still shows free space. The error is the same: "No space left on device". Check with `df -i`.

**Timestamps.** `mtime` is when the content changed, `ctime` is when the metadata (such as permissions) changed, and `atime` is when the file was last read. Backup tools and `find -mtime` rely on these.

**File types** show as the first character of `ls -l`: `-` file, `d` folder, `l` symlink, `b` disk device, `c` character device, `p` pipe, `s` socket.

## 5. Users, groups, and permissions

### Users and groups

Every process runs as a **user** (a number called a UID) and belongs to **groups** (GIDs). The `root` user (UID 0) can do almost anything. Services run as their own low-privilege users, so a bug in one service cannot read another's data.

```bash
id                       # your UID, GID, and groups
getent passwd alice      # account details, including from LDAP or SSO directories
getent group docker      # members of a group
```

Accounts live in `/etc/passwd`, password hashes in `/etc/shadow` (readable only by root), and groups in `/etc/group`.

### Read, write, execute

Each file has an **owner**, a **group**, and three sets of permissions: for the owner (**u**), the group (**g**), and everyone else (**o**).

```text
-rwxr-x---  1 app  devs  4096 Nov 29 10:00 deploy.sh
 |  |  |
 |  |  +-- others: nothing
 |  +----- group "devs": read and execute
 +-------- owner "app": read, write, execute
```

Each permission has a number: read = 4, write = 2, execute = 1. Add them up per set:

| Number | Letters | On a file | On a folder |
|---|---|---|---|
| 7 | `rwx` | read, change, run | list, add/delete files, enter |
| 6 | `rw-` | read, change | (rarely useful) |
| 5 | `r-x` | read, run | list and enter |
| 4 | `r--` | read | list names only |
| 0 | `---` | nothing | nothing |

```bash
chmod 750 deploy.sh          # owner rwx, group r-x, others nothing
chmod u+x,o-r notes.txt      # add or remove single permissions
chown app:devs deploy.sh     # change owner and group
umask                        # default "mask" for new files; 022 gives files 644 and folders 755
```

**Two rules that surprise people:**
1. To open `/a/b/file`, you need **execute** permission on the folders `/a` and `/a/b`, not just read permission on the file.
2. Deleting a file needs **write** permission on its **folder**, not on the file itself.

### Special permission bits

| Bit | Number | Effect | Example |
|---|---|---|---|
| setuid | 4000 | The program runs as its owner (often root) | `passwd` changes `/etc/shadow` |
| setgid | 2000 | On a folder: new files get the folder's group | Shared team folders |
| sticky | 1000 | On a folder: users can delete only their own files | `/tmp` (mode `1777`) |

setuid programs are a common way attackers gain root, so check them now and then:

```bash
sudo find / -xdev -perm -4000 -type f 2>/dev/null
```

### ACLs: permissions for specific people

When owner/group/others is not enough, **ACLs** add rules for individual users or groups. A `+` at the end of `ls -l` permissions means an ACL exists.

```bash
setfacl -m u:alice:rwx /srv/shared        # give alice full access
setfacl -d -m g:devs:rwx /srv/shared      # default rule inherited by new files
getfacl /srv/shared                       # show all rules
```

### sudo: borrowing root safely

`sudo` lets permitted users run specific commands as root, and logs what they ran. Edit its rules only with `visudo` (it checks syntax), preferably in files under `/etc/sudoers.d/`. Give each role only the commands it needs, and run `sudo -l` to see what you may do.

**Common mistakes**
- `chmod 777` to "fix" an access problem. It hides the real cause (wrong owner, a missing execute bit on a parent folder, an SELinux label) and lets anyone change the file.
- Running services as root because it is easier. Use a dedicated user plus a specific capability if needed (section 18).

## 6. Processes and threads

**What a process is.** A process is a running program. It has an ID (PID), a parent (PPID), its own memory, open files, a user, a current folder, and environment variables. A **thread** is a worker inside a process; threads of one process share its memory. New processes are created by copying a parent (`fork`) and then loading a new program (`exec`).

```bash
ps -eo pid,ppid,user,stat,%cpu,%mem,etime,cmd --sort=-%cpu | head   # busiest processes
pstree -p | head -30                 # who started whom
ps -eLf | wc -l                      # count threads
cat /proc/1234/status                # details for PID 1234
ls -l /proc/1234/fd                  # files it has open
cat /proc/1234/environ | tr '\0' '\n'   # its environment (root needed for other users)
```

**Process states** (the `STAT` column):

| State | Meaning | What to think |
|---|---|---|
| `R` | Running or waiting for a CPU | Normal; many of these means CPU is busy |
| `S` | Sleeping, waiting for something | Normal for idle services |
| `D` | Waiting on disk or network storage; cannot be interrupted | Many `D` processes means storage is slow or stuck |
| `T` | Stopped (paused) | Someone pressed Ctrl-Z or a debugger is attached |
| `Z` | Zombie: finished, but its parent has not collected the result | A few are harmless; thousands mean a buggy parent |

**Zombies and orphans.** When a process ends, its parent must "collect" (reap) its exit status. Until then it stays a **zombie**. You cannot kill a zombie; it is already dead. Fix or restart the **parent**. If a parent dies first, its children become **orphans** and PID 1 adopts and reaps them. This is why containers need a proper PID 1 (chapter 07).

**Background jobs.**

```bash
long-task &          # run in the background
jobs                 # list background jobs
fg %1                # bring job 1 back to the foreground
nohup long-task &    # keep running after you log out
```

On servers, run long interactive work inside `tmux` so a dropped SSH connection does not kill it.

**Priorities.** `nice -n 10 cmd` starts a command with lower CPU priority (from -20, highest, to 19, lowest). `renice` changes a running process. `ionice -c3 cmd` gives a command the lowest disk priority, which is useful for backups.

## 7. Signals and exit codes

**Signals** are messages sent to a process. The ones you need:

| Signal | Number | Normal effect | Used for |
|---|---|---|---|
| `SIGTERM` | 15 | Ask to stop | The polite way to stop anything; `kill` sends it by default |
| `SIGKILL` | 9 | Stop immediately | Last resort; the program cannot clean up |
| `SIGINT` | 2 | Stop | What Ctrl-C sends |
| `SIGHUP` | 1 | Stop | Many services treat it as "reload your config" |
| `SIGQUIT` | 3 | Stop and dump core | Java prints a thread dump |
| `SIGSEGV` | 11 | Crash | The program accessed invalid memory |
| `SIGPIPE` | 13 | Stop | Writing to a closed pipe or connection |
| `SIGSTOP` / `SIGCONT` | 19 / 18 | Pause / resume | Cannot be blocked |
| `SIGUSR1` / `SIGUSR2` | 10 / 12 | Program-specific | For example, "reopen log files" |

```bash
kill 1234              # send SIGTERM
kill -9 1234           # send SIGKILL (last resort)
pkill -HUP -x nginx    # signal by exact program name
kill -l                # list all signals
```

**Graceful shutdown** means: send SIGTERM, let the program finish current work and save state, and send SIGKILL only if it has not exited after a timeout. systemd does this with `TimeoutStopSec=`, Kubernetes with `terminationGracePeriodSeconds`. Using `kill -9` first can corrupt files and destroys the evidence the program would have logged.

**Exit codes** tell you how a program ended. Check the last one with `echo $?`.

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | General error |
| 2 | Wrong usage or bad arguments |
| 126 | Found the file, but it is not executable |
| 127 | Command not found |
| 128 + N | Killed by signal number N |
| 130 | Killed by SIGINT (Ctrl-C) |
| 137 | Killed by SIGKILL: often the out-of-memory killer, sometimes `kill -9` or a timeout |
| 139 | Crashed with SIGSEGV |
| 143 | Stopped by SIGTERM |

Exit code 137 suggests, but does not prove, an out-of-memory kill. Confirm with the kernel log (section 14).

## 8. File descriptors and limits

**What they are.** Every open file, network connection, and pipe is a **file descriptor**, a small number the process uses to refer to it. 0 is input (stdin), 1 is output (stdout), 2 is errors (stderr). A busy proxy or database can hold tens of thousands.

```bash
ls /proc/1234/fd | wc -l                 # how many PID 1234 has open
grep 'open files' /proc/1234/limits      # its limit
cat /proc/sys/fs/file-nr                 # system-wide: in use, free, maximum
```

**"Too many open files"** means a process hit its limit. First check whether the count keeps growing (a leak: the program forgets to close connections) or is simply high for the workload. For a service, raise the limit in its systemd unit with `LimitNOFILE=65536`.

**Common mistake:** editing `/etc/security/limits.conf` for a service. That file applies to user logins, not to services started by systemd.

## 9. Services with systemd

### Units

systemd starts and supervises everything after boot. Each thing it manages is a **unit**:

| Unit type | What it is |
|---|---|
| `.service` | A program to run and keep running |
| `.timer` | A schedule that starts a service (like cron) |
| `.socket` | A port that starts a service when someone connects |
| `.target` | A group of units, such as `multi-user.target` (the normal running state) |
| `.mount` | A mounted filesystem (generated from `/etc/fstab`) |
| `.slice` | A resource group for limits (section 16) |

Unit files come from packages in `/usr/lib/systemd/system/`. Your own units and changes go in `/etc/systemd/system/`, which takes priority. To change a packaged unit, do not edit it; create a **drop-in** override:

```bash
sudo systemctl edit nginx        # opens an override file for your changes
systemctl cat nginx              # shows the unit plus all overrides
sudo systemctl daemon-reload     # needed after editing unit files by hand
```

### A service file, explained

```ini
[Unit]
Description=Example API
After=network-online.target
Wants=network-online.target

[Service]
# Run as an unprivileged user.
User=example
Group=example
# Optional file of KEY=value settings; the leading "-" means "ignore if missing".
EnvironmentFile=-/etc/example/api.env
ExecStart=/opt/example/bin/api --config /etc/example/api.yaml
# Consider the service started once the program has launched successfully.
Type=exec
# Restart after crashes, waiting 5 seconds between attempts.
Restart=on-failure
RestartSec=5s
# Allow 30 seconds for a graceful stop before SIGKILL.
TimeoutStopSec=30s
LimitNOFILE=65536
# Creates /var/lib/example owned by the service user.
StateDirectory=example
# Hardening: each line removes an ability the service should not need. Test after each change.
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/var/lib/example

[Install]
WantedBy=multi-user.target
```

systemd only treats `#` as a comment at the start of a line, so never put a comment after a value.

**Type=** tells systemd when the service counts as "started":

| Type | Started when | Use for |
|---|---|---|
| `exec` | The program launched successfully | Most new services (a wrong path fails immediately) |
| `simple` | The process was created | The default; similar, but reports errors later |
| `notify` | The program reports "I'm ready" | Programs that support systemd notification |
| `forking` | The launcher process exits | Old-style daemons that background themselves |
| `oneshot` | The program finishes | Setup scripts and timer jobs |

**Restart and crash loops.** With `Restart=on-failure`, systemd restarts a crashed service. If it crashes too often in a short time, systemd gives up with "start request repeated too quickly". Find the *first* error in the log, fix it, then run `systemctl reset-failed NAME`.

**Ordering is not the same as depending.** `After=db.service` only says "if both are starting, start me after db". It does not start db. `Wants=db.service` (soft) or `Requires=db.service` (hard) actually pulls it in. To depend on something *and* start after it, use both lines.

### Everyday commands

```bash
systemctl status api                 # state, PID, recent log lines
sudo systemctl start|stop|restart api
sudo systemctl reload api            # re-read config without a restart (if supported)
sudo systemctl enable --now api      # start now and at every boot
sudo systemctl disable api           # do not start at boot
sudo systemctl mask api              # block it from starting at all
systemctl --failed                   # everything that failed
systemctl list-dependencies api
systemd-analyze verify /etc/systemd/system/api.service   # check a unit file for errors
systemd-analyze security api         # how well sandboxed the service is
```

**Run a one-off command with limits.** `systemd-run` starts a temporary unit, so the command gets logging and resource limits:

```bash
sudo systemd-run --unit=cleanup --property=MemoryMax=256M /usr/local/bin/cleanup.sh
journalctl -u cleanup
```

## 10. Scheduled jobs: cron and systemd timers

### cron

Each line is `minute hour day-of-month month day-of-week command`:

```text
# Every day at 02:30
30 2 * * *     /usr/local/bin/backup.sh >> /var/log/backup.log 2>&1
# Every 5 minutes on weekdays, never two copies at once
*/5 * * * 1-5  /usr/bin/flock -n /run/lock/sync.lock /usr/local/bin/sync.sh
```

Edit your own jobs with `crontab -e`; system jobs go in `/etc/cron.d/`. Cron runs with a minimal environment, so use full paths, redirect output to a log, and use `flock` to stop overlapping runs.

### systemd timers

A timer is two small files. The job:

```ini
# /etc/systemd/system/report.service
[Unit]
Description=Nightly report export

[Service]
Type=oneshot
User=report
ExecStart=/opt/report/bin/export --date yesterday
```

The schedule:

```ini
# /etc/systemd/system/report.timer
[Unit]
Description=Run the nightly report export

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true
RandomizedDelaySec=10m

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl enable --now report.timer
systemctl list-timers                     # next and last run times
systemd-analyze calendar 'Mon..Fri 09:00' # test a schedule expression
journalctl -u report.service
```

| | cron | systemd timer |
|---|---|---|
| Missed runs (server was off) | Skipped | `Persistent=true` runs it once at boot |
| Logs | You redirect them | Automatic, per job, in the journal |
| Resource limits and sandboxing | No | Yes, like any service |
| Prevent overlapping runs | Use `flock` | Built in for `oneshot` services |
| Spread load across servers | Manual | `RandomizedDelaySec=` |

Neither tool guarantees a job runs exactly once across *several* servers. That needs a lock or idempotent job design (chapter 05).

## 11. Logs: journald, syslog, and logrotate

### journald

systemd collects logs from every service, plus kernel messages, into the **journal**.

```bash
journalctl -u api                      # one service
journalctl -u api -f                   # follow live
journalctl -u api --since '1 hour ago'
journalctl -b                          # since this boot
journalctl -p err -b                   # only errors and worse
journalctl -k                          # kernel messages
journalctl -u api -o json-pretty -n 3  # see all fields of each entry
journalctl --disk-usage
sudo journalctl --vacuum-time=14d      # delete entries older than 14 days
```

By default on some systems the journal is kept only in memory and lost at reboot, which loses exactly the evidence you need after a crash. Keep it on disk by creating `/var/log/journal` or setting `Storage=persistent` in `/etc/systemd/journald.conf`, and cap its size with `SystemMaxUse=`.

### Classic log files

Many systems also run **rsyslog**, which writes text files such as `/var/log/syslog` or `/var/log/messages` (general), `/var/log/auth.log` or `/var/log/secure` (logins and sudo), and can forward logs to a central server.

### logrotate

Programs that write their own log files need rotation, or they fill the disk.

```text
/var/log/example/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 example example
    postrotate
        systemctl kill -s USR1 example.service >/dev/null 2>&1 || true
    endscript
}
```

This keeps 14 days of compressed logs, creates a fresh file, and tells the program (with `USR1`) to start writing to it. The alternative, `copytruncate`, copies and then empties the file. It works for programs that cannot reopen logs but can lose a few lines.

**Simplest approach for new services:** write logs to standard output, let the journal capture them, and ship them to a central system (chapter 27).

## 12. Installing software: package managers

| Task | Debian / Ubuntu | RHEL / Fedora | Alpine |
|---|---|---|---|
| Refresh the package list | `apt update` | `dnf makecache` | `apk update` |
| Install | `apt install nginx` | `dnf install nginx` | `apk add nginx` |
| Upgrade everything | `apt upgrade` | `dnf upgrade` | `apk upgrade` |
| Remove | `apt remove nginx` | `dnf remove nginx` | `apk del nginx` |
| Which package owns a file | `dpkg -S /usr/sbin/nginx` | `rpm -qf /usr/sbin/nginx` | `apk info --who-owns /usr/sbin/nginx` |
| List a package's files | `dpkg -L nginx` | `rpm -ql nginx` | `apk info -L nginx` |
| Available versions | `apt-cache policy nginx` | `dnf list --showduplicates nginx` | `apk policy nginx` |
| Keep a version fixed | `apt-mark hold nginx` | `dnf versionlock add nginx` | pin in `/etc/apk/world` |
| History / undo | `/var/log/apt/history.log` | `dnf history`, `dnf history undo N` | none |

**Repositories and trust.** Packages are signed. Your system trusts only repositories whose signing keys you installed. On current Debian and Ubuntu, put a third-party key in `/etc/apt/keyrings/` and reference it with `signed-by=` in the repository line, so that key is trusted for that repository only.

**Updates that need a restart.** Updating a library or the kernel does not change programs already running. Restart affected services, or reboot for kernel updates. Check with `/var/run/reboot-required` (Debian/Ubuntu) or `dnf needs-restarting -r` (RHEL family).

## 13. Disks, filesystems, and LVM

### See what you have

```bash
lsblk -f        # disks, partitions, filesystem types, UUIDs, mount points
df -hT          # space used per mounted filesystem
df -i           # inodes used
findmnt         # mount tree with options
du -xh --max-depth=1 / | sort -h    # biggest folders on the root filesystem
```

### Mounting with /etc/fstab

Device names such as `/dev/sdb` can change between boots, so mount by **UUID**:

```text
# device                                    mount  type  options                                   dump fsck
UUID=0f3c6c7e-8d6a-4f0e-9b7e-3a1d2c4b5a69   /data  xfs   defaults,noatime,nofail,x-systemd.device-timeout=30s  0  2
```

- `noatime`: do not write a timestamp on every read (less disk work).
- `nofail`: boot normally even if this disk is missing. Use it for every non-essential disk.
- `x-systemd.device-timeout=30s`: wait at most 30 seconds for the disk.

**Always test before rebooting:** `sudo findmnt --verify && sudo mount -a`.

### Choosing a filesystem

| Filesystem | Good for | Watch out for |
|---|---|---|
| ext4 | General use; can shrink (while unmounted) | Reserves 5% for root by default (`tune2fs -m` changes it) |
| XFS | Large files and heavy parallel I/O; RHEL default | Cannot shrink |
| btrfs | Snapshots, checksums, compression | Learn its space reporting before relying on it |
| ZFS | Checksums, snapshots, replication | Installed separately on most distributions |
| tmpfs | Fast temporary data in RAM | Uses memory; gone at reboot |

### LVM: flexible disk space

LVM stacks disks into a pool and carves volumes from it:

```mermaid
flowchart LR
  A[Disks: physical volumes] --> B[Volume group: the pool]
  B --> C[Logical volume: app]
  B --> D[Logical volume: logs]
```

Its biggest benefit is growing space while the system runs. A typical cloud task, "the data disk is full":

```bash
# 1. Take a snapshot of the volume in your cloud console.
# 2. Make the cloud disk bigger in the console, then on the VM:
sudo growpart /dev/nvme1n1 1                   # grow partition 1 to the new disk size
sudo pvresize /dev/nvme1n1p1                   # tell LVM the disk grew
sudo lvextend -r -l +100%FREE /dev/data/app    # grow the volume and (-r) its filesystem
df -h /srv/app                                 # confirm
```

Without LVM, grow the partition and then the filesystem: `sudo resize2fs /dev/DEVICE` for ext4 or `sudo xfs_growfs /mountpoint` for XFS.

### Going deeper: what happens when a program writes a file

1. `write()` copies data into memory (the **page cache**) and returns immediately. The data is not on disk yet.
2. The kernel flushes these "dirty" pages to disk in the background a few seconds later.
3. The filesystem records changes in a journal, so a crash does not corrupt its structure.
4. The block layer queues requests to the device.

A program that must not lose data (a database) calls `fsync()`, which waits until the data is really on disk. That is why `fsync` speed largely determines database write speed.

```bash
iostat -xz 1        # per disk: r/s, w/s, r_await/w_await (latency in ms), aqu-sz (queue)
```

On modern SSDs and cloud volumes, `%util` near 100% does not necessarily mean the disk is maxed out, because they handle many requests in parallel. Watch latency (`await`) instead.

**Common mistakes**
- Mounting by `/dev/sdX` name instead of UUID.
- Growing the cloud disk but forgetting to grow the partition and filesystem.
- Ignoring disk growth until it is at 95%. Alert on the growth rate, with enough time to act.

## 14. Memory: page cache, swap, and the OOM killer

### Reading memory correctly

```text
$ free -m
               total        used        free      shared  buff/cache   available
Mem:           15869        6120         412         210        9337        9180
Swap:           2047          12        2035
```

Only 412 MB is "free", yet this server is fine: **available** is 9180 MB. Linux uses spare RAM to cache files (**buff/cache**) and gives it back instantly when programs need it. Look at `available`, never at `free`.

| Term | Meaning |
|---|---|
| Page cache | File data kept in RAM to make reads fast. Reclaimable |
| Anonymous memory | A program's own data (heap, stack). Can only move to swap |
| RSS | Memory a process currently has in RAM (counts shared libraries in full) |
| VSZ | Memory a process has reserved; usually much larger than what it uses |
| Swap | Disk space used to hold memory pages that have not been touched recently |

Useful fields in `/proc/meminfo`: `MemAvailable` (what you can still use), `Cached` (file cache), `AnonPages` (program data), `Dirty` (data waiting to be written to disk), and `Slab` (kernel caches).

### Virtual memory in one paragraph

Each process sees its own private address space, split into pages (usually 4 KB). The kernel maps those pages to real RAM only when the process touches them. Touching a page that is not mapped yet is a **page fault**: a *minor* fault is cheap (the page is already in RAM), a *major* fault means reading from disk and is slow. Lots of major faults mean the system is short of memory.

### Overcommit: why malloc rarely fails

Linux lets programs reserve more memory than exists, betting they will not use all of it. This is controlled by `vm.overcommit_memory` (0 = guess, the default; 1 = always allow; 2 = strict). The consequence: a program does not fail when it *asks* for memory; it can get killed later when it *uses* it.

### The OOM killer

When memory truly runs out, the kernel's **out-of-memory (OOM) killer** picks a process and kills it, usually the one using the most memory. Its score can be adjusted per process with `oom_score_adj` (-1000 means never kill, 1000 means kill first).

There are two kinds, and telling them apart matters:

| | Whole-host OOM | Limit (cgroup) OOM |
|---|---|---|
| Cause | The entire server ran out | A service or container hit its own memory limit |
| Host memory | Exhausted | Can be mostly free |
| Kernel log says | `Out of memory: Killed process ...` | `Memory cgroup out of memory: Killed process ...` |
| Typical example | Too many services on one VM | A Kubernetes pod showing `OOMKilled` |

```bash
dmesg -T | grep -iE 'out of memory|killed process'
journalctl -k | grep -i oom
```

### Swap

Swap holds memory pages that have not been used for a while, freeing RAM for active work. A little swap use is normal. Constant swapping in and out (**thrashing**) is the problem, and it shows as high `si`/`so` numbers in `vmstat 1`. `vm.swappiness` controls how eagerly the kernel swaps.

### Going deeper

- **Transparent Huge Pages (THP)** use 2 MB pages to speed up memory access, but background work to create them can cause latency spikes. Some databases ask for THP to be set to `madvise` or `never` (`/sys/kernel/mm/transparent_hugepage/enabled`). Follow your database's own documentation.
- **NUMA.** Servers with several CPU sockets have memory "closer" to each socket. Reaching the far memory is slower. `numactl --hardware` shows the layout. Large databases care; most services do not.

**Common mistakes**
- Treating low "free" memory as a problem.
- Adding RAM to fix a container being OOMKilled. Its own limit is what it hits (section 16).

## 15. CPU: scheduling and load average

### How CPU time is shared

The **scheduler** gives every runnable thread a fair share of CPU time, adjusted by its nice value. Each CPU has a queue of threads waiting to run. Since kernel 6.6 the default scheduler is called EEVDF (it replaced the older CFS); both aim for fairness.

### Load average explained

`uptime` shows three numbers, the average number of tasks that wanted to run over the last 1, 5, and 15 minutes:

```text
$ uptime
 10:02:11 up 12 days,  3:41,  2 users,  load average: 7.85, 6.10, 4.02
```

Compare the load with the number of CPUs (`nproc`). On 8 CPUs, a load of 8 means roughly full. Here the load is rising (7.85 now versus 4.02 fifteen minutes ago).

**The catch:** Linux also counts tasks stuck waiting on disk (`D` state). A server waiting on a slow disk or a hung network share can show a load of 50 while its CPUs are idle.

```bash
nproc                                   # number of CPUs
ps -eo state,pid,cmd | awk '$1=="D"'    # tasks stuck waiting on I/O
```

### Where CPU time goes

`top`, `vmstat`, and `mpstat` split CPU time into categories:

| Field | Meaning | If high |
|---|---|---|
| `us` | Running your programs | Profile the program (chapter 27) |
| `sy` | Kernel work for programs | Many system calls, networking, or locking |
| `wa` | Idle, waiting for disk | Disk is slow; this time is *not* CPU work |
| `si` | Handling network interrupts | Heavy network traffic (chapter 59) |
| `st` | "Steal": the hypervisor gave your CPU to another VM | Noisy neighbors, or a burstable VM out of credits |

```bash
mpstat -P ALL 1 3     # per CPU: is one CPU at 100% while others idle?
pidstat 1 3           # which processes use CPU
pidstat -w 1 3        # context switches per process
```

A single-threaded program can max out one CPU while the server looks only 12% busy overall on 8 CPUs. Always check per-CPU numbers.

## 16. cgroups: limiting CPU, memory, and I/O

### What cgroups are

**Control groups (cgroups)** put processes into groups and apply limits to each group: "this service may use at most 1 CPU and 512 MB of memory". systemd puts every service in its own group, and Docker and Kubernetes create a group for every container. Modern distributions use **cgroup v2**, mounted at `/sys/fs/cgroup`.

```bash
stat -fc %T /sys/fs/cgroup       # "cgroup2fs" means v2
cat /proc/self/cgroup            # which group your shell is in
systemd-cgls                     # tree of groups and their processes
systemd-cgtop                    # live usage per group
```

### The files that matter

Each group is a folder, for example `/sys/fs/cgroup/system.slice/api.service/`:

| File | Meaning |
|---|---|
| `cpu.max` | CPU limit as "quota period" in microseconds. `50000 100000` = half a CPU. `max 100000` = no limit |
| `cpu.weight` | Share of CPU when there is competition (default 100) |
| `cpu.stat` | Usage, plus how often the group was **throttled** (`nr_throttled`, `throttled_usec`) |
| `memory.max` | Hard memory limit. Going over it triggers an OOM kill inside the group |
| `memory.high` | Soft limit. The group is slowed down and squeezed, but not killed |
| `memory.current` | Memory used now (includes the group's file cache) |
| `memory.events` | Counters, including `oom_kill` |
| `io.max` | Disk limits per device: read/write bytes and operations per second |
| `pids.max` | Maximum number of processes and threads |

With systemd, set limits on a service instead of writing files by hand:

```ini
[Service]
MemoryHigh=400M
MemoryMax=512M
CPUQuota=150%
TasksMax=512
```

### CPU throttling: a hidden cause of slowness

A CPU limit is a budget per time slice (usually 100 ms). If a service has 1 CPU of quota and runs 8 threads at once, it spends its whole 100 ms budget in about 12.5 ms, then is frozen for the remaining 87.5 ms. Average CPU use looks low, yet requests stall. Check it:

```bash
cat /sys/fs/cgroup/system.slice/api.service/cpu.stat
# nr_periods 12000
# nr_throttled 3100        <- throttled in about a quarter of all time slices
```

Kubernetes CPU limits work the same way (chapter 08).

### Pressure: how much work is waiting

**PSI (pressure stall information)** reports the percentage of time tasks were stuck waiting for CPU, memory, or disk. It measures the *pain*, not just how busy something is.

```text
$ cat /proc/pressure/memory
some avg10=4.21 avg60=2.10 avg300=0.80 total=128734512
full avg10=1.02 avg60=0.40 avg300=0.12 total=22876101
```

`some` = at least one task was waiting; `full` = all tasks were waiting at once. The averages cover the last 10, 60, and 300 seconds. Each group has its own `cpu.pressure`, `memory.pressure`, and `io.pressure` files.

## 17. Namespaces: how containers are built

### What namespaces are

A **namespace** gives a process its own private view of one part of the system. Combine several and the process appears to be on its own machine. That is a container.

| Namespace | The process gets its own... | Example |
|---|---|---|
| `pid` | Process numbers | The container's main process is PID 1 |
| `mnt` | List of mounted filesystems | The container sees its own root `/` |
| `net` | Network interfaces, IPs, routes, ports | Each pod has its own `eth0` |
| `uts` | Hostname | Each container has its own hostname |
| `ipc` | Shared memory | No shared memory with other containers |
| `user` | User IDs | Root inside can be a normal user outside |
| `cgroup` | View of cgroups | The container sees its own group as the top |

### Try it

```bash
# A shell that thinks it is PID 1 and sees no other processes:
sudo unshare --pid --fork --mount-proc bash -c 'ps -ef'

# A shell with its own empty network (only a loopback interface):
sudo unshare --net bash -c 'ip link'

# See all namespaces on the host:
lsns
```

### Debugging inside a container with no tools

Minimal container images often have no shell, `ps`, or `ss`. From the host you can run your own tools *inside* the container's namespace:

```bash
PID=$(pgrep -f my-server | head -1)          # host PID of the container's process
sudo nsenter -t "$PID" -n ss -tlnp           # its listening ports, using the host's ss
sudo nsenter -t "$PID" -n ip addr            # its network interfaces
```

### What a container really is

**container = namespaces (what it can see) + cgroups (how much it can use) + capabilities and seccomp (what it is allowed to do) + an image filesystem.**

What is **not** isolated: the kernel itself. A kernel bug, a kernel panic, or a container running in privileged mode can affect every container on the host.

## 18. Security controls: capabilities, seccomp, SELinux, AppArmor

### Capabilities: root split into pieces

Instead of all-or-nothing root, Linux divides root's powers into **capabilities**. Give a program only the one it needs.

| Capability | Allows | Risk |
|---|---|---|
| `CAP_NET_BIND_SERVICE` | Listening on ports below 1024 | Low |
| `CAP_NET_RAW` | Raw packets (ping, packet capture) | Can sniff or fake traffic |
| `CAP_NET_ADMIN` | Changing interfaces, routes, firewall | Can take over the network |
| `CAP_SYS_PTRACE` | Inspecting other processes | Can read their memory and secrets |
| `CAP_DAC_OVERRIDE` | Ignoring file permissions | Can read or write any file |
| `CAP_SYS_ADMIN` | Mounting and many admin tasks | Nearly full root |

```bash
grep Cap /proc/1234/status           # capabilities as hex masks
capsh --decode=00000000a80425fb      # translate a mask into names
getcap /usr/bin/ping                 # capabilities attached to a program file
sudo setcap cap_net_bind_service=+ep /opt/app/bin/server   # allow port 443 without root
```

**no_new_privs** (`NoNewPrivileges=yes` in systemd, `no-new-privileges` in Docker) stops a process from gaining more power later, for example through setuid programs.

### seccomp: limiting system calls

**seccomp** blocks system calls a program should never use. Docker applies a default seccomp profile to every container; in Kubernetes you switch it on with `seccompProfile: type: RuntimeDefault` in the pod's security settings (or as a kubelet-wide default); systemd offers `SystemCallFilter=@system-service`. A blocked call makes the program fail or exit with code 159 (signal SIGSYS).

### SELinux (RHEL, Fedora, Rocky, Amazon Linux)

SELinux labels every file and process and only allows combinations the policy permits. Even root inside a confined service cannot break the rules. Most SELinux problems are **wrong labels**, typically after moving files to a new folder.

```bash
getenforce                                          # Enforcing / Permissive / Disabled
ls -Z /var/www/html                                 # file labels
ps -eZ | grep httpd                                 # process labels
sudo ausearch -m AVC -ts recent | audit2why         # recent denials, explained
sudo semanage fcontext -a -t httpd_sys_content_t '/srv/www(/.*)?'   # labeling rule for a new folder
sudo restorecon -Rv /srv/www                        # apply the rule
sudo setsebool -P httpd_can_network_connect on      # switch on a documented permission
sudo semanage port -a -t http_port_t -p tcp 8081    # allow a web server on port 8081
```

### AppArmor (Ubuntu, Debian, SUSE)

AppArmor uses per-program profiles based on file paths.

```bash
sudo aa-status                        # loaded profiles and their mode
sudo dmesg | grep 'apparmor="DENIED"' # denials
sudo aa-complain /etc/apparmor.d/usr.sbin.nginx   # log instead of block while you fix it
sudo apparmor_parser -r /etc/apparmor.d/usr.sbin.nginx   # reload after editing
```

**Common mistake:** disabling SELinux or AppArmor to make an app work. The denial tells you exactly what the app tried to do. Fix the label, boolean, port, or profile instead. If you need to experiment, make only that one program permissive and undo it afterward.

## 19. Kernel settings: sysctl and modules

### sysctl

Kernel settings live under `/proc/sys/` and are changed with `sysctl`:

```bash
sysctl net.core.somaxconn                      # read a setting
sudo sysctl -w net.core.somaxconn=4096         # change it now (lost at reboot)
echo 'net.core.somaxconn = 4096' | sudo tee /etc/sysctl.d/90-backlog.conf
sudo sysctl --system                           # load saved settings
```

Settings people commonly change:

| Setting | Why | Careful |
|---|---|---|
| `fs.inotify.max_user_watches` | File watchers (IDEs, log agents, kubelet) run out | Uses kernel memory |
| `vm.max_map_count` | Elasticsearch and OpenSearch require 262144 | Only for software that needs it |
| `net.core.somaxconn` | Larger queue for incoming connections | The program's own setting must also be raised |
| `net.ipv4.ip_local_port_range` | More ports for many outgoing connections | Do not overlap ports your services listen on |
| `vm.swappiness` | How eagerly to swap | Defaults suit most servers |
| `net.ipv4.ip_forward` | Let the host route traffic (VPN gateways, Kubernetes nodes) | Pair with firewall rules |

Many `net.*` settings belong to a network namespace, so a container or pod can have its own values. Chapter 59 covers tuning in depth. **Rule:** change a setting only when a measurement shows you need to, and write down why.

### Kernel modules

Drivers and optional features are **modules** that load into the kernel.

```bash
lsmod                       # loaded modules
modinfo overlay             # details of one module
sudo modprobe br_netfilter  # load one (with its dependencies)
```

Files in `/etc/modprobe.d/` set module options or block modules you never want loaded.

## 20. Networking on the host

Chapter 03 explains networking fully. These are the host commands you will use every day:

```bash
ip -br addr                  # interfaces and their IP addresses
ip route                     # routing table; "default via ..." is the gateway
ip route get 192.0.2.10      # which interface and source IP a packet to that address would use
ss -tulpn                    # listening ports and the programs behind them (use sudo to see all)
ss -tanp state established   # open connections
ss -s                        # summary, including TIME_WAIT counts
getent hosts example.com     # resolve a name the same way programs do
resolvectl status            # DNS servers per interface (systemd-resolved systems)
```

**Listening address matters.** A service on `127.0.0.1:8080` accepts connections only from the same machine. On `0.0.0.0:8080` it accepts them from any network. "It works on the server but not from my laptop" is very often this, or a firewall (chapter 56).

Ports below 1024 need root or `CAP_NET_BIND_SERVICE`.

## 21. SSH: secure remote access

### Keys instead of passwords

```bash
ssh-keygen -t ed25519 -C "alice@laptop"           # create a key pair
ssh-copy-id -i ~/.ssh/id_ed25519.pub alice@server # install the public key on a server
```

Permissions must be strict or SSH ignores the key: `~/.ssh` must be `700`, `~/.ssh/authorized_keys` must be `600`.

### A client config that saves typing

```text
# ~/.ssh/config
Host bastion
    HostName bastion.example.internal
    User alice
    IdentityFile ~/.ssh/id_ed25519
    IdentitiesOnly yes

Host app-*.example.internal
    User alice
    ProxyJump bastion
    IdentityFile ~/.ssh/id_ed25519
    IdentitiesOnly yes
```

Now `ssh app-01.example.internal` hops through the bastion automatically. `ProxyJump` is safer than agent forwarding (`ForwardAgent yes`), which lets anyone with root on the middle server use your keys while you are connected.

### Hardening the SSH server

In `/etc/ssh/sshd_config` (or a file in `/etc/ssh/sshd_config.d/`):

```text
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
AllowGroups ssh-users
MaxAuthTries 3
```

Before reloading, test the file with `sudo sshd -t`, and **keep your current session open** until a new login works. Otherwise one typo can lock you out.

### Useful extras

```bash
ssh -L 5432:db.internal:5432 bastion    # reach a private database at localhost:5432
rsync -avz ./site/ server:/srv/www/     # copy files efficiently (resumable, only changes)
ssh -vvv server                         # debug a slow or failing login
```

**Host key warnings.** "REMOTE HOST IDENTIFICATION HAS CHANGED" means either the server was rebuilt (update `~/.ssh/known_hosts` deliberately) or someone is intercepting the connection. Never turn off host key checking to silence it.

At scale, managing keys by hand does not work. Use short-lived SSH certificates (chapter 60) or your cloud provider's session service (chapter 56).

## 22. Time and locale

**Why time matters.** TLS certificates, Kerberos logins (which fail after about 5 minutes of clock difference), login tokens, log correlation, and databases all depend on accurate clocks.

```bash
timedatectl             # is the clock synchronized? which time zone?
chronyc tracking        # how far off the clock is
chronyc sources -v      # which time servers are used
```

Run servers in **UTC** and convert to local time only for display. Set a UTF-8 locale (for example `LANG=C.UTF-8` in containers), because sorting, text matching, and file decoding change with the locale.

## 23. Looking inside a running process

### strace: what is it actually doing?

`strace` shows every system call a process makes. It answers "which config file is it reading?", "why permission denied?", and "is it stuck connecting?".

```bash
sudo strace -f -tt -T -p 1234 -o /tmp/trace.txt   # -f threads, -tt timestamps, -T time per call
grep -E 'ENOENT|EACCES|ECONNREFUSED' /tmp/trace.txt | head   # missing files, denied access, refused connections
sudo strace -c -p 1234                            # summary of calls (stop with Ctrl-C)
strace -e trace=openat ./myprogram 2>&1 | grep config     # which config files a program opens
```

`strace` slows the target down a lot. On busy production processes, prefer lighter tools such as `perf trace` or bpftrace (chapters 27 and 59).

### lsof and /proc

```bash
sudo lsof -p 1234          # everything PID 1234 has open
sudo lsof -i :8080         # who is using port 8080
sudo lsof +L1              # deleted files still held open
sudo fuser -vm /mnt/data   # who keeps a mount busy ("target is busy")
cat /proc/1234/limits      # its resource limits
sudo cat /proc/1234/stack  # where in the kernel it is waiting (useful for D-state tasks)
cat /proc/1234/io          # bytes it has read and written
coredumpctl list           # recent crashes captured by systemd
```

## 24. Running Linux at scale (for senior engineers)

### Keep the fleet simple and current

- Support only a few distributions and versions, with a calendar of end-of-life dates. Those dates arrive on schedule: CentOS Linux 7 reached end of life in June 2024 and left many companies without security updates. Start migrations 12–18 months early.
- Build servers from **images** (chapter 17) that already contain your hardening baseline, monitoring agent, and time sync. Avoid configuring servers by hand.
- For container hosts, consider minimal "immutable" operating systems (Bottlerocket, Flatcar, Talos, Fedora CoreOS). They have read-only system files and update atomically, so they cannot drift.

### Patch like a pipeline

1. Set deadlines by risk: internet-facing servers and actively exploited bugs first.
2. Roll out in waves: a few canary servers, then a small percentage, then everyone, checking health between waves.
3. Plan reboots so capacity holds: drain and replace nodes, or reboot in rolling batches.
4. Use kernel live patching only as a bridge until the next reboot.
5. Report automatically: package versions, pending reboots, and time-to-patch per server.

### Control access

- No shared accounts. People log in with their own identity, ideally through short-lived SSH certificates or a cloud session service, so access ends when someone leaves.
- Log privileged commands centrally. Keep a tested "break-glass" emergency account that alerts when used.

### Measure every host

Collect CPU, memory and memory pressure, disk space and inode use (alert on growth rate), file descriptor use, network errors, clock offset, and hardware errors (memory, disks). Chapter 26 shows how.

### Tune only with evidence

Default kernel settings suit most workloads. Many companies carry sysctl files copied from old blog posts that nobody can explain. Change one setting at a time under realistic load, record the reason and owner, and remove settings that no longer help.

### Server readiness checklist

| Area | What "ready" looks like |
|---|---|
| Ownership | In the inventory, with an owning team and purpose |
| Lifecycle | Supported OS version, known end-of-life date, assigned patch wave |
| Build | Created from a versioned image or configuration code |
| Security | Hardening baseline applied, SELinux/AppArmor enforcing, no shared logins |
| Time | Clock synchronized and monitored |
| Logs | Journal kept on disk or shipped centrally |
| Monitoring | Metrics and alerts with owners |
| Services | Restart policy, limits, graceful stop; a reboot has been tested |
| Data | Backups and a tested restore, if the server holds data (chapter 47) |
| Recovery | Runbook, including how to reach the console |

## 25. Troubleshooting guide

### First 60 seconds on a slow or unhealthy server

Look before you change anything. This read-only sequence is based on a well-known checklist from Netflix's performance team. `mpstat`, `pidstat`, `iostat`, and `sar` come from the `sysstat` package.

```bash
uptime                       # load: rising or falling?
dmesg -T | tail -40          # out-of-memory kills, disk errors, network resets
journalctl -p err -b | tail -40
vmstat 1 5                   # r = waiting for CPU, b = blocked on I/O, si/so = swapping
mpstat -P ALL 1 3            # is one CPU maxed out?
pidstat 1 3                  # which process uses CPU
iostat -xz 1 3               # disk latency (await) and queue
free -m                      # look at "available"
sar -n DEV 1 3               # network traffic per interface
sar -n TCP,ETCP 1 3          # new connections and retransmissions
df -h; df -i                 # disk space and inodes
ss -s                        # connection counts
```

Write down the time and what you saw, form a guess (a hypothesis), and test it (chapter 44).

### Symptom → cause → fix

| Symptom | Check first | Likely cause | Fix |
|---|---|---|---|
| High load, but CPUs are idle | `vmstat 1` (`b` column), tasks in `D` state | Slow or stuck disk or network storage | Fix the storage path; a reboot only hides it |
| A process vanished | `dmesg -T \| grep -i oom`, `journalctl -u NAME`, exit code | Out of memory (host or limit), crash | Size memory from real usage; fix the leak |
| "No space left" but `df -h` shows space | `df -i` | Out of inodes (millions of small files) | Delete the small files; find what creates them |
| Disk still full after deleting files | `sudo lsof +L1` | A process holds the deleted file open | Restart the process or make it reopen its logs |
| "Too many open files" | `/proc/PID/limits`, count of `/proc/PID/fd` | Leak, or limit too low | Fix the leak; raise `LimitNOFILE=` |
| Service will not start | `systemctl status NAME`, `journalctl -u NAME -b` | Bad config, permissions, port taken, missing file | Fix the first error shown |
| "Start request repeated too quickly" | First error in the journal | Crash loop | Fix the crash, then `systemctl reset-failed NAME` |
| "Address already in use" | `sudo ss -ltnp 'sport = :8080'` | Another copy is running | Stop the duplicate |
| "Permission denied" with correct permissions | Execute bit on parent folders, `ls -Z`, SELinux/AppArmor logs | Missing folder access, wrong SELinux label, systemd sandbox | Fix the label or path, not `chmod 777` |
| Works by hand, fails in cron or systemd | Environment, `PATH`, working folder, user | Missing variables, relative paths | Use full paths; set `Environment=` |
| Many zombie processes | `ps -eo ppid,pid,stat,cmd \| awk '$3 ~ /Z/'` | Parent does not reap children | Fix or restart the parent |
| Everything slow, high `wa` | `iostat -xz 1`, `pidstat -d 1` | Disk overloaded or failing | Reduce I/O, get a faster disk, check disk health |
| Constant swapping | `vmstat` `si`/`so`, `/proc/pressure/memory` | Not enough memory | Use less memory or add more |
| "Certificate not yet valid", Kerberos errors | `timedatectl`, `chronyc tracking` | Clock is wrong | Fix time sync |
| Filesystem suddenly read-only | `dmesg` for I/O errors | Disk errors | Stop writes, check the disk, repair or restore |
| SSH login is slow | `ssh -vvv`, server's SSH log | Reverse DNS lookup, slow login scripts | Fix DNS or set `UseDNS no` |
| "task blocked for more than 120 seconds" | `dmesg`, `/proc/PID/stack` | Storage stalls | Investigate the storage path |
| High `st` (steal) | `mpstat` | Hypervisor contention or no CPU credits | Change VM type or host |
| Names do not resolve | `getent hosts NAME`, `resolvectl status` | DNS settings | Fix DNS configuration (chapter 03) |

## 26. Practice labs

Use a throwaway VM. Each lab takes 10–30 minutes.

### Lab 1: processes, signals, and exit codes (basic)

```bash
sleep 600 &                          # start a background process
ps -o pid,ppid,stat,cmd -p $!        # inspect it
kill $!; wait $!; echo $?            # expect 143 (SIGTERM)
sleep 600 & kill -9 $!; wait $!; echo $?   # expect 137 (SIGKILL)
```

Now create a zombie and watch it:

```bash
python3 -c '
import os, time
if os.fork() == 0:
    os._exit(0)     # the child exits at once
time.sleep(60)      # the parent never collects it
' &
sleep 1; ps -eo pid,ppid,stat,cmd | awk '$3 ~ /Z/'
kill %1             # kill the parent: the zombie disappears
```

**Question:** why could you not kill the zombie directly?

### Lab 2: permissions and shared folders (basic)

1. Create a group `devs`, two users in it, and a folder `/srv/team` with `sudo chown root:devs /srv/team && sudo chmod 2770 /srv/team`.
2. Create files as each user. Notice that files get the `devs` group (the setgid bit).
3. Run `umask 027`, create a file, and predict its permissions before checking.
4. Give an outside user read access with `setfacl -m u:auditor:rx /srv/team`; check with `getfacl`.

### Lab 3: a self-healing service (intermediate)

1. Create a user `web` and a service that runs `python3 -m http.server 8080 --directory /srv/www` as that user, with `Restart=on-failure`.
2. Kill it with `sudo kill -9 MAINPID` and watch systemd restart it (`systemctl status web`).
3. Break it: change `ExecStart` to a wrong path, run `daemon-reload` and `start`, then read the error with `journalctl -u web`.
4. Add the hardening lines from section 9 and compare `systemd-analyze security web` before and after.

### Lab 4: the disk that would not free up (intermediate)

```bash
fallocate -l 1G /var/tmp/big                 # create a 1 GB file
tail -f /var/tmp/big > /dev/null &           # keep it open
rm /var/tmp/big
df -h /var/tmp; du -sh /var/tmp              # df still counts it, du does not
sudo lsof +L1 | grep big                     # find the holder
kill %1; df -h /var/tmp                      # space returns
```

### Lab 5: turn a cron job into a timer (intermediate)

Convert a cron entry into a `.service` + `.timer` pair with `Persistent=true`. Shut the VM down across a scheduled time, boot it again, and confirm with `systemctl list-timers` and `journalctl` that the missed run happened.

### Lab 6: memory limits and the OOM killer (advanced)

```bash
sudo systemd-run --unit=memhog --property=MemoryMax=100M --property=MemorySwapMax=0 \
  python3 -c 'data = [b"x" * 10_000_000 for _ in range(50)]'
systemctl status memhog --no-pager           # shows it was killed
journalctl -k | grep -i 'memory cgroup' | tail -3
```

Run `free -m` and note that the host had plenty of memory: this was a *limit* OOM. Repeat with `--property=MemoryHigh=80M --property=MemoryMax=200M` and see the program slowed down instead of killed.

### Lab 7: CPU throttling (advanced)

```bash
sudo systemd-run --unit=spin --property=CPUQuota=20% python3 -c 'while True: pass'
sleep 10; cat /sys/fs/cgroup/system.slice/spin.service/cpu.stat
sudo systemctl stop spin
```

`nr_throttled` keeps rising. Then run four busy processes with `CPUQuota=100%` and explain why they are throttled even though, on average, they use only one CPU.

### Lab 8: build a container network by hand (advanced)

```bash
sudo ip netns add red
sudo ip netns add blue
sudo ip link add veth-red type veth peer name veth-blue     # a virtual cable with two ends
sudo ip link set veth-red netns red
sudo ip link set veth-blue netns blue
sudo ip -n red  addr add 10.200.0.1/24 dev veth-red
sudo ip -n blue addr add 10.200.0.2/24 dev veth-blue
sudo ip -n red  link set veth-red up
sudo ip -n blue link set veth-blue up
sudo ip netns exec red ping -c 2 10.200.0.2                 # red talks to blue
sudo ip netns del red; sudo ip netns del blue               # clean up
```

This is a tiny version of what Docker and Kubernetes network plugins do for every container (chapter 51).

### Lab 9: fix an SELinux denial (advanced, RHEL family or Fedora)

1. Install `httpd`, put an `index.html` in `/srv/www`, and point `DocumentRoot` at `/srv/www`.
2. Request the page: you get "403 Forbidden" even though the file permissions are fine.
3. Find out why: `sudo ausearch -m AVC -ts recent | audit2why`.
4. Fix it with `semanage fcontext` and `restorecon` (section 18), without turning SELinux off.

### Lab 10: plan patching for a fleet (senior)

Write a one-page plan for patching 400 servers running two distributions in three environments: patch waves, deadlines by risk, how each type of server is rebooted safely, how exceptions are approved and expire, and what report proves to an auditor that it happened.

## 27. Interview questions

<details><summary><b>1. (Basic) What happens between turning a server on and getting a login prompt?</b></summary>

Firmware checks the hardware and finds the boot disk. The bootloader (GRUB) loads the kernel and the initramfs. The kernel starts its drivers and runs the initramfs, which finds the real root disk (even through LVM or encryption) and switches to it. systemd then starts as process 1 and brings up mounts, networking, SSH, and the services. Mention where to look when it fails: `journalctl -b`, `dmesg`, `systemd-analyze`, and the serial console for cloud VMs.

</details>

<details><summary><b>2. (Basic) What is the difference between a process and a thread?</b></summary>

A process is a running program with its own memory, open files, and user. Threads are workers inside one process that share its memory. Threads are cheaper and can share data easily, but need locking, and one thread crashing takes down the whole process. On Linux both are scheduled the same way; `ps -eLf` lists threads.

</details>

<details><summary><b>3. (Basic) You deleted a 20 GB log, but the disk is still full. Why?</b></summary>

Deleting removes the file's name, but the data stays until no program has the file open. The service writing the log still holds it. Find it with `lsof +L1`, then restart the service or make it reopen its log. Also check you deleted on the right disk, and check inodes with `df -i`.

</details>

<details><summary><b>4. (Basic) What does <code>chmod 750</code> mean? What files does <code>umask 027</code> create?</b></summary>

`750` gives the owner read/write/execute, the group read/execute, and others nothing. With `umask 027`, new files get `640` and new folders `750`. Remember that "execute" on a folder means "may enter it", and deleting a file needs write permission on its folder.

</details>

<details><summary><b>5. (Basic) What is the difference between SIGTERM and SIGKILL, and what does exit code 137 mean?</b></summary>

SIGTERM politely asks a program to stop so it can clean up; SIGKILL stops it instantly and cannot be blocked. Exit code 137 is 128 + 9, so the process was killed by SIGKILL, often by the out-of-memory killer, sometimes by a person or by a supervisor whose stop timeout expired. Check the kernel log to confirm an OOM.

</details>

<details><summary><b>6. (Intermediate) In systemd, what is the difference between <code>After=</code> and <code>Requires=</code>?</b></summary>

`After=` only controls order: "if we both start, start me later". It does not start the other unit. `Requires=` (or the softer `Wants=`) actually starts the other unit as a dependency. To depend on a database and start after it, use both.

</details>

<details><summary><b>7. (Intermediate) A program works when you run it, but fails as a systemd service. What do you check?</b></summary>

The environment (systemd does not load your shell profile), the working folder, which user it runs as, relative paths, sandbox options like `ProtectHome=` or `ProtectSystem=`, limits, SELinux, and whether `Type=` matches how the program starts. Read `journalctl -u NAME -b` for the first error and `systemctl show NAME` for the real settings.

</details>

<details><summary><b>8. (Intermediate) The load average is 20 on an 8-CPU server, but the CPUs are 70% idle. How?</b></summary>

Linux load counts tasks waiting on disk (`D` state) as well as tasks wanting CPU. Many tasks stuck on slow storage or a hung network share push load up without using CPU. Confirm with `vmstat` (the `b` and `wa` columns), a list of `D` processes, `/proc/pressure/io`, and `iostat -xz`.

</details>

<details><summary><b>9. (Intermediate) <code>free</code> shows only 200 MB free on a 16 GB server. Is that a problem?</b></summary>

Usually not. Linux uses spare memory as file cache and frees it instantly when needed. Look at the `available` column. Real trouble shows as falling `available` memory, constant swapping, high memory pressure, or OOM kills.

</details>

<details><summary><b>10. (Intermediate) How do you add space to a full data disk on a cloud VM?</b></summary>

Snapshot it first. Enlarge the disk in the cloud console. On the VM, grow the partition (`growpart`), then LVM if used (`pvresize`, `lvextend -r`), then the filesystem (`xfs_growfs` or `resize2fs`). Both ext4 and XFS can grow while mounted. Then find out why it filled up, and add an alert on growth rate.

</details>

<details><summary><b>11. (Advanced) A container is OOMKilled, but the server has lots of free memory. Why won't adding RAM help?</b></summary>

The container hit its own cgroup memory limit, not the server's memory. The kernel log says "Memory cgroup out of memory" and the group's `memory.events` counts the kill. Fix it by setting the limit from measured peak usage, or by fixing a leak or reducing concurrency. Adding RAM to the server changes nothing while the limit stays the same.

</details>

<details><summary><b>12. (Advanced) How can a CPU limit make a service slow even when its average CPU use is low?</b></summary>

A CPU limit is a budget per time slice (usually 100 ms) shared by all the service's threads. Many threads can burn the budget early in the slice, and then the whole service is frozen until the next slice. Requests in flight wait, which shows up as high p99 latency. Check `nr_throttled` in `cpu.stat`. Fix by raising or removing the limit, or by running fewer threads.

</details>

<details><summary><b>13. (Advanced) What is PSI and why is it useful?</b></summary>

Pressure Stall Information reports what percentage of time tasks were stuck waiting for CPU, memory, or disk (files in `/proc/pressure/` and per cgroup). Utilization only says how busy something is; pressure says how much work is actually being delayed. It is a better signal for alerts and for deciding when a server is overloaded.

</details>

<details><summary><b>14. (Advanced) How is a container built from Linux features, and what is still shared?</b></summary>

Namespaces give it its own view of processes, mounts, network, hostname, and users. cgroups limit how much CPU, memory, and I/O it can use. Capabilities and seccomp limit what it is allowed to do, and an image provides its filesystem. The kernel itself is shared, so a kernel bug or a privileged container can affect the whole host.

</details>

<details><summary><b>15. (Advanced) SELinux blocks your application. What do you do?</b></summary>

Read the denial with `ausearch -m AVC` and `audit2why`. Usually the fix is a file label (`semanage fcontext` plus `restorecon`), a documented boolean (`setsebool -P`), or a port label (`semanage port`). If the app truly needs something new, write a small reviewed policy module. Never disable SELinux for the whole server.

</details>

<details><summary><b>16. (Senior) How would you patch 2,000 servers safely?</b></summary>

Group servers by risk and criticality, with deadlines for each group. Roll out in waves (canaries, a small percentage, then everyone) with automatic health checks and a stop rule. Plan reboots so capacity holds (drain and replace, or rolling reboots). Use live patching only as a bridge. Track pending reboots and exceptions with expiry dates, and generate the compliance report automatically.

</details>

<details><summary><b>17. (Senior) Your servers carry dozens of unexplained sysctl tweaks. What do you do?</b></summary>

List them and find out where each came from and what problem it was meant to solve. Many are already defaults on current kernels or no longer help. Test removing or keeping each one on a small group of servers under realistic load. Keep only the ones backed by measurements, documented with an owner and reason in configuration code.

</details>

## 28. Cheat sheet

| Task | Command |
|---|---|
| OS and kernel version | `cat /etc/os-release`, `uname -r` |
| CPUs and memory | `nproc`, `lscpu`, `free -m` |
| Busiest processes | `ps -eo pid,user,%cpu,%mem,cmd --sort=-%cpu \| head` |
| Process tree | `pstree -p` |
| Stop a process politely / forcibly | `kill PID` / `kill -9 PID` |
| Service status / logs | `systemctl status NAME` / `journalctl -u NAME -f` |
| Start at boot | `sudo systemctl enable --now NAME` |
| Failed services | `systemctl --failed` |
| Errors this boot | `journalctl -p err -b` |
| Kernel messages | `dmesg -T \| tail` |
| Disk space / inodes | `df -h` / `df -i` |
| Biggest folders | `du -xh --max-depth=1 / \| sort -h` |
| Deleted files still open | `sudo lsof +L1` |
| Disks and mounts | `lsblk -f`, `findmnt` |
| Test fstab | `sudo findmnt --verify && sudo mount -a` |
| Disk latency | `iostat -xz 1` |
| CPU per core | `mpstat -P ALL 1` |
| System pressure | `cat /proc/pressure/{cpu,memory,io}` |
| Listening ports | `sudo ss -tulpn` |
| Who uses a port | `sudo lsof -i :PORT` |
| IP addresses / routes | `ip -br a` / `ip route` |
| Your identity / sudo rights | `id` / `sudo -l` |
| Permissions and ACLs | `ls -l`, `chmod`, `chown`, `getfacl`, `setfacl` |
| Which package owns a file | `dpkg -S FILE` / `rpm -qf FILE` |
| Group a process is in | `cat /proc/PID/cgroup` |
| Run a command with limits | `sudo systemd-run -p MemoryMax=200M CMD` |
| Enter a container's network | `sudo nsenter -t PID -n CMD` |
| SELinux denials | `sudo ausearch -m AVC -ts recent \| audit2why` |
| Trace system calls | `sudo strace -f -tt -T -p PID` |
| Clock sync | `timedatectl`, `chronyc tracking` |

| Exit code | Meaning |
|---|---|
| 0 | Success |
| 1 | General error |
| 126 / 127 | Not executable / not found |
| 130 | Ctrl-C (SIGINT) |
| 137 | Killed (SIGKILL), often out of memory |
| 139 | Crash (SIGSEGV) |
| 143 | Stopped (SIGTERM) |

## References

- [Linux kernel documentation: cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [Linux kernel documentation: pressure stall information](https://docs.kernel.org/accounting/psi.html)
- [Linux kernel documentation: sysctl](https://docs.kernel.org/admin-guide/sysctl/index.html)
- [systemd service units](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)
- [systemd execution and sandboxing options](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
- [systemd timers](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)
- [Linux manual pages](https://www.kernel.org/doc/man-pages/)
- [capabilities(7) manual page](https://man7.org/linux/man-pages/man7/capabilities.7.html)
- [namespaces(7) manual page](https://man7.org/linux/man-pages/man7/namespaces.7.html)
- [proc(5) manual page](https://man7.org/linux/man-pages/man5/proc.5.html)
- [Filesystem Hierarchy Standard 3.0](https://refspecs.linuxfoundation.org/FHS_3.0/fhs/index.html)
- [Red Hat: Using SELinux](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/using_selinux/index)
- [Linux performance analysis in 60,000 milliseconds (Netflix Technology Blog)](https://netflixtechblog.com/linux-performance-analysis-in-60-000-milliseconds-accc10403c55)
- [Brendan Gregg: Linux performance](https://www.brendangregg.com/linuxperf.html)

---

[Index](../../README.md) · [← 01 DevOps culture](../01-devops-culture/README.md) · [03 Networking, DNS, TLS →](../03-networking-dns-tls/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
