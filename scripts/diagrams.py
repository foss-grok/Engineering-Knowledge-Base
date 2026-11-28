#!/usr/bin/env python3
"""Architecture diagrams as clean inline SVG, written into site pages.

Each diagram is described with boxes, groups and arrows. The script computes
every coordinate, then checks the layout before writing anything:

  - every label fits inside its box (measured with a wide font, so it also
    fits with narrower system fonts)
  - boxes do not overlap each other, and everything stays inside the canvas
  - each arrow starts and ends exactly on the edge of the boxes it connects
  - no arrow line passes through a box it does not connect
  - arrow labels and notes do not cover any box, line or other label

Colors come from CSS variables (see figure.diagram in styles.css), so the
same SVG works in the light and the dark theme.

The SVG goes between <!-- diagram:NAME:start --> and <!-- diagram:NAME:end -->
markers. The first time, it replaces an old ASCII drawing (a <pre> block) or is
inserted after a paragraph of the target section.

Drawing and checking code: scripts/diagram_core.py
Diagrams: this file (the first six) and scripts/diagrams_*.py (one per subject)

Usage:
  python3 scripts/diagrams.py           # check layouts and write pages
  python3 scripts/diagrams.py --check   # CI: fail on a bad layout or a stale page
"""
import sys

from diagram_core import ROOT, Diagram, figure, place  # noqa: F401
import diagrams_os
import diagrams_net
import diagrams_db
import diagrams_docker
import diagrams_k8s
import diagrams_ai
import diagrams_scen
import diagrams_ops


# ───────────────────────── diagrams ─────────────────────────


def k8s():
    d = Diagram("k8s-arch", 760, 514, "Kubernetes cluster architecture",
                "kubectl talks to the API server. The scheduler and controller manager watch the API server. "
                "Only the API server reads and writes etcd. On each worker node the kubelet watches the API server "
                "and starts pods through the container runtime. kube-proxy programs Service rules.")
    d.box("kubectl", 290, 16, 180, 46, "kubectl / CI")
    d.group(20, 86, 720, 176, "CONTROL PLANE")
    d.box("sched", 44, 118, 200, 56, "kube-scheduler", "picks a node for each pod")
    d.box("cm", 44, 190, 200, 56, "controller-manager", "reconcile loops")
    d.box("api", 290, 146, 180, 64, "kube-apiserver", "the only front door", cls="dg-hl")
    d.box("etcd", 540, 146, 180, 64, "etcd", "cluster state (key-value)", cls="dg-hl-2")
    d.arrow("kubectl", "api", "b", "t", label="HTTPS + auth")
    d.arrow("sched", "api", "r", "l", offb=-14, both=True)
    d.arrow("cm", "api", "r", "l", offb=14, both=True)
    d.arrow("api", "etcd", "r", "l", both=True, hl=True)
    for i, x in enumerate((20, 390)):
        d.group(x, 312, 350, 186, f"WORKER NODE {i + 1}")
        d.box(f"proxy{i}", x + 20, 344, 144, 56, "kube-proxy", "Service rules")
        d.box(f"kubelet{i}", x + 180, 344, 150, 56, "kubelet", "node agent")
        d.box(f"pods{i}", x + 20, 426, 144, 56, "Pods", "your containers", cls="dg-hl-3")
        d.box(f"rt{i}", x + 180, 426, 150, 56, "containerd", "runtime + CNI")
        d.arrow(f"rt{i}", f"pods{i}", "l", "r")
    d.arrow("api", "kubelet0", "b", "t", offa=-24, both=True, label="watch pods, report status", lpos=(186, 290))
    d.arrow("api", "kubelet1", "b", "t", offa=24, both=True)
    d.arrow("kubelet0", "rt0", "b", "t")
    d.arrow("kubelet1", "rt1", "b", "t")
    return d, "Docker-Kubernetes/learn/Kubernetes/kubernetes-architecture.html", "cluster-overview", ("replace-pre", 0), \
        "Everything goes through the API server. Components watch it for changes and write their results back."


def rag():
    d = Diagram("rag-pipeline", 760, 384, "RAG pipeline: ingest and query",
                "Offline, documents are split into chunks, embedded, and stored in a vector index. "
                "For each question, the question is embedded, the index returns the nearest chunks, a reranker keeps the best ones, "
                "a prompt is built with those chunks, and the LLM writes an answer with citations.")
    d.group(20, 16, 720, 116, "INGEST (WHEN DOCUMENTS CHANGE)")
    y = 52
    for i, (bid, t, s) in enumerate([("docs", "Documents", "PDF, HTML, wiki"), ("chunk", "Split", "into chunks"),
                                      ("embed", "Embed", "each chunk"), ("index", "Vector index", "+ BM25 index")]):
        d.box(bid, 40 + i * 175, y, 150, 60, t, s, cls="dg-hl-2" if bid == "index" else "dg-box")
    d.arrow("docs", "chunk"); d.arrow("chunk", "embed"); d.arrow("embed", "index")
    d.group(20, 164, 720, 204, "QUERY (EVERY QUESTION)")
    for i, (bid, t, s) in enumerate([("q", "Question", "from the user"), ("qe", "Embed", "the question"),
                                      ("search", "Search", "top 20-100"), ("rerank", "Rerank", "keep top 3-10")]):
        d.box(bid, 40 + i * 175, 200, 150, 60, t, s)
    for i, (bid, t, s) in enumerate([("ans", "Answer", "with citations"), ("llm", "LLM", "writes from context"),
                                      ("prompt", "Build prompt", "question + chunks")]):
        d.box(bid, 215 + i * 175, 290, 150, 60, t, s, cls="dg-hl" if bid == "llm" else "dg-box")
    d.arrow("q", "qe"); d.arrow("qe", "search"); d.arrow("search", "rerank")
    d.arrow("index", "search", "b", "t", label="nearest chunks")
    d.arrow("rerank", "prompt", "b", "t")
    d.arrow("prompt", "llm", "l", "r"); d.arrow("llm", "ans", "l", "r", hl=True)
    return d, "AI Engineer/learn/Prompting-and-Retrieval/ai-engineering-rag.html", "big-picture", ("replace-pre", 0), \
        "Top row runs when documents change. Bottom rows run for every question."


def vm():
    d = Diagram("vm-translate", 760, 344, "How a virtual address becomes a physical address",
                "The CPU sends a virtual address to the TLB. On a hit, the physical address goes straight to RAM. "
                "On a miss, the hardware walks the page table. If the page is present, the TLB is filled and the access continues. "
                "If not, a page fault traps to the OS, which loads the page from disk and runs the instruction again.")
    d.box("cpu", 20, 40, 130, 60, "CPU", "virtual address")
    d.box("tlb", 200, 40, 170, 60, "TLB lookup", "inside the MMU", cls="dg-hl")
    d.box("pa", 430, 40, 172, 60, "Physical address", "frame + offset")
    d.box("ram", 640, 40, 100, 60, "RAM")
    d.box("walk", 200, 150, 170, 60, "Page table walk", "4 levels on x86-64")
    d.box("fault", 200, 262, 170, 60, "Page fault", "trap into the kernel", cls="dg-hl-3")
    d.box("os", 440, 262, 300, 60, "OS loads the page from disk", "updates the page table, retries")
    d.arrow("cpu", "tlb")
    d.arrow("tlb", "pa", label="hit", hl=True)
    d.arrow("pa", "ram", hl=True)
    d.arrow("tlb", "walk", "b", "t", label="miss")
    d.arrow("walk", "pa", "r", "b", label="present: fill TLB")
    d.arrow("walk", "fault", "b", "t", label="not in RAM")
    d.arrow("fault", "os")
    return d, "CS-Fundamentals/learn/Operating-Systems/os-virtual-memory-paging.html", "tlb", ("after-p", 1), \
        "Most accesses take the top path. A page fault costs microseconds to milliseconds, so it must be rare."


def lb():
    d = Diagram("lb-topology", 760, 316, "Load balancer topology",
                "Clients connect over HTTPS to a layer 4 load balancer, which spreads TCP connections across layer 7 reverse proxies. "
                "The proxy terminates TLS, reads each HTTP request, runs health checks, and sends each request to one of three app servers.")
    d.box("clients", 12, 122, 116, 70, "Clients", "browsers, apps")
    d.box("l4", 196, 122, 170, 70, "L4 load balancer", ["TCP connections", "very fast"])
    d.box("l7", 426, 122, 170, 70, "L7 reverse proxy", ["TLS, HTTP routing", "health checks"], cls="dg-hl")
    d.group(616, 16, 134, 284, "APP POOL")
    d.box("a1", 632, 52, 104, 56, "app-1", "healthy")
    d.box("a2", 632, 129, 104, 56, "app-2", "healthy")
    d.box("a3", 632, 206, 104, 56, "app-3", "slow", cls="dg-hl-3")
    d.arrow("clients", "l4", label="HTTPS")
    d.arrow("l4", "l7", label="TCP")
    d.arrow("l7", "a1", offa=-22)
    d.arrow("l7", "a2")
    d.arrow("l7", "a3", offa=22)
    return d, "CS-Fundamentals/learn/Computer-Networks/cn-load-balancing-reverse-proxies.html", "layers", ("after-p", 0), \
        "A layer 4 balancer only sees connections. The layer 7 proxy sees each request, so it can route by path and skip a slow server."


def llm():
    d = Diagram("llm-serving", 760, 300, "How an LLM server handles a request",
                "Requests enter a scheduler that does continuous batching. Prefill reads the whole prompt in one pass, "
                "writes keys and values to the paged KV cache, and makes the first token. Decode then makes one token per step, "
                "reading and appending to the KV cache, and streams tokens back to the user.")
    d.box("req", 20, 40, 130, 60, "Requests", "prompts arrive")
    d.box("sched", 200, 40, 170, 60, "Scheduler", "continuous batching")
    d.box("prefill", 420, 40, 160, 60, "Prefill", "whole prompt, 1 pass", cls="dg-hl")
    d.box("decode", 420, 190, 160, 60, "Decode", "1 token per step", cls="dg-hl")
    d.box("kv", 636, 110, 116, 70, "KV cache", "paged blocks", cls="dg-hl-2")
    d.box("out", 200, 190, 170, 60, "Token stream", "sent to the user")
    d.arrow("req", "sched"); d.arrow("sched", "prefill")
    d.arrow("prefill", "decode", "b", "t", label="first token")
    d.arrow("prefill", "kv", "r", "t", label="write K, V")
    d.arrow("decode", "kv", "r", "b", both=True, label="read, append")
    d.arrow("decode", "out", "l", "r", hl=True)
    return d, "AI Engineer/learn/Inference-Deployment-Operations/ai-engineering-inference-optimization.html", "how-generation-works", ("after-pre", 0), \
        "Prefill is compute-bound. Decode is memory-bound: every step reads the weights and the whole KV cache."


def tls():
    d = Diagram("tls13", 760, 440, "TLS 1.3 handshake",
                "The client sends ClientHello with its key share and SNI. The server answers with ServerHello and its key share. "
                "Both sides now share a secret, so the server's EncryptedExtensions, Certificate, CertificateVerify and Finished are encrypted. "
                "The client checks the certificate, then sends Finished together with its first HTTP request. One round trip in total.")
    d.box("c", 40, 16, 150, 46, "Client")
    d.box("s", 570, 16, 150, 46, "Server")
    d.line(115, 62, 115, 424)
    d.line(645, 62, 645, 424)
    rows = [
        (100, "c", "ClientHello: key share, SNI, ciphers", False),
        (150, "s", "ServerHello: server key share", False),
        (236, "s", "Certificate + CertificateVerify", True),
        (282, "s", "Finished", True),
        (358, "c", "Finished + GET /", True),
        (404, "s", "HTTP response", True),
    ]
    for y, frm, text, enc in rows:
        x1, x2 = (115, 645) if frm == "c" else (645, 115)
        d.arrow("c", "s", pts=[(x1, y), (x2, y)], label=text, hl=enc, lpos=(380, y - 13))
    d.note(380, 194, "from here on, everything is encrypted")
    d.note(124, 318, "client checks chain, name, dates", anchor="start")
    return d, "CS-Fundamentals/learn/Computer-Networks/cn-tls-https-certificates.html", "handshake", ("replace-pre", 1), \
        "Colored arrows carry encrypted data. The client can send its request after one round trip."


DIAGRAMS = [k8s, rag, vm, lb, llm, tls]
for _mod in (diagrams_os, diagrams_net, diagrams_db, diagrams_docker, diagrams_k8s, diagrams_ai, diagrams_ops, diagrams_scen):
    DIAGRAMS += _mod.DIAGRAMS


def main():
    check = "--check" in sys.argv
    bad, stale = 0, []
    for fn in DIAGRAMS:
        d, page, section, how, caption = fn()
        errs = d.check()
        for e in errs:
            print(f"LAYOUT {d.name}: {e}")
        bad += len(errs)
        path = ROOT / page
        text = path.read_text(encoding="utf-8")
        new = place(text, d.name, section, how, figure(d.name, d.svg(), caption))
        if new != text:
            stale.append(page)
            if not check and not errs:
                path.write_text(new, encoding="utf-8")
    if check:
        for s in stale:
            print("stale diagram in", s)
    print(f"{len(DIAGRAMS)} diagrams, {bad} layout problem(s), {len(stale)} page(s) {'stale' if check else 'updated'}")
    return 1 if bad or (check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
