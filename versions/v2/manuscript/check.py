"""Binary permutation module on the 13 points of PG(2,3). Python 3.9+."""
from itertools import product, permutations


def point(v):
    a = next(x for x in v if x % 3)
    return tuple(a * x % 3 for x in v)  # nonzero scalars are self-inverse


P = sorted({point(v) for v in product(range(3), repeat=3) if any(v)})
lines = [sum(1 << i for i, v in enumerate(P) if sum(a*b for a,b in zip(v,w)) % 3 == 0)
         for w in P]
assert len(P) == len(set(lines)) == 13
assert all(bin(l).count('1') == 4 for l in lines)
assert all(bin(l & m).count('1') == 1 for l, m in permutations(lines, 2))

# Elementary row operations generate GL(3,3) by elimination.
def maps():
    for i, j in permutations(range(3), 2):
        for swap in (False, True):
            perm = []
            for x in P:
                y = list(x)
                if swap:
                    y[i], y[j] = y[j], y[i]
                else:
                    y[i] += y[j]
                perm.append(P.index(point(y)))
            yield perm
    for i in range(3):
        yield [P.index(point(tuple(-a if t == i else a for t, a in enumerate(x)))) for x in P]


def image(p, v):
    return sum(1 << j for i, j in enumerate(p) if (v >> i) & 1)


def basis(seed, actions=()):
    pivots = {}
    stack = list(seed)
    while stack:
        v = stack.pop()
        while v and v.bit_length() in pivots:
            v ^= pivots[v.bit_length()]
        if v:
            pivots[v.bit_length()] = v
            stack.extend(action[v] for action in actions)
    return list(pivots.values())


vectors = range(1 << len(P))
actions = [[image(p, v) for v in vectors] for p in maps()]
small = []
for v in vectors:
    W = basis([v], actions)
    if len(basis([w & lines[0] for w in W])) <= 3:
        small.append(v)
    else:
        assert len(W) >= 12
assert small == [0, 8191]
print("PG(2,3) over F2: 13 lines, 8192 seeds, only the two constants generate spans of restriction rank at most 3.")
