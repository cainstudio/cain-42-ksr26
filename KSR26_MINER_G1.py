def mine(dev_targets, prims, lib, k):
    items = [np.asarray(x, dtype=np.uint8) for x in list(prims) + list(lib)]
    item_keys = set(x.tobytes() for x in items)
    # depth-2 products (valid proposals must be reachable this way)
    P = {}
    for x in items:
        for y in items:
            z = then(x, y)
            kb = z.tobytes()
            if kb not in P:
                P[kb] = z
    closure = set(item_keys) | set(P.keys())
    targets = [np.asarray(t, dtype=np.uint8) for t in dev_targets]
    unsolved = [i for i, t in enumerate(targets) if t.tobytes() not in closure]
    use = unsolved if unsolved else list(range(len(targets)))
    invs = [inv(x) for x in items]
    cover = {}
    order = {}
    for ti in use:
        t = targets[ti]
        for iv in invs:
            # t = then(x, c)  -> x = then(t, inv(c))
            x = then(t, iv)
            kb = x.tobytes()
            if kb in P and kb not in item_keys:
                cover.setdefault(kb, set()).add(ti)
                order.setdefault(kb, len(order))
            # t = then(a, y) -> y = then(inv(a), t)
            y = then(iv, t)
            kb = y.tobytes()
            if kb in P and kb not in item_keys:
                cover.setdefault(kb, set()).add(ti)
                order.setdefault(kb, len(order))
    chosen = []
    chosen_keys = set()
    uncovered = set(use)
    keys = list(cover.keys())
    while len(chosen) < k and keys:
        best = None
        bs = None
        for kb in keys:
            if kb in chosen_keys:
                continue
            gain = len(cover[kb] & uncovered)
            s = (gain, len(cover[kb]), -order[kb])
            if bs is None or s > bs:
                bs = s
                best = kb
        if best is None:
            break
        chosen_keys.add(best)
        chosen.append(P[best].copy())
        uncovered -= cover[best]
        if not uncovered:
            # continue by total count only (gain will be 0, ties by total)
            pass
    # fill with other products if needed
    if len(chosen) < k:
        for kb, z in P.items():
            if len(chosen) >= k:
                break
            if kb in item_keys or kb in chosen_keys:
                continue
            chosen_keys.add(kb)
            chosen.append(z.copy())
    return chosen[:k]
