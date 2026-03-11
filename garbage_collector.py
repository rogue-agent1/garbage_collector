#!/usr/bin/env python3
"""garbage_collector — Mark-and-sweep + reference counting GC simulation. Zero deps."""

class Object:
    _id = 0
    def __init__(self, name=None):
        Object._id += 1
        self.id = Object._id
        self.name = name or f"obj{self.id}"
        self.refs = []
        self.marked = False
        self.ref_count = 0

class Heap:
    def __init__(self):
        self.objects = []
        self.roots = []

    def alloc(self, name=None):
        obj = Object(name)
        self.objects.append(obj)
        return obj

    def add_ref(self, src, dst):
        src.refs.append(dst)
        dst.ref_count += 1

    def add_root(self, obj):
        self.roots.append(obj)
        obj.ref_count += 1

    def mark_sweep(self):
        for o in self.objects: o.marked = False
        stack = list(self.roots)
        while stack:
            obj = stack.pop()
            if obj.marked: continue
            obj.marked = True
            stack.extend(obj.refs)
        garbage = [o for o in self.objects if not o.marked]
        self.objects = [o for o in self.objects if o.marked]
        return garbage

    def ref_count_collect(self):
        garbage = [o for o in self.objects if o.ref_count == 0 and o not in self.roots]
        for g in garbage:
            for ref in g.refs:
                ref.ref_count -= 1
            self.objects.remove(g)
        return garbage

def main():
    h = Heap()
    a = h.alloc("A"); b = h.alloc("B"); c = h.alloc("C")
    d = h.alloc("D"); e = h.alloc("E")
    h.add_root(a)
    h.add_ref(a, b); h.add_ref(b, c)
    h.add_ref(d, e)  # D->E but D not reachable
    print(f"Heap: {[o.name for o in h.objects]}")
    print(f"Roots: {[o.name for o in h.roots]}")
    garbage = h.mark_sweep()
    print(f"Collected: {[o.name for o in garbage]}")
    print(f"Surviving: {[o.name for o in h.objects]}")

    # Cycle demo
    print("\n--- Cycle detection ---")
    h2 = Heap()
    x = h2.alloc("X"); y = h2.alloc("Y"); z = h2.alloc("Z")
    h2.add_root(x)
    h2.add_ref(x, y)
    # Create orphan cycle
    p = h2.alloc("P"); q = h2.alloc("Q")
    h2.add_ref(p, q); h2.add_ref(q, p)
    print(f"Before GC: {[o.name for o in h2.objects]}")
    garbage = h2.mark_sweep()
    print(f"Collected (incl cycle): {[o.name for o in garbage]}")

if __name__ == "__main__":
    main()
