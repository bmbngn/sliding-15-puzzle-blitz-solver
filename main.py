"""Sliding 15-puzzle: exact minimum moves per board, as fast as possible.

Method: IDA* (iterative-deepening A*) guided by an additive disjoint
pattern database. The 15 tiles are partitioned into three groups of five
({1,2,5,6,9}, {3,4,7,8,12}, {10,11,13,14,15}); tables.txt holds, for each
group, the fewest moves of that group's tiles needed to bring them home
(blank position included; moving a non-group tile costs 0 in that group's
table), stored as the excess over the group's Manhattan distance. Summing
the three tables plus the total Manhattan distance never overestimates the
true optimum, because every move slides exactly one tile and that tile
belongs to exactly one group. Each table is folded from 2^24 packed states
to 2^22 slots by XOR-folding, keeping the minimum value among colliding
states, which preserves admissibility. The search only stops once a bound
is reached that no shorter solution can beat, so every printed number is
proven optimal by the search itself. A per-iteration transposition table
(board -> shallowest depth seen) and ordering children by heuristic value
cut the node count further.
"""

import base64
import os
import sys
import zlib

sys.setrecursionlimit(10000)

GROUPS = ((1, 2, 5, 6, 9), (3, 4, 7, 8, 12), (10, 11, 13, 14, 15))
GROUP_OF = [0] * 16
SLOT_OF = [0] * 16
for _g in range(3):
    for _i, _t in enumerate(GROUPS[_g]):
        GROUP_OF[_t] = _g
        SLOT_OF[_t] = _i

NEIGHBORS = []
for _c in range(16):
    _r, _col = divmod(_c, 4)
    _ns = []
    if _r > 0:
        _ns.append(_c - 4)
    if _r < 3:
        _ns.append(_c + 4)
    if _col > 0:
        _ns.append(_c - 1)
    if _col < 3:
        _ns.append(_c + 1)
    NEIGHBORS.append(tuple(_ns))

# MDIST[tile][cell]: Manhattan distance from cell to the tile's home cell.
MDIST = [[0] * 16 for _ in range(16)]
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    for _c in range(16):
        MDIST[_t][_c] = abs(_c // 4 - _gr) + abs(_c % 4 - _gc)

MASK22 = (1 << 22) - 1


def load_tables():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tables.txt")
    with open(path, "rb") as f:
        lines = f.read().split()
    return [zlib.decompress(base64.b85decode(line)) for line in lines]


TABLES = load_tables()
T0, T1, T2 = TABLES


def solve(board):
    """Return the proven minimum number of slides for one board (list of 16)."""
    board = board[:]
    pos = [0] * 16
    for i, t in enumerate(board):
        pos[t] = i
    md = 0
    for t in range(1, 16):
        md += MDIST[t][pos[t]]
    # Packed pattern index per group: blank + 16*p0 + 256*p1 + ... where
    # p_i is the cell of the group's i-th tile.
    idx = []
    for g in range(3):
        v = pos[0]
        for i, t in enumerate(GROUPS[g]):
            v += pos[t] << (4 * (i + 1))
        idx.append(v)
    code = 0
    for i, t in enumerate(board):
        code |= t << (4 * i)
    bound = md + T0[(idx[0] & MASK22) ^ (idx[0] >> 22)] \
        + T1[(idx[1] & MASK22) ^ (idx[1] >> 22)] \
        + T2[(idx[2] & MASK22) ^ (idx[2] >> 22)]
    blank0 = pos[0]
    while True:
        tt = {}
        nxt = [1 << 30]

        def dfs(blank, prev, g, md, i0, i1, i2, code):
            h = md + T0[(i0 & MASK22) ^ (i0 >> 22)] \
                + T1[(i1 & MASK22) ^ (i1 >> 22)] \
                + T2[(i2 & MASK22) ^ (i2 >> 22)]
            f = g + h
            if f > bound:
                if f < nxt[0]:
                    nxt[0] = f
                return False
            if md == 0:
                return True
            old = tt.get(code)
            if old is not None and old <= g:
                return False
            tt[code] = g
            children = []
            for nb in NEIGHBORS[blank]:
                if nb == prev:
                    continue
                tile = board[nb]
                gg = GROUP_OF[tile]
                d = nb - blank
                j0, j1, j2 = i0 + d, i1 + d, i2 + d
                dd = (blank - nb) << (4 * (SLOT_OF[tile] + 1))
                if gg == 0:
                    j0 += dd
                elif gg == 1:
                    j1 += dd
                else:
                    j2 += dd
                nmd = md + MDIST[tile][blank] - MDIST[tile][nb]
                ch = nmd + T0[(j0 & MASK22) ^ (j0 >> 22)] \
                    + T1[(j1 & MASK22) ^ (j1 >> 22)] \
                    + T2[(j2 & MASK22) ^ (j2 >> 22)]
                children.append((ch, nb, tile, nmd, j0, j1, j2))
            children.sort(key=lambda c: c[0])
            for ch, nb, tile, nmd, j0, j1, j2 in children:
                if g + 1 + ch > bound:
                    if g + 1 + ch < nxt[0]:
                        nxt[0] = g + 1 + ch
                    continue
                board[blank] = tile
                board[nb] = 0
                ncode = code & ~(15 << (4 * nb)) | (tile << (4 * blank))
                if dfs(nb, blank, g + 1, nmd, j0, j1, j2, ncode):
                    return True
                board[nb] = tile
                board[blank] = 0
            return False

        if dfs(blank0, -1, 0, md, idx[0], idx[1], idx[2], code):
            return bound
        bound = nxt[0]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        nums = list(map(int, data.split()))
        answers = [str(solve(nums[i:i + 16])) for i in range(0, len(nums), 16)]
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write("\n".join(answers) + "\n")
    else:
        # Local sample check only; graded runs always provide the input file.
        nums = list(map(int, sys.stdin.buffer.read().split()))
        out = [str(solve(nums[i:i + 16])) for i in range(0, len(nums), 16)]
        sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
