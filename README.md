# Sliding 15-Puzzle Blitz — Fastest Solver

[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/bmbngn/sliding-15-puzzle-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/bmbngn/sliding-15-puzzle-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact minimum-move solver for 4x4 sliding 15-puzzle boards, entered in the
[make.fun competition](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg).

Method: IDA* guided by an additive disjoint pattern database (three groups
of five tiles, blank included, stored as excess over Manhattan distance in
`tables.txt`, folded to 2^22 slots per group with the minimum kept among
colliding states so the bound stays admissible), plus a per-iteration
transposition table and child ordering by heuristic value. The search only
stops at a bound no shorter solution can beat, so every answer is proven
optimal by the search itself.

Reads the single `/input/<id>.in` file (1–14 boards back to back) and writes
one minimum-move count per board to `/output/<id>.out`.
