# 07 · Containers, Docker, OCI, and runtime security

[Index](../../README.md) · [← 06 Builds and artifacts](../06-builds-artifacts-dependencies/README.md) · [08 Kubernetes fundamentals →](../08-kubernetes-fundamentals/README.md)

> **In short:** A container packages an application with everything it needs and runs it as an isolated process on a shared kernel. This chapter covers images, Docker commands, networking and storage, writing small and fast Dockerfiles, Compose, process and signal handling, resource limits, container security, how runtimes work underneath, and how to debug containers.

**Before you start:** Linux processes, permissions, namespaces, and cgroups (chapter 02); basic networking (chapter 03). Install Docker or Podman in a VM or on your laptop for the labs.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [06 Builds and artifacts](../06-builds-artifacts-dependencies/README.md) · [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [45 Developer experience](../45-developer-experience/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Building small, secure, reproducible images |
| SRE | Core | Debugging containers: limits, signals, and the runtime |
| Platform engineer | Core | Base images and runtime standards for all teams |

## Contents

- [1. What a container is (and is not)](#1-what-a-container-is-and-is-not)
- [2. Images, layers, and registries](#2-images-layers-and-registries)
- [3. How Docker works](#3-how-docker-works)
- [4. Running containers: the essential commands](#4-running-containers-the-essential-commands)
- [5. Ports, networks, and DNS between containers](#5-ports-networks-and-dns-between-containers)
- [6. Storage: volumes, bind mounts, and tmpfs](#6-storage-volumes-bind-mounts-and-tmpfs)
- [7. Writing a Dockerfile: the instructions](#7-writing-a-dockerfile-the-instructions)
- [8. Layer caching and fast builds](#8-layer-caching-and-fast-builds)
- [9. Multi-stage builds and small images](#9-multi-stage-builds-and-small-images)
- [10. BuildKit features](#10-buildkit-features)
- [11. Docker Compose for local environments](#11-docker-compose-for-local-environments)
- [12. Process lifecycle: PID 1, signals, and graceful shutdown](#12-process-lifecycle-pid-1-signals-and-graceful-shutdown)
- [13. Logging from containers](#13-logging-from-containers)
- [14. Resource limits](#14-resource-limits)
- [15. Container security](#15-container-security)
- [16. How container runtimes work (advanced)](#16-how-container-runtimes-work-advanced)
- [17. Debugging containers](#17-debugging-containers)
- [18. Containers at scale (for senior engineers)](#18-containers-at-scale-for-senior-engineers)
- [19. Troubleshooting guide](#19-troubleshooting-guide)
- [20. Practice labs](#20-practice-labs)
- [21. Interview questions](#21-interview-questions)
- [22. Cheat sheet](#22-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–11 are what you need to build and run containers every day. Sections 12–17 cover signals, logging, limits, security, runtime internals, and debugging. Section 18 is for senior engineers who set container standards. Sections 19–22 are for practice.

## 1. What a container is (and is not)

**What it is.** A container is a normal Linux process (or group of processes) that:
- sees its own filesystem, process list, network, and hostname (**namespaces**),
- can use only a limited amount of CPU, memory, and other resources (**cgroups**),
- has restricted privileges (**capabilities, seccomp, AppArmor/SELinux**),
- and starts from an **image**: a packaged filesystem with the application and its libraries.

**Why it matters.** "It works on my machine" goes away: the same image runs the same way on a laptop, in CI, and in production. Containers start in milliseconds to seconds, use little overhead, and are the unit that Kubernetes and most cloud services run.

| | Container | Virtual machine |
|---|---|---|
| What is isolated | Processes, sharing the host's kernel | A whole computer with its own kernel |
| Start time | Milliseconds to seconds | Tens of seconds to minutes |
| Size | Megabytes | Gigabytes |
| Isolation strength | Good, but a kernel exploit affects all containers on the host | Stronger: a separate kernel per VM |
| Patching | Rebuild the image; the host kernel is patched separately | Patch each VM's operating system |
| Typical use | Microservices, CI jobs, packaged apps | Mixed operating systems, strong isolation, legacy apps |

**Docker is one tool, not the definition.** The Open Container Initiative (OCI) defines standard formats for images and runtimes, so images built with Docker run on Podman, containerd, CRI-O, and Kubernetes.

## 2. Images, layers, and registries

**An image** is a stack of read-only **layers** (each a set of file changes) plus configuration: the default command, environment variables, user, exposed ports. A **container** is a running instance of an image with a thin writable layer on top.

```mermaid
flowchart TB
  A[Writable container layer: lost when the container is removed] --> B[Layer 3: your application code]
  B --> C[Layer 2: installed dependencies]
  C --> D[Layer 1: base image such as python:3.12-slim]
```

Layers are shared: ten images built on the same base store that base once.

**Image names:**

```text
registry.example.com/team/api:1.4.0
└──── registry ────┘ └─repo─┘ └tag┘

registry.example.com/team/api@sha256:3f2a9c...   <- by digest: exact content
```

- A **tag** (`1.4.0`, `latest`) is a movable label. `latest` is just the default tag name; it does **not** mean "newest".
- A **digest** (`sha256:...`) identifies exact content and never changes. Deploy by digest when you need certainty (chapter 06).
- **Multi-architecture images** contain variants for several CPU types (`linux/amd64`, `linux/arm64`) under one name; the runtime pulls the matching one.

**Registries** store images: Docker Hub, GitHub Container Registry, Amazon ECR, Azure ACR, Google Artifact Registry, Harbor, Quay.

```bash
docker pull python:3.12-slim
docker images                                   # local images
docker image inspect python:3.12-slim --format '{{.Os}}/{{.Architecture}} {{.Size}}'
docker buildx imagetools inspect python:3.12-slim   # list architectures and digests
docker tag api:dev registry.example.com/team/api:1.4.0
docker push registry.example.com/team/api:1.4.0
```

## 3. How Docker works

```mermaid
flowchart LR
  A[docker CLI] -->|REST API over /var/run/docker.sock| B[dockerd: Docker daemon]
  B --> C[containerd: manages images and containers]
  C --> D[containerd-shim: one per container]
  D --> E[runc: creates namespaces and cgroups, starts the process]
  E --> F[Your container process]
```

- The **CLI** sends requests to the **daemon** (`dockerd`) through a Unix socket.
- `containerd` pulls images, manages storage, and supervises containers.
- `runc` is a small program that sets up the namespaces, cgroups, and security settings, starts your process, and exits; the shim stays behind as the container's parent.

**Important consequence:** anyone who can talk to `/var/run/docker.sock` can start a privileged container and control the host. Membership in the `docker` group is effectively root access.

## 4. Running containers: the essential commands

```bash
docker run --rm -it python:3.12-slim python -c 'print("hello")'   # run once, interactive, remove after
docker run -d --name web -p 127.0.0.1:8080:80 nginx:stable        # background, publish a port locally
docker ps                     # running containers (add -a for stopped ones too)
docker logs -f --tail 50 web  # follow logs
docker exec -it web sh        # open a shell inside a running container
docker stop web               # SIGTERM, then SIGKILL after 10 seconds
docker start web
docker rm web                 # remove a stopped container (-f to force)
docker inspect web            # everything: config, state, network, mounts
docker stats                  # live CPU and memory use
docker top web                # processes inside
```

Useful `docker run` options:

| Option | Meaning |
|---|---|
| `-d` / `-it` | Run in the background / interactive with a terminal |
| `--name api` | A name instead of a random one |
| `--rm` | Delete the container when it exits |
| `-p 127.0.0.1:8080:80` | Host address and port 8080 forward to container port 80 |
| `-e KEY=value`, `--env-file .env` | Environment variables |
| `-v data:/var/lib/app` | Mount a named volume |
| `--mount type=bind,src=$PWD/conf,dst=/conf,readonly` | Mount a host folder (explicit form) |
| `--restart unless-stopped` | Restart automatically unless you stopped it |
| `--user 10001:10001` | Run as this user and group |
| `--memory 256m --cpus 1` | Resource limits (section 14) |
| `--read-only --tmpfs /tmp` | Read-only filesystem with a writable temporary folder (section 15) |
| `--init` | Use a tiny init process as PID 1 (section 12) |
| `--network app-net` | Attach to a specific network |

## 5. Ports, networks, and DNS between containers

**Publishing ports.** `-p 8080:80` listens on port 8080 on **all host interfaces** and forwards to port 80 inside the container. Docker programs the host firewall (iptables or nftables) itself, so tools like `ufw` may not block published ports. If a service should only be reachable from the host, publish on loopback: `-p 127.0.0.1:8080:80`.

**The application must listen on 0.0.0.0 inside the container.** An app bound to `127.0.0.1` inside the container is only reachable from inside that container, and the published port will appear dead. This is one of the most common container mistakes.

| Network mode | What the container gets | Use |
|---|---|---|
| Default `bridge` | A private IP on `docker0`; outbound NAT; no name-based discovery | Quick tests |
| User-defined bridge (`docker network create app-net`) | A private network **with DNS**: containers find each other by name | Multi-container apps (Compose does this automatically) |
| `host` | The host's network stack directly; no isolation, no port mapping | Network tools, some high-performance cases |
| `none` | Only loopback | Batch jobs that need no network |

```bash
docker network create app-net
docker run -d --name db --network app-net -e POSTGRES_PASSWORD=example postgres:16
docker run --rm --network app-net postgres:16 pg_isready -h db     # "db" resolves by name
```

Containers on a user-defined network resolve names through Docker's embedded DNS server at `127.0.0.11`.

## 6. Storage: volumes, bind mounts, and tmpfs

Everything written to the container's writable layer is **lost when the container is removed**. Persist data deliberately:

| Type | What it is | Good for | Watch out for |
|---|---|---|---|
| **Named volume** (`-v pgdata:/var/lib/postgresql/data`) | Storage managed by Docker | Database data, anything that must survive the container | Back it up; `docker compose down -v` deletes it |
| **Bind mount** (`-v /srv/conf:/conf:ro`) | A host folder mapped into the container | Configuration, source code during development | File ownership (UIDs) must match; mounting over a folder **hides** the image's files there |
| **tmpfs** (`--tmpfs /tmp:size=64m`) | Memory-backed temporary storage | Scratch space with a read-only root filesystem | Uses RAM; gone on restart |

```bash
docker volume ls
docker volume inspect pgdata
docker run --rm -v pgdata:/data -v "$PWD":/backup busybox tar -czf /backup/pgdata.tgz -C /data .   # simple volume backup
```

For databases, a file-level copy of a running database is not a safe backup; use the database's own backup tools (chapter 32).

**Permission problems with bind mounts.** The container process runs as some UID (say `10001`); the host folder is owned by another (say `1000`). The fix is to match ownership (`chown 10001 /srv/data`) or run with a matching `--user`. On SELinux hosts, add `:Z` (private) or `:z` (shared) to the mount so Docker relabels the folder.

## 7. Writing a Dockerfile: the instructions

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=8080 PYTHONUNBUFFERED=1
USER 10001:10001
EXPOSE 8080
CMD ["python", "-m", "app"]
```

| Instruction | What it does | Tips |
|---|---|---|
| `FROM` | Base image | Pin a version; pin a digest for controlled builds |
| `WORKDIR` | Sets the working folder (creates it) | Use instead of `RUN cd ...` |
| `COPY` | Copies files from the build context | Prefer it over `ADD` |
| `ADD` | Like COPY, but also downloads URLs and unpacks archives | Surprising behavior; use only when you need unpacking |
| `RUN` | Runs a command at build time, creating a layer | Combine related commands; clean caches in the same step |
| `ENV` | Environment variable for build **and** runtime | Never for secrets: visible in `docker inspect` |
| `ARG` | Variable for build time only | Also visible in image history; never for secrets |
| `USER` | User for later instructions and at runtime | Run as non-root (section 15) |
| `EXPOSE` | Documents the port | Does not publish anything by itself |
| `ENTRYPOINT` | The executable that always runs | Use exec form (a JSON array) |
| `CMD` | Default command, or default arguments to ENTRYPOINT | Easily overridden at `docker run` |
| `HEALTHCHECK` | A command Docker runs to judge health | Kubernetes ignores it and uses its own probes |
| `LABEL` | Metadata | `org.opencontainers.image.source`, `.revision`, `.version` |
| `STOPSIGNAL` | Signal sent by `docker stop` | Default SIGTERM |

**ENTRYPOINT and CMD together:**

```dockerfile
ENTRYPOINT ["/app/server"]
CMD ["--port", "8080"]
# docker run IMAGE                -> /app/server --port 8080
# docker run IMAGE --port 9090    -> /app/server --port 9090
```

**Exec form vs shell form:**

| Form | Example | PID 1 is | Signals |
|---|---|---|---|
| Exec (recommended) | `CMD ["python", "app.py"]` | Your program | Delivered to your program |
| Shell | `CMD python app.py` | `/bin/sh -c ...` | The shell may not forward SIGTERM, so `docker stop` waits and then SIGKILLs |

## 8. Layer caching and fast builds

Each instruction makes a layer. When an instruction or the files it uses change, that layer **and every layer after it** is rebuilt. So order instructions from "changes rarely" to "changes often":

```dockerfile
# Slow: any source change reinstalls all dependencies
COPY . .
RUN pip install -r requirements.txt

# Fast: dependencies are reinstalled only when requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

**Keep the build context small** with a `.dockerignore` file. Everything in the folder is sent to the builder otherwise, including secrets and gigabytes of junk:

```text
.git
.venv
node_modules
__pycache__
*.log
.env
dist/
tests/fixtures/large/
```

**Clean up in the same layer.** Deleting files in a later layer does not shrink the image; the data still exists in the earlier layer:

```dockerfile
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
```

## 9. Multi-stage builds and small images

A multi-stage build uses one stage with compilers and tools to build, and copies only the result into a small final stage.

**Go, compiled to a static binary:**

```dockerfile
# syntax=docker/dockerfile:1
FROM golang:1.26 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/server ./cmd/server

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/server /server
USER nonroot:nonroot
ENTRYPOINT ["/server"]
```

The final image contains the binary, CA certificates, and time zone data, and nothing else: no shell, no package manager, a tiny attack surface. (Use a currently supported Go release and pin images by digest for real builds.)

**Python, with dependencies built in a separate stage:**

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.12-slim AS build
WORKDIR /app
RUN python -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim
COPY --from=build /opt/venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH PYTHONUNBUFFERED=1
WORKDIR /app
COPY app/ ./app/
USER 10001:10001
CMD ["python", "-m", "app"]
```

**Choosing a base image:**

| Base | Size | Contains | Good for | Watch out for |
|---|---|---|---|---|
| `scratch` | Empty | Nothing | Fully static binaries | Add CA certificates and time zone data yourself |
| Distroless | Very small | Runtime libraries, CA certificates, no shell | Production services | Debug with debug containers, not `exec sh` |
| Alpine | Small | BusyBox shell, `apk`, **musl** libc | Small tools | musl differs from glibc (DNS behavior, some native packages) |
| Debian/Ubuntu `-slim` | Medium | glibc, `apt`, shell | Most applications; best compatibility | More packages to patch |
| Minimal hardened images (for example Wolfi-based) | Small | Few packages, rebuilt frequently | Teams prioritizing low vulnerability counts | Different package ecosystem |

Smaller images pull faster and contain fewer packages that can have vulnerabilities. But compatibility and debuggability matter too.

## 10. BuildKit features

BuildKit is Docker's build engine (the default since Docker Engine 23). Start Dockerfiles with `# syntax=docker/dockerfile:1` to get the latest Dockerfile features.

**Cache mounts** keep package caches between builds without putting them in the image:

```dockerfile
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt
```

**Secret mounts** make a secret available to one `RUN` step only, never written to a layer:

```dockerfile
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci
```

```bash
docker build --secret id=npmrc,src=$HOME/.npmrc -t web:dev .
```

**SSH mounts** let a build fetch private Git repositories using your SSH agent:

```dockerfile
RUN --mount=type=ssh git clone git@github.com:org/private-lib.git /src/lib
```

```bash
docker build --ssh default -t app:dev .
```

**Multi-platform builds:**

```bash
docker buildx create --use --name multi
docker buildx build --platform linux/amd64,linux/arm64 \
  -t registry.example.com/team/api:1.4.0 --push .
```

**Shared build cache** across CI runs:

```bash
docker buildx build \
  --cache-from type=registry,ref=registry.example.com/team/api:buildcache \
  --cache-to type=registry,ref=registry.example.com/team/api:buildcache,mode=max \
  -t registry.example.com/team/api:1.4.0 --push .
```

**Supply-chain metadata:** `docker buildx build --sbom=true --provenance=true ...` attaches an SBOM and build provenance to the image (chapter 23).

## 11. Docker Compose for local environments

Compose describes a multi-container application in one file and runs it with one command. It is ideal for local development and tests (chapter 45).

```yaml
# compose.yaml
services:
  api:
    build: .
    ports:
      - "127.0.0.1:8080:8080"
    environment:
      DATABASE_URL: postgresql://app:app@db:5432/app
    depends_on:
      db:
        condition: service_healthy
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: app
      POSTGRES_DB: app
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
      timeout: 3s
      retries: 10
volumes:
  pgdata:
```

```bash
docker compose up -d --build      # build and start everything
docker compose ps                 # status and health
docker compose logs -f api
docker compose exec db psql -U app
docker compose down               # stop and remove containers (keeps volumes)
docker compose down -v            # ...and delete volumes (data loss!)
```

`depends_on` with `condition: service_healthy` waits for the database's health check, not merely for its container to start. Use the `docker compose` command (Compose v2); the old `docker-compose` v1 tool is no longer maintained.

## 12. Process lifecycle: PID 1, signals, and graceful shutdown

**Your main process is PID 1 inside the container,** and PID 1 is special:

1. The kernel does not apply default signal actions to PID 1. If your program does not install a handler for SIGTERM, **SIGTERM does nothing**. `docker stop` then waits its timeout (10 seconds by default) and sends SIGKILL: exit code 137 and no graceful shutdown.
2. PID 1 must reap zombie child processes. Most applications never do this, so programs that spawn children (shell scripts, some tools) leak zombies.

**Fixes:**
- Use exec-form `CMD`/`ENTRYPOINT` so your program, not a shell, is PID 1.
- If you need an entrypoint script, end it with `exec "$@"` so the script is replaced by your program:

  ```bash
  #!/bin/sh
  set -e
  # setup steps here (render config, wait for dependencies with a timeout, ...)
  exec "$@"
  ```

- Add a tiny init (`docker run --init`, or `tini` in the image) when the process spawns children or cannot handle signals.
- Handle SIGTERM in the application: stop accepting new work, finish in-flight requests, close connections, exit.

**What a graceful stop looks like:** SIGTERM arrives → stop accepting connections and mark yourself not ready → finish in-flight work within the grace period → flush logs → exit 0. Kubernetes uses the same signal sequence (chapter 08).

## 13. Logging from containers

**Write logs to standard output and standard error.** The runtime collects them; `docker logs` and Kubernetes read them; a log agent ships them (chapter 27). Do not write log files inside the container: they fill the writable layer and disappear with it.

Docker's default `json-file` logging driver keeps logs on the host **without rotation by default**, so a chatty container can fill the disk. Configure rotation in `/etc/docker/daemon.json`:

```json
{
  "log-driver": "local",
  "log-opts": { "max-size": "10m", "max-file": "3" }
}
```

(`json-file` accepts the same `max-size` and `max-file` options.) In Kubernetes, the kubelet rotates container logs instead.

## 14. Resource limits

Without limits, one container can take all the host's memory or CPU.

| Option | Limit | Becomes (cgroup v2) | At the limit |
|---|---|---|---|
| `--memory 256m` | Hard memory cap | `memory.max` | The container is OOM-killed: exit code 137, `OOMKilled: true` |
| `--memory-swap 256m` | Memory + swap (equal to `--memory` means no swap) | `memory.swap.max` | |
| `--cpus 1.5` | 1.5 CPUs' worth of time | `cpu.max` | Throttled (slowed down), not killed |
| `--cpu-shares 512` | Relative weight under contention | `cpu.weight` | Gets less CPU when others compete |
| `--pids-limit 200` | Maximum processes and threads | `pids.max` | New processes fail to start |
| `--ulimit nofile=65536:65536` | Open-file limit | rlimit | "Too many open files" |

```bash
docker run -d --name api --memory 256m --cpus 1 --pids-limit 200 api:dev
docker inspect api --format '{{.State.OOMKilled}} {{.State.ExitCode}}'
docker stats --no-stream
```

**Make your runtime limit-aware.** The program inside sees the host's CPU count and memory unless it reads cgroup limits. Modern JVMs detect container limits automatically. Recent Go releases (1.25 and later) set `GOMAXPROCS` from the CPU limit; older ones need a library such as `automaxprocs`. Node.js and Python worker counts often need explicit settings. A runtime that thinks it has 64 CPUs inside a 1-CPU container creates far too many threads and gets throttled (chapter 02, section 16).

## 15. Container security

Containers are only as isolated as you configure them to be. Defaults are reasonable, but you can do much better.

### Hardening checklist

| Control | How | Why |
|---|---|---|
| Run as non-root | `USER 10001` in the Dockerfile, or `--user` | If the app is compromised, the attacker is not root in the container |
| Drop capabilities | `--cap-drop ALL`, then `--cap-add` only what is needed | Removes powers like raw sockets and changing file ownership |
| No privilege escalation | `--security-opt no-new-privileges` | Blocks setuid tricks |
| Read-only root filesystem | `--read-only --tmpfs /tmp` | Attackers cannot modify binaries or drop tools |
| Keep default seccomp and AppArmor/SELinux profiles | Do not pass `seccomp=unconfined` | Blocks dangerous system calls |
| Limit resources | `--memory`, `--cpus`, `--pids-limit` | Contains runaway or malicious processes |
| Minimal base image | Distroless or slim | Fewer packages, fewer vulnerabilities, no shell for attackers |
| No secrets in images | BuildKit secret mounts; runtime secret injection | Image layers and history are readable by anyone who can pull the image |
| Scan and sign | `trivy image IMAGE`; sign with cosign | Know what is inside; verify where it came from |

A hardened run of the sample service from Project 1:

```bash
docker run --rm -p 127.0.0.1:8080:8080 \
  --user 10001:10001 --read-only --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --cap-drop ALL --security-opt no-new-privileges:true \
  --memory 128m --cpus 1 --pids-limit 100 \
  field-guide:local
```

### Things that destroy isolation

- **`--privileged`**: gives every capability and all host devices, and disables seccomp and AppArmor. Equivalent to root on the host.
- **Mounting `/var/run/docker.sock`**: the container can start new privileged containers on the host.
- **Host namespaces** (`--pid host`, `--network host`) and sensitive host mounts (`-v /:/host`).
- **Secrets baked into images**: `ARG` and `ENV` values show in `docker history` and `docker inspect`, and a file deleted in a later layer still exists in an earlier one.

### Rootless containers and user namespaces

**Rootless mode** (Docker rootless, or Podman by default) runs the daemon and containers as a normal user, so "root" inside the container maps to an unprivileged user on the host. It reduces the damage of an escape, with some limits on networking performance and privileged ports.

## 16. How container runtimes work (advanced)

### The filesystem: overlayfs

```text
merged/     <- what the container sees
  = upperdir/  (the container's writable layer)
  + lowerdir/  (the image layers, read-only, stacked)
```

Reading a file reads the topmost layer that has it. **Writing** an image file first copies it up into `upperdir` ("copy-up"), which is slow for large files; that is why databases should write to volumes. Deleting an image file creates a "whiteout" marker in `upperdir`. `docker inspect --format '{{json .GraphDriver.Data}}' NAME` shows the real paths.

### The pieces

| Component | Role |
|---|---|
| OCI image | Manifest, configuration, and layer archives, addressed by digest |
| OCI runtime bundle | A root filesystem plus a `config.json` describing namespaces, cgroups, mounts, capabilities |
| runc (or crun) | Reads the bundle and creates the container |
| containerd / CRI-O | Manage images and container lifecycles; Kubernetes talks to them through the **CRI** (Container Runtime Interface) |
| Shim | Stays as the container's parent so containerd can restart without killing containers |

**Kubernetes does not use Docker** as its runtime since version 1.24 (the "dockershim" was removed); it uses containerd or CRI-O directly. Images built by Docker still run unchanged because they are OCI images. On a Kubernetes node, use `crictl` instead of `docker`:

```bash
sudo crictl ps            # containers
sudo crictl pods
sudo crictl logs CONTAINER_ID
sudo crictl inspect CONTAINER_ID
```

### Alternatives and stronger isolation

| Tool | What it is |
|---|---|
| **Podman** | Daemonless, rootless-by-default Docker-compatible CLI; can generate Kubernetes YAML and systemd units |
| **nerdctl** | Docker-compatible CLI for containerd |
| **gVisor** | A user-space kernel that intercepts system calls, for untrusted workloads |
| **Kata Containers** | Each container (pod) runs inside a lightweight VM |
| **Firecracker** | MicroVMs that start very quickly (used under some serverless platforms) |

In Kubernetes, these stronger sandboxes are selected per pod with a **RuntimeClass**.

## 17. Debugging containers

```bash
docker logs --tail 100 api                    # always start here
docker inspect api --format '{{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}}'
docker exec -it api sh                        # if the image has a shell
docker cp api:/app/config.yaml .              # copy files out
docker diff api                               # files changed in the writable layer
docker events --since 10m                     # starts, stops, OOM events
docker stats --no-stream
docker system df                              # disk used by images, containers, volumes, build cache
```

**Minimal images have no shell.** Instead of adding tools to production images, attach a tools container to the target's namespaces:

```bash
docker run --rm -it --network container:api --pid container:api nicolaka/netshoot
# now 'ss -tlnp', 'curl localhost:8080', 'ps aux' see the api container's network and processes
```

Or from the host, enter just the network namespace with your own tools (chapter 02):

```bash
PID=$(docker inspect -f '{{.State.Pid}}' api)
sudo nsenter -t "$PID" -n ss -tlnp
```

Kubernetes has the same idea built in: `kubectl debug` with ephemeral containers (chapter 08).

## 18. Containers at scale (for senior engineers)

| Area | Good practice |
|---|---|
| Base images | A small set of approved, owned base images, rebuilt on a schedule and when critical vulnerabilities are fixed; application images rebuild automatically after a base update |
| Vulnerability management | Prioritize findings that are reachable and exploitable (known exploited, network-exposed); publish VEX statements for "not affected" findings; set fix SLAs by real risk, not raw scanner counts |
| Standards | Non-root user, read-only root filesystem where possible, no secrets in images, OCI labels for source and revision, health endpoints |
| Supply chain | Build in CI only, sign images, attach SBOM and provenance, verify signatures at deploy time (admission control, chapter 52) |
| Registries | Mirrors near clusters, pull-through caches for public images, retention that keeps everything deployed, immutable tags for releases |
| Multi-architecture | Build `amd64` and `arm64`; ARM instances are often cheaper per unit of work, but test performance and native dependencies |
| Build infrastructure | Remote BuildKit builders with shared caches; rootless or isolated builders for untrusted code |
| Developer experience | Fast local builds, Compose files maintained alongside services, documented debugging paths |

## 19. Troubleshooting guide

### Exit codes

| Code | Meaning | Usual cause |
|---|---|---|
| 0 | The main process finished | The command ended (for example a script that runs once); containers stop when PID 1 exits |
| 1 | Application error | Read the logs |
| 125 | `docker run` itself failed | Bad option, name conflict, daemon error |
| 126 | Command cannot be executed | Not executable, wrong permissions |
| 127 | Command not found | Wrong path, missing binary, typo in `CMD` |
| 137 | Killed by SIGKILL | Memory limit (check `OOMKilled`), or the process ignored SIGTERM and `docker stop` timed out |
| 139 | Segmentation fault | Native crash; architecture or library mismatch |
| 143 | SIGTERM | Normal stop if the app does not set its own exit code |

### Symptom → cause → fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Container exits immediately | The command finished, or crashed at startup | `docker logs`; run interactively with `--entrypoint sh` to investigate |
| Published port does not respond | App listens on `127.0.0.1` inside the container, wrong container port, firewall | Make the app bind `0.0.0.0`; check `docker port NAME` |
| Permission denied on a mounted folder | UID mismatch, SELinux labels | `chown` to the container UID, `--user`, `:Z` mount option |
| Name resolution fails inside the container | Host uses a stub resolver Docker cannot reach, corporate DNS, wrong network | `docker run --rm busybox nslookup NAME`; set DNS in `daemon.json` |
| `no space left on device` | Old images, stopped containers, build cache, unrotated logs | `docker system df`; prune deliberately; configure log rotation |
| Builds are slow | Cache busted early, huge build context | Reorder layers; `.dockerignore`; cache mounts |
| `exec format error` | Image built for another CPU architecture | Build for the target platform, or multi-architecture |
| `exec ... no such file or directory` for a file that exists | Missing interpreter or dynamic libraries (glibc binary on Alpine or scratch), Windows line endings in a script | Static build, a matching base image, fix line endings |
| `x509: certificate signed by unknown authority` | No CA certificates in the image, or a corporate TLS proxy | Install `ca-certificates`; add the corporate CA |
| `docker stop` takes 10 seconds | SIGTERM not handled (shell form or missing handler) | Exec form, `exec "$@"`, `--init`, handle SIGTERM |
| Container restarts in a loop | Crash on start with `--restart` | Logs of the previous run; remove the restart policy while debugging |
| Wrong time zone in logs | Container defaults to UTC | Log in UTC (recommended) or set `TZ` |
| Image much larger than expected | Build tools left in, caches in layers, large context copied | Multi-stage builds; clean in the same `RUN`; `.dockerignore`; inspect with `docker history` |

## 20. Practice labs

### Lab 1: run, inspect, and remove (basic)

```bash
docker run -d --name web -p 127.0.0.1:8081:80 nginx:stable
curl -s http://127.0.0.1:8081 | head -5
docker logs web | tail -3
docker exec web nginx -v
docker inspect web --format '{{.NetworkSettings.IPAddress}} {{.State.Pid}}'
docker rm -f web
```

### Lab 2: build the sample service and harden it (basic)

From the repository root:

```bash
docker build -t field-guide:local projects/01-local-service/app
```

Run it with the hardened command from section 15, then call `curl http://127.0.0.1:8080/healthz` and `curl http://127.0.0.1:8080/work`. Remove `--tmpfs /tmp` and see whether anything breaks. [Project 1](../../projects/01-local-service/README.md) describes the endpoints.

### Lab 3: see layer caching (intermediate)

Write the "slow" and "fast" Dockerfile orders from section 8 for a small Python app with one dependency. Build each, change one line of source code, rebuild, and compare build times and which steps show `CACHED`. Then run `docker history IMAGE` to see each layer's size.

### Lab 4: shrink an image (intermediate)

Build a "hello world" Go or Python service three ways: single stage on the full base image, multi-stage on `-slim`, and multi-stage on distroless. Compare sizes with `docker images` and vulnerability counts with `trivy image` (if installed).

### Lab 5: PID 1 and signals (intermediate)

```dockerfile
# shell-form.Dockerfile
FROM python:3.12-slim
CMD python -c "import time; time.sleep(3600)"
```

```dockerfile
# exec-form.Dockerfile
FROM python:3.12-slim
CMD ["python", "-c", "import signal, sys, time; signal.signal(signal.SIGTERM, lambda *a: sys.exit(0)); time.sleep(3600)"]
```

Build both, run each with `-d`, and time `docker stop`. The first takes about 10 seconds and exits with 137; the second stops at once with exit code 0. Then run the first with `--init` and compare.

### Lab 6: Compose with a health-checked database (intermediate)

Use the `compose.yaml` from section 11 with any small API (or replace `api` with `adminer:latest` on port 8080). Start it, watch `docker compose ps` until the database is healthy, stop the database container, and watch what happens to the API. Run `docker compose down -v` at the end and confirm the volume is gone.

### Lab 7: memory limits and OOM (advanced)

```bash
docker run --name hog --memory 64m --memory-swap 64m python:3.12-slim \
  python -c "data = [b'x' * 10_000_000 for _ in range(20)]"
docker inspect hog --format 'exit={{.State.ExitCode}} oom={{.State.OOMKilled}}'
docker rm hog
```

Explain why the host had plenty of memory but the container was still killed.

### Lab 8: debug a shell-less container (advanced)

Run a distroless-based image (from Lab 4) and try `docker exec -it NAME sh` (it fails). Then attach `nicolaka/netshoot` to its network and PID namespaces (section 17) and find its listening port and process.

## 21. Interview questions

<details><summary><b>1. (Basic) What is the difference between a container and a virtual machine?</b></summary>

A container is an isolated process sharing the host's kernel, isolated by namespaces and limited by cgroups; it starts in seconds and is small. A VM runs a full operating system with its own kernel on a hypervisor, giving stronger isolation at the cost of size and start time. A kernel vulnerability can affect every container on a host but not other VMs.

</details>

<details><summary><b>2. (Basic) What is the difference between an image and a container?</b></summary>

An image is a read-only template: layered filesystem plus configuration. A container is a running (or stopped) instance of an image with its own writable layer, process, and network. Many containers can run from one image.

</details>

<details><summary><b>3. (Basic) What is the difference between <code>CMD</code> and <code>ENTRYPOINT</code>?</b></summary>

`ENTRYPOINT` sets the executable that always runs; `CMD` sets the default command or, when an entrypoint exists, default arguments to it. Arguments given to `docker run` replace `CMD` but are appended to `ENTRYPOINT`. Use the exec (JSON array) form for both so signals reach your program.

</details>

<details><summary><b>4. (Basic) Why does a container's published port not respond even though the container is running?</b></summary>

Most often the application listens on `127.0.0.1` inside the container, so only the container itself can reach it; it must listen on `0.0.0.0`. Other causes: the wrong container port in `-p`, the app not yet listening, or a host firewall.

</details>

<details><summary><b>5. (Intermediate) How do you make Docker builds faster?</b></summary>

Order instructions so rarely changing steps come first (copy dependency manifests and install before copying source), keep the build context small with `.dockerignore`, use BuildKit cache mounts for package managers, multi-stage builds, and a shared registry cache in CI.

</details>

<details><summary><b>6. (Intermediate) How do you keep secrets out of images?</b></summary>

Never use `ARG` or `ENV` for secrets and never copy secret files in; both remain visible in image history or layers even if deleted later. Use BuildKit secret mounts (`RUN --mount=type=secret`) for build-time secrets and inject runtime secrets from the platform (environment variables or mounted files from a secret manager).

</details>

<details><summary><b>7. (Intermediate) Why does <code>docker stop</code> sometimes take 10 seconds and end with exit code 137?</b></summary>

The process did not exit on SIGTERM, so Docker waited its timeout and sent SIGKILL. Typical causes: shell-form CMD makes `/bin/sh` PID 1 and it does not forward signals, or the app has no SIGTERM handler (PID 1 gets no default signal behavior). Fix with exec form, `exec "$@"` in entrypoints, `--init`, and proper signal handling.

</details>

<details><summary><b>8. (Intermediate) What is a multi-stage build, and why use one?</b></summary>

A Dockerfile with several `FROM` stages: build in a stage that has compilers and tools, then copy only the result into a small runtime stage. Images become much smaller, contain fewer vulnerable packages, and have no build tools for attackers to use.

</details>

<details><summary><b>9. (Intermediate) A container is OOMKilled. How do you confirm it and what do you do?</b></summary>

`docker inspect` shows `OOMKilled: true` and exit code 137; the kernel log shows a memory cgroup OOM. Measure real peak usage, check whether the runtime is limit-aware (heap settings, worker counts), look for leaks or larger inputs, then raise the limit or reduce memory use. Adding host memory does not help while the container's limit is the constraint.

</details>

<details><summary><b>10. (Advanced) Why is mounting the Docker socket into a container dangerous?</b></summary>

Whoever can use the socket can ask the daemon to start a privileged container with the host filesystem mounted, which is full root on the host. Treat socket access like root; use rootless builders or dedicated build services instead.

</details>

<details><summary><b>11. (Advanced) How would you harden a container that runs a web API?</b></summary>

Use a minimal base image, run as a non-root user, drop all capabilities and add back only what is required, set `no-new-privileges`, use a read-only root filesystem with a small tmpfs, keep the default seccomp and AppArmor/SELinux profiles, set memory, CPU, and PID limits, keep secrets out of the image, and scan and sign it.

</details>

<details><summary><b>12. (Advanced) Kubernetes removed dockershim. Do Docker-built images still work?</b></summary>

Yes. Images are OCI images and run on containerd or CRI-O, which Kubernetes uses through the CRI. What changed is that the node no longer runs Docker, so you debug with `crictl` instead of `docker`, and anything that relied on the Docker socket on nodes needs another approach.

</details>

<details><summary><b>13. (Advanced) How do you debug a container image that has no shell?</b></summary>

Use logs and `docker inspect` first. Then attach a tools image to the container's namespaces (`docker run --network container:NAME --pid container:NAME nicolaka/netshoot`), use `nsenter` from the host, or `kubectl debug` with an ephemeral container in Kubernetes. Avoid adding shells and tools to production images just for debugging.

</details>

<details><summary><b>14. (Advanced) What is overlayfs copy-up, and why should databases use volumes?</b></summary>

Image layers are read-only; the first write to a file from a lower layer copies the whole file into the container's writable layer. That adds latency, wastes space, and the data disappears with the container. Databases should write to volumes, which bypass the overlay and persist independently.

</details>

<details><summary><b>15. (Senior) How would you set up a base image program for 300 services?</b></summary>

Offer a few approved, owned base images (for example distroless, slim with glibc, and language-specific variants), rebuild them on a schedule and on critical fixes, sign them and publish SBOMs, trigger automatic rebuilds of application images when a base changes, track adoption and image age, prioritize vulnerabilities by real exploitability with VEX for non-affected findings, and provide documented debugging paths for minimal images.

</details>

<details><summary><b>16. (Senior) Should production containers ever run privileged?</b></summary>

Rarely, and only for specific infrastructure agents (some CNI, storage, or security agents) that genuinely need host access, in dedicated namespaces with admission policies limiting who can deploy them. Application workloads should never be privileged; use specific capabilities, device plugins, or a sandboxed runtime instead.

</details>

## 22. Cheat sheet

| Task | Command |
|---|---|
| Run once and remove | `docker run --rm -it IMAGE CMD` |
| Run in background with a local port | `docker run -d --name N -p 127.0.0.1:8080:80 IMAGE` |
| List containers / images | `docker ps -a` / `docker images` |
| Logs | `docker logs -f --tail 100 N` |
| Shell inside | `docker exec -it N sh` |
| Exit code and OOM status | `docker inspect N --format '{{.State.ExitCode}} {{.State.OOMKilled}}'` |
| Resource use | `docker stats --no-stream` |
| Build / build for two architectures | `docker build -t T .` / `docker buildx build --platform linux/amd64,linux/arm64 -t T --push .` |
| Layers and sizes | `docker history IMAGE` |
| Architectures and digests | `docker buildx imagetools inspect IMAGE` |
| Disk usage / clean up | `docker system df` / `docker system prune` (careful) |
| Networks / volumes | `docker network ls` / `docker volume ls` |
| Debug a shell-less container | `docker run --rm -it --network container:N --pid container:N nicolaka/netshoot` |
| Compose up / down | `docker compose up -d --build` / `docker compose down` |
| Scan an image | `trivy image IMAGE` |
| Kubernetes node equivalent | `crictl ps`, `crictl logs ID` |

| Dockerfile habit | Why |
|---|---|
| `# syntax=docker/dockerfile:1` | Latest Dockerfile features |
| Pin base image versions (and digests) | Reproducible builds |
| Copy manifests, install, then copy source | Layer caching |
| `.dockerignore` | Small, secret-free context |
| Multi-stage build | Small runtime image |
| `USER` non-root | Least privilege |
| Exec-form `CMD`/`ENTRYPOINT` | Signals reach your app |
| Secrets via `--mount=type=secret` | Never stored in layers |

## References

- [Docker build best practices](https://docs.docker.com/build/building/best-practices/)
- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- [Docker build secrets](https://docs.docker.com/build/building/secrets/)
- [BuildKit](https://docs.docker.com/build/buildkit/)
- [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/)
- [Docker Compose](https://docs.docker.com/compose/)
- [Docker Engine security](https://docs.docker.com/engine/security/)
- [Docker rootless mode](https://docs.docker.com/engine/security/rootless/)
- [OCI image specification](https://github.com/opencontainers/image-spec)
- [OCI runtime specification](https://github.com/opencontainers/runtime-spec)
- [Kubernetes: container runtimes](https://kubernetes.io/docs/setup/production-environment/container-runtimes/)
- [crictl user guide](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/)
- [Podman documentation](https://docs.podman.io/)
- [gVisor documentation](https://gvisor.dev/docs/)

---

[Index](../../README.md) · [← 06 Builds and artifacts](../06-builds-artifacts-dependencies/README.md) · [08 Kubernetes fundamentals →](../08-kubernetes-fundamentals/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
