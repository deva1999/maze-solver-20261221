import os

# State table: wall and row separator -> 0, every open cell -> 1.
TAB = bytes(0 if i in (35, 10) else 1 for i in range(256))
# Same, as ASCII digits, so int(..., 2) packs one bit per cell.
TAB01 = bytes(48 if i in (35, 10) else 49 for i in range(256))


def cell_bfs(st, W, fa, fb, da, db):
    # Bidirectional BFS, one whole level at a time, alternating sides.
    # st: 0 wall, 1 open unvisited, 2 reached from S, 3 reached from E.
    # The row separator column and the sentinel rows are walls, so the
    # four neighbours x-1, x+1, x-W, x+W never wrap or leave the grid.
    # Because the sides alternate single levels, the first cell one side
    # generates that the other side has already reached lies on a
    # shortest path, and its length is da + db + 1 at that moment.
    while True:
        nf = []
        ap = nf.append
        for x in fa:
            y = x - 1
            v = st[y]
            if v == 1:
                st[y] = 2
                ap(y)
            elif v == 3:
                return da + db + 1
            y = x + 1
            v = st[y]
            if v == 1:
                st[y] = 2
                ap(y)
            elif v == 3:
                return da + db + 1
            y = x - W
            v = st[y]
            if v == 1:
                st[y] = 2
                ap(y)
            elif v == 3:
                return da + db + 1
            y = x + W
            v = st[y]
            if v == 1:
                st[y] = 2
                ap(y)
            elif v == 3:
                return da + db + 1
        if not nf:
            return -1
        fa = nf
        da += 1
        nf = []
        ap = nf.append
        for x in fb:
            y = x - 1
            v = st[y]
            if v == 1:
                st[y] = 3
                ap(y)
            elif v == 2:
                return da + db + 1
            y = x + 1
            v = st[y]
            if v == 1:
                st[y] = 3
                ap(y)
            elif v == 2:
                return da + db + 1
            y = x - W
            v = st[y]
            if v == 1:
                st[y] = 3
                ap(y)
            elif v == 2:
                return da + db + 1
            y = x + W
            v = st[y]
            if v == 1:
                st[y] = 3
                ap(y)
            elif v == 2:
                return da + db + 1
        if not nf:
            return -1
        fb = nf
        db += 1


def cell_solve(maze, W, s, e):
    st = bytearray(W)
    st += maze.translate(TAB)
    st += bytes(W + 1)
    s += W
    e += W
    st[s] = 2
    st[e] = 3
    return cell_bfs(st, W, [s], [e], 0, 0)


def bit_solve(maze, W, s, e):
    # Bidirectional BFS over Python integers used as bit sets: one bit
    # per cell of the maze bytes (row separators are wall bits, so a
    # step sideways off a row lands on a separator and is masked out).
    # int(bits, 2) puts the first cell in the most significant bit, so
    # cell i is bit n-1-i; the four shifts are the four neighbours.
    # Each level costs big-integer work proportional to the grid size,
    # which wins while the frontier is fat (open grids, random walls)
    # and loses badly in corridors, where the frontier stays a few
    # cells wide for thousands of levels.  Checkpoints therefore hand
    # over to the per-cell search when the frontier proves thin.
    n = len(maze)
    openm = int(maze.translate(TAB01), 2)
    fa = 1 << (n - 1 - s)
    fb = 1 << (n - 1 - e)
    va = fa
    vb = fb
    aa = openm ^ fa  # open cells not yet reached from S
    ab = openm ^ fb  # open cells not yet reached from E
    da = 0
    while True:
        fa = ((fa << 1) | (fa >> 1) | (fa << W) | (fa >> W)) & aa
        if fa & vb:
            return 2 * da + 1
        if not fa:
            return -1
        va |= fa
        aa ^= fa
        da += 1
        fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & ab
        if fb & va:
            return 2 * da
        if not fb:
            return -1
        vb |= fb
        ab ^= fb
        # Checkpoint: da levels done on each side.  In an open grid the
        # two frontiers together hold about 2*da cells or more; at or
        # below da the maze is corridor-like and per-cell search wins.
        if da in (8, 16, 32, 64, 128):
            if fa.bit_count() + fb.bit_count() <= da:
                break
        elif da >= 256 and da % 64 == 0:
            f = fa.bit_count() + fb.bit_count()
            if f * 2 < da or f < n // 2000 or da >= 2500:
                break
    # Hand over to per-cell search.  Bit j of va/vb is cell n-1-j of
    # the maze, i.e. cell j of the maze read backwards, which is the
    # same grid rotated 180 degrees: same stride, separator column
    # still last.  Build that grid's state and mark both visited sets.
    from array import array

    st = bytearray(W)
    st += maze[::-1].translate(TAB)
    st += bytes(W + 1)
    nb = (n + 63) // 64 * 8
    frontiers = []
    for mark, visited, frontier in ((2, va, fa), (3, vb, fb)):
        words = array("Q")
        words.frombytes(visited.to_bytes(nb, "little"))
        base = W
        for word in words:
            while word:
                lsb = word & -word
                st[base + lsb.bit_length() - 1] = mark
                word ^= lsb
            base += 64
        words = array("Q")
        words.frombytes(frontier.to_bytes(nb, "little"))
        cells = []
        base = W
        for word in words:
            while word:
                lsb = word & -word
                cells.append(base + lsb.bit_length() - 1)
                word ^= lsb
            base += 64
        frontiers.append(cells)
    return cell_bfs(st, W, frontiers[0], frontiers[1], da, da)


def solve(maze):
    nl = maze.find(10)
    C = nl if nl >= 0 else len(maze)
    W = C + 1
    s = maze.find(83)
    e = maze.find(69)
    manh = abs(s // W - e // W) + abs(s % W - e % W)
    if maze.find(35) < 0:
        return manh
    n = len(maze)
    if n < 5000 or manh < 24:
        return cell_solve(maze, W, s, e)
    # Corridor mazes (perfect, serpentine, looped with few openings)
    # are about half wall, and random walls near a third already thin
    # the frontier enough that per-cell search handles them best.
    # The bit-set search takes the more open grids, with its
    # checkpoints as a safeguard for shapes the wall share does not
    # predict.
    if maze.count(35) * 25 >= 8 * n:
        return cell_solve(maze, W, s, e)
    return bit_solve(maze, W, s, e)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in os.listdir(in_dir) if f.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(maze)) for maze in data.split(b"\n\n")]
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
