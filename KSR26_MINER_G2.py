def mine(dev_targets, prims, lib, k):
    items = [np.asarray(x, dtype=np.uint8) for x in list(prims) + list(lib)]
    item_keys = set(x.tobytes() for x in items)
    P = {}
    for x in items:
        for y in items:
            z = then(x, y)
            kb = z.tobytes()
            if kb not in P:
                P[kb] = z
    closure = set(item_keys) | set(P.keys())
    targets = [np.asarray(t, dtype=np.uint8) for t in dev_targets]
    w = {}
    for i, t in enumerate(targets):
        w[i] = 1 if t.tobytes() in closure else 3
    invs = [inv(x) for x in items]
    cover = {}
    order = {}
    for ti, t in enumerate(targets):
        for iv in invs:
            x = then(t, iv)
            kb = x.tobytes()
            if kb in P and kb not in item_keys:
                cover.setdefault(kb, set()).add(ti)
                order.setdefault(kb, len(order))
            y = then(iv, t)
            kb = y.tobytes()
            if kb in P and kb not in item_keys:
                cover.setdefault(kb, set()).add(ti)
                order.setdefault(kb, len(order))
    chosen = []
    chosen_keys = set()
    uncovered = set(range(len(targets)))
    keys = list(cover.keys())
    tot = {kb: sum(w[i] for i in cover[kb]) for kb in keys}
    while len(chosen) < k and keys:
        best = None
        bs = None
        for kb in keys:
            if kb in chosen_keys:
                continue
            gain = sum(w[i] for i in cover[kb] if i in uncovered)
            s = (gain, tot[kb], -order[kb])
            if bs is None or s > bs:
                bs = s
                best = kb
        if best is None:
            break
        chosen_keys.add(best)
        chosen.append(P[best].copy())
        uncovered -= cover[best]
    if len(chosen) < k:
        np_ = len(prims)
        pr = items[:np_]
        for x in pr:
            for y in pr:
                if len(chosen) >= k:
                    break
                z = then(x, y)
                kb = z.tobytes()
                if kb in item_keys or kb in chosen_keys:
                    continue
                chosen_keys.add(kb)
                chosen.append(z.copy())
        for kb, z in P.items():
            if len(chosen) >= k:
                break
            if kb in item_keys or kb in chosen_keys:
                continue
            chosen_keys.add(kb)
            chosen.append(z.copy())
    return chosen[:k]
