import argparse, json
from .score import benchmark, render
from .constitution import run_tests

p = argparse.ArgumentParser(prog="curryswarm")
sub = p.add_subparsers(dest="cmd", required=True)
b = sub.add_parser("bench", help="run the scoreboard")
b.add_argument("--seeds", type=int, default=30)
b.add_argument("--first-seed", type=int, default=0)
b.add_argument("--days", type=int, default=90)
b.add_argument("--theta", type=float, default=0.60)
b.add_argument("--json", default="")
sub.add_parser("constitution", help="check the default genome against the sealed standing tests")
a = p.parse_args()
if a.cmd == "bench":
    res = benchmark(seeds=range(a.first_seed, a.first_seed + a.seeds), days=a.days, theta=a.theta)
    print(render(res))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
else:
    from .swarm import DEFAULT_GENOME
    failed = run_tests(DEFAULT_GENOME)
    print("all standing tests pass" if not failed else "FAILED: " + "; ".join(failed))
