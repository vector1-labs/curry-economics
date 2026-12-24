"""MNE-Physarum: episodic memory nodes joined by slime-mold tubes, with learning gated by significance.

Design, written before the first test (Brian Curry's idea, 21 December 2026):

  Memory-Node Encapsulation supplies the nodes. Every entity in the system (here: a computer acting as a
  source) keeps episodes, one encapsulated summary of what it did per day, each with a significance weight.
  Routine episodes are consolidated into the node's profile. Significant ones stay as separate, unresolved
  episodes until someone clears them.

  The slime mold is the only learning rule. A connection (account to computer, computer to destination) is a
  tube with a conductance between 0 and 1. Flow through a tube thickens it, disuse thins it. There is no
  backpropagation and there are no labels.

  The neural network is the weighted graph that results. In this first build it has no hidden layers: it is
  the tube graph itself, an associative network with a local learning rule. That is said plainly because
  "neural network" could suggest more.

  Surprise is effort. Pushing today's activity through the network costs little along thick tubes and a lot
  through thin or missing ones. A node's effort today is compared with the efforts in its own consolidated
  profile, which gives the episode's significance.

  The gate. Only routine episodes thicken tubes and enter the profile. A significant episode does neither
  until a reviewer clears it. This is what should stop a persistent intruder from becoming normal, which is
  how the earlier blend failed on real data (Result 16). A trusted burn-in period is assumed at the start.

  Recurrence and contact. A node with an unresolved episode that again pushes flow through a thin tube
  carries that episode's significance forward. Accounts on the thin tubes of an unresolved episode are
  marked, and another node that uses a marked account through a thin tube inherits part of the mark. This is
  the slime mold growing connections between episodes, so that scattered weak episodes join a strong one.

Settings (fixed before the first run): growth 0.5, decay 0.03 a day, half-cost conductance 0.5, significance
threshold 3, memory of unresolved episodes 14 days, contact share 0.5, burn-in 5 days, reviewer reads 10 a day.
"""
from __future__ import annotations

import collections

GROWTH, DECAY, HALF, THRESHOLD, MEMORY, CONTACT = 0.5, 0.03, 0.5, 3.0, 14, 0.5


class MnePhysarum:
    def __init__(self, gated: bool = True, burn_in: int = 5):
        self.gated, self.burn_in = gated, burn_in
        self.tube = {}                                        # (kind, a, b) -> [conductance, day of last update]
        self.profile = collections.defaultdict(list)          # node -> efforts of its consolidated episodes (last 30)
        self.unresolved = collections.defaultdict(list)       # node -> [(day, significance)]
        self.mark = {}                                        # account -> (significance, day)
        self._today = {}

    def conductance(self, key, day):
        t = self.tube.get(key)
        if t is None:
            return 0.0
        return t[0] * (1.0 - DECAY) ** max(0, day - t[1])

    def _cost(self, key, day):
        return HALF / (self.conductance(key, day) + HALF)     # 1 for a missing tube, near 0 for a thick one

    def score(self, routes, day):
        """Score every source for one day. routes: iterable of (account, source, destination)."""
        flows = collections.defaultdict(set)
        for (u, s, t) in routes:
            flows[s].add(("us", u, s))
            flows[s].add(("st", s, t))
        effort = {s: sum(self._cost(k, day) for k in fl) for s, fl in flows.items()}
        vals = sorted(effort.values())
        peer_mid = vals[len(vals) // 2]
        peer_dev = sorted(abs(v - peer_mid) for v in vals)[len(vals) // 2]
        scores, signif, thin_accounts = {}, {}, {}
        for s, fl in flows.items():
            past = self.profile[s]
            if len(past) >= 3:
                xs = sorted(past)
                mid = xs[len(xs) // 2]
                dev = sorted(abs(x - mid) for x in xs)[len(xs) // 2]
            else:
                mid, dev = peer_mid, peer_dev
            z = (effort[s] - mid) / (1.4826 * dev + 0.5)
            signif[s] = z
            thin = {k[1] for k in fl if k[0] == "us" and self.conductance(k, day) < 0.2}
            thin_accounts[s] = thin
            carried = 0.0
            if effort[s] > 0.5:                               # it pushed flow through at least one thin tube today
                own = [sig for (d, sig) in self.unresolved[s] if day - d <= MEMORY]
                if own:
                    carried += max(own)
                inherited = [self.mark[u][0] for u in thin if u in self.mark and day - self.mark[u][1] <= MEMORY]
                if inherited:
                    carried += CONTACT * max(inherited)
            scores[s] = z + carried
        self._today = {"flows": flows, "effort": effort, "signif": signif, "thin": thin_accounts, "day": day}
        return scores

    def _consolidate(self, s):
        t = self._today
        for k in t["flows"][s]:
            d = self.conductance(k, t["day"])
            self.tube[k] = [d + GROWTH * (1.0 - d), t["day"]]
        p = self.profile[s]
        p.append(t["effort"][s])
        if len(p) > 30:
            del p[0]

    def learn(self, cleared=()):
        """End of day. Routine episodes consolidate. Significant ones stay unresolved unless a reviewer cleared them.

        cleared: sources the reviewer looked at today and found innocent.
        """
        t = self._today
        day = t["day"]
        for s in t["flows"]:
            significant = t["signif"][s] >= THRESHOLD
            if not self.gated or day <= self.burn_in or not significant or s in cleared:
                self._consolidate(s)
            else:
                self.unresolved[s].append((day, t["signif"][s]))
                for u in t["thin"][s]:
                    if u not in self.mark or self.mark[u][0] < t["signif"][s]:
                        self.mark[u] = (t["signif"][s], day)



class MnePhysarum2(MnePhysarum):
    """MNE-Physarum, second design (v0.21): the reviewer's verdict becomes part of the memory.

    Written after Results 18 and 19, which showed gaps in the first design. None of the numeric settings above
    is changed and no new one is added; what changes is what a verdict means and how the day's list is built.

    1. A hold is remembered. A computer the reviewer has judged suspicious is held: it is ranked first on every
       day it is active, and none of its episodes consolidate, whatever their significance, until it is
       released. In the first design a held computer's quiet days counted as routine and taught the network,
       which is how the real intruder was lost after day 27.
    2. Verdicts are episodes too, and they are weighed. Every verdict on a computer is kept for the memory
       period. The computer is held while holds outnumber clears. One wrong hold is undone by the next clear
       (the first design kept the innocent computer near the top for 14 days), and one wrong clear does not
       erase a computer that has been held many times.
    3. One verdict can be wrong, so the network learns only from two. A single clear does not consolidate a
       significant episode; it stays unresolved until clears outnumber holds by two. Then the computer's
       unresolved episodes and the marks they put on accounts are dropped and today's episode consolidates.
       (On the real logins one wrong clear on the intruder's loudest day taught the network the whole burst.)
    4. Contact from a held computer. Accounts on a held computer's thin tubes are marked. Another computer that
       uses a marked account through a thin tube is a contact. Its strength is the held computer's standing,
       divided by the number of computers using that account through a thin tube today (an account seen
       everywhere says little), averaged over the contact's unfamiliar accounts (a shared desk where 3 of 35
       visitors trace to a held computer ranks below a workstation whose only unfamiliar account does).
    5. The day's list is read in turn. Held computers come first, ordered by standing. After them the list
       alternates between the strongest contact and the most surprising computer nobody has explained, so a
       flood of contacts from one wrong hold can take half the reviewer's attention and no more.

    Development record, said plainly: points 1 and 2 were written before any run. Points 3 to 5 were shaped by
    four development checks on simulation seeds 0 to 9 and by two runs on the LANL logins, which are therefore
    development data for this design. The numbers to trust are from seeds the design never saw.
    """

    def __init__(self, gated: bool = True, burn_in: int = 5):
        super().__init__(gated, burn_in)
        self.held = set()
        self.verdicts = collections.defaultdict(list)         # computer -> [(day, +1 for a hold or -1 for a clear)]
        self.confirmed = {}                                   # account -> held computer that marked it

    def _net(self, s, day):
        return sum(x[1] for x in self.verdicts.get(s, ()) if day - x[0] <= MEMORY)

    def score(self, routes, day):
        base = super().score(routes, day)
        thin = self._today["thin"]
        net = {h: self._net(h, day) for h in self.held}
        users = collections.Counter(u for s in thin for u in thin[s] if u in self.confirmed)
        contact = {}
        for s, accounts in thin.items():
            if s in self.held or not accounts:
                continue
            traced = sum(net.get(self.confirmed[u], 0) / users[u] for u in accounts if u in self.confirmed and self.confirmed[u] != s)
            if traced > 0:
                contact[s] = traced / len(accounts)
        held_now = sorted((s for s in base if s in self.held), key=lambda s: (-net[s], -base[s]))
        by_contact = sorted(contact, key=lambda s: (-contact[s], -base[s]))
        by_surprise = sorted((s for s in base if s not in self.held), key=lambda s: -base[s])
        order, taken, i, j = list(held_now), set(held_now), 0, 0
        while i < len(by_contact) or j < len(by_surprise):
            while i < len(by_contact) and by_contact[i] in taken:
                i += 1
            if i < len(by_contact):
                order.append(by_contact[i]); taken.add(by_contact[i]); i += 1
            while j < len(by_surprise) and by_surprise[j] in taken:
                j += 1
            if j < len(by_surprise):
                order.append(by_surprise[j]); taken.add(by_surprise[j]); j += 1
        return {s: float(len(order) - k) for k, s in enumerate(order)}

    def _resolve(self, s):
        self.unresolved.pop(s, None)
        self.held.discard(s)
        for table in (self.mark, self.confirmed):
            for u in [u for u, v in table.items() if (v[2] if isinstance(v, tuple) else v) == s]:
                del table[u]

    def learn(self, cleared=(), held=()):
        """End of day. cleared: computers the reviewer found innocent today. held: computers the reviewer judged suspicious."""
        t = self._today
        day = t["day"]
        for s in t["flows"]:
            if s in cleared or s in held:
                self.verdicts[s] = [x for x in self.verdicts[s] if day - x[0] <= MEMORY] + [(day, 1 if s in held else -1)]
                net = self._net(s, day)
                if net > 0:
                    self.held.add(s)
                else:
                    self.held.discard(s)
                    if net <= -2 or day <= self.burn_in:
                        self._resolve(s)
                        self._consolidate(s)
                        continue
            if s in self.held:
                self.unresolved[s].append((day, max(t["signif"][s], THRESHOLD)))
                for u in t["thin"][s]:
                    self.confirmed[u] = s
            elif not self.gated or day <= self.burn_in or t["signif"][s] < THRESHOLD:
                self._consolidate(s)
            else:
                self.unresolved[s].append((day, t["signif"][s]))
                for u in t["thin"][s]:
                    if u not in self.mark or self.mark[u][0] < t["signif"][s]:
                        self.mark[u] = (t["signif"][s], day, s)
