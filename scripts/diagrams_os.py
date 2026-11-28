"""Diagrams for os pages. See scripts/diagram_core.py."""
from diagram_core import Diagram, sequence, text_w  # noqa: F401

DIAGRAMS = []

OS = "CS-Fundamentals/learn/Operating-Systems/"


def prod_cons():
    d = Diagram("producer-consumer", 780, 176, "Producer and consumer with a bounded buffer",
                "A producer puts items into a buffer with N = 3 slots and a consumer takes them out. "
                "Two semaphores track the buffer: empty counts free slots and starts at N, full counts filled slots and starts at 0.")
    d.box("p", 16, 50, 130, 56, "Producer", cls="dg-hl")
    d.note(390, 36, "buffer, N = 3 slots", cls="dg-n")
    d.strip("buf", 240, 50, [("s0", 100, "item 1", (), "dg-hl-2"), ("s1", 100, "item 2", (), "dg-hl-2"),
                             ("s2", 100, "free", (), "dg-box-2")], 56)
    d.box("c", 634, 50, 130, 56, "Consumer", cls="dg-hl")
    d.arrow("p", "s0", label="put")
    d.arrow("s2", "c", label="take")
    d.note(390, 138, "semaphore empty = free slots (starts at N)")
    d.note(390, 160, "semaphore full = filled slots (starts at 0)")
    return d, OS + "os-concurrency-synchronization-deadlocks.html", "classic", ("pre-has", "producers"), \
        "The producer waits when no slot is free. The consumer waits when no slot is full."


def deadlock():
    d = Diagram("deadlock-cycle", 600, 270, "A deadlock cycle between two threads and two locks",
                "Thread T1 holds lock_a and waits for lock_b. Thread T2 holds lock_b and waits for lock_a. "
                "Following the arrows gives T1, lock_b, T2, lock_a, then T1 again: a cycle, so neither thread can move.")
    d.box("la", 40, 30, 150, 50, "lock_a", cls="dg-hl-2")
    d.box("t1", 410, 30, 150, 50, "Thread T1", cls="dg-hl")
    d.box("lb", 410, 170, 150, 50, "lock_b", cls="dg-hl-2")
    d.box("t2", 40, 170, 150, 50, "Thread T2", cls="dg-hl")
    d.arrow("la", "t1", label="held by", hl=True)
    d.arrow("t1", "lb", "b", "t", label="waits for")
    d.arrow("lb", "t2", "l", "r", label="held by", hl=True)
    d.arrow("t2", "la", "t", "b", label="waits for")
    d.note(300, 254, "Follow the arrows: T1, lock_b, T2, lock_a, T1. A cycle.")
    return d, OS + "os-concurrency-synchronization-deadlocks.html", "deadlock", ("pre-has", "lock_a"), \
        "Each thread holds what the other one needs. Break any one arrow and the deadlock is gone."


def hierarchy():
    rows = [("Registers", "~0.3 ns, a few hundred bytes, in the core", 150),
            ("L1 cache", "~1 ns, 32-64 KiB per core", 190),
            ("L2 cache", "~4 ns, 1-2 MiB per core", 230),
            ("L3 cache", "~10-40 ns, tens to hundreds of MiB, shared", 270),
            ("RAM (DRAM)", "~80-150 ns, gigabytes", 310),
            ("SSD / disk", "~20-100 µs SSD, ~5-10 ms spinning disk", 350)]
    d = Diagram("memory-hierarchy", 780, 384, "The memory hierarchy",
                "From fastest and smallest to slowest and biggest: " +
                "; ".join(f"{t}: {s}" for t, s, w in rows) + ".")
    d.note(230, 26, "faster, smaller, costlier per byte", cls="dg-n")
    for i, (t, s, w) in enumerate(rows):
        d.box(f"r{i}", 230 - w / 2, 40 + i * 52, w, 40, t, cls="dg-hl" if i < 4 else ("dg-hl-2" if i == 4 else "dg-hl-3"))
        d.note(424, 40 + i * 52 + 25, s, anchor="start")
    d.note(230, 372, "slower, bigger, cheaper per byte", cls="dg-n")
    d.arrow("r5", "r0", pts=[(30, 340), (30, 42)], both=True)
    return d, OS + "os-cpu-caches-memory-hierarchy.html", "hierarchy", ("pre-has", "Registers"), \
        "Each step down is about 3 to 10 times slower but holds far more. Caches hide that gap most of the time."


def numa():
    d = Diagram("numa", 800, 214, "A two-socket NUMA machine",
                "The machine has two NUMA nodes. Node 0 has cores 0 to 31, its own L3 cache and 256 GiB of RAM. Node 1 has cores "
                "32 to 63, its own L3 and 256 GiB. A link joins the sockets. Local memory access takes about 80 to 100 ns. "
                "Access to the other node's memory goes over the link and is often 1.5 to 2 times slower.")
    for i, (x, cores) in enumerate([(16, "0-31"), (424, "32-63")]):
        d.group(x, 16, 360, 150, f"NODE {i}")
        d.box(f"c{i}", x + 16, 52, 104, 56, "Cores", cores, cls="dg-hl")
        d.box(f"l{i}", x + 128, 52, 104, 56, "L3 cache")
        d.box(f"m{i}", x + 240, 52, 104, 56, "RAM", "256 GiB", cls="dg-hl-2")
    d.note(196, 146, "local access: about 80-100 ns")
    d.note(604, 146, "remote access: often 1.5-2x slower")
    d.arrow("m0", "c1", both=True, hl=True)
    d.note(400, 200, "the link between sockets (UPI on Intel, Infinity Fabric on AMD)")
    return d, OS + "os-cpu-caches-memory-hierarchy.html", "numa", ("pre-has", "node 0"), \
        "Keep a thread and its memory on the same node, and it avoids the slower trip across the link."


def io_stack():
    rows = [("prog", "Your program", "write(fd, \"hello\", 5) is a system call"),
            ("vfs", "VFS", "one common front door for every file system"),
            ("pc", "Page cache", "copies of file data kept in RAM (section 7)"),
            ("fs", "File system (ext4)", "maps a byte in a file to a disk block, keeps a journal"),
            ("blk", "Block layer", "queues and merges requests, picks an order"),
            ("drv", "Device driver", "speaks NVMe, SATA or a cloud disk protocol"),
            ("disk", "Disk (SSD or HDD)", "stores the bits, has its own small cache")]
    d = Diagram("io-stack", 760, 470, "The path of a write through the kernel",
                "A write goes from your program through a system call into the kernel: the VFS, the page cache, the file system "
                "such as ext4, the block layer, the device driver, and finally the disk.")
    ys = [16, 100, 162, 224, 286, 348, 410]
    for (bid, t, s), y in zip(rows, ys):
        d.box(bid, 16, y, 200, 44, t, cls="dg-hl" if bid in ("prog", "disk") else ("dg-hl-2" if bid == "pc" else "dg-box"))
        d.note(236, y + 27, s, anchor="start")
    d.line(16, 80, 744, 80)
    d.note(744, 74, "user space above, kernel below", anchor="end", cls="dg-n")
    for a, b in zip(rows, rows[1:]):
        d.arrow(a[0], b[0], "b", "t")
    return d, OS + "os-file-systems-io.html", "big-picture", ("pre-has", "VFS"), \
        "Most writes stop at the page cache and reach the disk later. fsync forces them all the way down."


def fd_tables():
    d = Diagram("fd-tables", 780, 222, "File descriptors, the open file table and the inode",
                "Process A's file descriptor table maps small numbers to kernel objects. fd 0 and fd 1 point to the terminal. "
                "fd 3 points to an entry in the kernel's open file table, which keeps the offset 4096 and the mode read. "
                "That entry points to the inode of notes.txt, which has the size, owner and block list.")
    d.note(101, 30, "process A's fd table", cls="dg-n")
    d.strip("fdt", 16, 44, [("f0", 44, "fd 0: terminal", (), "dg-box"), ("f1", 44, "fd 1: terminal", (), "dg-box"),
                            ("f3", 44, "fd 3: notes.txt", (), "dg-hl")], 170, vertical=True)
    d.group(270, 16, 494, 190, "KERNEL", align="right")
    d.box("oft", 290, 118, 190, 72, "Open file entry", ["offset: 4096", "mode: read"], cls="dg-hl-2")
    d.box("ino", 554, 118, 190, 72, "inode", ["notes.txt: size,", "owner, block list"], cls="dg-hl-2")
    d.arrow("f3", "oft")
    d.arrow("oft", "ino")
    return d, OS + "os-file-systems-io.html", "fds", ("pre-has", "process A's fd table"), \
        "The offset lives in the open file entry, not in the inode. Two opens of one file get two offsets."


def inodes():
    d = Diagram("inode-lookup", 780, 210, "From a file name to its data",
                "The directory /home/asha is a table of names and inode numbers: dot is 553390, dot dot is 2048, notes.txt is 553404. "
                "Inode 553404 holds the size 6 bytes, owner asha, mode 0644, 1 link and the block list 81233. "
                "Block 81233 holds the bytes hello and a newline.")
    d.note(116, 30, "directory /home/asha", cls="dg-n")
    d.strip("dir", 16, 44, [("d0", 44, ".   553390", (), "dg-box"), ("d1", 44, "..   2048", (), "dg-box"),
                            ("d2", 44, "notes.txt   553404", (), "dg-hl")], 200, vertical=True)
    d.box("ino", 300, 52, 230, 120, "inode 553404", ["size: 6 bytes", "owner: asha, mode 0644", "links: 1", "blocks: [81233]"], cls="dg-hl-2")
    d.box("blk", 610, 80, 150, 64, "Block 81233", "hello\\n", cls="dg-hl-3")
    d.arrow("d2", "ino", "r", "l", offb=42)
    d.arrow("ino", "blk")
    return d, OS + "os-file-systems-io.html", "inodes", ("pre-has", "directory /home/asha"), \
        "A name lives only in a directory. The inode holds everything else about the file."


def indirect():
    d = Diagram("inode-pointers", 810, 290, "Direct and indirect block pointers in an inode",
                "Slots 0 to 11 of the inode point straight at data blocks 0 to 11. Slot 12 points to one block of 1024 pointers, "
                "which reach data blocks 12 to 1035. Slot 13 adds a second level and reaches up to block 1,049,611. "
                "Slot 14 adds a third level for very large files.")
    d.note(106, 30, "inode", cls="dg-n")
    d.strip("ino", 16, 44, [("s0", 56, "[0] to [11]", "direct", "dg-hl"), ("s1", 56, "[12]", "single indirect", "dg-box"),
                            ("s2", 56, "[13]", "double indirect", "dg-box"), ("s3", 56, "[14]", "triple indirect", "dg-box")], 180, vertical=True)
    X = [230, 358, 486]
    for row in range(1, 4):
        y = 44 + 56 * row + 8
        prev = f"s{row}"
        for lvl in range(row):
            bid = f"p{row}{lvl}"
            d.box(bid, X[lvl], y, 112, 40, "1024 ptrs", cls="dg-box-2")
            d.arrow(prev, bid, "r", "l", offa=0)
            prev = bid
        d.box(f"dt{row}", 618, y, 180, 40, ["blocks 12-1035", "up to 1,049,611", "~1 billion more"][row - 1], cls="dg-hl-2")
        d.arrow(prev, f"dt{row}")
    d.box("dt0", 618, 52, 180, 40, "blocks 0-11", cls="dg-hl-2")
    d.arrow("s0", "dt0")
    d.note(16, 284, "Small files need only the direct slots. Each extra level multiplies the reach by 1024.", anchor="start")
    return d, OS + "os-file-systems-io.html", "blocks", ("pre-has", "ptr block"), \
        "Classic ext2 and ext3 layout with 4 KiB blocks. ext4 uses extents instead, but the idea of levels is the same."


def overlay_files():
    d = Diagram("overlay-files", 800, 356, "How overlayfs builds the file view a container sees",
                "The container sees /app/server.py, /etc/config.yml and /tmp/cache.db. Each name comes from the top-most layer "
                "that has it. server.py comes from image layer 3. config.yml comes from the writable layer, where an edited copy "
                "hides the original in layer 1. cache.db is a new file in the writable layer.")
    rows = [("Container sees", "dg-n"), ("Writable layer", ""), ("Layer 3: COPY app", ""), ("Layer 2: pip install", ""), ("Layer 1: base OS", "")]
    for i, (t, _) in enumerate(rows):
        d.box(f"row{i}", 16, 16 + 68 * i, 220, 52, t, cls="dg-hl" if i == 0 else ("dg-hl-2" if i == 1 else "dg-box-2"))
    X = [280, 452, 624]
    for j, t in enumerate(["/app/server.py", "/etc/config.yml", "/tmp/cache.db"]):
        d.box(f"v{j}", X[j], 16, 160, 52, t, cls="dg-hl")
    d.box("w1", X[1], 84, 160, 52, "config.yml", "edited copy", cls="dg-hl-2")
    d.box("w2", X[2], 84, 160, 52, "cache.db", "new file", cls="dg-hl-2")
    d.box("l3", X[0], 152, 160, 52, "server.py", "from the image")
    d.box("l1", X[1], 288, 160, 52, "config.yml", "original, hidden", cls="dg-box-2")
    d.arrow("v0", "l3", "b", "t")
    d.arrow("v1", "w1", "b", "t")
    d.arrow("v2", "w2", "b", "t")
    d.arrow("l1", "w1", "t", "b", dash=True, label="copied up on first write")
    return d, OS + "os-file-systems-io.html", "containers", ("pre-has", "what the container sees"), \
        "The top layer wins. The original config.yml is still in layer 1, just hidden."


def epoll_seq():
    d = sequence("epoll-sequence", "How epoll works, step by step",
                 "The program creates an epoll instance and registers fd 7 and fd 8 for reading. It calls epoll_wait and sleeps. "
                 "A packet arrives for fd 8, the kernel puts fd 8 on the ready list and wakes the program. epoll_wait returns fd 8, "
                 "and recv on fd 8 will not block.",
                 [("prog", "Your program", ""), ("kern", "Kernel", "")],
                 [("msg", "prog", "kern", "epoll_create()"),
                  ("act", "kern", "new instance: interest list + ready list", "r"),
                  ("msg", "prog", "kern", "epoll_ctl(ADD, fd 7, READ)"),
                  ("msg", "prog", "kern", "epoll_ctl(ADD, fd 8, READ)"),
                  ("msg", "prog", "kern", "epoll_wait()"),
                  ("act", "prog", "sleeps, uses no CPU", "r"),
                  ("act", "kern", "packet arrives for fd 8", "r"),
                  ("act", "kern", "fd 8 goes on the ready list", "r"),
                  ("msg", "kern", "prog", "returns [fd 8]", {"hl": True}),
                  ("act", "prog", "recv(fd 8) will not block", "r")],
                 W=760, gaps=[110, 480])
    return d, OS + "os-io-models-event-loops.html", "readiness", ("pre-has", "epoll_create()"), \
        "One thread can wait on thousands of sockets. The kernel hands back only the ones that are ready."


def block_loop():
    d = Diagram("blocked-loop", 760, 176, "One slow call blocks the whole event loop",
                "On the loop thread, client 1's handler sleeps for 100 ms, then client 2's handler sleeps for 100 ms, then client 3's. "
                "While each one sleeps, every other client just waits.")
    d.arrow("t0", "t1", pts=[(170, 30), (744, 30)], label="time", lpos=(457, 30))
    d.box("lab0", 16, 52, 140, 46, "Loop thread")
    d.box("lab1", 16, 114, 140, 46, "Other clients", cls="dg-box-2")
    d.strip("loop", 170, 52, [("a", 190, "client 1 sleeps", "100 ms", "dg-hl-3"), ("b", 190, "client 2 sleeps", "100 ms", "dg-hl-3"),
                              ("c", 190, "client 3 ...", (), "dg-hl-3")], 52)
    d.strip("wait", 170, 114, [("w0", 190, "waiting", (), "dg-box-2"), ("w1", 190, "waiting", (), "dg-box-2"),
                               ("w2", 190, "waiting", (), "dg-box-2")], 46)
    return d, OS + "os-io-models-event-loops.html", "block-loop", ("pre-has", "loop thread:"), \
        "Three clients, 300 ms of nothing. Never block inside the loop: use async calls or a worker thread."


def address_map():
    d = Diagram("address-space", 760, 404, "The memory map of a process",
                "From high to low addresses: the stack, which grows down with one frame per call; free space; the mmap area for big "
                "malloc blocks, shared libraries and mapped files; free space; the heap, which grows up for small malloc blocks; "
                "data and bss for global variables; and text, the read-only machine code.")
    d.note(126, 26, "high addresses", cls="dg-n")
    cells = [("stack", 56, "Stack", "grows down", "dg-hl"), ("f1", 40, "free", (), "dg-box-2"),
             ("mmap", 56, "mmap area", (), "dg-hl-2"), ("f2", 40, "free", (), "dg-box-2"),
             ("heap", 56, "Heap", "grows up", "dg-hl"), ("data", 40, "data / bss", (), "dg-box"), ("text", 40, "text", (), "dg-hl-3")]
    d.strip("mem", 16, 40, cells, 220, vertical=True)
    notes = {"stack": ["one frame per call", "limit often 8 MB per thread"], "mmap": ["big malloc blocks, shared", "libraries, memory-mapped files"],
             "heap": ["small malloc blocks", "grows with brk"], "data": ["global variables"], "text": ["your machine code, read-only"]}
    for c in cells:
        if c[0] in notes:
            b = d.boxes[c[0]]
            lines = notes[c[0]]
            for k, t in enumerate(lines):
                d.note(260, b.y + b.h / 2 + 4 + (k - (len(lines) - 1) / 2) * 17, t, anchor="start")
    d.note(126, 386, "low addresses", cls="dg-n")
    return d, OS + "os-memory-allocation-gc.html", "map", ("pre-has", "mmap area"), \
        "The stack and the heap grow toward each other through free space."


def stack_frames():
    d = Diagram("stack-frames", 780, 268, "Stack frames during a function call",
                "Step 1: main starts and its frame holds a = 3 and b unknown. Step 2: main calls square, and a new frame for square "
                "with x = 3, r = 9 and the return address is pushed on top. Step 3: square returns, its frame is popped, and b = 9 in main.")
    titles = ["1. main starts", "2. main calls square", "3. square returns"]
    for k, x in enumerate([16, 276, 536]):
        d.note(x + 114, 26, titles[k], cls="dg-n")
        cells = []
        if k == 1:
            cells.append((f"sq{k}", 104, "square", ["x = 3, r = 9", "return to main"], "dg-hl"))
        cells.append((f"m{k}", 88, "main", ["a = 3", "b = 9" if k == 2 else "b = ?"], "dg-hl-2" if k != 1 else "dg-box"))
        top = 252 - sum(c[1] for c in cells)
        d.strip(f"st{k}", x, top, cells, 228, vertical=True)
    return d, OS + "os-memory-allocation-gc.html", "stack", ("pre-has", "main calls square"), \
        "A call pushes a frame. A return pops it. That is why stack memory is so fast and so short-lived."


def heap_block():
    d = Diagram("heap-chunk", 760, 196, "What malloc(100) really uses",
                "malloc(100) uses a 112-byte chunk: an 8-byte header that stores the size, then your 100 bytes, which is where the "
                "returned pointer buf points, then 4 bytes of padding for alignment.")
    d.box("buf", 156, 16, 120, 40, "buf", cls="dg-hl")
    d.strip("chunk", 40, 88, [("hdr", 140, "header", "size = 112", "dg-box-2"), ("pay", 440, "your 100 bytes", (), "dg-hl"),
                              ("pad", 100, "padding", (), "dg-box-2")], 56)
    d.arrow("buf", "pay", "b", "t", offa=-40, offb=-204)
    d.note(110, 168, "8 bytes")
    d.note(400, 168, "100 bytes")
    d.note(670, 168, "4 bytes")
    return d, OS + "os-memory-allocation-gc.html", "heap", ("pre-has", "your 100 bytes"), \
        "The header lets free() know how big the chunk is. That is why free() needs no size."


def refcount_cycle():
    d = Diagram("refcount-cycle", 720, 150, "A reference cycle that reference counting cannot free",
                "Object X points to Y and Y points to X through the field other. Nothing outside points to them, "
                "but each keeps the other's count at 1, so the counts never reach 0 and neither is freed.")
    d.box("x", 40, 40, 120, 72, "X", "count = 1", cls="dg-hl-3")
    d.box("y", 300, 40, 120, 72, "Y", "count = 1", cls="dg-hl-3")
    d.arrow("x", "y", offa=-18, offb=-18, label="other")
    d.arrow("y", "x", "l", "r", offa=18, offb=18, label="other")
    d.note(450, 58, "Nothing outside points to X or Y,", anchor="start")
    d.note(450, 80, "but each keeps the other at 1.", anchor="start")
    d.note(450, 102, "Neither is ever freed.", anchor="start")
    return d, OS + "os-memory-allocation-gc.html", "refcount", ("pre-has", "nothing outside points to X or Y"), \
        "Python adds a cycle collector on top of reference counting for exactly this case."


def tracing():
    d = Diagram("mark-sweep", 760, 300, "Mark and sweep from the roots",
                "The roots r1 and r2 point to A and B. A points to B, B points to C and D. These are reachable and get marked. "
                "E and F point to each other but nothing reachable points to them, so the sweep frees them, cycle or not.")
    d.group(16, 16, 330, 92, "ROOTS")
    d.box("r1", 50, 50, 80, 40, "r1")
    d.box("r2", 190, 50, 80, 40, "r2")
    d.box("a", 40, 140, 100, 44, "A", cls="dg-hl")
    d.box("b", 180, 140, 100, 44, "B", cls="dg-hl")
    d.box("c", 320, 140, 100, 44, "C", cls="dg-hl")
    d.box("dd", 180, 220, 100, 44, "D", cls="dg-hl")
    d.group(450, 110, 294, 120, "NOT REACHABLE")
    d.box("e", 470, 150, 90, 44, "E", cls="dg-hl-3")
    d.box("f", 634, 150, 90, 44, "F", cls="dg-hl-3")
    d.arrow("r1", "a", "b", "t")
    d.arrow("r2", "b", "b", "t")
    d.arrow("a", "b"); d.arrow("b", "c"); d.arrow("b", "dd", "b", "t")
    d.arrow("e", "f", offa=-10, offb=-10)
    d.arrow("f", "e", "l", "r", offa=10, offb=10)
    d.note(597, 256, "freed by the sweep, even as a cycle")
    d.note(16, 290, "Mark: follow pointers from the roots. Sweep: free everything not marked.", anchor="start")
    return d, OS + "os-memory-allocation-gc.html", "tracing", ("pre-has", "roots:"), \
        "Tracing asks what is reachable, not how many pointers there are. So cycles are not a problem."


def generational():
    d = Diagram("generations", 860, 208, "Generational garbage collection",
                "New objects start in the young generation, which is collected very often and cheaply. Objects that survive a few "
                "collections move to the middle generation, which is collected less often. Objects that survive more move to the "
                "old generation, which is collected rarely and costs more.")
    d.box("new", 16, 16, 180, 44, "New objects")
    d.box("young", 16, 100, 180, 72, "Young", ["collected very often,", "cheap"], cls="dg-hl")
    d.box("mid", 340, 100, 180, 72, "Middle", ["collected less often"], cls="dg-hl-2")
    d.box("old", 664, 100, 180, 72, "Old", ["collected rarely,", "expensive"], cls="dg-hl-3")
    d.arrow("new", "young", "b", "t")
    d.arrow("young", "mid", label="survives a few")
    d.arrow("mid", "old", label="survives more")
    return d, OS + "os-memory-allocation-gc.html", "generational", ("pre-has", "survives a few"), \
        "Most objects die young, so scanning the young area often frees a lot for little work."


def proc_layout():
    d = Diagram("process-memory", 760, 360, "The memory layout of a process",
                "From high to low addresses: the stack with local variables and call frames, one per thread, growing down; free space; "
                "the heap for malloc, new and Python objects, growing up; BSS for globals that start as zero; data for globals with "
                "initial values; and text, the read-only machine instructions.")
    d.note(126, 26, "high addresses", cls="dg-n")
    cells = [("stack", 56, "Stack", "grows down", "dg-hl"), ("free", 56, "free space", (), "dg-box-2"),
             ("heap", 56, "Heap", "grows up", "dg-hl"), ("bss", 40, "BSS", (), "dg-box"), ("data", 40, "Data", (), "dg-box"),
             ("text", 40, "Text (code)", (), "dg-hl-3")]
    d.strip("mem", 16, 40, cells, 220, vertical=True)
    notes = {"stack": "local variables, call frames (one stack per thread)", "heap": "malloc, new, Python objects",
             "bss": "globals that start as zero", "data": "globals with initial values", "text": "machine instructions, read-only"}
    for c in cells:
        if c[0] in notes:
            b = d.boxes[c[0]]
            d.note(260, b.y + b.h / 2 + 4, notes[c[0]], anchor="start")
    d.note(126, 342, "low addresses", cls="dg-n")
    return d, OS + "os-processes-threads-scheduling.html", "process", ("pre-has", "grows downward"), \
        "Every process sees this same layout in its own private virtual address space."


def proc_states():
    d = Diagram("process-states", 780, 330, "Process states",
                "A new process is admitted to Ready. The scheduler picks it and it becomes Running. When its time slice is used up "
                "or it is preempted, it goes back to Ready. If it waits for I/O, a lock or a sleep, it becomes Waiting, also called "
                "Blocked, and returns to Ready when the I/O is done. When it calls exit, it becomes Terminated.")
    d.box("new", 16, 40, 110, 46, "New")
    d.box("ready", 250, 40, 130, 46, "Ready", cls="dg-hl")
    d.box("run", 250, 180, 130, 46, "Running", cls="dg-hl")
    d.box("term", 16, 180, 150, 46, "Terminated", cls="dg-hl-3")
    d.box("wait", 600, 260, 160, 46, "Waiting", "(Blocked)" if False else (), cls="dg-hl-2")
    d.arrow("new", "ready", label="admitted")
    d.arrow("ready", "run", "b", "t", offa=-30, offb=-30, label="scheduler picks it", lpos=(225, 133))
    d.arrow("run", "ready", "t", "b", offa=30, offb=30, label="time slice used up", lpos=(408, 133))
    d.arrow("run", "term", "l", "r", label="exit()")
    d.arrow("run", "wait", "b", "l", label="waits for I/O, a lock, sleep")
    d.arrow("wait", "ready", "t", "r", label="I/O done")
    d.note(680, 324, "also called Blocked")
    return d, OS + "os-processes-threads-scheduling.html", "states", ("pre-has", "TERMINATED"), \
        "Only one process per core is Running at a time. Most processes spend most of their life Waiting."


def two_worlds():
    d = Diagram("user-kernel", 760, 250, "User space and kernel space",
                "Your process runs in user space with your code, data and libraries such as libc. It cannot talk to disks or change "
                "page tables. The kernel talks to devices, owns files, memory and the network, switches between processes and "
                "enforces permissions. The only way across is a system call, a controlled door.")
    d.group(16, 16, 350, 160, "USER SPACE")
    d.group(394, 16, 350, 160, "KERNEL SPACE")
    d.box("u", 36, 52, 310, 104, "Your process", ["your code, data, libc", "cannot touch disks", "or change page tables"], cls="dg-hl")
    d.box("k", 414, 52, 310, 104, "The kernel", ["talks to devices", "owns files, memory, network", "switches processes, checks rights"], cls="dg-hl-2")
    d.arrow("u", "k", pts=[(191, 156), (191, 220), (569, 220), (569, 156)], label="system call: a controlled door", lpos=(380, 220))
    return d, OS + "os-system-calls.html", "two-worlds", ("pre-has", "a controlled door"), \
        "The CPU enforces the wall. A system call switches the CPU into kernel mode at one fixed entry point."


def pt_bits():
    d = Diagram("va-bits", 760, 206, "How x86-64 splits a 48-bit virtual address",
                "Bits 47 to 39 index the PML4 table, level 4. Bits 38 to 30 index the PDPT, level 3. Bits 29 to 21 index the page "
                "directory, level 2. Bits 20 to 12 index the page table, level 1. Bits 11 to 0 are the offset inside the 4 KiB page. "
                "Each level has 9 bits, so 512 entries of 8 bytes, which is 4096 bytes, exactly one page.")
    parts = [("pml4", "PML4", "9 bits", "47-39", "level 4"), ("pdpt", "PDPT", "9 bits", "38-30", "level 3"),
             ("pd", "PD", "9 bits", "29-21", "level 2"), ("pt", "PT", "9 bits", "20-12", "level 1"),
             ("off", "Offset", "12 bits", "11-0", "byte in page")]
    x = 40
    cells = []
    for bid, t, s, bits, lvl in parts:
        w = 160 if bid == "off" else 124
        cells.append((bid, w, t, s, "dg-hl-2" if bid == "off" else "dg-hl"))
        d.note(x + w / 2, 36, "bits " + bits)
        d.note(x + w / 2, 134, lvl)
        x += w
    d.strip("va", 40, 50, cells, 60)
    d.note(380, 180, "Each level: 9 bits = 512 entries x 8 bytes = 4096 bytes, exactly one page.", cls="dg-n")
    return d, OS + "os-virtual-memory-paging.html", "page-table-size", ("pre-has", "PML4 (9)"), \
        "Four lookups turn one virtual address into a physical one. The TLB remembers the answer."


DIAGRAMS = [prod_cons, deadlock, hierarchy, numa, io_stack, fd_tables, inodes, indirect, overlay_files, epoll_seq,
            block_loop, address_map, stack_frames, heap_block, refcount_cycle, tracing, generational, proc_layout,
            proc_states, two_worlds, pt_bits]


def priority_inversion():
    d = Diagram("priority-inversion", 800, 214, "Priority inversion",
                "Time runs left to right. Low priority holds lock L. High priority starts, wants lock L and is blocked. "
                "Medium priority, which needs no lock, runs and runs. Low never gets the CPU, so it never releases L, "
                "and High stays blocked.")
    d.arrow("t0", "t1", pts=[(150, 24), (784, 24)], label="time")
    rows = [("High", 48), ("Medium", 94), ("Low", 140)]
    for name, y in rows:
        d.note(16, y + 23, name, anchor="start", cls="dg-n")
    d.box("hi", 260, 48, 524, 36, "wants lock L: blocked", cls="dg-hl-3")
    d.box("me", 340, 94, 444, 36, "runs, runs, runs (needs no lock)", cls="dg-hl")
    d.strip("low", 150, 140, [("lo1", 190, "holds L", (), "dg-hl-2"),
                              ("lo2", 444, "holds L, never gets the CPU, never releases L", (), "dg-box-2")], 36)
    d.note(400, 204, "Medium never touches the lock, yet it keeps High waiting.")
    return d, OS + "os-concurrency-synchronization-deadlocks.html", "liveness", ("pre-has", "wants lock L"), \
        "Priority inheritance fixes this: while High waits for L, Low runs at High's priority."


DIAGRAMS.append(priority_inversion)
