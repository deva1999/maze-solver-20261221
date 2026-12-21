# maze-solver-20261221

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/deva1999/maze-solver-20261221/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/deva1999/maze-solver-20261221/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest exact shortest-path solver for grid mazes in pure Python 3.13 (standard library only). It reads every maze in `/input/<id>.in` and writes one answer per maze to `/output/<id>.out`: the fewest 4-directional moves from `S` to `E`, or `-1` when `E` is unreachable.

The solver is a hybrid bidirectional breadth-first search that picks its engine per maze. With no walls the answer is the Manhattan distance. On open grids (sparse random walls, rooms, pillar lattices) both frontiers expand as Python integers used as bit sets, one bit per cell, so a whole BFS level is a handful of big-integer shifts and masks. In corridor mazes (perfect, serpentine, looped, dense walls), where the frontier stays a few cells wide for thousands of levels and bit-set levels would cost grid-sized work each, it runs a per-cell bidirectional BFS over a padded byte grid instead. The bit-set search also watches its own frontier width at checkpoints and hands over to the per-cell search mid-maze if the frontier proves thin, so neither engine's worst case can bite. Both engines expand one whole level at a time, alternating sides, which makes the first meeting of the two searches lie on a shortest path.

## Run it

```sh
python3 -P -s main.py
```

The program reads the single `.in` file in `/input` (or `$MAKEFUN_INPUT_DIR`) and writes the matching `.out` file to `/output` (or `$MAKEFUN_OUTPUT_DIR`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=gx4yrk51&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
