# Multi-source Dijkstra over every map, tuned for least CPU time.
# Edges are packed into single ints (weight << 13 | node, nodes < 8192),
# heap entries likewise (distance << 13 | node), and the C _heapq module
# is imported directly so heapq.py is never compiled. Maps whose heaviest
# road is at most 16 use Dial's circular-bucket algorithm instead of a
# heap. Self-loops are dropped while building the adjacency lists.
import os
import sys
from _heapq import heapify, heappop, heappush

INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    i = 1
    out = []
    append = out.append
    for _ in range(nums[0]):
        n = nums[i]
        m = nums[i + 1]
        s = nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        if m == 0:
            append(f"{s} 0")
            continue
        if s == n:
            i += 3 * m
            append(f"{n} 0")
            continue
        adj = [[] for _ in range(n)]
        maxw = 0
        end = i + 3 * m
        while i < end:
            u = nums[i]
            v = nums[i + 1]
            w = nums[i + 2]
            i += 3
            if u != v:
                adj[u].append((w << 13) | v)
                if w > maxw:
                    maxw = w
        dist = [INF] * n
        count = 0
        total = 0
        if maxw <= 16:
            size = maxw + 1
            buckets = [[] for _ in range(size)]
            queued = 0
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
                queued += 1
            cur = 0
            bi = 0
            while queued and count < n:
                b = buckets[bi]
                while b:
                    u = b.pop()
                    queued -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    for code in adj[u]:
                        v = code & 8191
                        w = code >> 13
                        nd = cur + w
                        if nd < dist[v]:
                            dist[v] = nd
                            idx = bi + w
                            if idx >= size:
                                idx -= size
                            buckets[idx].append(v)
                            queued += 1
                cur += 1
                bi += 1
                if bi == size:
                    bi = 0
        else:
            heap = list(hubs)
            for h in hubs:
                dist[h] = 0
            heapify(heap)
            while heap:
                code = heappop(heap)
                u = code & 8191
                d = code >> 13
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e & 8191
                    nd = d + (e >> 13)
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd << 13) | v)
        append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "w") as f:
            f.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


main()
