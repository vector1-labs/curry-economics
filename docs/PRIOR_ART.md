# Prior art for the MNE-Physarum detector: what already exists and what might be new

First pass, 21 December 2026. This is a reading of public papers and patent abstracts found by web search. It is not a legal search and not legal advice. Before any claim of novelty, in a paper or a filing, a patent professional should run a proper search.

## What already exists

Graphs of logins for finding lateral movement are an established field. Bowman and co-authors (RAID 2020) build an authentication graph, learn node embeddings and flag unlikely logins with a link predictor, tested on the LANL data; the same work is the subject of US patent application US20210243212A1 and granted patent US 11,856,013. A separate granted patent, US 11,770,387, covers graph-based detection of lateral movement. Los Alamos holds patents on using new edges in a network graph as an anomaly signal (US 9,038,180 and US 10,015,183), and Metelli and Heard (Annals of Applied Statistics, 2019) publish a statistical model of new edges. Result 18 in this repository shows that a plain count of new routes is already a strong detector on LANL, which fits that literature.

Following an attacker from a known bad machine is also established. Latte (Microsoft, MILCOM 2018) models computers and accounts as nodes and has a forensic mode that starts from an infected computer or account and finds other compromised computers. Hopper (USENIX Security 2021) builds login paths, infers the user who caused each login and reports under nine alerts a day on 780 million logins. A 2019 paper models the spread of credential exposure over an authentication network with contagion models. The contact rule in `MnePhysarum2` (accounts seen on a held computer mark other computers that use them) is in this family.

Learning from an analyst's verdicts is established too. Active Anomaly Discovery (Das and co-authors, ICDM 2016) and its tree-based successors show a detector presenting its top item to an analyst and updating on the label. Those methods adjust the scoring model from the label.

Recent work on the same two datasets: LARES uses a two-stage design, suspicious hosts first and then edges, on LANL and OpTC. A 2025 paper on a graph foundation model for lateral movement (arXiv 2504.13527) relabels OpTC by hand (626 lateral movement edges against 21,731 under a looser rule), reports that the LANL red team repeated the same moves, and argues that earlier preprocessing made LANL easier than it is. Any OpTC result here should say which labels it uses.

Slime mold (Physarum) models are a known optimisation method for shortest paths and network design. No use of Physarum conductance as a learned picture of normal logins turned up in this search, but the search was shallow.

## What might be new, stated carefully

None of these is established as new. Each is a candidate that the search above did not find.

1. The gate as a defence against a slow intruder: episodes that are surprising and unreviewed are kept out of the model of normal, so repeated intrusion cannot become normal. Related ideas exist under the names poisoning-resistant baselines and concept drift with contamination; these need a targeted search.
2. Verdicts stored as episodes and weighed over a memory period, with different thresholds for acting and for learning: one hold pins, but the network learns only when clears lead by two. Active anomaly discovery updates on every label.
3. Contact weighted by how exclusive an account is that day, and a list read in turn between contacts and unexplained surprises so that one wrong hold cannot flood the reviewer.
4. The combination: episodic memory nodes (Brian Curry's Memory Node Encapsulation), Physarum conductance as the long-term memory, and reviewer verdicts as a third kind of memory.

## What this means for positioning

The honest claim available today is an engineering one: a detector built around a reviewer, robust to the reviewer's mistakes, tested against simple rivals with its failures published. The claim to avoid is "a new way to detect lateral movement with graphs", because that field is crowded and patented. Evidence so far is one real dataset on which the design ties a watch list (Result 20), and a simulation.

## Sources

- Bowman et al., Detecting Lateral Movement in Enterprise Computer Networks with Unsupervised Graph AI, RAID 2020: https://www.usenix.org/system/files/raid20-bowman.pdf
- US20210243212A1: https://patents.google.com/patent/US20210243212A1/en
- Ho et al., Hopper: Modeling and Detecting Lateral Movement, USENIX Security 2021: https://www.usenix.org/conference/usenixsecurity21/presentation/ho
- Liu et al., Latte: Large-Scale Lateral Movement Detection, MILCOM 2018: https://www.microsoft.com/en-us/research/?p=574425
- The epidemiology of lateral movement: exposures and countermeasures with network contagion models: https://arxiv.org/abs/1903.07741
- Das et al., Incorporating Expert Feedback into Active Anomaly Discovery, ICDM 2016: https://web.engr.oregonstate.edu/~afern/papers/icdm16-das.pdf
- LARES: Host-centered Lateral Movement Detection via Inductive Graph Reasoning: https://ora.ox.ac.uk/objects/uuid:07b7d2a5-91f8-4c37-a90c-4ca615b428a7/files/ss7526g13z
- Designing a Reliable Lateral Movement Detector Using a Graph Foundation Model: https://arxiv.org/abs/2504.13527
- OpTC data release: https://github.com/FiveDirections/OpTC-data
