# Containers, Docker, OCI, and runtime security

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Linux, networking, builds, and artifacts.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## The model

An image is a packaged filesystem and configuration. A container is a running instance using a runtime and the host kernel. An image registry stores artifacts; a container runtime starts processes; an orchestrator manages desired state across machines. Docker is one ecosystem around these concepts, not the definition of containers.

Understand image layers, tags, content digests, architecture-specific images, volumes, bind mounts, networks, entrypoints, and signals. A writable container layer is usually disposable. Persist important data using a deliberate storage design and backups.

## Build a small, understandable image

```dockerfile
# Teaching example: resolve a maintained base to a digest for production.
FROM python:3.12-slim
WORKDIR /app
COPY app.py /app/app.py
USER 10001:10001
EXPOSE 8080
CMD ["python", "-B", "/app/app.py"]
```

The runnable sample application is in [Project 1](../../projects/01-local-service/README.md). This example intentionally has no third-party Python dependencies. For compiled applications, use a build stage and copy only required runtime output into the final stage. Include a `.dockerignore` to reduce context and avoid sending local secrets to the builder.

Tags are mutable names; a digest identifies content. Pinning prevents surprise changes, but you must still update the pinned base when fixes arrive. Record CPU architecture and libc requirements; an image built for one platform may not run on another.

## Runtime controls

Run as a non-root user when possible. Drop unnecessary capabilities, prevent privilege escalation, use a read-only root filesystem when compatible, and give writable temporary data an explicit mount. Bound memory, CPU, processes, and file descriptors. Restrict network exposure to the required interface and port.

Do not mount the host Docker socket into untrusted workloads. Access to a privileged daemon can provide extensive host control. Rootless runtimes can reduce some risks but have their own networking and resource-management considerations.

## Process lifecycle

The application should run in the foreground, handle termination, stop accepting new work, finish bounded in-flight requests, and exit within the platform's grace period. Exec-form commands avoid an unnecessary shell layer that can interfere with signal delivery. Some applications need a minimal init process to reap children.

A container health check is a local signal. It does not automatically establish user-visible availability or tell every orchestrator how to route traffic. Kubernetes probes are configured separately.

## Workflow and diagnosis

```bash
docker build -t field-guide:local projects/01-local-service/app
docker run --rm -p 127.0.0.1:8080:8080 --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --cap-drop ALL --security-opt no-new-privileges:true \
  --memory 128m --cpus 1 field-guide:local
```

Run from the repository root after installing Docker. The foreground command holds the terminal until stopped. These are lab limits, not measured production sizing.

If a container exits, inspect its exit code and logs before adding restart loops. Check whether the application binds to `0.0.0.0` inside the container, whether the port is published, and whether a mounted directory changed ownership or hid image contents. An exit code consistent with SIGKILL is a clue, not proof of OOM without runtime evidence.

## Practice and interview

Compare a container with a VM: startup overhead, kernel boundary, patching responsibilities, isolation, portability, and operational burden. Build the sample, call its endpoints, stop it under traffic, and explain where logs and data go after removal.

**Interview:** A minimal image has no shell. How do you debug it? Prefer logs, metrics, runtime inspection, and an authorized debug container with matching namespaces rather than permanently adding broad tools to every production image.

## Official references and further study

- [Docker build best practices](https://docs.docker.com/build/building/best-practices/)
- [Docker build secrets](https://docs.docker.com/build/building/secrets/)
- [OCI runtime specification](https://github.com/opencontainers/runtime-spec)
- [Docker rootless mode](https://docs.docker.com/engine/security/rootless/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
