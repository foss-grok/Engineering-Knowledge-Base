"""Diagrams for net pages. See scripts/diagram_core.py."""
from diagram_core import Diagram, sequence, text_w  # noqa: F401

DIAGRAMS = []

CN = "CS-Fundamentals/learn/Computer-Networks/"


def page_load():
    d = Diagram("page-load-steps", 760, 216, "What happens when you open a web page",
                "Six steps: 1, parse the URL into scheme, host and path. 2, DNS turns the host name into an IP address. "
                "3, a TCP connection with a 3-way handshake to port 443. 4, a TLS handshake checks the certificate and agrees on keys. "
                "5, the HTTP request GET / gets 200 OK and the HTML. 6, the browser renders, fetching CSS, JS and images with more requests.")
    top = [("s1", "1. Parse the URL", "scheme, host, path"), ("s2", "2. DNS lookup", "host name to IP address"),
           ("s3", "3. TCP connect", "3-way handshake, port 443")]
    bot = [("s6", "6. Render", "HTML, then CSS, JS, images"), ("s5", "5. HTTP request", "GET / gets 200 OK + HTML"),
           ("s4", "4. TLS handshake", "check cert, agree on keys")]
    for i, (bid, t, s) in enumerate(top):
        d.box(bid, 16 + 260 * i, 16, 220, 56, t, s, cls="dg-hl" if bid == "s2" else "dg-box")
    for i, (bid, t, s) in enumerate(bot):
        d.box(bid, 16 + 260 * i, 136, 220, 56, t, s, cls="dg-hl" if bid == "s5" else "dg-box")
    d.arrow("s1", "s2"); d.arrow("s2", "s3")
    d.arrow("s3", "s4", "b", "t")
    d.arrow("s4", "s5", "l", "r"); d.arrow("s5", "s6", "l", "r")
    return d, CN + "cn-dns-http.html", "big-picture", ("pre-has", "Parse the URL"), \
        "This page covers steps 2 and 5. The TCP page covers steps 3 and 4."


def dns_resolution():
    d = sequence("dns-resolution", "How a DNS name is resolved",
                 "Your laptop asks a recursive resolver such as 1.1.1.1 for www.github.com. The resolver asks a root server, which "
                 "points to the com servers. The com TLD server points to github's name servers. github's authoritative server says "
                 "www.github.com is an alias for github.com, which has the address 140.82.112.3. The resolver caches the answer and "
                 "returns it to the laptop.",
                 [("lap", "Your laptop", "stub resolver"), ("res", "Recursive resolver", "e.g. 1.1.1.1"),
                  ("root", "Root server", ""), ("tld", "com TLD server", ""), ("auth", "github.com", "authoritative")],
                 [("msg", "lap", "res", "1. www.github.com A?"),
                  ("msg", "res", "root", "2. www.github.com A?", {"lx": 340}),
                  ("msg", "root", "res", "3. ask the com servers", {"lx": 340}),
                  ("msg", "res", "tld", "4. same question", {"lx": 340}),
                  ("msg", "tld", "res", "5. ask github's servers", {"lx": 340}),
                  ("msg", "res", "auth", "6. same question", {"lx": 340}),
                  ("msg", "auth", "res", "7. CNAME + A 140.82.112.3", {"lx": 340}),
                  ("msg", "res", "lap", "8. 140.82.112.3", {"hl": True}),
                  ("act", "res", "caches it (TTL)", "r")],
                 W=830, gaps=[70, 240, 440, 600, 752], step=44)
    return d, CN + "cn-dns-http.html", "resolution", ("pre-has", "recursive resolver"), \
        "The resolver does the walking. Next time, the cached answer comes back in about a millisecond."


def post_retry():
    d = sequence("post-retry", "Why retrying a POST can charge twice",
                 "The client sends POST /payments with amount 100 and the server charges the card. The 200 OK reply is lost. "
                 "The client times out and retries the same POST, and the server charges the card again.",
                 [("c", "Client", ""), ("s", "Server", "")],
                 [("msg", "c", "s", "POST /payments  amount=100"),
                  ("act", "s", "charges the card", "r"),
                  ("msg", "s", "c", "200 OK (lost on the way)", {"dash": True}),
                  ("act", "c", "timeout... so it retries", "r"),
                  ("msg", "c", "s", "POST /payments  amount=100"),
                  ("act", "s", "charges the card AGAIN", "r")],
                 W=760, gaps=[110, 540])
    return d, CN + "cn-dns-http.html", "methods", ("pre-has", "charges the card AGAIN"), \
        "POST is not idempotent. An idempotency key lets the server spot the retry and skip the second charge."


def middle_boxes():
    d = Diagram("request-path", 760, 344, "The boxes between a browser and the database",
                "The browser connects to a CDN edge near the user. On a cache hit, the edge answers straight away. "
                "On a miss, the request goes to a load balancer, which picks one of three app servers. The app servers talk to the database.")
    d.box("br", 16, 100, 120, 56, "Browser")
    d.box("cdn", 186, 100, 160, 56, "CDN edge", "near you", cls="dg-hl")
    d.box("lb", 420, 100, 150, 56, "Load balancer", cls="dg-hl-2")
    for i in range(3):
        d.box(f"a{i}", 620, 16 + 84 * i, 124, 56, f"app server {i + 1}")
        d.arrow("lb", f"a{i}", offa=(i - 1) * 16)
    d.box("db", 620, 272, 124, 56, "Database", cls="dg-hl-3")
    d.arrow("a2", "db", "b", "t")
    d.arrow("br", "cdn", both=True)
    d.arrow("cdn", "lb", label="miss")
    d.note(266, 186, "cache hit?", cls="dg-n")
    d.note(266, 206, "answer from the edge")
    return d, CN + "cn-dns-http.html", "middle", ("pre-has", "CDN edge"), \
        "Each box can cache, block or slow a request. Debugging means finding which box answered."


def ip_hops():
    d = Diagram("ip-hops", 760, 236, "How a packet travels across the internet",
                "Your laptop at 192.168.1.23 sends a packet for 140.82.112.3. The home router sees it is not on the local network and "
                "sends it to the ISP. The ISP router sends it toward 140.82.x.x. Backbone routers each look only at the network part "
                "of the address. GitHub's router sees its own network and delivers to host .3, the web server.")
    d.box("lap", 16, 16, 170, 72, "Your laptop", ["192.168.1.23"], cls="dg-hl")
    d.box("home", 256, 16, 220, 72, "Home router", ["not my network:", "send to the ISP"])
    d.box("isp", 526, 16, 218, 72, "ISP router", ["send toward", "140.82.x.x"])
    d.box("srv", 16, 148, 170, 72, "Web server", ["140.82.112.3"], cls="dg-hl")
    d.box("gh", 256, 148, 220, 72, "GitHub's router", ["my network!", "deliver to .3"])
    d.box("bb", 526, 148, 218, 72, "Backbone routers", ["each looks only at the", "network part"])
    d.arrow("lap", "home"); d.arrow("home", "isp")
    d.arrow("isp", "bb", "b", "t")
    d.arrow("bb", "gh", "l", "r"); d.arrow("gh", "srv", "l", "r", hl=True)
    return d, CN + "cn-ip-addressing-subnetting-routing.html", "big-picture", ("pre-has", "home router"), \
        "No router knows the whole path. Each one only picks the next hop."


def subnet_plan():
    d = Diagram("subnet-plan", 760, 210, "Splitting 10.0.0.0/24 into subnets",
                "The office gets a /25, addresses .0 to .127. The servers get a /26, .128 to .191. The guest network gets a /27, "
                ".192 to .223. A router link gets a /30, .224 to .227. Addresses .228 to .255 are free.")
    d.note(22, 26, "10.0.0.0/24, 256 addresses (not to scale)", anchor="start", cls="dg-n")
    d.strip("net", 22, 40, [("off", 280, "office /25", ".0 - .127", "dg-hl"), ("srv", 150, "servers /26", ".128 - .191", "dg-hl-2"),
                            ("gst", 120, "guest /27", ".192 - .223", "dg-hl-3"), ("lnk", 40, "L", (), "dg-box"),
                            ("free", 126, "free", ".228 - .255", "dg-box-2")], 56)
    d.box("link", 497, 136, 190, 56, "router link /30", ".224 - .227")
    d.arrow("link", "lnk", "t", "b")
    return d, CN + "cn-ip-addressing-subnetting-routing.html", "subnetting", ("pre-has", "office /25"), \
        "Put the biggest blocks first, so every subnet starts on a boundary of its own size."


def arp_seq():
    d = sequence("arp-sequence", "ARP: finding the router's MAC address",
                 "The laptop broadcasts: who has 192.168.1.1? Everyone on the network hears it. The router answers: 192.168.1.1 is "
                 "at 3c:22:fb:9a:10:4e. The laptop then sends a frame to that MAC address, carrying an IP packet for 8.8.8.8.",
                 [("lap", "Laptop", "192.168.1.23"), ("rt", "Router", "192.168.1.1")],
                 [("msg", "lap", "rt", "broadcast: who has 192.168.1.1?", {"dash": True}),
                  ("act", "lap", "every device on the network hears this", "r"),
                  ("msg", "rt", "lap", "192.168.1.1 is at 3c:22:fb:9a:10:4e"),
                  ("msg", "lap", "rt", "frame to 3c:22:..., carrying a packet for 8.8.8.8", {"hl": True})],
                 W=760, gaps=[100, 660])
    return d, CN + "cn-ip-addressing-subnetting-routing.html", "local-or-remote", ("pre-has", "who has 192.168.1.1"), \
        "The IP address says where the packet is going. The MAC address says which box gets it next."


def vpc_plan():
    d = Diagram("vpc-plan", 800, 388, "A VPC address plan across three zones",
                "The VPC 10.20.0.0/16 has 65,536 addresses. Each of three zones has a public /24, a private app /20 and a private "
                "database /24. Zone a uses 10.20.0.0/24, 10.20.16.0/20 and 10.20.64.0/24, zone b the next ones, zone c the next. "
                "A large range such as 10.20.128.0/17 stays free for later.")
    d.group(16, 16, 768, 356, "VPC 10.20.0.0/16 (65,536 ADDRESSES)")
    nets = [("a", "10.20.0.0/24", "10.20.16.0/20", "10.20.64.0/24"), ("b", "10.20.1.0/24", "10.20.32.0/20", "10.20.65.0/24"),
            ("c", "10.20.2.0/24", "10.20.48.0/20", "10.20.66.0/24")]
    for i, (z, pub, app, db) in enumerate(nets):
        x = 36 + 248 * i
        d.group(x, 52, 232, 236, f"ZONE {z.upper()}")
        d.box(f"pub{z}", x + 16, 88, 200, 52, "Public", pub)
        d.box(f"app{z}", x + 16, 156, 200, 52, "Private app", app, cls="dg-hl")
        d.box(f"db{z}", x + 16, 224, 200, 52, "Private DB", db, cls="dg-hl-2")
    d.box("free", 36, 304, 728, 52, "Free for later", "for example 10.20.128.0/17, half the VPC", cls="dg-box-2")
    return d, CN + "cn-ip-addressing-subnetting-routing.html", "cloud-k8s", ("pre-has", "VPC 10.20.0.0/16"), \
        "App subnets are big (/20) because Kubernetes pods often take their IPs from them."


def lb_why():
    d = Diagram("lb-fanout", 760, 340, "One address in front of many servers",
                "Clients connect to one address, api.example.com, which is the load balancer. It spreads requests across four "
                "backends, app-1 to app-4, at 10.0.1.11 to 10.0.1.14 on port 8080. These are called backends or upstreams.")
    d.box("cl", 16, 136, 160, 72, "Clients", ["one address:", "api.example.com"])
    d.box("lb", 236, 144, 150, 56, "Load balancer", cls="dg-hl")
    for i in range(4):
        d.box(f"a{i}", 480, 16 + 76 * i, 264, 56, f"app-{i + 1}", f"10.0.1.1{i + 1}:8080", cls="dg-hl-2")
        d.arrow("lb", f"a{i}", offa=-21 + 14 * i)
    d.arrow("cl", "lb")
    d.note(612, 330, "the backends, or upstreams")
    return d, CN + "cn-load-balancing-reverse-proxies.html", "why", ("pre-has", "app-4  10.0.1.14"), \
        "Clients never see the backends. You can add, remove or restart them behind the one address."


def proxy_conns():
    d = Diagram("proxy-connections", 760, 196, "A reverse proxy uses two connections",
                "Connection 1 runs from the client to the proxy over TCP and TLS. The proxy reads the request GET /orders/42 and "
                "picks app-2 because it is least busy. Connection 2 runs from the proxy to app-2, reusing an idle keep-alive connection.")
    d.box("cl", 16, 52, 130, 56, "Client")
    d.box("px", 290, 44, 210, 72, "Reverse proxy", ["reads GET /orders/42,", "picks app-2 (least busy)"], cls="dg-hl")
    d.box("app", 640, 52, 110, 56, "app-2", cls="dg-hl-2")
    d.arrow("cl", "px", hl=True, label="conn 1: TCP + TLS")
    d.arrow("px", "app", label="conn 2: kept alive")
    d.note(380, 168, "Two separate TCP connections. The proxy reuses idle ones to the app.")
    return d, CN + "cn-load-balancing-reverse-proxies.html", "layers", ("pre-has", "conn #1"), \
        "Because it ends the client's connection, a layer 7 proxy can read and route each request."


def geo_dns():
    d = Diagram("geo-dns", 780, 256, "Global load balancing with DNS",
                "A user in Chennai asks DNS for api.example.com and gets 13.200.1.1, the Mumbai load balancer, which sends traffic "
                "to pods in Mumbai. A user in Berlin gets 3.120.5.5, the Frankfurt load balancer, which sends traffic to pods in Frankfurt.")
    d.box("u1", 16, 16, 160, 56, "User in Chennai")
    d.box("dns", 16, 100, 160, 56, "GeoDNS", "answers by location", cls="dg-hl-2")
    d.box("u2", 16, 184, 160, 56, "User in Berlin")
    d.box("lb1", 400, 16, 150, 56, "Mumbai LB", "13.200.1.1", cls="dg-hl")
    d.box("lb2", 400, 184, 150, 56, "Frankfurt LB", "3.120.5.5", cls="dg-hl")
    d.box("p1", 604, 16, 160, 56, "Pods", "in Mumbai")
    d.box("p2", 604, 184, 160, 56, "Pods", "in Frankfurt")
    d.arrow("u1", "dns", "b", "t", both=True, dash=True)
    d.arrow("u2", "dns", "t", "b", both=True, dash=True)
    d.arrow("u1", "lb1", label="DNS said 13.200.1.1")
    d.arrow("u2", "lb2", label="DNS said 3.120.5.5")
    d.arrow("lb1", "p1"); d.arrow("lb2", "p2")
    return d, CN + "cn-load-balancing-reverse-proxies.html", "global", ("pre-has", "user in Chennai"), \
        "DNS picks the region. The regional load balancer picks the pod."


def quic_layers():
    d = Diagram("quic-layers", 760, 304, "HTTP/2 and HTTP/3 protocol stacks",
                "HTTP/2 runs on TLS, which runs on TCP, which runs on IP. HTTP/3 runs on QUIC, which includes TLS 1.3 and does "
                "the reliable stream work that TCP did, and QUIC runs on UDP over IP.")
    d.note(200, 26, "HTTP/2", cls="dg-n")
    d.note(560, 26, "HTTP/3", cls="dg-n")
    d.strip("h2", 60, 40, [("a1", 46, "HTTP/2 frames", (), "dg-box"), ("a2", 46, "TLS", (), "dg-hl-2"),
                           ("a3", 92, "TCP", "reliable, in-order bytes", "dg-box"), ("a4", 46, "IP", (), "dg-box-2")], 280, vertical=True)
    d.strip("h3", 420, 40, [("b1", 46, "HTTP/3 frames", (), "dg-box"), ("b2", 92, "QUIC", ["TLS 1.3 built in,", "streams, loss recovery"], "dg-hl"),
                            ("b3", 46, "UDP", (), "dg-box"), ("b4", 46, "IP", (), "dg-box-2")], 280, vertical=True)
    d.note(380, 292, "QUIC does the jobs of TLS and most of TCP, on top of plain UDP.")
    return d, CN + "cn-quic-http3.html", "udp", ("pre-has", "QUIC (includes TLS 1.3)"), \
        "Moving to UDP lets QUIC fix head-of-line blocking and ship updates without changing the kernel."


def tcp_handshake():
    d = sequence("tcp-handshake", "The TCP three-way handshake with sequence numbers",
                 "The client, with initial sequence number 1000, sends SYN seq 1000. The server, with initial sequence number 5000, "
                 "replies SYN+ACK seq 5000 ack 1001. The client sends ACK seq 1001 ack 5001. The connection is now established.",
                 [("c", "Client", "ISN = 1000"), ("s", "Server", "ISN = 5000")],
                 [("msg", "c", "s", "SYN, seq=1000"),
                  ("act", "c", "\"I want to talk. My bytes start after 1000.\"", "r"),
                  ("msg", "s", "c", "SYN+ACK, seq=5000, ack=1001"),
                  ("act", "c", "\"OK. Mine start after 5000. I expect your 1001.\"", "r"),
                  ("msg", "c", "s", "ACK, seq=1001, ack=5001"),
                  ("act", "c", "\"Got it. I expect your 5001.\"", "r"),
                  ("msg", "c", "s", "connection ESTABLISHED: data flows both ways", {"hl": True, "both": True})],
                 W=760, gaps=[100, 660])
    return d, CN + "cn-tcp-deep-dive.html", "handshake", ("pre-has", "SYN+ACK, seq=5000"), \
        "Each side picks a random starting number. The ACK always names the next byte it expects."


def cwnd_chart():
    d = Diagram("cwnd-sawtooth", 760, 290, "How the congestion window changes over time",
                "Slow start doubles the congestion window every round trip, so the curve rises fast. On a loss, the window is cut "
                "in half. Then it grows by about one segment per round trip, a straight line, until the next loss. The result is a sawtooth.")
    d.arrow("x0", "x1", pts=[(60, 240), (740, 240)])
    d.arrow("y0", "y1", pts=[(60, 240), (60, 24)])
    d.note(740, 266, "time", anchor="end")
    d.note(70, 30, "cwnd", anchor="start", cls="dg-n")
    pts = [(62, 234), (80, 230), (100, 222), (120, 205), (140, 175), (160, 120)]
    peak = 120
    x = 160
    for _ in range(3):
        low = 240 - (240 - peak) / 2
        pts.append((x, low))
        x2 = x + 160
        pts.append((x2, peak))
        x = x2
    pts.append((x, 240 - (240 - peak) / 2))
    pts.append((x + 60, 240 - (240 - peak) / 2 - 22))
    d.poly(pts)
    d.note(100, 110, "slow start")
    d.note(240, 104, "loss: halve", cls="dg-n")
    d.note(400, 200, "then +1 segment per round trip")
    return d, CN + "cn-tcp-deep-dive.html", "congestion", ("pre-has", "linear growth, halve on loss"), \
        "This is classic Reno. CUBIC grows along a curve instead of a line, and BBR paces by measured bandwidth."


def tcp_teardown():
    d = sequence("tcp-teardown", "Closing a TCP connection",
                 "The active closer A sends FIN: I am done sending. B sends ACK. B may still send data. Then B sends its own FIN, "
                 "and A sends ACK. B is closed. A waits in TIME_WAIT for 2 times MSL, 60 seconds on Linux, then closes.",
                 [("a", "Active closer A", ""), ("b", "Passive closer B", "")],
                 [("msg", "a", "b", "FIN: \"I am done sending\""),
                  ("msg", "b", "a", "ACK"),
                  ("act", "a", "B may still send data", "r"),
                  ("msg", "b", "a", "FIN: \"I am done too\""),
                  ("msg", "a", "b", "ACK"),
                  ("act", "b", "CLOSED", "l"),
                  ("act", "a", "TIME_WAIT: wait 2 x MSL (60 s on Linux)", "r"),
                  ("act", "a", "then CLOSED", "r")],
                 W=760, gaps=[110, 650])
    return d, CN + "cn-tcp-deep-dive.html", "teardown", ("pre-has", "Active closer"), \
        "Four messages, because each direction closes on its own. TIME_WAIT catches late packets from the old connection."


def tls_layers():
    d = Diagram("tls-layers", 760, 264, "Where TLS sits",
                "HTTP, for example GET /account, runs on top of TLS. TLS encrypts, protects and proves identity. "
                "TLS runs on TCP, a reliable byte stream on port 443. TCP runs on IP, which moves packets between addresses.")
    rows = [("h", "HTTP", "GET /account, readable only at the two ends", "dg-box"),
            ("t", "TLS", "encrypts, protects, proves identity", "dg-hl"),
            ("c", "TCP", "reliable byte stream, port 443", "dg-box"),
            ("i", "IP", "packets between addresses", "dg-box-2")]
    d.strip("st", 40, 16, [(b, 52, t, (), c) for b, t, s, c in rows], 200, vertical=True)
    for k, (b, t, s, c) in enumerate(rows):
        d.note(270, 16 + 52 * k + 31, s, anchor="start")
    d.note(380, 252, "TLS sits between your app protocol and TCP, so HTTP itself does not change.")
    return d, CN + "cn-tls-https-certificates.html", "why", ("pre-has", "encrypts + protects + proves identity"), \
        "HTTPS is simply HTTP spoken through a TLS connection."


def cert_chain():
    d = Diagram("cert-chain", 760, 290, "A certificate chain",
                "The Demo Root CA is in the client's trust store and signs itself. It signs the Demo Intermediate CA, which the "
                "server sends. The intermediate signs the leaf certificate for shop.test, which the server also sends.")
    d.box("root", 16, 16, 260, 56, "Demo Root CA", "signs itself", cls="dg-hl-2")
    d.box("int", 16, 116, 260, 56, "Demo Intermediate CA", cls="dg-hl")
    d.box("leaf", 16, 216, 260, 56, "shop.test", "the leaf certificate", cls="dg-hl-3")
    d.arrow("root", "int", "b", "t", label="signs")
    d.arrow("int", "leaf", "b", "t", label="signs")
    d.note(300, 49, "already in the client's trust store", anchor="start")
    d.note(300, 149, "sent by the server", anchor="start")
    d.note(300, 249, "sent by the server, names the site", anchor="start")
    return d, CN + "cn-tls-https-certificates.html", "certificates", ("pre-has", "Demo Intermediate CA"), \
        "The client checks each signature up the chain until it reaches a root it already trusts."


def tls_lb():
    d = Diagram("tls-at-lb", 800, 276, "Three ways to handle TLS at a load balancer",
                "1, TLS termination: the client uses TLS to the load balancer, which sends plain HTTP to the app. "
                "2, re-encryption: TLS to the load balancer, then a new TLS connection to the app. "
                "3, TLS passthrough at layer 4: the client's TLS goes untouched to the app, and the load balancer only sees TCP and the SNI name.")
    rows = [("1. TLS termination", "plain HTTP", False), ("2. Re-encryption", "new TLS", True), ("3. TLS passthrough", "same TLS", True)]
    for i, (name, second, enc) in enumerate(rows):
        y = 24 + 80 * i
        d.note(16, y + 30, name, anchor="start", cls="dg-n")
        d.box(f"c{i}", 200, y, 110, 50, "Client")
        d.box(f"l{i}", 430, y, 140, 50, "Load balancer" if i < 2 else "L4 balancer", cls="dg-hl-2")
        d.box(f"a{i}", 680, y, 104, 50, "App")
        d.arrow(f"c{i}", f"l{i}", hl=True, label="TLS")
        d.arrow(f"l{i}", f"a{i}", hl=enc, label=second)
    d.note(495, 270, "the L4 balancer sees only TCP and the SNI name")
    return d, CN + "cn-tls-https-certificates.html", "load-balancers", ("pre-has", "TLS termination"), \
        "Colored arrows are encrypted. Termination is simplest. Passthrough keeps the keys only on the app."


DIAGRAMS = [page_load, dns_resolution, post_retry, middle_boxes, ip_hops, subnet_plan, arp_seq, vpc_plan, lb_why,
            proxy_conns, geo_dns, quic_layers, tcp_handshake, cwnd_chart, tcp_teardown, tls_layers, cert_chain, tls_lb]
