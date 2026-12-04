def mine(dev_targets, prims, lib, k):
    items = [np.asarray(x, dtype=np.uint8) for x in list(prims) + list(lib)]
    npr = len(prims)
    item_keys = set(x.tobytes() for x in items)
    P = {}
    primprod = set()
    for i, x in enumerate(items):
        for j, y in enumerate(items):
            z = then(x, y)
            kb = z.tobytes()
            if kb not in P:
                P[kb] = z
            if i < npr and j < npr:
                primprod.add(kb)
    closure = set(item_keys) | set(P.keys())
    targets = [np.asarray(t, dtype=np.uint8) for t in dev_targets]
    w = {}
    for i, t in enumerate(targets):
        w[i] = 1 if t.tobytes() in closure else 4
    invs = [inv(x) for x in items]
    cover = {}
    order = {}
    for ti, t in enumerate(targets):
        for iv in invs:
            for z in (then(t, iv), then(iv, t)):
                kb = z.tobytes()
                if kb in P and kb not in item_keys:
                    cover.setdefault(kb, set()).add(ti)
                    order.setdefault(kb, len(order))
    keys = list(cover.keys())
    tot = {kb: sum(w[i] for i in cover[kb]) for kb in keys}
    bonus = {kb: (1 if kb in primprod else 0) for kb in keys}
    chosen = []
    chosen_keys = set()
    uncovered = set(range(len(targets)))
    while len(chosen) < k and keys:
        best = None
        bs = None
        for kb in keys:
            if kb in chosen_keys:
                continue
            gain = sum(w[i] for i in cover[kb] if i in uncovered)
            s = (gain, bonus[kb], tot[kb], -order[kb])
            if bs is None or s > bs:
                bs = s
                best = kb
        if best is None:
            break
        chosen_keys.add(best)
        chosen.append(P[best].copy())
        uncovered -= cover[best]
    if len(chosen) < k:
        pr = items[:npr]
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
