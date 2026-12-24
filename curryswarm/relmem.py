"""Relationship memory: Physarum tubes between parties that keep meeting.

The third kind of food for the swarm, beside costs and pairs of facts (Result 21 showed that those two miss a
cartel whose prices are ordinary). It reads only who took part in the same event: firms bidding on the same
contract, accounts on the same computer, payers of the same payee. It names no kind of problem.

Rule, fixed on 23 December 2026 after a development look at the Ohio milk auctions and before any other data:

  Flow. In each period every party sends out one unit of flow. The unit is split equally over the events it
  shared with others that period, and within an event equally over the others present. So the flow from a to
  b is the share of a's encounters that were with b.

  Tube. The tube between a and b carries the smaller of the two flows, because a tube is only as wide as its
  narrow end: b may be most of a's world while a is a small part of b's. Each period the tube's conductance
  moves toward what it carried, D <- D + GROWTH * (carried - D), with the same growth rate (0.5) as the tubes
  in mnephys.py. A tube not used in a period carries nothing and thins.

  Reading. A pair's strength is its conductance averaged over the periods seen. It is high only when two
  parties are a large part of each other's encounters, period after period. An event's score is the average
  strength over the pairs present; an event with one party scores zero. A party's score is its strongest tube.

What it cannot see, said in advance: taking turns at winning, prices, and why two parties keep meeting. Two
local firms in a small market meet often for innocent reasons, so a thick tube is a lead and not a verdict.
The idea of reading cartels from who bids with whom is not new (Wachs and Kertesz 2019 score groups in the
co-bidding network for coherence and exclusivity); what is tried here is one tube rule shared with the
security side of this repository.
"""
from __future__ import annotations

import collections
import itertools

GROWTH = 0.5


class RelationshipMemory:
    def __init__(self):
        self.tube = collections.defaultdict(float)            # (a, b) with a < b -> conductance now
        self.total = collections.defaultdict(float)           # (a, b) -> sum of conductance over periods
        self.periods = 0

    def add_period(self, events):
        """events: iterable of collections of parties that took part in the same event this period."""
        shared = [sorted(set(e)) for e in events if len(set(e)) >= 2]
        n = collections.Counter(p for e in shared for p in e)
        flow = collections.defaultdict(float)                 # (from, to) -> share of from's encounters
        for e in shared:
            for a in e:
                for b in e:
                    if a != b:
                        flow[(a, b)] += 1.0 / (n[a] * (len(e) - 1))
        carried = {}
        for (a, b), f in flow.items():
            if a < b:
                carried[(a, b)] = min(f, flow[(b, a)])
        for key in set(self.tube) | set(carried):
            self.tube[key] += GROWTH * (carried.get(key, 0.0) - self.tube[key])
            self.total[key] += self.tube[key]
        self.periods += 1

    def strength(self, a, b):
        if not self.periods:
            return 0.0
        return self.total.get((a, b) if a < b else (b, a), 0.0) / self.periods

    def event_score(self, parties):
        parties = sorted(set(parties))
        if len(parties) < 2:
            return 0.0
        pairs = list(itertools.combinations(parties, 2))
        return sum(self.strength(a, b) for a, b in pairs) / len(pairs)

    def party_score(self, party):
        return max((v for (a, b), v in self.total.items() if party in (a, b)), default=0.0) / max(1, self.periods)
