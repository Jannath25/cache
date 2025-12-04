import hashlib
import bisect
import statistics
from collections import defaultdict


# Hash function
def hash_digest(value: str) -> int:
    return int(hashlib.md5(value.encode("utf-8")).hexdigest(), 16)


# Node class
class Node:
    def __init__(self, node_id):
        self.node_id = node_id
        self.store = {}

    def put(self, key, value):
        self.store[key] = value

    def get(self, key):
        return self.store.get(key)


# Consistent Hash Ring
class ConsistentHashRing:
    def __init__(self, vnodes=100):
        self.vnodes = vnodes
        self.ring = []            # sorted vnode hashes
        self.vnode_map = {}       # vnode_hash → node_name
        self.nodes = {}           # node_name → Node()

    def add_node(self, node_id):
        self.nodes[node_id] = Node(node_id)
        for i in range(self.vnodes):
            vnode = f"{node_id}-{i}"
            h = hash_digest(vnode)
            bisect.insort(self.ring, h)
            self.vnode_map[h] = node_id

    def remove_node(self, node_id):
        remove_hashes = set()
        for i in range(self.vnodes):
            vnode = f"{node_id}-{i}"
            h = hash_digest(vnode)
            remove_hashes.add(h)
            self.vnode_map.pop(h, None)

        self.ring = [h for h in self.ring if h not in remove_hashes]
        self.nodes.pop(node_id, None)

    def get_node(self, key):
        h = hash_digest(key)
        if not self.ring:
            raise Exception("Empty ring")

        idx = bisect.bisect_left(self.ring, h)
        if idx == len(self.ring):
            idx = 0
        vnode_hash = self.ring[idx]
        return self.vnode_map[vnode_hash]

    def put(self, key, value):
        node_id = self.get_node(key)
        self.nodes[node_id].put(key, value)
        return node_id

    def distribution(self):
        return {nid: len(n.store) for nid, n in self.nodes.items()}


# Simulation
def run_simulation():
    ring = ConsistentHashRing(vnodes=100)

    # Add 4 nodes
    for i in range(4):
        ring.add_node(f"Node{i}")

    # Add 10,000 keys
    before_map = {}
    for i in range(10000):
        key = f"key-{i}"
        before_map[key] = ring.put(key, i)

    before_dist = ring.distribution()

    # Add new node
    ring.add_node("Node4")

    # Count how many keys moved
    moved = 0
    after_dist = defaultdict(int)

    for key, old_node in before_map.items():
        new_node = ring.get_node(key)
        after_dist[new_node] += 1
        if new_node != old_node:
            moved += 1

    # Print results
    print("\n--- BEFORE ---")
    print(before_dist)

    print("\n--- AFTER ADDING Node4 ---")
    print(dict(after_dist))

    print(f"\nMoved keys: {moved}")
    print(f"Moved fraction: {moved/10000:.2f}")


# Run
if __name__ == "__main__":
    run_simulation()
