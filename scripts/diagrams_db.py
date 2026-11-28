"""Diagrams for db pages. See scripts/diagram_core.py."""
from diagram_core import Diagram, sequence, text_w  # noqa: F401

DIAGRAMS = []

DB = "CS-Fundamentals/learn/Databases/"


def heap_pages():
    d = Diagram("heap-pages", 760, 170, "A table stored as pages",
                "The orders table file, called the heap, is a row of 8 KB pages. Page 0 holds rows 1 to 129, then page 1, page 2, "
                "and so on up to page 7739. 7,740 pages of 8 KB is about 60 MB.")
    d.note(380, 26, "orders table file (the \"heap\")", cls="dg-n")
    d.strip("heap", 30, 40, [("p0", 140, "page 0", "rows 1-129", "dg-hl"), ("p1", 140, "page 1", "rows 130-258", "dg-box"),
                             ("p2", 140, "page 2", "...", "dg-box"), ("pd", 140, "...", (), "dg-box-2"),
                             ("pl", 140, "page 7739", "the last rows", "dg-box")], 64)
    d.note(380, 138, "7,740 pages x 8 KB = about 60 MB. A full scan reads them all.")
    return d, DB + "dbms-indexing-btrees-query-plans.html", "pages", ("pre-has", "page 7739"), \
        "The database reads and writes whole pages, never single rows."


def index_idea():
    d = Diagram("index-lookup", 760, 290, "An index points into the heap",
                "The index on customer_id is sorted. Each entry holds a customer_id and a pointer, a page and slot, into the unsorted heap. "
                "The three entries for customer 4242 point to page 12 slot 7, page 803 slot 1 and page 5120 slot 9.")
    d.note(140, 26, "index on customer_id (sorted)", cls="dg-n")
    rows = [("4241", "(55, 3)"), ("4242", "(12, 7)"), ("4242", "(803, 1)"), ("4242", "(5120, 9)"), ("4243", "(77, 2)")]
    d.strip("idx", 40, 40, [(f"i{k}", 44, f"{a}  ->  {b}", (), "dg-hl" if a == "4242" else "dg-box") for k, (a, b) in enumerate(rows)],
            200, vertical=True)
    d.note(600, 26, "heap (unsorted)", cls="dg-n")
    for k, pg in ((1, "12"), (2, "803"), (3, "5120")):
        d.box(f"h{k}", 470, 40 + 44 * k + 3, 260, 38, f"page {pg}: row for 4242", cls="dg-hl-2")
        d.arrow(f"i{k}", f"h{k}")
    d.note(380, 278, "Find 4242 in the sorted index, then jump straight to each row. No full scan.")
    return d, DB + "dbms-indexing-btrees-query-plans.html", "idea", ("pre-has", "index on customer_id"), \
        "An index is a sorted copy of one column plus a pointer back to each row."


def clustered():
    d = Diagram("clustered-vs-heap", 760, 300, "Looking up a row by email in InnoDB and in PostgreSQL",
                "In InnoDB, the secondary index on email gives the primary key 77, and a second lookup in the primary key tree, "
                "which holds the rows, gives the full row. In PostgreSQL, the index on email gives a tuple id, page 803 slot 1, "
                "and the database reads that slot from the heap to get the full row.")
    d.group(16, 16, 350, 270, "INNODB (MYSQL)")
    d.group(394, 16, 350, 270, "POSTGRESQL")
    d.box("i1", 36, 52, 310, 56, "Index on email", "gives primary key 77")
    d.box("i2", 36, 136, 310, 56, "Primary key B-tree", "the clustered index holds the rows", cls="dg-hl")
    d.box("i3", 36, 220, 310, 50, "Full row", cls="dg-hl-2")
    d.box("p1", 414, 52, 310, 56, "Index on email", "gives TID (803, 1)")
    d.box("p2", 414, 136, 310, 56, "Heap page 803, slot 1", "rows live in the heap", cls="dg-hl")
    d.box("p3", 414, 220, 310, 50, "Full row", cls="dg-hl-2")
    for a, b in (("i1", "i2"), ("i2", "i3"), ("p1", "p2"), ("p2", "p3")):
        d.arrow(a, b, "b", "t")
    return d, DB + "dbms-indexing-btrees-query-plans.html", "clustered", ("pre-has", "InnoDB secondary lookup"), \
        "InnoDB does two tree walks. PostgreSQL does one tree walk plus one page read."


def lsm():
    d = Diagram("lsm-tree", 760, 330, "How an LSM tree stores writes",
                "Writes go into the memtable, a sorted structure in memory. When it is full, it is written out as one sorted file, "
                "an SSTable, at level 0. Level 0 has the newest, small files. Background compaction merges files into level 1 and "
                "then level 2, which holds the oldest and biggest files.")
    d.box("w", 16, 16, 110, 46, "Write")
    d.box("mem", 196, 16, 300, 56, "Memtable", "sorted, in memory", cls="dg-hl")
    d.arrow("w", "mem", "r", "l", offb=-5)
    d.group(16, 112, 728, 200, "DISK", align="right")
    d.note(36, 168, "L0", anchor="start", cls="dg-n")
    d.note(36, 228, "L1", anchor="start", cls="dg-n")
    d.note(36, 288, "L2", anchor="start", cls="dg-n")
    for k in range(3):
        d.box(f"a{k}", 80 + 112 * k, 146, 100, 40, "SST", cls="dg-hl-2")
    for k in range(2):
        d.box(f"b{k}", 80 + 172 * k, 206, 160, 40, "SST", cls="dg-hl-2")
    d.box("c0", 80, 266, 330, 40, "SST", cls="dg-hl-2")
    d.arrow("mem", "a1", "b", "t", offa=-104, label="when full, write one sorted file", lpos=(242, 94))
    d.note(450, 170, "newest, small files", anchor="start")
    d.note(450, 230, "compaction merges them down", anchor="start")
    d.note(450, 290, "oldest, biggest files", anchor="start")
    return d, DB + "dbms-indexing-btrees-query-plans.html", "lsm", ("pre-has", "memtable"), \
        "Writes are always sequential, which is why LSM trees are fast to write. Reads may check several files."


def leader_followers():
    d = Diagram("leader-followers", 760, 400, "Leader and follower replication",
                "The app sends all writes to the leader. The leader sends its change log, the WAL, in order to three followers. "
                "Reads can go to the leader or to any follower.")
    d.box("aw", 16, 40, 130, 56, "App", "writes")
    d.box("lead", 300, 40, 160, 56, "LEADER", cls="dg-hl")
    d.box("ar", 614, 40, 130, 56, "App", "reads")
    for k in range(3):
        d.box(f"f{k}", 40 + 260 * k, 190, 160, 56, f"FOLLOWER {k + 1}", cls="dg-hl-2")
        d.arrow("lead", f"f{k}", "b", "t", offa=(k - 1) * 40, label="WAL, in order" if k == 1 else None, lpos=(380, 170) if k == 1 else None)
    d.box("ar2", 300, 320, 160, 56, "App", "reads")
    d.arrow("aw", "lead", label="writes", hl=True)
    d.arrow("ar", "lead", "l", "r", label="reads")
    for k in range(3):
        d.arrow("ar2", f"f{k}", "t", "b", offa=(k - 1) * 40, dash=True)
    return d, DB + "dbms-replication-sharding-cap.html", "leader", ("pre-has", "FOLLOWER 1"), \
        "One writer, many readers. Followers can fall behind, so a read there may be a little old."


def repl_async():
    d = sequence("repl-async", "Asynchronous replication",
                 "The app sends COMMIT. The leader writes its WAL and answers OK at once. It sends the WAL to the follower later.",
                 [("app", "App", ""), ("lead", "Leader", ""), ("fol", "Follower", "")],
                 [("msg", "app", "lead", "COMMIT"),
                  ("act", "lead", "writes WAL", "r"),
                  ("msg", "lead", "app", "OK", {"hl": True}),
                  ("msg", "lead", "fol", "WAL (later)", {"dash": True}),
                  ("act", "fol", "writes WAL", "l")],
                 W=760, gaps=[90, 380, 670])
    return d, DB + "dbms-replication-sharding-cap.html", "sync", ("pre-has", "ASYNCHRONOUS"), \
        "Asynchronous: fast, but if the leader dies right after OK, the follower may not have the write."


def repl_sync():
    d = sequence("repl-sync", "Synchronous replication",
                 "The app sends COMMIT. The leader writes its WAL, sends it to the follower and waits. The follower writes its WAL "
                 "and acknowledges. Only then does the leader answer OK.",
                 [("app", "App", ""), ("lead", "Leader", ""), ("fol", "Follower", "")],
                 [("msg", "app", "lead", "COMMIT"),
                  ("act", "lead", "writes WAL", "r"),
                  ("msg", "lead", "fol", "WAL"),
                  ("act", "fol", "writes WAL", "l"),
                  ("msg", "fol", "lead", "ack"),
                  ("msg", "lead", "app", "OK", {"hl": True})],
                 W=760, gaps=[90, 380, 670])
    return d, DB + "dbms-replication-sharding-cap.html", None, ("after-diagram", "repl-async"), \
        "Synchronous: no write is lost if the leader dies, but every commit waits for the follower."


def lag():
    d = sequence("replica-lag", "Reading your own write from a lagging follower",
                 "At 0.0 seconds the user posts a comment, which is saved on the leader. At 0.3 seconds the page reloads and reads "
                 "from a follower that is 2 seconds behind, so the comment is missing. At 2.0 seconds the comment reaches the follower. "
                 "At 2.5 seconds a reload shows it.",
                 [("u", "User", ""), ("lead", "Leader", ""), ("fol", "Follower", "lag 2 s")],
                 [("msg", "u", "lead", "0.0 s: post a comment"),
                  ("msg", "u", "fol", "0.3 s: reload, read"),
                  ("act", "fol", "no comment yet!", "l"),
                  ("msg", "lead", "fol", "2.0 s: comment arrives", {"dash": True}),
                  ("msg", "u", "fol", "2.5 s: reload again"),
                  ("act", "fol", "comment shows", "l")],
                 W=760, gaps=[90, 380, 670])
    return d, DB + "dbms-replication-sharding-cap.html", "lag", ("pre-has", "posts a comment"), \
        "Fix: read your own recent writes from the leader, or wait until the follower has caught up."


def split_brain():
    d = Diagram("split-brain", 760, 270, "Split brain after a failover",
                "A network partition splits the cluster. App A still talks to the old leader, which thinks it still leads and takes "
                "order 9001. App B talks to the new, promoted leader, which also takes an order 9001. Now there are two different "
                "orders with the same ID.")
    d.box("aa", 16, 30, 140, 56, "App A")
    d.box("old", 300, 22, 270, 72, "Old leader", ["still thinks it leads,", "takes order #9001"], cls="dg-hl-3")
    d.line(16, 122, 744, 122)
    d.note(744, 114, "network partition: the sides cannot talk", anchor="end", cls="dg-n")
    d.box("ab", 16, 150, 140, 56, "App B")
    d.box("new", 300, 142, 270, 72, "New leader", ["promoted, also takes", "an order #9001"], cls="dg-hl-3")
    d.arrow("aa", "old"); d.arrow("ab", "new")
    d.note(380, 256, "Two different orders with the same ID. Which one is real?", cls="dg-n")
    return d, DB + "dbms-replication-sharding-cap.html", "failover", ("pre-has", "network partition"), \
        "Fencing stops this: the old leader must lose its right to write before a new one is promoted."


def sharding():
    d = Diagram("sharding", 760, 236, "A router in front of three shards",
                "A router knows which shard holds which keys. Each of the three shards holds one range of customers and is itself a "
                "leader with two followers.")
    d.box("r", 230, 16, 300, 56, "Router", "knows which shard has which keys", cls="dg-hl")
    for k in range(3):
        d.box(f"s{k}", 16 + 250 * k, 130, 228, 90, f"SHARD {k + 1}",
              [["customers 1 - 1M", "customers 1M - 2M", "customers 2M - 3M"][k], "leader + 2 followers"], cls="dg-hl-2")
    d.arrow("r", "s0", "b", "t", offa=-100)
    d.arrow("r", "s1", "b", "t")
    d.arrow("r", "s2", "b", "t", offa=100)
    return d, DB + "dbms-replication-sharding-cap.html", "sharding", ("pre-has", "SHARD 1"), \
        "Sharding splits the data. Replication copies it. Real systems use both."


def cap():
    d = Diagram("cap", 760, 316, "CAP during a network partition",
                "Client 1 writes x = 7 to node A. Client 2 reads x from node B. The network between A and B is cut, so B still has "
                "x = 3. B must choose: answer x = 3, which is available but not consistent, or answer error, try later, which is "
                "consistent but not available.")
    d.box("c1", 40, 16, 150, 46, "Client 1")
    d.box("c2", 570, 16, 150, 46, "Client 2")
    d.box("a", 40, 124, 150, 56, "Node A", "has x = 7", cls="dg-hl")
    d.box("b", 570, 124, 150, 56, "Node B", "still has x = 3", cls="dg-hl-3")
    d.arrow("c1", "a", "b", "t", label="write x = 7")
    d.arrow("c2", "b", "b", "t", label="read x")
    d.arrow("a", "b", both=True, dash=True, label="network cut: no sync")
    d.note(380, 222, "During the cut, B must choose:", cls="dg-n")
    d.box("o1", 40, 236, 330, 56, "Option 1: answer x = 3", "available, but not consistent", cls="dg-hl-2")
    d.box("o2", 390, 236, 330, 56, "Option 2: answer an error", "consistent, but not available", cls="dg-hl-2")
    return d, DB + "dbms-replication-sharding-cap.html", "cap", ("pre-has", "network cut"), \
        "Partitions happen, so the real choice is between consistency and availability while one lasts."


DIAGRAMS = [heap_pages, index_idea, clustered, lsm, leader_followers, repl_async, repl_sync, lag, split_brain, sharding, cap]
