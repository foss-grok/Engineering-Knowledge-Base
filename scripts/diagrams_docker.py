"""Diagrams for docker pages. See scripts/diagram_core.py."""
from diagram_core import Diagram, sequence, text_w  # noqa: F401

DIAGRAMS = []

FUND = "Docker-Kubernetes/learn/Docker/docker-fundamentals.html"
ADV = "Docker-Kubernetes/learn/Docker/docker-advanced.html"
COMPOSE = "Docker-Kubernetes/learn/Docker/docker-compose.html"
HOOD = "Docker-Kubernetes/learn/Docker/containers-under-the-hood.html"


def vm_vs_container():
    d = Diagram("vm-vs-container", 760, 330, "Virtual machines compared with containers",
                "Left: each virtual machine runs its own guest OS and kernel on top of a hypervisor, which runs on the host. "
                "Right: containers are ordinary processes. containerd and runc isolate them with namespaces and cgroups, "
                "and they all share the one host kernel.")
    d.group(16, 16, 356, 300, "VIRTUAL MACHINES")
    d.group(388, 16, 356, 300, "CONTAINERS")
    for i in range(3):
        d.box(f"vm{i}", 32 + i * 110, 52, 104, 76, f"VM {i + 1}", ["app + libs", "guest kernel"], cls="dg-hl-3")
        d.box(f"ct{i}", 404 + i * 110, 52, 104, 76, f"Container {i + 1}" if False else f"App {i + 1}", ["app + libs", "no kernel"], cls="dg-hl")
    d.box("hyp", 32, 156, 324, 56, "Hypervisor", "KVM, Hyper-V, ESXi")
    d.box("rt", 404, 156, 324, 56, "containerd + runc", "namespaces + cgroups")
    d.box("host1", 32, 228, 324, 56, "Host OS + hardware", "CPU, RAM, disk, network")
    d.box("host2", 404, 228, 324, 56, "Host OS: one shared kernel", "+ the same hardware", cls="dg-hl-2")
    for i in range(3):
        d.arrow(f"vm{i}", "hyp", "b", "t", offb=(i - 1) * 110)
        d.arrow(f"ct{i}", "rt", "b", "t", offb=(i - 1) * 110)
    d.note(194, 304, "each VM boots a full OS: GBs, seconds to minutes")
    d.note(566, 304, "each container is a process: MBs, milliseconds")
    return d, FUND, None, ("pre-has", "Guest OS"), \
        "A VM fakes a whole computer, so it needs its own kernel. A container is just isolated processes on the host kernel."


def docker_arch():
    d = Diagram("docker-arch", 760, 300, "Docker architecture",
                "The docker CLI sends REST calls to dockerd. dockerd manages images, networks and volumes, pulls and pushes images "
                "from a registry, and asks containerd to run containers. containerd starts runc, and runc creates the container "
                "with Linux namespaces and cgroups.")
    d.box("cli", 12, 40, 150, 72, "docker CLI", ["docker build", "docker run, ps"])
    d.box("dockerd", 250, 40, 180, 72, "dockerd", ["images, networks,", "volumes"], cls="dg-hl")
    d.box("ctrd", 520, 40, 200, 72, "containerd", ["runs and watches", "containers"])
    d.box("reg", 250, 200, 180, 72, "Registry", ["Docker Hub, ECR,", "GHCR, private"], cls="dg-hl-2")
    d.box("runc", 520, 152, 200, 56, "runc", "OCI runtime")
    d.box("kern", 520, 232, 200, 56, "Linux kernel", "namespaces + cgroups")
    d.arrow("cli", "dockerd", label="REST API")
    d.arrow("dockerd", "ctrd", label="gRPC")
    d.arrow("dockerd", "reg", "b", "t", both=True, label="pull / push")
    d.arrow("ctrd", "runc", "b", "t")
    d.arrow("runc", "kern", "b", "t")
    return d, FUND, None, ("pre-has", "dockerd (daemon)"), \
        "The CLI is only a client. The real work happens in dockerd, containerd and runc."


def image_layers():
    d = Diagram("image-layers", 700, 330, "Image layers and the container layer",
                "A container is the read-only image layers plus one thin writable layer on top. "
                "Layer 1 is the base image from FROM, layer 2 comes from RUN npm ci, layer 3 from COPY. "
                "The writable layer is deleted when the container is removed. CMD and ENV only change image settings and add no files.")
    d.box("rw", 20, 20, 300, 56, "Writable container layer", "your changes at run time", cls="dg-hl")
    d.group(12, 96, 316, 206, "IMAGE (READ-ONLY)")
    d.box("l3", 28, 128, 284, 46, "Layer 3: COPY . /app")
    d.box("l2", 28, 186, 284, 46, "Layer 2: RUN npm ci")
    d.box("l1", 28, 244, 284, 46, "Layer 1: FROM node:22", cls="dg-hl-2")
    d.note(344, 44, "deleted when the container is removed", anchor="start")
    d.note(344, 64, "(use a volume for data you keep)", anchor="start")
    d.note(344, 156, "changes most often, so it goes last", anchor="start")
    d.note(344, 214, "cached until package-lock.json changes", anchor="start")
    d.note(344, 272, "base image, shared by many images", anchor="start")
    d.note(20, 322, "overlayfs merges all layers into one view. CMD and ENV add no layer, only settings.", anchor="start")
    return d, FUND, None, ("pre-has", "Writable layer"), \
        "Read-only layers are shared and cached. Each container gets only its own thin writable layer."


def multi_stage():
    d = Diagram("multi-stage", 760, 250, "Multi-stage Docker build",
                "Stage 1, the builder, starts from the full Go image with about 500 MB of tools and compiles one binary. "
                "Stage 2 starts from a tiny distroless image and copies only that binary from stage 1. "
                "The final image is about 15 MB and has no shell or compiler. The builder layers are thrown away.")
    d.group(16, 16, 290, 170, "STAGE 1: BUILDER")
    d.group(454, 16, 290, 170, "STAGE 2: FINAL IMAGE")
    d.box("b", 32, 56, 258, 106, "golang:1.22-alpine", ["Go compiler, git, build tools", "go build -o /app", "about 500 MB"], cls="dg-hl-3")
    d.box("p", 470, 56, 258, 106, "distroless/static", ["only the /app binary", "no shell, no compiler", "about 15 MB"], cls="dg-hl")
    d.arrow("b", "p", label="COPY --from=builder")
    d.note(161, 214, "thrown away, never shipped")
    d.note(599, 214, "this is what you push and run")
    return d, ADV, "multi-stage", ("pre-has", "Stage: builder"), \
        "Only what you COPY into the last stage ends up in the image you ship."


def rootless():
    d = Diagram("rootless", 760, 336, "Rootful compared with rootless Docker",
                "In rootful Docker, dockerd runs as root and UID 0 in a container is UID 0 on the host, so an escape can mean root. "
                "In rootless Docker, dockerd runs as your user inside a user namespace, and UID 0 in the container maps to your own "
                "unprivileged user, so an escape only gets your user's rights.")
    d.group(16, 16, 356, 306, "ROOTFUL (DEFAULT)")
    d.group(388, 16, 356, 306, "ROOTLESS")
    d.box("d1", 40, 48, 308, 56, "dockerd", "runs as root")
    d.box("c1", 40, 148, 308, 56, "Container process", "UID 0 inside")
    d.box("h1", 40, 248, 308, 56, "Host: UID 0 (root)", "escape = full control", cls="dg-hl-3")
    d.box("d2", 412, 48, 308, 56, "dockerd + rootlesskit", "runs as your user")
    d.box("c2", 412, 148, 308, 56, "Container process", "UID 0 inside")
    d.box("h2", 412, 248, 308, 56, "Host: UID 1000 (you)", "escape = only your rights", cls="dg-hl")
    d.arrow("d1", "c1", "b", "t", label="starts")
    d.arrow("c1", "h1", "b", "t", label="is really")
    d.arrow("d2", "c2", "b", "t", label="starts")
    d.arrow("c2", "h2", "b", "t", label="maps to")
    return d, ADV, "rootless", ("pre-has", "Rootful Docker"), \
        "Rootless mode uses a user namespace. Root inside the container is a normal user outside it. Ports below 1024 need extra setup."


def compose():
    d = Diagram("compose-up", 800, 330, "What docker compose up creates",
                "docker compose up creates the network myapp_default and the volume myapp_postgres_data, then starts postgres, "
                "redis and api. api starts last because it depends on the other two. On the network, each service name "
                "is a DNS name, so api reaches postgres and redis by name.")
    d.box("up", 16, 122, 182, 56, "docker compose up", "reads compose.yaml")
    d.group(214, 16, 424, 268, "NETWORK: myapp_default")
    d.box("api", 234, 122, 130, 56, "api", "myapp-api-1", cls="dg-hl")
    d.box("pg", 474, 52, 150, 56, "postgres", "myapp-postgres-1")
    d.box("redis", 474, 192, 150, 56, "redis", "myapp-redis-1")
    d.box("vol", 656, 52, 136, 56, "Volume", "postgres_data", cls="dg-hl-2")
    d.arrow("up", "api")
    d.arrow("api", "pg", "r", "l", offa=-12, label="DNS: postgres")
    d.arrow("api", "redis", "r", "l", offa=12, label="DNS: redis")
    d.arrow("pg", "vol")
    d.note(400, 314, "api has depends_on: postgres, redis. So it starts last.")
    return d, COMPOSE, "what-is-compose", ("pre-has", "creates network: myapp_default"), \
        "One command creates the network, the volume and every container. Services find each other by name."


def big_idea():
    d = Diagram("container-parts", 760, 330, "What a container is made of",
                "A container is one ordinary process with three things around it. Namespaces decide what it can see. "
                "cgroups decide how much it can use. A root filesystem made of image layers decides which files it has. "
                "Security filters such as capabilities, seccomp and AppArmor or SELinux sit on top.")
    d.box("proc", 230, 16, 300, 60, "One ordinary process", "for example nginx", cls="dg-hl")
    d.box("ns", 16, 124, 228, 104, "Namespaces", ["what can I see?", "own PIDs, network,", "hostname, mounts, users"])
    d.box("cg", 266, 124, 228, 104, "cgroups", ["how much can I use?", "memory.max = 512M", "cpu.max, pids.max"])
    d.box("fs", 516, 124, 228, 104, "Root filesystem", ["which files are mine?", "image layers (overlayfs)", "+ a thin writable layer"])
    d.box("sec", 16, 258, 728, 56, "Security filters on top", "capabilities, seccomp, AppArmor or SELinux", cls="dg-hl-3")
    d.arrow("proc", "ns", "b", "t", offa=-100)
    d.arrow("proc", "cg", "b", "t")
    d.arrow("proc", "fs", "b", "t", offa=100)
    return d, HOOD, "big-idea", ("pre-has", "one ordinary process"), \
        "There is no container object in the kernel. It is a normal process with these limits applied."


def netns():
    d = Diagram("container-netns", 760, 346, "How container networking works with a bridge",
                "Each container has its own network namespace with an eth0 interface. A veth pair links it to the host. "
                "The host ends of the veth pairs plug into the docker0 bridge at 172.17.0.1. Traffic to the internet "
                "leaves through the host eth0, and NAT (MASQUERADE) rewrites the source address to the host address.")
    d.group(16, 16, 220, 108, "CONTAINER A NETNS")
    d.group(256, 16, 220, 108, "CONTAINER B NETNS")
    d.box("ea", 36, 52, 180, 56, "eth0", "172.17.0.2", cls="dg-hl")
    d.box("eb", 276, 52, 180, 56, "eth0", "172.17.0.3", cls="dg-hl")
    d.group(16, 160, 728, 170, "HOST NETNS")
    d.box("va", 36, 196, 180, 46, "vethA1")
    d.box("vb", 276, 196, 180, 46, "vethB1")
    d.box("br", 36, 262, 420, 52, "docker0 bridge", "172.17.0.1, the containers' gateway", cls="dg-hl-2")
    d.box("he", 530, 262, 194, 52, "host eth0", "the real network card")
    d.box("net", 530, 52, 194, 56, "Internet", "or other hosts")
    d.arrow("ea", "va", "b", "t", offa=40, offb=40, both=True, label="veth pair", lpos=(166, 142))
    d.arrow("eb", "vb", "b", "t", offa=40, offb=40, both=True, label="veth pair", lpos=(406, 142))
    d.arrow("va", "br", "b", "t", offb=-120)
    d.arrow("vb", "br", "b", "t", offb=120)
    d.arrow("br", "he", both=True)
    d.arrow("he", "net", "t", "b", both=True, label="NAT (MASQUERADE)")
    return d, HOOD, "netns", ("pre-has", "veth pair"), \
        "A veth pair works like a cable with one end in the container and one end on the host bridge."


def runtime_stack():
    d = Diagram("runtime-stack", 760, 548, "From docker run or kubelet down to your process",
                "docker run talks to dockerd, which calls containerd. On Kubernetes, the kubelet calls containerd or CRI-O "
                "through the CRI gRPC API. containerd pulls images and starts one containerd-shim per container. The shim calls runc. "
                "runc creates namespaces, joins the cgroup, mounts the root filesystem, drops privileges, then execs your program, "
                "which becomes PID 1 in the container.")
    d.box("cli", 16, 16, 170, 56, "docker run", "you, on a laptop")
    d.box("kubelet", 560, 16, 184, 56, "kubelet", "on every node")
    d.box("dockerd", 16, 110, 170, 56, "dockerd")
    d.box("ctrd", 270, 110, 240, 72, "containerd (or CRI-O)", ["pulls images, unpacks", "layers into snapshots"], cls="dg-hl")
    d.box("shim", 270, 220, 240, 72, "containerd-shim", ["one per container, keeps it", "alive if containerd restarts"])
    d.box("runc", 270, 330, 240, 72, "runc", ["OCI runtime: reads config.json", "exits once the app starts"], cls="dg-hl-2")
    steps = [("clone", "Clone", "new namespaces"), ("join", "Join cgroup", "apply limits"),
             ("mount", "Mount rootfs", "pivot_root"), ("lock", "Lock down", "caps, seccomp"),
             ("exec", "Exec the app", "it becomes PID 1")]
    for i, (bid, t, sub) in enumerate(steps):
        d.box(bid, 16 + 150 * i, 476, 132, 56, t, sub, cls="dg-hl-3" if bid == "exec" else "dg-box")
        if i:
            d.arrow(steps[i - 1][0], bid)
    d.arrow("cli", "dockerd", "b", "t")
    d.arrow("dockerd", "ctrd", "r", "l", offb=-8)
    d.arrow("kubelet", "ctrd", "b", "r", label="CRI (gRPC)")
    d.arrow("ctrd", "shim", "b", "t")
    d.arrow("shim", "runc", "b", "t")
    d.arrow("runc", "clone", "l", "t", label="then, in order")
    return d, HOOD, "runtime-stack", ("pre-has", "containerd-shim"), \
        "Docker and Kubernetes share the same lower layers. runc does the real kernel work, then gets out of the way."


DIAGRAMS = [vm_vs_container, docker_arch, image_layers, multi_stage, rootless, compose, big_idea, netns, runtime_stack]
