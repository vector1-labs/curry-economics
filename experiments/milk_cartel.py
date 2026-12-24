"""Result 21: the unchanged learning core on a real economic system, the Ohio school milk auctions.

Data: 7,004 bids by 120 dairies on 3,754 school milk contracts in 506 Ohio districts, 1980 to 1990. Three
firms were convicted of rigging bids in the Cincinnati area; the file marks their bids. The data come from the
antitrust case studied by Porter and Zona (1999) and were used by Wachs and Kertesz (2019); this copy was read
from a public GitHub repository and is kept outside this repository because no license is stated for it.

The plan below was written after seeing only counts and the two median prices (cartel firms 0.1015, other
firms 0.1001, inflation adjusted), and before any run.

Mapping. One node per firm, per contract and per district. A firm has a "bid" edge to each contract it bid
on, with the inflation-adjusted bid as its cost; the winner has a second edge of kind "win" with the same
cost. A contract has a "for" edge to its district at cost 1 and carries one plain fact, its number of bidders
(1, 2, 3, or 4+). Nothing about cartels is told to the swarm.

Method. `LearnedKnowledge` exactly as in v0.7 to v0.9, looking at every node, in two configurations already
used in this repository: the organization settings (no options) and the ledger settings (rare facts and local
context). No setting is changed for this data.

What counts. The collusive bids are bids by a convicted firm on a contract where at least two convicted firms
bid. Measures: the share of findings that touch a collusive bid, against the share of all bids that are
collusive; the share of collusive bids found; and where the three convicted firms rank among firms with at
least five bids when firms are ordered by findings per bid. Rivals for the ranking: number of bids, win rate,
and mean price.

Expectation, stated in advance: the prices of the convicted firms are barely higher than the others', and
this core mostly reads prices, so it will probably not find the cartel. The signal in the literature is who
bids against whom, year after year.

Run: python3 experiments/milk_cartel.py /path/to/ohio_milk_data.csv
"""
import csv, collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.orggraph import OrgGraph
from curryswarm.amoeba import search


def load(path):
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        r["cartel"] = r["is_cartel_firm"] == "1"
        r["price"] = float(r["inflation_adjusted_bid"])
        r["won"] = r["winning_bid"] == "1"
    return rows


def build(rows):
    g = OrgGraph()
    by_contract = collections.defaultdict(list)
    for r in rows:
        by_contract[r["contract_id"]].append(r)
    for f in sorted({r["firm"] for r in rows}):
        g.add_node("firm:" + f, "firm", 0)
    for d in sorted({c.split("_")[1] for c in by_contract}):
        g.add_node("district:" + d, "district", 0)
    edge_row, collusive = {}, set()
    for c, bids in sorted(by_contract.items()):
        g.add_node("contract:" + c, "contract", 0)
        g.nodes["contract:" + c]["facts"] = [f"bidders={min(len(bids), 4)}{'+' if len(bids) >= 4 else ''}"]
        g.add_edge("contract:" + c, "district:" + c.split("_")[1], "for", 1.0)
        n_cartel = sum(b["cartel"] for b in bids)
        for b in bids:
            i = g.add_edge("firm:" + b["firm"], "contract:" + c, "bid", b["price"])
            edge_row[i] = b
            if b["cartel"] and n_cartel >= 2:
                collusive.add(i)
            if b["won"]:
                j = g.add_edge("firm:" + b["firm"], "contract:" + c, "win", b["price"])
                edge_row[j] = b
                if b["cartel"] and n_cartel >= 2:
                    collusive.add(j)
    g.planted = collusive                                     # ground truth, for scoring only
    return g, edge_row


def rank_of(firms, score, names):
    order = sorted(firms, key=lambda f: -score[f])
    return {n: order.index(n) + 1 for n in names}


def main(path, out_path="results/milk_cartel_v0.23.json"):
    rows = load(path)
    g, edge_row = build(rows)
    bids = collections.Counter(r["firm"] for r in rows)
    wins = collections.Counter(r["firm"] for r in rows if r["won"])
    price = collections.defaultdict(list)
    for r in rows:
        price[r["firm"]].append(r["price"])
    firms = sorted(f for f in bids if bids[f] >= 5)
    cartel = sorted({r["firm"] for r in rows if r["cartel"]})
    bid_edges = [i for i, e in enumerate(g.edges) if e[2] == "bid"]
    base = sum(1 for i in bid_edges if i in g.planted) / len(bid_edges)
    res = {"bids": len(rows), "firms": len(bids), "firms_with_5_or_more_bids": len(firms), "contracts": len({r['contract_id'] for r in rows}),
           "collusive_bids": sum(1 for i in bid_edges if i in g.planted), "share_of_bids_that_are_collusive": round(base, 4), "convicted_firms": cartel}
    print(res)
    for name, options in (("organization_settings", {}), ("ledger_settings", dict(rare_facts=True, local_context=True))):
        _, k = search(g, "uniform", budget=len(g.nodes), seed=0, learned=True, options=options, return_knowledge=True)
        findings = k.findings()
        touched = [f for f in findings if f & g.planted]
        found = {i for f in findings for i in f} & g.planted
        per_firm = collections.Counter()
        for f in findings:
            for firm in {edge_row[i]["firm"] for i in f if i in edge_row}:
                per_firm[firm] += 1
        score = {f: per_firm[f] / bids[f] for f in firms}
        kinds = collections.Counter("pair on a node" if len(f) > 1 else g.edges[next(iter(f))][2] + " edge" for f in findings)
        r = {"findings": len(findings), "kinds_of_finding": dict(kinds),
             "share_of_findings_touching_a_collusive_bid": round(len(touched) / len(findings), 4) if findings else None,
             "share_of_collusive_bid_and_win_edges_found": round(len(found) / len(g.planted), 4),
             "rank_of_convicted_firms_by_findings_per_bid": rank_of(firms, score, cartel)}
        res[name] = r
        print(name, r)
    rivals = {"number_of_bids": {f: bids[f] for f in firms}, "win_rate": {f: wins[f] / bids[f] for f in firms},
              "mean_price": {f: sum(price[f]) / len(price[f]) for f in firms}}
    res["rival_rankings"] = {n: rank_of(firms, s, cartel) for n, s in rivals.items()}
    print("rivals", res["rival_rankings"])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/data/econ/ohio_milk_data.csv")
