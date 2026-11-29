"""Diagrams for k8s pages. See scripts/diagram_core.py."""
from diagram_core import Diagram, sequence, text_w  # noqa: F401

DIAGRAMS = []

K = "Docker-Kubernetes/learn/Kubernetes/"


def pod_netns():
    d = Diagram("pod-netns", 760, 236, "How a pod connects to the network",
                "Each pod has its own network namespace with an eth0 interface and its own IP. A veth pair links it to the node. "
                "On the node, the host end plugs into a bridge such as cni0. Traffic to pods on other nodes goes through an overlay "
                "such as VXLAN or through BGP routes.")
    d.group(16, 16, 240, 108, "POD NETWORK NAMESPACE")
    d.box("eth0", 36, 52, 200, 56, "eth0", "10.244.2.15/24", cls="dg-hl")
    d.box("veth", 296, 52, 150, 56, "veth pair", "pod end to host end")
    d.box("br", 500, 52, 230, 56, "Bridge cni0", "on the node")
    d.box("route", 500, 150, 230, 56, "Other nodes", "overlay (VXLAN) or BGP routes", cls="dg-hl-2")
    d.arrow("eth0", "veth", both=True)
    d.arrow("veth", "br", both=True)
    d.arrow("br", "route", "b", "t", both=True)
    d.note(16, 182, "Some CNIs, such as Cilium or Calico,", anchor="start")
    d.note(16, 202, "route without a bridge. The idea is the same.", anchor="start")
    return d, K + "kubernetes-architecture.html", "worker-nodes", ("pre-has", "Pod network namespace"), \
        "Every pod gets a real IP. The CNI plugin builds this wiring when the pod starts."


def reconcile():
    d = Diagram("k8s-reconcile", 760, 504, "The Kubernetes reconciliation loop",
                "You write the desired state, for example a Deployment with 3 replicas of image v2. The API server stores it in etcd. "
                "Controllers watch the API server. The Deployment controller creates or updates a ReplicaSet, the ReplicaSet controller "
                "creates or deletes Pods, and the scheduler picks a node for each Pod. The kubelet on that node runs the containers "
                "and reports status back to the API server, and the loop repeats.")
    d.box("spec", 230, 16, 300, 56, "Desired state (spec)", "Deployment: 3 replicas, image v2")
    d.box("api", 230, 110, 300, 56, "API server + etcd", "stores spec and status", cls="dg-hl")
    d.box("dc", 40, 220, 210, 56, "Deployment controller")
    d.box("rc", 275, 220, 210, 56, "ReplicaSet controller")
    d.box("sch", 530, 220, 210, 56, "Scheduler")
    d.box("rs", 40, 330, 210, 56, "ReplicaSet", "created or updated")
    d.box("pods", 275, 330, 210, 56, "Pods", "created or deleted")
    d.box("node", 530, 330, 210, 56, "Node chosen", "sets spec.nodeName")
    d.box("kubelet", 275, 432, 210, 56, "kubelet", "runs the containers", cls="dg-hl-2")
    d.arrow("spec", "api", "b", "t", label="kubectl apply")
    d.arrow("api", "dc", "b", "t", offa=-100)
    d.arrow("api", "rc", "b", "t", label="watch")
    d.arrow("api", "sch", "b", "t", offa=100)
    d.arrow("dc", "rs", "b", "t")
    d.arrow("rc", "pods", "b", "t")
    d.arrow("sch", "node", "b", "t")
    d.arrow("pods", "kubelet", "b", "t")
    d.arrow("node", "kubelet", "b", "r")
    d.arrow("kubelet", "api", pts=[(275, 460), (20, 460), (20, 138), (230, 138)], hl=True,
            label="status goes back, loop repeats", lpos=(147, 460))
    return d, K + "kubernetes-architecture.html", "reconciliation", ("pre-has", "DESIRED STATE"), \
        "No component gives orders to another. Each one watches the API server and fixes the gap it owns."


def autoscale():
    d = Diagram("k8s-autoscale", 840, 548, "How autoscaling, rollouts and probes fit together",
                "When traffic goes up, the HPA adds pods based on metrics. If no node has room, the pods stay Pending and the "
                "Cluster Autoscaler or Karpenter adds a node. On a new release, a rolling update makes new pods. Every new pod "
                "starts, passes its startup probe, then must pass the readiness probe before the Service sends it traffic. "
                "The liveness probe restarts a container that gets stuck.")
    d.box("traffic", 16, 16, 230, 46, "Traffic goes up")
    d.box("hpa", 16, 96, 230, 56, "HPA adds pods", "reads CPU or custom metrics", cls="dg-hl")
    d.box("pend", 16, 186, 230, 56, "If no node has room", "the new pods stay Pending")
    d.box("ca", 16, 276, 230, 56, "Node autoscaler", "Cluster Autoscaler or Karpenter", cls="dg-hl")
    d.box("release", 594, 16, 230, 46, "New release")
    d.box("deploy", 594, 96, 230, 56, "Rolling update", "the Deployment makes new pods", cls="dg-hl")
    d.box("start", 16, 380, 230, 56, "Pods start", "on a node with room")
    d.box("startup", 282, 380, 170, 56, "Startup probe", "app has booted?")
    d.box("ready", 488, 380, 170, 56, "Readiness probe", "ready for traffic?", cls="dg-hl-2")
    d.box("svc", 694, 380, 130, 56, "Service", "sends traffic")
    d.box("live", 488, 476, 170, 56, "Liveness probe", "restart if stuck", cls="dg-hl-3")
    d.arrow("traffic", "hpa", "b", "t")
    d.arrow("hpa", "pend", "b", "t")
    d.arrow("pend", "ca", "b", "t")
    d.arrow("ca", "start", "b", "t")
    d.arrow("release", "deploy", "b", "t")
    d.arrow("deploy", "ready", "b", "t", offb=60, label="new pods must pass it first")
    d.arrow("start", "startup")
    d.arrow("startup", "ready")
    d.arrow("ready", "svc", hl=True)
    d.arrow("startup", "live", "b", "l")
    return d, K + "kubernetes-autoscaling-probes-rollouts.html", "big-picture", ("pre-has", "traffic goes up"), \
        "Scaling makes pods, the node autoscaler finds room for them, and probes decide when they get traffic."


def shutdown():
    d = Diagram("pod-shutdown", 800, 300, "What happens when a pod is deleted",
                "Two things start at the same time. Path A: the kubelet runs the preStop hook if there is one, then sends SIGTERM, "
                "waits up to terminationGracePeriodSeconds (30 seconds by default), and sends SIGKILL if the process is still running. "
                "Path B: the pod is removed from the Service endpoints, and kube-proxy, ingress controllers and cloud load balancers "
                "update a little later.")
    d.box("del", 16, 106, 190, 56, "Pod is deleted", "delete, rollout, scale down", cls="dg-hl")
    d.group(240, 12, 548, 100, "A: THE KUBELET STOPS IT")
    d.box("pre", 256, 44, 140, 56, "preStop hook", "if you set one")
    d.box("term", 436, 44, 130, 56, "SIGTERM", "app shuts down")
    d.box("kill", 656, 44, 116, 56, "SIGKILL", "if still alive", cls="dg-hl-3")
    d.group(240, 140, 548, 116, "B: TRAFFIC MOVES AWAY")
    d.box("ep", 256, 172, 284, 72, "Removed from endpoints", ["EndpointSlice controller", "updates the Service"])
    d.box("px", 580, 172, 192, 72, "Proxies update", ["kube-proxy, ingress,", "cloud LBs: a bit later"])
    d.arrow("del", "pre")
    d.arrow("del", "ep")
    d.arrow("pre", "term")
    d.arrow("term", "kill", label="up to 30 s")
    d.arrow("ep", "px")
    d.note(400, 286, "A and B race. Requests can still arrive after SIGTERM, so a short preStop sleep helps.")
    return d, K + "kubernetes-autoscaling-probes-rollouts.html", "shutdown", ("pre-has", "endpoints controller"), \
        "Both paths start at once. That race is why pods can drop requests during a rollout."


def rbac():
    d = Diagram("rbac", 760, 206, "How RBAC connects subjects to permissions",
                "A RoleBinding lists subjects (users, groups or service accounts) and points to one Role. The Role lists the allowed "
                "verbs on resources. Role and RoleBinding work in one namespace. ClusterRole and ClusterRoleBinding work cluster-wide.")
    d.box("subj", 16, 40, 190, 72, "Subject", ["User, Group or", "ServiceAccount"])
    d.box("rb", 296, 44, 180, 64, "RoleBinding", "connects the two", cls="dg-hl")
    d.box("role", 556, 44, 188, 64, "Role", "verbs on resources", cls="dg-hl-2")
    d.arrow("rb", "subj", "l", "r", label="who")
    d.arrow("rb", "role", label="what")
    d.note(380, 160, "Role + RoleBinding = one namespace")
    d.note(380, 182, "ClusterRole + ClusterRoleBinding = the whole cluster")
    return d, K + "kubernetes-config-security.html", "rbac", ("pre-has", "bound by"), \
        "The binding is the glue. Without one, a Role gives nobody anything."


def pod_network():
    d = Diagram("pod-network", 760, 334, "The Kubernetes network model",
                "Every pod gets its own IP address. Pods on one node connect through the CNI plugin on that node. "
                "Pods on different nodes reach each other through an overlay such as VXLAN or through cloud VPC routes, "
                "with no NAT and no port mapping.")
    for i, (x, nip, a, b) in enumerate([(16, "10.0.1.5", "10.244.1.3", "10.244.1.4"), (390, "10.0.2.7", "10.244.2.5", "10.244.2.6")]):
        d.group(x, 16, 354, 210, f"NODE {nip}")
        d.box(f"p{i}a", x + 20, 52, 150, 56, "Pod", a, cls="dg-hl")
        d.box(f"p{i}b", x + 184, 52, 150, 56, "Pod", b, cls="dg-hl")
        d.box(f"cni{i}", x + 20, 150, 314, 56, "CNI plugin", "bridge or eBPF, on every node")
        d.arrow(f"p{i}a", f"cni{i}", "b", "t", offb=-82, both=True)
        d.arrow(f"p{i}b", f"cni{i}", "b", "t", offb=82, both=True)
    d.box("net", 230, 262, 300, 56, "Node network", "overlay (VXLAN) or VPC routes", cls="dg-hl-2")
    d.arrow("cni0", "net", "b", "l", both=True)
    d.arrow("cni1", "net", "b", "r", both=True)
    return d, K + "kubernetes-networking.html", "networking-model", ("pre-has", "Node 10.0.1.5"), \
        "Any pod can reach any other pod by its IP, on the same node or another one, without NAT."


def operator_idea():
    d = Diagram("operator-loop", 760, 226, "What an operator does",
                "You write a custom object, for example kind Database with replicas 3. The operator watches it and, again and again, "
                "reads the desired state, reads the actual state, takes one step toward the desired state, and writes what it saw "
                "into status, for example ready 3 of 3.")
    d.box("cr", 16, 46, 210, 72, "Your Database object", ["kind: Database", "spec.replicas: 3"], cls="dg-hl")
    d.box("op", 330, 30, 414, 104, "Operator, again and again", ["1. read desired state (spec)", "2. read actual state (pods, PVCs)",
                                                                  "3. take one step toward desired", "4. write what it saw into status"], cls="dg-hl-2")
    d.arrow("cr", "op", label="watch")
    d.arrow("op", "cr", pts=[(537, 134), (537, 190), (121, 190), (121, 118)], label="status: ready 3/3", lpos=(329, 190))
    return d, K + "kubernetes-operators-crds.html", "idea", ("pre-has", "kind: Database  |"), \
        "You describe what you want. The operator keeps doing small steps until the world matches."


def controller_chain():
    d = Diagram("controller-chain", 760, 288, "What happens after kubectl scale",
                "kubectl scale changes the Deployment in the API server, which stores it in etcd. Each next step is a different "
                "component that watches the API server: the Deployment controller updates the ReplicaSet, the ReplicaSet controller "
                "creates two new Pods, the scheduler picks a node for each, and the kubelet on that node starts the containers.")
    left = [("s1", "1. kubectl scale --replicas=5", "you change the desired state"),
            ("s2", "2. API server", "stores spec.replicas = 5 in etcd"),
            ("s3", "3. Deployment controller", "sets ReplicaSet web-7d9f to 5")]
    right = [("s4", "4. ReplicaSet controller", "sees 3 pods, creates 2 (no node yet)"),
             ("s5", "5. Scheduler", "picks a node for each new pod"),
             ("s6", "6. kubelet on that node", "starts containers, reports status")]
    for col, (x, items) in enumerate([(16, left), (416, right)]):
        for i, (bid, t, s) in enumerate(items):
            d.box(bid, x, 16 + 100 * i, 328, 56, t, s, cls="dg-hl" if bid == "s2" else "dg-box")
    d.arrow("s1", "s2", "b", "t", label="writes")
    d.arrow("s2", "s3", "b", "t", label="watch")
    d.arrow("s3", "s4", "r", "l")
    d.arrow("s4", "s5", "b", "t", label="watch")
    d.arrow("s5", "s6", "b", "t", label="watch")
    return d, K + "kubernetes-operators-crds.html", "controllers", ("pre-has", "kubectl scale deploy web"), \
        "Five different components, and none of them calls another. They all talk only through the API server."


def informer():
    d = Diagram("informer-queue", 760, 262, "Inside a controller: informer, work queue and reconcile",
                "The informer lists objects once, then watches the API server for changes and keeps a local cache. "
                "It puts the key of each changed object, such as default/orders-db, on a work queue that removes duplicates and "
                "limits the rate. Workers take keys and call reconcile, which reads from the cache and writes to the API server. "
                "On an error the key is put back on the queue with back-off.")
    d.box("api", 16, 16, 170, 46, "API server")
    d.box("inf", 16, 128, 170, 64, "Informer", "+ local cache")
    d.box("q", 274, 116, 222, 88, "Work queue", ["keys like default/orders-db", "de-duplicated,", "rate-limited"], cls="dg-hl")
    d.box("rec", 560, 128, 184, 64, "reconcile(key)", ["reads the cache"], cls="dg-hl-2")
    d.arrow("api", "inf", "b", "t", label="list, then watch")
    d.arrow("inf", "q", label="key")
    d.arrow("q", "rec")
    d.arrow("rec", "api", pts=[(652, 128), (652, 39), (186, 39)], label="writes changes", lpos=(419, 39))
    d.arrow("rec", "q", pts=[(652, 192), (652, 240), (385, 240), (385, 204)], dash=True,
            label="error? requeue with back-off", lpos=(518, 240))
    return d, K + "kubernetes-operators-crds.html", "controllers", ("pre-has", "informer"), \
        "Reads come from the local cache, so a controller does not hammer the API server."


def owners():
    d = Diagram("owner-refs", 760, 262, "Owner references of an operator's objects",
                "The Database orders-db owns a StatefulSet, a Service and a backup CronJob. The StatefulSet owns the pods "
                "orders-db-0, -1 and -2. When the Database is deleted, the garbage collector deletes everything it owns.")
    d.box("db", 16, 100, 200, 56, "Database orders-db", "your custom object", cls="dg-hl")
    d.box("sts", 290, 16, 200, 56, "StatefulSet", "orders-db")
    d.box("svc", 290, 100, 200, 56, "Service", "orders-db")
    d.box("cron", 290, 184, 200, 56, "CronJob", "orders-db-backup")
    d.box("pods", 556, 16, 188, 56, "Pods", "orders-db-0, -1, -2", cls="dg-hl-2")
    d.arrow("db", "sts", offa=-12, label="owns")
    d.arrow("db", "svc")
    d.arrow("db", "cron", offa=12)
    d.arrow("sts", "pods", label="owns")
    d.note(650, 120, "Delete the Database and")
    d.note(650, 140, "the garbage collector")
    d.note(650, 160, "deletes the rest.")
    return d, K + "kubernetes-operators-crds.html", "owners", ("pre-has", "Database orders-db"), \
        "Each child has an ownerReference that points to its parent."


def scheduling():
    d = Diagram("scheduler-steps", 760, 450, "How the scheduler places a pod",
                "A new pod has an empty spec.nodeName. Step 1, filter, drops every node that cannot run the pod. If no node is left, "
                "the pod stays Pending and preemption may run. Step 2, score, gives each remaining node 0 to 100 per rule and picks "
                "the highest total. Step 3, bind, writes spec.nodeName. The kubelet on that node then starts the containers.")
    d.box("pod", 16, 16, 280, 56, "New pod", "spec.nodeName is empty")
    d.box("filter", 16, 108, 280, 88, "1. Filter", ["drop nodes that cannot run it:", "low CPU or memory, taint,", "affinity or spread rule"], cls="dg-hl")
    d.box("score", 16, 232, 280, 72, "2. Score", ["each rule gives 0-100,", "highest total wins"], cls="dg-hl")
    d.box("bind", 16, 340, 280, 56, "3. Bind", "write spec.nodeName", cls="dg-hl")
    d.box("pend", 470, 124, 274, 56, "Pod stays Pending", "preemption may free room", cls="dg-hl-3")
    d.box("kubelet", 470, 340, 274, 56, "kubelet on that node", "starts the containers", cls="dg-hl-2")
    d.arrow("pod", "filter", "b", "t")
    d.arrow("filter", "score", "b", "t")
    d.arrow("filter", "pend", label="0 nodes left")
    d.arrow("score", "bind", "b", "t")
    d.arrow("bind", "kubelet", label="pod is bound")
    d.note(16, 434, "Filter is a hard yes or no. Score only ranks the nodes that passed.", anchor="start")
    return d, K + "kubernetes-scheduling.html", "big-picture", ("pre-has", "1. FILTER"), \
        "Filter, then score, then bind. A Pending pod usually failed the filter step."


def pv_pvc():
    d = Diagram("pv-pvc", 800, 236, "Pod, PVC, PV and StorageClass",
                "The Pod names a PersistentVolumeClaim. The PVC is a request, for example 10Gi ReadWriteOnce. It is bound to a "
                "PersistentVolume, the actual volume, which is backed by a real disk such as EBS, a persistent disk or NFS. "
                "A StorageClass creates PVs on demand.")
    d.box("pod", 16, 40, 140, 72, "Pod", ["volumes:", "claimName"])
    d.box("pvc", 236, 40, 160, 72, "PVC", ["the request:", "10Gi, ReadWriteOnce"], cls="dg-hl")
    d.box("pv", 486, 40, 150, 72, "PV", ["the actual", "volume"], cls="dg-hl-2")
    d.box("disk", 666, 40, 118, 72, "Real disk", ["EBS, PD,", "NFS, ..."])
    d.box("sc", 476, 160, 170, 56, "StorageClass", "makes PVs on demand")
    d.arrow("pod", "pvc", label="uses")
    d.arrow("pvc", "pv", label="bound to")
    d.arrow("pv", "disk")
    d.arrow("sc", "pv", "t", "b", label="provisions")
    return d, K + "kubernetes-storage.html", "pv-pvc", ("pre-has", "binds to"), \
        "Apps ask for storage with a PVC. They never need to know which disk they got."


def lifecycle():
    stages = [("1. Schedule", "scheduler picks a node", "Pending"),
              ("2. Prepare", "network and volumes set up", "ContainerCreating (stuck)"),
              ("3. Pull", "image is downloaded", "ErrImagePull, ImagePullBackOff"),
              ("4. Configure", "env from ConfigMap, Secret", "CreateContainerConfigError"),
              ("5. Run", "your process runs", "Error, CrashLoopBackOff, OOMKilled"),
              ("6. Ready", "readiness probe passes", "Running but READY 0/1"),
              ("7. Stop", "later, when deleted", "Terminating (stuck)")]
    d = Diagram("pod-lifecycle", 760, 560, "Pod lifecycle stages and how each one fails",
                "A pod goes through seven stages. Each stage has its own failure status: " +
                "; ".join(f"{a}: {c}" for a, b, c in stages) + ".")
    d.note(16, 30, "STAGE", anchor="start", cls="dg-n")
    d.note(390, 30, "IF IT FAILS, YOU SEE", anchor="start", cls="dg-n")
    for i, (t, s, f) in enumerate(stages):
        y = 44 + i * 72
        d.box(f"s{i}", 16, y, 260, 52, t, s, cls="dg-hl" if i < 6 else "dg-box")
        d.box(f"f{i}", 390, y + 3, 354, 46, f, cls="dg-hl-3")
        d.arrow(f"s{i}", f"f{i}", dash=True)
        if i:
            d.arrow(f"s{i - 1}", f"s{i}", "b", "t", dash=(i == 6))
    return d, K + "kubernetes-troubleshooting.html", "lifecycle", ("pre-has", "1. SCHEDULE"), \
        "Read the status, find the stage, and you know where to look first."


def pod_anatomy():
    d = Diagram("pod-anatomy", 600, 230, "Inside a pod",
                "A pod with IP 10.244.1.8 runs two containers: the app on port 8080 and a logging sidecar. "
                "They share one network namespace, so they talk over localhost, and they share volumes and the hostname.")
    d.group(16, 16, 568, 198, "POD 10.244.1.8")
    d.box("app", 40, 52, 200, 64, "app", "listens on :8080", cls="dg-hl")
    d.box("side", 360, 52, 200, 64, "sidecar", "ships the logs")
    d.box("shared", 40, 142, 520, 56, "Shared by both containers", "one IP and localhost, volumes, hostname", cls="dg-box-2")
    d.arrow("app", "side", both=True, label="localhost")
    return d, K + "kubernetes-workloads.html", "pods", ("pre-has", "Pod  10.244.1.8"), \
        "A pod is the unit Kubernetes schedules. Its containers always run together on one node."


def deployment_rs():
    d = Diagram("deployment-rs", 760, 222, "A Deployment and its ReplicaSets",
                "The Deployment api wants 3 replicas of image v2. It owns two ReplicaSets. The new one, revision 2 with image v2, "
                "runs 3 pods. The old one, revision 1 with image v1, is scaled to 0 and kept so you can roll back.")
    d.box("dep", 16, 76, 200, 72, "Deployment api", ["desired: 3 replicas", "image v2"], cls="dg-hl")
    d.box("rs2", 296, 24, 240, 64, "ReplicaSet api-7d4f8b", "revision 2, image v2", cls="dg-hl")
    d.box("rs1", 296, 136, 240, 64, "ReplicaSet api-9a2c1e", "revision 1, image v1")
    d.box("pods", 600, 24, 144, 64, "3 Pods", "running v2", cls="dg-hl-2")
    d.arrow("dep", "rs2", offa=-12)
    d.arrow("dep", "rs1", offa=12)
    d.arrow("rs2", "pods")
    d.note(560, 164, "scaled to 0, kept", anchor="start")
    d.note(560, 184, "for rollback", anchor="start")
    return d, K + "kubernetes-workloads.html", "deployments", ("pre-has", "ReplicaSet api-7d4f8b"), \
        "A rollback just scales the old ReplicaSet up and the new one down."


def daemonset():
    d = Diagram("daemonset", 760, 262, "A DaemonSet runs one pod per node",
                "The DaemonSet controller makes sure every eligible node runs exactly one copy of the pod, for example a log or "
                "metrics agent. When a node joins, it gets a pod. When a node leaves, its pod is removed.")
    d.box("ds", 16, 16, 728, 56, "DaemonSet", "one pod per eligible node", cls="dg-hl")
    for i in range(3):
        x = 16 + 250 * i
        d.group(x, 110, 228, 130, f"NODE {i + 1}")
        d.box(f"p{i}", x + 24, 150, 180, 64, "Agent pod", "logs, metrics, CNI", cls="dg-hl-2")
        d.arrow("ds", f"p{i}", "b", "t", offa=(i - 1) * 250)
    return d, K + "kubernetes-workloads.html", "daemonsets", ("pre-has", "DS   "), \
        "Add a node and it gets the pod. Remove a node and its pod goes away."


DIAGRAMS = [pod_netns, reconcile, autoscale, shutdown, rbac, pod_network, operator_idea, controller_chain, informer,
            owners, scheduling, pv_pvc, lifecycle, pod_anatomy, deployment_rs, daemonset]
