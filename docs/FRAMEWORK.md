# The Curry Economic System: returning value to people as AI takes over work

Draft 1, 24 December 2026, version 0.65.1. Curry Economics is the field and the project; the Curry Economic System is the design set out here. Theoretical work, published for review. Every number comes from the code and results in this repository; design choices that no result settles are marked as choices.

## The system in one page

The Curry Economic System keeps capitalism and adds one thing it lacks: a rule that ties what owners gain to what people get back, and that tightens by formula as AI moves income from wages to owners.

Today US sectors claim $27.83 trillion a year and return $17.74 trillion to people, a Curry ratio of 0.637, or $53,456 per person. On a narrower measure that can be tracked over time (state accounts, without owners' gains), the share returned has already fallen, from 0.707 around 1999 to 0.683 around 2023. Wages are the main channel by which value reaches people. If AI takes over a quarter of ordinary pay and nothing else changes, the ratio falls to 0.596.

The system has five parts. A measure (the Curry ratio). A uniform public stake in owner income, set each year at the level that holds the ratio steady. Distributed holding of that stake in personal accounts, with no central pool. Two payments from it: income for people whose work is displaced, and an equal dividend for everyone. And protection of plentiful supply of the essentials people cannot live without.

In the central scenario, a stake of 18.8% of owner income covers both payments and leaves every group better off than today by about $4,000 a year.

## What stays

Private ownership, market prices, competition, profit and the freedom to start, run and sell a business all stay. So do existing taxes and programs at the start (a choice, see below). Nothing is nationalized and no sector is banned or capped. The stake is a share of owner income, and it applies to every actor by the same rule.

## Principles

1. People come first. Organizations, systems and AI exist to serve them.
2. People require food, water, shelter, energy and the means to move. Harm from producing these is weighed against the need they meet.
3. One rule for every actor. The same measure, sources and thresholds apply to all; nothing is rated low or spared by label.
4. Measured before judged. No claim about a sector without a number and its source.
5. The bar comes before the data. Tests and thresholds are written down before results are seen, and failures are published.

## Part 1: the measure

The Curry ratio is value returned to people divided by value claimed from them. Claim is pay, taxes, owner income and owners' gains in market value. Return is the income that reaches ordinary households plus the degree to which output meets real needs without only moving value around or harming outsiders. The method, inputs and robustness tests are in the README.

The ratio's role in the system is narrow on purpose. It sets one economy-wide target. Sector ratios are a public scoreboard and nothing is charged by them. Two results support this. Half of each sector's ratio still rests on judged scores, which is too weak a base for charging one sector more than another. And when the model tested a levy aimed at low-ratio sectors, a dollar returned $0.39 wherever it was raised, so aiming it gained nothing. (This is the assumption taken for draft 1; the alternative is a stake that scales by sector.)

## Part 2: the stake

A uniform share of owner income (profits after depreciation, plus gains in market value) is owed to the public. The rate is set once a year by formula: the lowest rate that keeps the economy-wide ratio from falling below its level in the base year.

The rate starts near zero and rises only as AI moves pay to owners. In the model:

| Ordinary pay taken over by AI | Ratio with no stake, before prices and jobs respond | Stake that funds both payments, central case |
|---|---|---|
| 10% | 0.621 | 8.3% |
| 25% | 0.596 | 18.8% |
| 50% | 0.555 | 32.7% |

On a 20-year path to 50%, the rate passes roughly 10%, 20%, 28% and 35% at years 5, 10, 15 and 20. If AI does not displace pay, the formula returns a rate of zero and the system changes nothing.

## Part 3: distributed holding

The stake is collected by one rule and held by no one centrally. Each person has a personal account. Each year's stake is credited to all accounts equally. An account cannot be sold, pledged, seized for debt or inherited as a lump; it pays its holder for life.

Accounts sit with many competing custodians (banks, credit unions, state funds, new entrants) under one open standard, and a person can move theirs at will. Every account holds the same broad claim on the whole economy, so the choice of custodian changes service, not return. The ledger of credits is public and auditable, and the Curry Swarm engine in this repository is the kind of tool that audits such flows for leakage.

The reason for this design is capture. A single national fund is one pool, one board and one vote away from being raided or steered. A distributed system has no pool to raid and no board to lobby: the rate is a formula, the credit is automatic, and the assets are already in people's names. The cost is coordination: an open standard, custodian licensing and a clearing ledger have to exist first. This part is a design choice by the author. It has not been modeled, and it does not change any number above; it changes who can interfere with them.

## Part 4: two payments

A dividend alone does not work. In the central scenario 32.2 million people lose their work, and the one who finds nothing loses about $81,000 a year, while an equal dividend from a stake that holds the ratio pays $7,600. No dividend-only stake of any size makes that person whole.

So the stake funds two things in order. First, transition income: a share of previous pay for people whose work was displaced, while they retrain, move to other work, or reach retirement. Second, the equal dividend to every person. At 25% displacement, transition income takes a stake of 13.1% ($1,602 billion) and the dividend 5.7%, and every group, displaced or not, ends ahead of today by $3,996.

Whether a dividend weakens the will to work is an empirical question with one good data point: Alaska's dividend, about $1,500 a person a year, showed no detectable effect on employment and a small rise in part-time work. That payment is far smaller than transition income, so the rules for how long support lasts remain open.

## Part 5: abundant essentials

Income is only worth what it buys. The framework therefore treats plentiful, reliable supply of food, water, housing, energy and transport as a goal in its own right. It does not provide these directly. It holds that rules which make essentials scarcer or less reliable are a claim on people like any other, and must be measured by the same ratio: what they cost people against what they return. (This is the assumption taken for draft 1; the alternatives are income alone, or a directly provided basket.)

## How it starts

Nothing here needs a national act to begin. The measure is public now. A state can open personal accounts and fund them from a state-level stake, as Alaska funds its dividend from oil. Custodians can adopt the account standard before any stake exists. The formula can be published yearly and run at a rate of zero until displacement shows up in the data.

Existing taxes and programs stay in place at the start (the assumption taken for draft 1). The dividend sits on top of them. Whether it later replaces income-tested programs, or whether taxes on wages fall as the stake rises, is left open.

## What is established and what is not

Established by the repository's own results: the accounting of claim and income return from public tables; the four sectors that stay lowest under every redraw of assumptions; the arithmetic of each scenario.

Not established: that the ratio tracks how people actually fare. Three pre-registered tests against outcomes across states and over time did not support it. The scenario parameters (how fast AI displaces pay, how prices and jobs respond) are assumptions, not estimates. Use return rests on judged scores. Distributed holding and the essentials principle are design, not findings.

## Open questions

- The legal form of the stake: a payment in cash, or newly issued shares credited to accounts.
- How long transition income lasts and what it asks in return.
- How owners' gains are counted when they are unrealized.
- How firms that earn worldwide owe a stake to one country's people.
- What happens to the accounts of people who leave or arrive.
- Whether the essentials principle needs its own measure.

Prior work this builds on is in `PRIOR_WORK_AND_NAMES.md`.
