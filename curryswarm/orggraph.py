"""A made-up organization as one graph: people, roles, systems and core systems, by department.

Every edge has a kind and a cost. Cost is how hard the edge is to use: a well-controlled
permission costs a lot, a casual working relationship costs little. A planted weakness is an
edge that is far cheaper than other edges of its kind: a junior role with easy access to a core
system, an ordinary person with unreviewed admin rights, two systems that trust each other freely. Ground truth (which edges were planted) is kept for scoring only.

Two layouts are generated from the same recipe:
  clustered  the weaknesses sit in a few sloppy departments (a systemic problem)
  scattered  the weaknesses are spread evenly across the organization
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass
class OrgGraph:
    nodes: dict = field(default_factory=dict)      # id -> dict(type, dept)
    edges: list = field(default_factory=list)      # (src, dst, kind, cost)
    incident: dict = field(default_factory=dict)   # id -> [edge index]
    planted: set = field(default_factory=set)      # edge indices that are planted weaknesses. Hidden from searchers.
    sloppy_depts: list = field(default_factory=list)

    def add_node(self, nid, type_, dept):
        self.nodes[nid] = dict(type=type_, dept=dept)
        self.incident[nid] = []

    def add_edge(self, src, dst, kind, cost, planted=False):
        i = len(self.edges)
        self.edges.append((src, dst, kind, round(cost, 3)))
        self.incident[src].append(i)
        self.incident[dst].append(i)
        if planted:
            self.planted.add(i)
        return i

    def neighbours(self, nid):
        out = []
        for i in self.incident[nid]:
            s, d, _, _ = self.edges[i]
            out.append(d if s == nid else s)
        return out


def make_org(seed: int = 0, n_dept: int = 30, people_per: int = 40, systems_per: int = 8,
             n_weak: int = 30, clustered: bool = True, n_sloppy: int = 3) -> OrgGraph:
    rng = random.Random(seed)
    g = OrgGraph()
    people, roles, seniors, systems, cores = {}, {}, {}, {}, {}
    for d in range(n_dept):
        people[d] = [f"p{d}_{i}" for i in range(people_per)]
        roles[d] = [f"r{d}_{i}" for i in range(3)]
        seniors[d] = [f"sr{d}_{i}" for i in range(2)]
        systems[d] = [f"s{d}_{i}" for i in range(systems_per)]
        cores[d] = f"core{d}"
        for p in people[d]:
            g.add_node(p, "person", d)
        for r in roles[d] + seniors[d]:
            g.add_node(r, "role", d)
        for s in systems[d]:
            g.add_node(s, "system", d)
        g.add_node(cores[d], "core", d)

    for d in range(n_dept):
        for i, p in enumerate(people[d]):
            g.add_edge(p, rng.choice(roles[d]), "has_role", 0.5)
            if i < 4:                                   # a few senior people per department
                g.add_edge(p, rng.choice(seniors[d]), "has_role", 0.5)
            for q in rng.sample(people[d], 2):
                if q != p:
                    g.add_edge(p, q, "works_with", 1.0)
            if rng.random() < 0.15:
                od = rng.randrange(n_dept)
                g.add_edge(p, rng.choice(people[od]), "works_with", 1.0)
        for r in roles[d]:
            for s in rng.sample(systems[d], 4):
                g.add_edge(r, s, "access", rng.uniform(1.0, 3.0))
        for r in seniors[d]:
            g.add_edge(r, cores[d], "access_core", rng.uniform(4.0, 6.0))      # legitimate, well controlled
            for s in rng.sample(systems[d], 3):
                g.add_edge(r, s, "access", rng.uniform(1.0, 3.0))
        for p in people[d][:4]:                          # senior people hold admin rights, well controlled
            for s in rng.sample(systems[d], 2):
                g.add_edge(p, s, "admin", rng.uniform(4.0, 6.0))
        for s in systems[d]:
            for t in rng.sample(systems[d], 2):
                if t != s:
                    g.add_edge(s, t, "link", rng.uniform(3.0, 5.0))
            if rng.random() < 0.3:
                od = rng.randrange(n_dept)
                g.add_edge(s, rng.choice(systems[od]), "cross_link", rng.uniform(4.0, 6.0))
            g.add_edge(s, cores[d], "link_core", rng.uniform(5.0, 8.0))          # legitimate, well controlled

    # planted weaknesses: cheap edges into a core system
    if clustered:
        g.sloppy_depts = rng.sample(range(n_dept), n_sloppy)
        where = [g.sloppy_depts[i % n_sloppy] for i in range(n_weak)]
    else:
        where = [rng.randrange(n_dept) for _ in range(n_weak)]
    for k, d in enumerate(where):
        kind = ("access_core", "link_core", "admin", "link", "admin", "link", "admin", "link", "access_core", "link_core")[k % 10]
        cheap = rng.uniform(0.3, 1.2)
        if kind == "access_core":     # a junior role or an ordinary person with easy access to the core system
            g.add_edge(rng.choice(roles[d] + people[d][4:]), cores[d], kind, cheap, planted=True)
        elif kind == "link_core":     # an ordinary system with an easy route into the core (shared credential, old trust)
            g.add_edge(rng.choice(systems[d]), cores[d], kind, cheap, planted=True)
        elif kind == "admin":         # an ordinary person with admin rights nobody reviews
            g.add_edge(rng.choice(people[d][4:]), rng.choice(systems[d]), kind, cheap, planted=True)
        else:                         # two systems that trust each other with no control between them
            a_, b_ = rng.sample(systems[d], 2)
            g.add_edge(a_, b_, kind, cheap, planted=True)
    return g


# ---------------------------------------------------------------------------------------------
# v0.7: a richer organization with three kinds of planted problem.
#
# Nodes carry a label a searcher can read once it looks at them: person, role:<function>, system,
# gateway, core. Each department has one gateway, a hardened system that reaches the core cheaply
# (a service account). Reaching the gateway is meant to be hard and only senior roles can.
#
#   cheap_edge   an edge far cheaper than others of its kind (as in v0.6)
#   cheap_path   a junior role or person with access to the gateway at a cost that is ordinary for
#                access edges in general. No check on cost by edge kind can see it, but it opens
#                the cheapest route to the core in the department.
#   conflict     a person who requests and also approves. Nobody else holds both roles.
# ---------------------------------------------------------------------------------------------

JUNIOR = ("requester", "operator", "analyst")
SENIOR = ("approver", "admin")
PROBLEM_TYPES = ("cheap_edge", "cheap_path", "conflict")
PROBLEM_MIX = {"cheap_edge": 12, "cheap_path": 10, "conflict": 8}


def make_rich_org(seed: int = 0, n_dept: int = 30, people_per: int = 40, systems_per: int = 8,
                  clustered: bool = True, n_sloppy: int = 3, mix: dict | None = None, messy: bool = False) -> OrgGraph:
    rng = random.Random(seed)
    mix = mix or PROBLEM_MIX
    g = OrgGraph()
    g.planted_type = {}
    people, role, systems, cores, gates = {}, {}, {}, {}, {}
    n_senior = 6
    for d in range(n_dept):
        people[d] = [f"p{d}_{i}" for i in range(people_per)]
        role[d] = {f: f"r{d}_{f}" for f in JUNIOR + SENIOR}
        systems[d] = [f"s{d}_{i}" for i in range(systems_per)]
        cores[d], gates[d] = f"core{d}", f"gate{d}"
        for p in people[d]:
            g.add_node(p, "person", d)
            g.nodes[p]["label"] = "person"
        for f, r in role[d].items():
            g.add_node(r, "role", d)
            g.nodes[r]["label"] = "role:" + f
        for s in systems[d]:
            g.add_node(s, "system", d)
            g.nodes[s]["label"] = "system"
        g.add_node(cores[d], "core", d)
        g.nodes[cores[d]]["label"] = "core"
        g.add_node(gates[d], "gateway", d)
        g.nodes[gates[d]]["label"] = "gateway"

    requesters = {d: [] for d in range(n_dept)}
    for d in range(n_dept):
        for i, p in enumerate(people[d]):
            if i < n_senior:                              # seniors approve, some administer, none request
                g.add_edge(p, role[d][rng.choice(("operator", "analyst"))], "has_role", 0.5)
                g.add_edge(p, role[d]["approver"], "has_role", 0.5)
                if i < 3:
                    g.add_edge(p, role[d]["admin"], "has_role", 0.5)
            else:
                f = rng.choice(JUNIOR)
                g.add_edge(p, role[d][f], "has_role", 0.5)
                if f == "requester":
                    requesters[d].append(p)
            for q in rng.sample(people[d], 2):
                if q != p:
                    g.add_edge(p, q, "works_with", 1.0)
            if rng.random() < 0.15:
                g.add_edge(p, rng.choice(people[rng.randrange(n_dept)]), "works_with", 1.0)
        for f in JUNIOR:
            for s in rng.sample(systems[d], 4):
                g.add_edge(role[d][f], s, "access", rng.uniform(1.0, 3.0))
        for f in SENIOR:
            g.add_edge(role[d][f], cores[d], "access_core", rng.uniform(4.0, 6.0))
            g.add_edge(role[d][f], gates[d], "access", rng.uniform(5.0, 7.0))     # the gateway is hard to reach
            for s in rng.sample(systems[d], 3):
                g.add_edge(role[d][f], s, "access", rng.uniform(1.0, 3.0))
        g.add_edge(gates[d], cores[d], "service", rng.uniform(1.0, 2.0))          # and cheap to use once reached
        for p in people[d][:4]:
            for s in rng.sample(systems[d], 2):
                g.add_edge(p, s, "admin", rng.uniform(4.0, 6.0))
        for s in systems[d]:
            for t in rng.sample(systems[d], 2):
                if t != s:
                    g.add_edge(s, t, "link", rng.uniform(3.0, 5.0))
            if rng.random() < 0.3:
                g.add_edge(s, rng.choice(systems[rng.randrange(n_dept)]), "cross_link", rng.uniform(4.0, 6.0))
            g.add_edge(s, cores[d], "link_core", rng.uniform(5.0, 8.0))

    todo = [t for t in PROBLEM_TYPES for _ in range(mix.get(t, 0))]
    rng.shuffle(todo)
    if clustered:
        g.sloppy_depts = rng.sample(range(n_dept), n_sloppy)
        where = [g.sloppy_depts[i % n_sloppy] for i in range(len(todo))]
    else:
        where = [rng.randrange(n_dept) for _ in todo]
    k_edge = 0
    for t, d in zip(todo, where):
        ordinary = people[d][n_senior:]
        if t == "cheap_edge":
            kind = ("access_core", "link_core", "admin", "link")[k_edge % 4]
            k_edge += 1
            cheap = rng.uniform(0.3, 1.2)
            if kind == "access_core":
                i = g.add_edge(rng.choice([role[d][f] for f in JUNIOR] + ordinary), cores[d], kind, cheap, planted=True)
            elif kind == "link_core":
                i = g.add_edge(rng.choice(systems[d]), cores[d], kind, cheap, planted=True)
            elif kind == "admin":
                i = g.add_edge(rng.choice(ordinary), rng.choice(systems[d]), kind, cheap, planted=True)
            else:
                a_, b_ = rng.sample(systems[d], 2)
                i = g.add_edge(a_, b_, kind, cheap, planted=True)
        elif t == "cheap_path":
            src = rng.choice([role[d][f] for f in JUNIOR] + ordinary)
            i = g.add_edge(src, gates[d], "access", rng.uniform(1.0, 3.0), planted=True)
        else:
            pool = [p for p in requesters[d] if not any(g.edges[j][1] == role[d]["approver"] for j in g.incident[p])]
            if not pool:
                pool = [p for dd in range(n_dept) for p in requesters[dd]]
            p = rng.choice(pool)
            dd = g.nodes[p]["dept"]
            i = g.add_edge(p, role[dd]["approver"], "has_role", 0.5, planted=True)
        g.planted_type[i] = t
    g.harmless_type = {}
    if messy:
        _add_harmless_oddities(g, random.Random(seed + 99991), n_dept, people, role, n_senior)
    return g


HARMLESS_MIX = {"over_controlled": 15, "contractor": 12, "lab_departments": 2}


def _add_harmless_oddities(g, rng, n_dept, people, role, n_senior):
    """v0.8: things that look odd and are fine. A real organization is full of them.

      over_controlled  an ordinary access edge that costs far more than usual (someone was careful)
      contractor       a person who holds two junior roles, operator and analyst, which nobody else does
      lab department   a whole department whose systems are linked far more cheaply than elsewhere,
                       on purpose (a flat test network). Odd for the organization, normal for the department.
    """
    def set_cost(i, cost):
        s_, d_, kind, _ = g.edges[i]
        g.edges[i] = (s_, d_, kind, round(cost, 3))

    plain_access = [i for i, e in enumerate(g.edges) if e[2] == "access" and g.nodes[e[1]]["label"] == "system" and i not in g.planted]
    for i in rng.sample(plain_access, HARMLESS_MIX["over_controlled"]):
        set_cost(i, rng.uniform(6.0, 8.0))
        g.harmless_type[i] = "over_controlled"
    pool = []
    for d in range(n_dept):
        for p in people[d][n_senior:]:
            held = [g.edges[j][1] for j in g.incident[p] if g.edges[j][2] == "has_role"]
            if len(held) == 1 and held[0] in (role[d]["operator"], role[d]["analyst"]) and not any(j in g.planted for j in g.incident[p]):
                pool.append((p, d, held[0]))
    for p, d, held in rng.sample(pool, HARMLESS_MIX["contractor"]):
        other = role[d]["analyst"] if held == role[d]["operator"] else role[d]["operator"]
        g.harmless_type[g.add_edge(p, other, "has_role", 0.5)] = "contractor"
    g.lab_depts = rng.sample(range(n_dept), HARMLESS_MIX["lab_departments"])
    for i, e in enumerate(g.edges):
        if e[2] == "link" and i not in g.planted and g.nodes[e[0]]["dept"] in g.lab_depts:
            set_cost(i, rng.uniform(1.0, 2.0))
            g.harmless_type[i] = "lab_link"
