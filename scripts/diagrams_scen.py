"""Diagrams for the Scenarios pages. See scripts/diagram_core.py."""
from diagram_core import Diagram, sequence, text_w  # noqa: F401

SC = "CS-Fundamentals/learn/Scenarios/"


def lock_queue():
    d = Diagram("lock-queue", 800, 300, "How one ALTER TABLE makes everyone wait",
                "Time runs left to right. A long report holds an ACCESS SHARE lock on accounts, a slow SELECT inside a transaction. "
                "Then ALTER TABLE wants ACCESS EXCLUSIVE and waits for the report. Then SELECT 1 wants ACCESS SHARE. It would fit "
                "with the report, but it must wait behind the ALTER. SELECT 2 also waits. Then everything that touches accounts, "
                "like the login page, waits.")
    d.arrow("t0", "t1", pts=[(150, 24), (784, 24)], label="time")
    rows = [("Long report", 150, "holds ACCESS SHARE (slow SELECT in a transaction)", "dg-hl-2"),
            ("ALTER TABLE", 200, "wants ACCESS EXCLUSIVE: waits for the report", "dg-hl-3"),
            ("SELECT #1", 250, "wants ACCESS SHARE: waits BEHIND the ALTER", "dg-box"),
            ("SELECT #2", 300, "wants ACCESS SHARE: also waits", "dg-box"),
            ("Login page", 350, "everything on accounts waits", "dg-box-2")]
    for k, (name, x, text, cls) in enumerate(rows):
        y = 48 + 46 * k
        d.note(16, y + 23, name, anchor="start", cls="dg-n")
        d.box(f"r{k}", x, y, 784 - x, 36, text, cls=cls)
    d.note(400, 290, "SELECT #1 would fit with the report, but the lock queue is first come, first served.")
    return d, SC + "scenario-database-lock-waits.html", "queues", ("pre-has", "would fit with the report"), \
        "The ALTER waits for the report, and every new query waits for the ALTER."


def deleted_open():
    d = Diagram("deleted-open", 800, 316, "A deleted file that still uses space",
                "Before rm: the directory /mnt/lab has the entry app.log, which points to inode 2, which owns 64 MB of blocks. "
                "After rm: the directory has no entry, but process 67144 still has the file open as fd 3. So inode 2 and its 64 MB "
                "of blocks are still in use.")
    d.group(16, 16, 372, 290, "BEFORE rm")
    d.group(412, 16, 372, 290, "AFTER rm", align="right")
    d.box("ld", 36, 140, 150, 56, "/mnt/lab", "\"app.log\" -> inode 2")
    d.box("li", 226, 140, 142, 56, "inode 2", "links: 1", cls="dg-hl")
    d.box("lb", 219, 236, 156, 56, "64 MB of blocks", cls="dg-hl-2")
    d.arrow("ld", "li")
    d.arrow("li", "lb", "b", "t")
    d.box("rd", 432, 56, 150, 56, "/mnt/lab", "no app.log entry", cls="dg-box-2")
    d.box("rp", 432, 140, 150, 56, "PID 67144", "fd 3 is still open")
    d.box("ri", 622, 140, 142, 56, "inode 2", "links: 0", cls="dg-hl")
    d.box("rb", 615, 236, 156, 56, "64 MB of blocks", "still used!", cls="dg-hl-3")
    d.arrow("rp", "ri")
    d.arrow("ri", "rb", "b", "t")
    return d, SC + "scenario-disk-full.html", "deleted-open", ("pre-has", "fd 3 of PID 67144"), \
        "rm only removes the name. The space comes back when the last process closes the file."


def deploy_path():
    d = Diagram("deploy-path", 860, 290, "The path of a request to the orders pods",
                "The user connects over HTTPS to the cloud load balancer, which sends the request to the ingress controller pods, "
                "nginx. The ingress controller picks a pod IP from the Service's endpoint list, and keeps its own copy of that list. "
                "It sends the request to one of the pods orders-1 to orders-6.")
    d.box("u", 16, 40, 110, 56, "User")
    d.box("lb", 196, 40, 190, 56, "Cloud load balancer")
    d.box("ing", 456, 32, 240, 72, "Ingress controller", ["nginx pods; pick a pod IP from", "their own copy of the endpoints"], cls="dg-hl")
    d.arrow("u", "lb", label="HTTPS")
    d.arrow("lb", "ing")
    pods = [("p1", "orders-1"), ("p2", "orders-2"), ("pd", "..."), ("p6", "orders-6")]
    for k, (b, t) in enumerate(pods):
        d.box(b, 311 + 140 * k, 200, 110, 56, t, "pod" if b != "pd" else (), cls="dg-box-2" if b == "pd" else "dg-hl-2")
        d.arrow("ing", b, "b", "t")
    return d, SC + "scenario-errors-during-deploys.html", "path", ("pre-has", "cloud load balancer"), \
        "The ingress controller, not Kubernetes, decides which pod gets each request."


def stop_race():
    d = Diagram("stop-race", 820, 264, "Why a stopping pod returns 502",
                "At t = 0 s the pod is marked terminating. Two things start at once. The kubelet sends SIGTERM and the app exits "
                "at once. The pod is removed from the endpoint list, but the ingress, kube-proxy and the load balancer each get "
                "the news at a different time, within about 0 to 2 seconds. Between the app exiting and everyone having the news, "
                "traffic still goes to a closed port: 502 Connection refused.")
    d.box("t", 16, 92, 170, 56, "Pod terminating", "t = 0 s", cls="dg-hl")
    d.box("s", 236, 24, 230, 56, "kubelet sends SIGTERM")
    d.box("x", 516, 24, 200, 56, "App exits at once", "t = 0 s", cls="dg-hl-3")
    d.box("e", 236, 160, 230, 56, "Removed from endpoints")
    d.box("n", 516, 160, 240, 56, "Ingress, kube-proxy, LB", "each hear at t = 0 to 2 s", cls="dg-hl-2")
    d.arrow("t", "s")
    d.arrow("t", "e")
    d.arrow("s", "x")
    d.arrow("e", "n")
    d.note(410, 252, "In between, traffic still goes to a closed port: 502 Connection refused.", cls="dg-n")
    return d, SC + "scenario-errors-during-deploys.html", "race", ("pre-has", "kubelet sends SIGTERM"), \
        "The app stops before the rest of the system knows it is gone."


def start_race():
    d = Diagram("start-race", 842, 96, "Why a starting pod returns 502",
                "A new pod is created and its container starts, but the app is still loading. With no readiness probe, Kubernetes "
                "treats a running container as ready, so the pod is added to the endpoint list at once. Traffic goes to a port that "
                "is not listening yet: 502.")
    steps = [("a", "New pod starts", "app still loading", "dg-box"),
             ("b", "No readiness probe", "running = ready", "dg-box-2"),
             ("c", "Added to endpoints", "at once", "dg-box"),
             ("e", "Traffic arrives", "port not listening: 502", "dg-hl-3")]
    for k, (b, t, s, c) in enumerate(steps):
        d.box(b, 16 + 210 * k, 20, 180, 56, t, s, cls=c)
    for a, b in zip("abc", "bce"):
        d.arrow(a, b)
    return d, SC + "scenario-errors-during-deploys.html", "race", ("pre-has", "no readiness probe"), \
        "A readiness probe keeps the pod out of the endpoint list until the app really listens."


def keepalive():
    d = sequence("keepalive-race", "The keep-alive timeout race",
                 "The proxy's idle timeout is 60 seconds and the app's is 5 seconds. At t = 0 the last request on connection 7 "
                 "finishes and both sides keep it open. At t = 5.000 the app closes the idle connection and sends FIN. At the same "
                 "moment, before the FIN arrives, the proxy sends a new request on connection 7. The app's kernel sees a closed "
                 "connection and answers RST. The proxy logs upstream prematurely closed and returns 502 to the user.",
                 [("u", "User", ""), ("p", "Proxy", "idle timeout 60 s"), ("a", "App", "idle timeout 5 s")],
                 [("note", 540, "t = 0: last request on #7 done; #7 stays open", "middle"),
                  ("msg", "a", "p", "t = 5.000: FIN (idle 5 s)", {"dash": True}),
                  ("msg", "p", "a", "t = 5.000: new request on #7"),
                  ("act", "a", "kernel: #7 is closed", "l"),
                  ("msg", "a", "p", "RST"),
                  ("act", "p", "\"upstream prematurely closed\"", "r"),
                  ("msg", "p", "u", "502")],
                 W=800, gaps=[90, 380, 700])
    return d, SC + "scenario-errors-during-deploys.html", "keepalive", ("pre-has", "proxy idle timeout"), \
        "The side that sends requests must close idle connections first: make the app's timeout longer than the proxy's."


def memory_numbers():
    d = Diagram("memory-numbers", 800, 270, "VSZ, RSS and what the cgroup counts",
                "Virtual size, VSZ, is everything the process has reserved, touched or not. Most of it is reserved but never "
                "touched, which costs nothing. The rest is resident in RAM, the RSS. The container's cgroup counts memory.current: "
                "anon memory, the heap, stacks and tmpfs, which cannot be dropped without swap, plus file page cache, split into "
                "active and inactive. The working set is memory.current minus inactive file.")
    d.note(40, 30, "virtual size (VSZ): everything the process has reserved, touched or not", anchor="start", cls="dg-n")
    d.strip("v", 40, 42, [("v1", 480, "Reserved, never touched", "costs nothing", "dg-box-2"),
                          ("v2", 240, "Resident in RAM (RSS)", (), "dg-hl")], 56)
    d.note(40, 136, "the container's cgroup counts (memory.current)", anchor="start", cls="dg-n")
    d.strip("c", 40, 148, [("an", 400, "anon: heap, stacks, tmpfs", "cannot be dropped (no swap)", "dg-hl-3"),
                           ("fa", 160, "file: active", "page cache", "dg-hl-2"),
                           ("fi", 160, "file: inactive", "page cache", "dg-box-2")], 56)
    d.arrow("w0", "w1", pts=[(40, 240), (600, 240)], both=True, label="working set = memory.current - inactive file")
    return d, SC + "scenario-pod-oomkilled-memory-leak.html", "memory-numbers", ("pre-has", "virtual size (VSZ)"), \
        "Page cache can be dropped under pressure. Anon memory cannot (no swap), so anon growth is what leads to OOMKilled."


def oom_graphs():
    d = Diagram("oom-patterns", 900, 300, "Three memory patterns that end in OOMKilled",
                "A, a leak: memory climbs steadily to the 1Gi limit, the pod is killed, and it repeats, at 42, 84 and 126 minutes. "
                "B, the limit is too small: memory is flat but just above the limit right after start, so the pod restarts every "
                "few seconds or minutes, during startup. C, a spike: memory is flat and normal, then one huge request, such as a "
                "huge upload or a query with no LIMIT, jumps past the limit.")
    panels = [(16, "A. Leak: climb, kill, repeat"), (316, "B. Limit too small"), (616, "C. Spike")]
    top, base = 80, 230
    for k, (x0, title) in enumerate(panels):
        d.note(x0 + 134, 26, title, cls="dg-n")
        d.arrow(f"ax{k}", f"bx{k}", pts=[(x0 + 20, base), (x0 + 268, base)])
        d.arrow(f"ay{k}", f"by{k}", pts=[(x0 + 20, base), (x0 + 20, 44)])
        d.line(x0 + 20, top, x0 + 264, top)
        d.note(x0 + 264, top - 24, "limit 1Gi", anchor="end")
    x0 = 16 + 20
    pts = []
    for i in range(3):
        a = x0 + 4 + i * 76
        pts += [(a, base - 6), (a + 74, top)]
    pts.append((x0 + 4 + 3 * 76, base - 6))
    d.poly(pts)
    for i in range(3):
        d.dot(x0 + 78 + i * 76, top, cls="dg-dot-2")
    for i, t in enumerate(["0", "42m", "84m", "126m"]):
        d.note(x0 + 4 + i * 76, base + 18, t)
    x0 = 316 + 20
    pts = [(x0 + 4, base - 6)]
    for i in range(6):
        a = x0 + 24 + i * 32
        pts += [(a, top - 6), (a + 2, base - 6)]
    d.poly(pts)
    d.note(x0 + 124, base + 18, "restarts every few seconds or minutes")
    d.note(x0 + 124, base + 36, "during startup")
    x0 = 616 + 20
    d.poly([(x0 + 4, base - 40), (x0 + 150, base - 40), (x0 + 152, top - 8)])
    d.dot(x0 + 152, top - 8, cls="dg-dot-2")
    d.note(x0 + 70, base - 50, "normal")
    d.note(x0 + 124, base + 18, "one big request (huge upload,")
    d.note(x0 + 124, base + 36, "a query with no LIMIT)")
    return d, SC + "scenario-pod-oomkilled-memory-leak.html", "graph", ("pre-has", "LIMIT TOO SMALL"), \
        "The shape of the memory graph tells you which of the three you have."


def db_map():
    d = Diagram("db-path-map", 800, 210, "Every hop from the pod to the database",
                "The checkout pod, 10.0.3.17, sends to its node, a VM at 10.1.20.15, then the route table of network B, the peering "
                "connection, the route table of network A, the security group, and finally PostgreSQL at 10.0.12.34 port 5432.")
    row1 = [("pod", "Checkout pod", "10.0.3.17 (?)"), ("node", "Node (VM)", "10.1.20.15"),
            ("rb", "Network B", "route table"), ("peer", "Peering", "connection")]
    for k, (b, t, s) in enumerate(row1):
        d.box(b, 16 + 196 * k, 16, 160, 56, t, s, cls="dg-hl" if b == "pod" else "dg-box")
    d.box("ra", 604, 136, 160, 56, "Network A", "route table")
    d.box("sg", 408, 136, 160, 56, "Security group", cls="dg-box-2")
    d.box("pg", 172, 136, 200, 56, "PostgreSQL", "10.0.12.34:5432", cls="dg-hl-2")
    for a, b in (("pod", "node"), ("node", "rb"), ("rb", "peer")):
        d.arrow(a, b)
    d.arrow("peer", "ra", "b", "t")
    d.arrow("ra", "sg", "l", "r")
    d.arrow("sg", "pg", "l", "r")
    return d, SC + "scenario-service-cannot-reach-database.html", "map", ("pre-has", "Layers to check, in order"), \
        "A packet must pass every hop, and the reply must find its way back the same way."


def db_fix():
    d = Diagram("db-fix-path", 800, 140, "The fixed path through PgBouncer",
                "The pod 10.0.3.17 connects to PgBouncer at 10.1.5.10 port 6432, which connects to PostgreSQL at 10.0.12.34 port "
                "5432. 10.1.5.10 is in 10.1.0.0/16, so the pod's traffic takes the normal route via eth0 and is masqueraded to "
                "the node IP.")
    d.box("pod", 16, 20, 180, 56, "Pod", "10.0.3.17")
    d.box("pgb", 296, 20, 200, 56, "PgBouncer", "10.1.5.10:6432", cls="dg-hl")
    d.box("pg", 596, 20, 188, 56, "PostgreSQL", "10.0.12.34:5432", cls="dg-hl-2")
    d.arrow("pod", "pgb")
    d.arrow("pgb", "pg")
    d.note(400, 112, "10.1.5.10 is in 10.1.0.0/16: the normal route via eth0, masqueraded to the node IP.")
    return d, SC + "scenario-service-cannot-reach-database.html", "fix", ("pre-has", "PgBouncer 10.1.5.10:6432"), \
        "The pod now talks to an address in its own network, which already routes fine."


def api_map():
    d = Diagram("slow-api-map", 800, 380, "The layers a slow API request passes through",
                "The phone app does a DNS lookup and a TCP and TLS handshake, the network layer, to reach the load balancer, "
                "which has a 3 second timeout. The load balancer sends the request to one of API servers 1 to 4, the OS layer: "
                "CPU, memory and threads. Each server has 50 worker threads and a database connection pool of 10. The servers "
                "query the PostgreSQL primary, the database layer: queries, locks and disk.")
    d.box("ph", 40, 16, 400, 50, "Phone app")
    d.box("lb", 40, 116, 400, 56, "Load balancer", "timeout 3 s")
    d.box("api", 40, 222, 400, 56, "API servers 1 to 4", "each: 50 worker threads, DB connection pool of 10", cls="dg-hl")
    d.box("pg", 40, 316, 400, 50, "PostgreSQL primary", cls="dg-hl-2")
    d.arrow("ph", "lb", "b", "t")
    d.arrow("lb", "api", "b", "t")
    d.arrow("api", "pg", "b", "t")
    d.note(480, 86, "NETWORK: DNS lookup, TCP + TLS handshake", anchor="start", cls="dg-n")
    d.note(480, 254, "OS: CPU, memory, threads", anchor="start", cls="dg-n")
    d.note(480, 345, "DATABASE: queries, locks, disk", anchor="start", cls="dg-n")
    return d, SC + "scenario-slow-api-debugging.html", "map", ("pre-has", "phone app"), \
        "A slow request can be slow at any layer. Check each one, top to bottom."


DIAGRAMS = [lock_queue, deleted_open, deploy_path, stop_race, start_race, keepalive, memory_numbers, oom_graphs,
            db_map, db_fix, api_map]
