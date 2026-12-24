"""Result 22: relationship memory (Physarum tubes between firms) on two real cartel datasets.

Ohio school milk auctions (development data). The tube rule in curryswarm/relmem.py was fixed after one look
at firm pairs in this data, so the Ohio numbers show that the rule fits what it was shaped on and no more.

Korean public procurement (held out). Real tenders with bid rigging confirmed by the Korean Fair Trade
Commission, from a public GitHub repository. Before this script was written only the header and one row had
been read. The plan, fixed in advance:

  Reading the file. Rows are grouped by `bid_notice_id`. The firms on a notice are the first-ranked bidder and
  every competing bidder listed for it. The period is the year, taken as the first four digits of the notice
  identifier. A notice is rigged if `bid_rigging_label` is 1 on any of its rows.
  Scored notices. Notices with at least two distinct firms listed.
  Method. RelationshipMemory, one period per year, then event_score for each notice. Nothing fitted.
  Measures. Primary: area under the ROC curve for rigged against not rigged. Secondary: share of rigged
  notices in the top 5% by score, against the share overall.
  Rivals, same measures. (a) plain count: the number of notices the pair of firms share, averaged over the
  pairs on the notice; (b) few bidders: minus `num_bidders`; (c) price screen: minus the absolute gap between
  the first-ranked and the competing bid rate, averaged over rows (close bids score high).
  Decision. The tube rule earns its place only if it beats the plain count, since both read who meets whom.
  Known risk, said in advance: if the file was assembled from case files, firms in cases recur and other
  firms do not, and then any measure of recurrence separates the classes for a reason that says little
  about a real market. The script reports how often firms recur in each class so this can be judged.
  One run.

Run: python3 experiments/relationship_memory.py ohio|korea
"""
import collections, csv, itertools, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.relmem import RelationshipMemory

DATA = "/home/claude/data/econ"


def auc(scores, labels):
    """Area under the ROC curve by ranks, ties shared."""
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    rank, i = [0.0] * len(scores), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and scores[order[j + 1]] == scores[order[i]]:
            j += 1
        for k in range(i, j + 1):
            rank[order[k]] = (i + j) / 2 + 1
        i = j + 1
    pos = [rank[i] for i in range(len(scores)) if labels[i]]
    n1, n0 = len(pos), len(scores) - len(pos)
    return (sum(pos) - n1 * (n1 + 1) / 2) / (n1 * n0)


def top_share(scores, labels, frac=0.05, seed=0):
    rng = random.Random(seed)
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], rng.random()))
    k = max(1, int(len(scores) * frac))
    return sum(labels[i] for i in order[:k]) / k


def report(name, scores, labels):
    r = {"auc": round(auc(scores, labels), 3), "rigged_share_in_top_5_percent": round(top_share(scores, labels), 3)}
    print(f"  {name:28s} {r}")
    return r


def ohio(out_path="results/relationship_memory_ohio_v0.24.json"):
    rows = list(csv.DictReader(open(os.path.join(DATA, "ohio_milk_data.csv"))))
    cartel = {r["firm"] for r in rows if r["is_cartel_firm"] == "1"}
    contests = collections.defaultdict(set)
    for r in rows:
        contests[(int(r["year"]), r["contract_id"])].add(r["firm"])
    m = RelationshipMemory()
    for year in sorted({y for y, _ in contests}):
        m.add_period([f for (y, _), f in contests.items() if y == year])
    multi = [(k, f) for k, f in sorted(contests.items()) if len(f) >= 2]
    labels = [len(f & cartel) >= 2 for _, f in multi]
    meet = collections.Counter(p for _, f in multi for p in itertools.combinations(sorted(f), 2))
    count = lambda f: sum(meet[p] for p in itertools.combinations(sorted(f), 2)) / (len(f) * (len(f) - 1) / 2)
    print(f"Ohio (development): {len(multi)} contracts with two or more bidders, {sum(labels)} with two or more convicted firms")
    res = {"contracts_scored": len(multi), "collusive": sum(labels),
           "tube_rule": report("tube rule", [m.event_score(f) for _, f in multi], labels),
           "plain_count": report("plain count of meetings", [count(f) for _, f in multi], labels),
           "few_bidders": report("few bidders", [-len(f) for _, f in multi], labels)}
    pairs = sorted(m.total, key=lambda p: -m.total[p])
    res["rank_of_convicted_pairs_among_pairs"] = {"pairs": len(pairs), "tube_rule": sorted(pairs.index(p) + 1 for p in pairs if set(p) <= cartel),
                                                  "plain_count": sorted(sorted(meet, key=lambda p: -meet[p]).index(p) + 1 for p in meet if set(p) <= cartel)}
    firms = sorted({f for _, fs in multi for f in fs})
    order = sorted(firms, key=lambda f: -m.party_score(f))
    res["rank_of_convicted_firms_among_firms"] = {"firms": len(firms), "tube_rule": sorted(order.index(f) + 1 for f in cartel)}
    res["strongest_tubes"] = [[a, b, round(m.strength(a, b), 3), a in cartel and b in cartel] for a, b in pairs[:10]]
    print("  convicted pairs rank", res["rank_of_convicted_pairs_among_pairs"], "; convicted firms rank", res["rank_of_convicted_firms_among_firms"])
    for t in res["strongest_tubes"]:
        print("   ", t)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


def korea(out_path="results/relationship_memory_korea_v0.24.json"):
    rows = list(csv.DictReader(open(os.path.join(DATA, "korea_bid_level.csv"))))
    firms, rigged, gaps, nbid = collections.defaultdict(set), collections.defaultdict(bool), collections.defaultdict(list), {}
    for r in rows:
        n = r["bid_notice_id"].split(".")[0]
        for col in ("Firm_id_(1st_rank_Bidder)", "Firm_id_(Competing_Bidder)"):
            if r[col].strip():
                firms[n].add(r[col].split(".")[0])
        rigged[n] = rigged[n] or r["bid_rigging_label"].strip() in ("1", "1.0")
        try:
            gaps[n].append(abs(float(r["BAR_(1st_rank_Bidder)"]) - float(r["BAR_(Competing_Bidder)"])))
            nbid[n] = float(r["num_bidders"])
        except ValueError:
            pass
    print(f"Korea (held out): {len(rows)} rows, {len(firms)} notices, {sum(rigged.values())} rigged; years {sorted(collections.Counter(n[:4] for n in firms).items())}")
    m = RelationshipMemory()
    for year in sorted({n[:4] for n in firms}):
        m.add_period([f for n, f in firms.items() if n[:4] == year])
    scored = sorted(n for n, f in firms.items() if len(f) >= 2 and n in nbid and gaps[n])
    labels = [rigged[n] for n in scored]
    meet = collections.Counter(p for n in scored for p in itertools.combinations(sorted(firms[n]), 2))
    count = lambda f: sum(meet[p] for p in itertools.combinations(sorted(f), 2)) / (len(f) * (len(f) - 1) / 2)
    seen = collections.Counter(f for n in scored for f in firms[n])
    recur = lambda flag: sum(seen[f] > 1 for n in scored if rigged[n] == flag for f in firms[n]) / max(1, sum(len(firms[n]) for n in scored if rigged[n] == flag))
    res = {"rows": len(rows), "notices": len(firms), "notices_scored": len(scored), "rigged_scored": sum(labels), "rigged_share": round(sum(labels) / len(scored), 3),
           "firms_listed_per_scored_notice": dict(sorted(collections.Counter(len(firms[n]) for n in scored).items())),
           "share_of_firm_appearances_by_firms_seen_more_than_once": {"rigged_notices": round(recur(True), 3), "other_notices": round(recur(False), 3)}}
    print(" ", {k: res[k] for k in ("notices_scored", "rigged_scored", "rigged_share", "firms_listed_per_scored_notice", "share_of_firm_appearances_by_firms_seen_more_than_once")})
    res["tube_rule"] = report("tube rule", [m.event_score(firms[n]) for n in scored], labels)
    res["plain_count"] = report("plain count of meetings", [count(firms[n]) for n in scored], labels)
    res["few_bidders"] = report("few bidders", [-nbid[n] for n in scored], labels)
    res["price_screen"] = report("close bids (price screen)", [-sum(gaps[n]) / len(gaps[n]) for n in scored], labels)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


def europe(out_path="results/relationship_memory_europe_v0.25.json", cache=os.path.join(DATA, "gti", "cache", "gti.pkl")):
    """European cartel set, whole market. Plan fixed in BRIEF.md before the file was opened (23 December 2026).

    One forced departure from that plan, decided after reading only the column list and before reading any
    relationship: the file has no tender or lot identifier. A lot is therefore rebuilt as the rows that share
    country, buyer, call date, award date, 4-digit product code, number of bids on the lot, and the two
    estimated prices. The script reports how well that works (share of rebuilt lots with exactly one winning
    bid, and with as many rows as the recorded number of bids) so the reader can judge it.
    """
    import pandas as pd
    df = pd.read_pickle(cache)
    losing = sorted(c for c, g in df.groupby("country") if (g["bid_iswinning"].astype(str) == "False").any())
    df = df[df["country"].isin(losing) & df["tender_year"].notna()].copy()
    key = ["country", "buyer_id", "tender_publications_firstcallfortenderdate", "tender_publications_firstdcontractawarddate",
           "main_cpv_4", "lot_bidscount", "lot_estimatedprice", "tender_estimatedprice"]
    df["lot"] = df.groupby(key, dropna=False).ngroup()
    res = {"countries_with_losing_bids": losing}
    pooled = {"tube": [], "count": [], "years": [], "label": []}
    for country in losing:
        d = df[df["country"] == country]
        lots = d.groupby("lot").agg(firms=("bidder_id", lambda x: frozenset(x)), rows=("bidder_id", "size"), winners=("bid_iswinning", lambda x: (x.astype(str) == "True").sum()),
                                    recorded=("lot_bidscount", "first"), year=("tender_year", "first"))
        multi = lots[lots["firms"].map(len) >= 2]
        check = {"rebuilt_lots": len(lots), "with_two_or_more_firms": len(multi),
                 "share_with_exactly_one_winner": round(float((lots["winners"] == 1).mean()), 3),
                 "share_of_multi_firm_lots_with_rows_equal_to_recorded_bids": round(float((multi["rows"] == multi["recorded"]).mean()), 3)}
        member = collections.defaultdict(set)
        for b, c in d[d["cartel_id"].notna()][["bidder_id", "cartel_id"]].drop_duplicates().itertuples(index=False):
            member[b].add(c)
        m, meet, years = RelationshipMemory(), collections.Counter(), collections.defaultdict(set)
        for year in sorted(multi["year"].unique()):
            events = list(multi[multi["year"] == year]["firms"])
            m.add_period(events)
            for e in events:
                for pr in itertools.combinations(sorted(e), 2):
                    meet[pr] += 1
                    years[pr].add(year)
        pairs = sorted(meet)
        labels = [bool(member.get(a, set()) & member.get(b, set())) for a, b in pairs]
        tube = [m.strength(a, b) for a, b in pairs]
        count = [meet[pr] for pr in pairs]
        yrs = [len(years[pr]) for pr in pairs]
        bidders = set(d["bidder_id"])
        info = {"cartel_firms": len(member), "cartel_cases": len({c for v in member.values() for c in v}), "firms_bidding": len(bidders),
                "pairs_that_met": len(pairs), "cartel_pairs_that_met": sum(labels)}
        print(f"{country}: {check} {info}")
        r = {"lot_rebuilding": check, **info}
        if sum(labels) >= 5:
            for name, sc in (("tube_rule", tube), ("plain_count", count), ("years_met", yrs)):
                order = sorted(range(len(sc)), key=lambda i: -sc[i])[:100]
                r[name] = {"auc": round(auc(sc, labels), 3), "cartel_pairs_in_top_100": sum(labels[i] for i in order)}
                print(f"  {name:12s} {r[name]}")
            pooled["tube"] += tube; pooled["count"] += count; pooled["years"] += yrs; pooled["label"] += labels
        else:
            print("  too few cartel pairs met to score")
        res[country] = r
    if pooled["label"]:
        res["pooled"] = {n: round(auc(pooled[k], pooled["label"]), 3) for n, k in (("tube_rule", "tube"), ("plain_count", "count"), ("years_met", "years"))}
        res["pooled"]["pairs"], res["pooled"]["cartel_pairs"] = len(pooled["label"]), sum(pooled["label"])
        print("pooled AUC:", res["pooled"])
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    {"korea": korea, "europe": europe}.get(sys.argv[1] if len(sys.argv) > 1 else "", ohio)()
