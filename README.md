<p align="center">
  <img src="assets/curry-economics-banner.png" alt="The US economy drawn as 71 sectors orbiting people at the centre: the closer and more golden a sector, the more of its claim it returns" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.65.1-blue.svg" alt="Version 0.65.1">
  <img src="https://img.shields.io/badge/python-3.10+-green.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-Apache%202.0%20%7C%20CC%20BY%204.0-lightgrey.svg" alt="Apache 2.0 for code, CC BY 4.0 for writing and results">
</p>

# Curry Economics: a map of the US economy by how much value each sector returns to people

**Curry Economics: human-first economics. Extending and adapting capitalism for an AI-augmented, post-human-labor world, built for human abundance.** Organizations, systems and AI serve people. Human abundance, plenty of what people need (material goods, time, health, security, capability), is the goal; human return is the principle; the Curry ratio is its measure (value returned to people over value claimed from them); value returned per person is the headline number; Curry Swarm is the engine that maps the economy and searches it.

Version 0.65.1. By Brian James Curry, Vector1 Research, Kansas City. Public US government data plus stated assumptions for the economy; simulation and public research datasets for the engine. No license chosen yet.

## First principles

1. **People come first.** Organizations, systems and AI are judged by what they return to people.
2. **People require food, water, shelter, energy and the means to move.** This is a fact, not a preference. Producing these has environmental costs, and some of that cost is an accepted price of people living and thriving. The framework therefore weighs harm against need (Result 53), and the target for harm is what lies above an acceptable, best-practice level, not total impact.
3. **One rule for every actor.** A company, a bank, a government agency, a nonprofit, a movement or an AI lab is rated by the same measure: what it claims from people and what comes back. Nothing is rated low, or spared, by label. An actor that makes food, energy or shelter cost people more hours of their lives, without a matching return, is extractive by this measure whatever its stated aim; one that lowers that cost is not.

## What this is, in one page

Every sector of the US economy claims value from people each year: the pay it hands out, the taxes it passes on, the income and market gains that go to its owners. Some of that comes back to ordinary households, as pay below the top tenth, as taxes, as reinvestment, and as output that meets a real need. The Curry ratio is the share that comes back. It is built from 71 sectors of the 2023 national accounts (and 398 finer industries for 2017), and it is not in any dataset: it is derived from measured inputs plus judged ones, and every judged one is a dial.

The numbers at the default settings, 2023:

| | |
|---|---|
| Claimed by all sectors | $27.83tn |
| Returned to people | $17.74tn |
| Not returned | $10.09tn |
| Economy-wide Curry ratio | 0.637 |
| Value returned per person | $53,456 |

Four sectors stay among the ten lowest in at least 90 percent of 2,000 redraws of every assumption: securities and investments (0.30), banking and credit (0.31), leasing and licensing of intangibles (0.34), and other real estate (0.38). Funds and trusts (0.36, 84 percent), legal services, refining, internet and data services, computers and electronics, and publishing and software are low at the defaults but fall short of that bar. From 1998 to 2000 to 2022 to 2024 the share returned fell in all 50 states and DC, from 0.707 to 0.683 nationally, on a version that holds sector figures fixed and leaves out owners' gain.

## What the tests showed, including the ones that failed

The claim that matters most was tested three times, with the bar written down before the data was opened each time, and it failed three times.

| Test | Bar set in advance | Result |
|---|---|---|
| Does a higher state Curry ratio go with better outcomes (life expectancy, poverty, real income, rent burden)? Result 43 | rank correlation of +0.30 or more, p below 0.05 | -0.248 (p = 0.080): against |
| Same, with each state's own figures and the framework's own measures (hours for needs, free life)? Result 44 | same | -0.276 (p = 0.050): against |
| Over 25 years, does a change in the ratio go with falling poverty once output growth is held constant? Result 45 | partial rank correlation of +0.30 or more | 0.029 (p = 0.84): nothing |

So, plainly:

- **Supported:** a descriptive account of who claims what and how much comes back, by sector, by supply chain and over time, with the assumptions exposed and a robustness test on every finding.
- **Not supported:** that the Curry ratio, or value returned per person, predicts or explains how well people live beyond what output per person already tells you. Do not cite this work for that.
- **Inside the model only:** a levy on owner income paid out as an equal dividend returns about $0.39 per dollar wherever it is raised, and tops out at a ratio of 0.708. The rest of the gap sits in what output does for people, which is the judged part of the metric (Result 49).

## How the ratio is built

- **Claim** = pay + taxes on production + owner income (surplus less depreciation) + owners' gain in market value (gains only).
- **Income return** = the share of that claim reaching ordinary households: pay up to the national 90th-percentile wage, taxes, net reinvestment, and the part of owner income and market gains held by the bottom 90 percent.
- **Use return** = need met, times an outcome factor where evidence exists (health care, education, housing), times one minus the zero-sum share, times one minus harm counted. Harm is weighed against how essential the output is: some impact is an accepted cost of feeding, heating and moving people, so it cancels little of an essential output and nearly all of a non-essential one (Result 53). Need, zero-sum and harm are judged by hand for each sector and listed with reasons in `results/judgments_sectors.json`.
- **Curry ratio** = half income return, half use return. **Value returned per person** = claim times ratio, divided by population.

Measured: national accounts (BEA), fixed assets (BEA), wages by occupation and industry (BLS), household wealth shares (Federal Reserve), market values by industry (Damodaran, NYU Stern). Judged: need, zero-sum share (replaced by published evidence for the four finance sectors, Results 50 and 51), harm (replaced by published air-pollution damages for eight sectors, Result 52), the equal weight on income and use, the 6 percent normal return on capital. The measured inputs for the 71 sectors are rebuilt from the raw tables by one script and match the file in use to $0.1bn (Result 48).

## Known weaknesses

- Use return carries half the weight and rests on hand judgments by one person. No outside review yet.
- Owners' gain covers five boom years (2020 to 2025) and listed firms that earn worldwide, set against domestic claims.
- Year-end bonuses and stock pay are missing from the wage data, so top pay is understated.
- Air-pollution damages now enter as harm for eight sectors, from one 2014 study; water pollution, unpaid use of public data and other unpriced takings are still out. Climate damages are left out on purpose: the dollar damage per ton is a long-run projection that moves several-fold with the discount rate and the choice of whose damages count, so it does not meet the bar of measured, present-day, domestic harm.
- Two frontier AI labs are now rated (Result 54), one from its own filing and one from press reports; their use return is borrowed from the parent sector, and their ratios are dominated by one year's rise in market value.
- The names (Curry Economics, Curry ratio, human return) turned up no prior use in a web and scholarly-index search on 24 December 2026; trademark registers were not searched. The method's parts all have precedents, set out in `docs/PRIOR_WORK_AND_NAMES.md`: social against private returns by occupation (Lockwood, Nathanson and Weyl 2017), rents and the cost of finance (Philippon 2015), accounts beyond GDP, distributional national accounts, and public AI wealth funds. The combination was not found; most of those papers were read as abstracts only.
- The author of the code and the tests is the same person, working with an AI assistant; nothing here has been replicated by anyone else.

## Reproduce the economy results

```
pip install -e ".[dev]"
python -m pytest -q                                   # 51 tests
python experiments/curry_ratio.py                     # ratios and robustness, both levels
python experiments/build_inputs.py BEA_FOLDER         # sector inputs from the raw tables
python experiments/optimize.py BEA_FOLDER 331800000   # embodied return and the two levers
python experiments/state_test.py STATE_FOLDER         # Result 43; state_test2.py and value_returned.py for 44 and 45
```

Raw tables are public and are not in this repository; `BRIEF.md` lists each file and where it came from, and holds every rule in the order it was written, including the departures. The interactive 3D map is a separate private page.

## Where to read

- **The Curry Economic System:** [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md) states the proposed system end to end: the measure, a uniform public stake set by formula, distributed holding in personal accounts, transition income and a dividend, and abundant essentials. Start here.
- **On the web:** the system at [vector1.ai/curry-economics](https://vector1.ai/curry-economics) and the live map at [vector1.ai/demos/curry-economics](https://vector1.ai/demos/curry-economics/).
- **Prior work and names:** [`docs/PRIOR_WORK_AND_NAMES.md`](docs/PRIOR_WORK_AND_NAMES.md).
- **Part 1, the economy:** Results 25 to 49, in the order they were found. Earlier results in that run (25 to 33) use measures that were later replaced; they are kept because the path matters.
- **Part 2, the engine:** Curry Swarm, the detectors, amoebas and slime-mold memory, Results 1 to 24, on simulated payments and real security and cartel data.

# Part 1: the economy

## Result 25: a first map of the whole US economy as a flow graph, at industry level

The first real layer for the project's stated purpose (`experiments/economy_layer.py`). The 2017 detailed use table of the Bureau of Economic Analysis gives 398 industries, what each buys from the others, and what each pays to workers, pays in production taxes and keeps as gross operating surplus. Total output is $34.4 trillion and surplus is 22.9% of it. The table was read from the Environmental Protection Agency's public `USEPA/useeior` repository and is kept outside this repository.

Two readings were computed for the 234 industries with output of $20 billion or more, as planned before the run. Kept is surplus as a share of output (median 17.5%). Reliance is the output lost in other industries if the industry is removed, per dollar of its own output (median 0.80), by the standard hypothetical-extraction calculation.

| Industry | Output, $bn | Surplus, $bn | Kept | Paid to workers | Reliance |
|---|---|---|---|---|---|
| Tenant-occupied housing | 460 | 372 | 80.8% | 0.7% | 0.10 |
| Owner-occupied housing | 1,553 | 1,164 | 75.0% | 0.0% | 0.25 |
| Pipeline transportation | 50 | 32 | 64.0% | 15.3% | 0.26 |
| Lessors of nonfinancial intangible assets | 158 | 96 | 60.8% | 1.8% | 0.58 |
| Tobacco manufacturing | 61 | 30 | 48.9% | 2.7% | 0.49 |
| Pharmaceutical preparation manufacturing | 153 | 74 | 48.1% | 5.6% | 0.74 |
| Wireless telecommunications carriers | 252 | 116 | 46.0% | 3.3% | 0.76 |
| Monetary authorities and depository credit intermediation | 653 | 261 | 39.9% | 24.9% | 0.48 |
| Software publishers | 252 | 101 | 39.9% | 18.8% | 0.43 |
| Insurance agencies, brokerages and related | 360 | 76 | 21.2% | 32.8% | 0.14 |
| Elementary and secondary schools | 46 | 1 | 1.8% | 72.4% | 0.47 |
| Animal slaughtering and processing | 149 | 8 | 5.6% | 10.1% | 1.54 |

This is a map of where money stays, and it is not a list of rent seekers. Four reasons, three of them written down before the run:

- Capital. Surplus includes the cost of the capital an industry uses. Housing, pipelines, power and telecommunications own a great deal of it, and this table has no capital stock to set the surplus against. Until that is added, capital-heavy industries will top any list of share kept.
- Accounting. Owner-occupied housing is not a business: it is the rent homeowners are counted as paying themselves, which is why it has no workers and keeps 75%.
- Market power or legal protection. Some of the high shares may be exactly that (patents, licences, spectrum, brands). The table cannot separate it from the first two.
- Reliance, as computed here, counts only what other industries lose. An industry that sells mainly to households scores low on it by construction, however much those households value it. That flatters suppliers of parts and penalizes anything consumer-facing, so surplus per unit of reliance should not be read as value given back.

Nothing here is a new method: this is input-output accounting. What it adds to the project is the top level of the map, real and complete, on which the finer levels can be hung. Bypass and captivity, the readings that did the work in Result 24, cannot be computed at this level because the table shows no alternatives; they need firm-level flows.

## Result 26: twelve of 71 industries kept more than 1.5 times the median share in every year from 2017 to 2023

Result 25 was one year. This adds persistence and a second reading of reliance (`experiments/economy_trend.py`), on the Bureau of Economic Analysis summary tables for 2017 to 2023 (71 industries). Output grew from $34.3 trillion to $48.1 trillion and surplus stayed between 22.8% and 24.5% of it. The median industry kept 18.7% of its output as surplus.

| Industry | Output 2023, $bn | Share kept, median 2017 to 2023 | Lowest and highest year | Paid to workers, 2023 | Reliance, open | Reliance, with households |
|---|---|---|---|---|---|---|
| Housing | 2,897 | 76.5% | 76.1% to 78.9% | 0.2% | 0.17 | 0.24 |
| Pipeline transportation | 75 | 48.1% | 45.4% to 64.2% | 14.0% | 0.52 | 1.02 |
| Rental, leasing and lessors of intangible assets | 678 | 44.2% | 40.7% to 47.1% | 8.5% | 0.73 | 1.25 |
| Publishing, including software | 550 | 39.3% | 35.4% to 41.0% | 25.4% | 0.40 | 1.05 |
| Federal Reserve banks, credit intermediation | 1,367 | 38.7% | 34.9% to 41.1% | 25.2% | 0.44 | 1.07 |
| Utilities | 623 | 37.9% | 33.6% to 42.4% | 15.0% | 0.43 | 0.85 |
| Chemical products | 931 | 37.3% | 30.4% to 40.6% | 7.9% | 0.45 | 0.76 |
| Broadcasting and telecommunications | 899 | 36.8% | 34.4% to 39.6% | 11.8% | 0.66 | 1.17 |
| Data processing, internet publishing, other information | 801 | 36.1% | 30.0% to 39.6% | 19.5% | 0.61 | 1.27 |
| Legal services | 447 | 35.3% | 33.4% to 36.4% | 39.3% | 0.33 | 1.14 |
| Other real estate | 1,972 | 31.9% | 31.4% to 34.1% | 6.9% | 0.77 | 1.26 |
| Insurance carriers and related | 1,368 | 23.2% | 22.5% to 26.5% | 26.3% | 0.20 | 0.73 |

Persistence. Twelve industries kept more than 1.5 times the median share in each of the seven years. The share kept is stable for most of them (housing moves within three points), which is what a structural feature looks like and what one good year does not. The largest rises from 2017 to 2023 were in support activities for mining (26.0% to 39.3%), mining other than oil and gas (23.3% to 33.8%), chemical products (30.4% to 39.9%) and petroleum and coal products (15.8% to 24.8%). The largest falls were in pipelines (64.2% to 49.9%) and computer systems design (9.1% to 5.2%).

Reliance with households. The second reading lets wages flow to households and households respend them, so an industry gets credit for the money it sends back into circulation through its workers. The two readings agree moderately (rank agreement 0.71). Legal services moves most: low on the open reading (0.33) because it sells little to other industries' production chains, average with households (1.14) because 39% of its output is wages. Housing and insurance stay lowest on both.

The caveats of Result 25 stand, and the first one matters most: surplus has not been set against capital. Housing, pipelines, utilities, real estate and telecommunications own very large capital stocks, and a fair reading subtracts a normal return on that capital before calling anything excess. That needs the fixed-assets tables, which are the next step. Until then this is a map of where money stays, and it accuses no one.

## Result 27: set against the capital they own, pipelines, utilities, oil and rail stop standing out, and software, internet services, banking and lessors of intangibles do not

Results 25 and 26 ranked industries by the share of output kept as surplus and warned that the ranking was mostly capital intensity. This adds the Bureau of Economic Analysis table of private nonresidential capital by industry (equipment, structures and intellectual property at current cost) and divides each industry's surplus by the capital it owns, for 2017 to 2023 (`experiments/economy_capital.py`). Sixty-five industries are covered, holding $34.3 trillion of capital and earning $8.8 trillion of surplus in 2023, an overall gross return of 25.5%; the median industry earns 22.7%. Housing and government are left out because their capital is not in this table.

| Industry | Share of output kept, 2023 | Capital per dollar of output | Gross return on capital, median 2017 to 2023 | Surplus 2023, $bn |
|---|---|---|---|---|
| Utilities | 42.4% | 5.34 | 6.8% | 264 |
| Oil and gas extraction | 36.8% | 5.10 | 6.9% | 165 |
| Rail transportation | 33.9% | 5.52 | 5.3% | 31 |
| Pipeline transportation | 49.9% | 5.19 | 9.4% | 37 |
| Broadcasting and telecommunications | 36.2% | 1.82 | 20.9% | 326 |
| Chemical products | 39.9% | 1.57 | 24.3% | 371 |
| Rental, leasing and lessors of intangible assets | 41.2% | 1.32 | 35.4% | 280 |
| Federal Reserve banks and credit intermediation | 39.7% | 0.92 | 41.9% | 542 |
| Data processing, internet publishing, other information | 39.6% | 0.78 | 42.4% | 317 |
| Publishing, including software | 39.9% | 0.88 | 45.1% | 219 |
| Wholesale trade | 22.6% | 0.31 | 65.3% | 627 |
| Insurance carriers and related | 22.5% | 0.28 | 82.8% | 307 |
| Construction | 20.6% | 0.19 | 107.7% | 508 |
| Legal services | 36.4% | 0.13 | 261.1% | 163 |

What changed. Four of the industries that kept the most are simply the ones that own the most: utilities, oil and gas, rail and pipelines hold more than five dollars of capital for each dollar of output and earn 5% to 9% on it, well below the median. The warning in Results 25 and 26 was right about them. Four others kept a large share and also earn about twice the median on their recorded capital: publishing with software, data processing and internet publishing, banking and credit, and rental and leasing with lessors of intangibles.

What the high returns do not yet mean, as written before the run:

- Unrecorded capital. Banks and insurers work with financial capital, which is not in a table of buildings, machines and software. Brands, customer bases and organization are not recorded for anyone. A return on recorded capital overstates the true return wherever such capital is large.
- Owners' pay. Legal services (261%), construction (108%) and much of professional services, medical practice and farming are partnerships and sole proprietors, whose own earnings are counted as surplus. Those figures are mostly labour income and say nothing about rent.
- Wear. This is a gross return. Software and equipment wear out fast and must earn more before anything is left over. The depreciation table is a separate file; with it the script computes surplus above depreciation and a normal return at 4%, 6% and 8%, as the plan in `BRIEF.md` set out.
- What is left after those three is the candidate for market power or legal protection, and at industry level the accounts cannot split it further.

This is still standard national accounting. Its use here is as the top level of the map: it says that the next level down should open publishing and software, internet services, banking and credit, and lessors of intangibles before pipelines or utilities.

## Result 28: after paying for wear and a normal return on recorded capital, nine industries stay at the top at every rate tried, and utilities, pipelines, oil and rail go negative

Result 27 divided surplus by capital. This finishes the step set out in `BRIEF.md` before the capital files were opened: excess surplus is gross operating surplus minus the wearing out of capital (the Bureau of Economic Analysis depreciation table, `detailnonres_dep1.xlsx`) minus a normal return on the net stock, at 4%, 6% and 8% a year because the right rate is a judgment (`experiments/economy_capital.py`, 65 industries, 2017 to 2023).

| Industry | Excess as a share of output at 4% / 6% / 8% (median year) | Excess in 2023 at 6%, $bn |
|---|---|---|
| Legal services | 33.3% / 33.1% / 32.8% | 153 |
| Other real estate | 23.4% / 21.4% / 19.3% | 412 |
| Federal Reserve banks and credit intermediation | 22.8% / 21.0% / 19.2% | 298 |
| Rental, leasing and lessors of intangible assets | 22.9% / 20.2% / 17.6% | 161 |
| Insurance carriers and related | 17.7% / 17.1% / 16.5% | 215 |
| Construction | 17.3% / 16.9% / 16.5% | 416 |
| Publishing, including software | 17.5% / 15.9% / 14.2% | 96 |
| Wholesale trade | 15.7% / 15.1% / 14.5% | 467 |
| Chemical products | 15.4% / 12.6% / 9.9% | 128 |
| Data processing, internet publishing, other information | 14.5% / 12.6% / 10.6% | 101 |
| Pipeline transportation | 5.8% / -4.5% / -14.0% | -2 |
| Utilities | -5.5% / -16.6% / -26.9% | -105 |
| Oil and gas extraction | -21.6% / -31.8% / -42.0% | -38 |

Robust to the rate. Nine industries are in the top twelve by excess share of output at all three rates: legal services, other real estate, banking and credit, rental and leasing with lessors of intangibles, insurance, construction, publishing with software, wholesale trade, and motor vehicle and parts dealers. Eighteen industries have negative excess at 6%, among them utilities, pipelines, rail, oil and gas, mining, hospitals and educational services: on these accounts they earn less than a normal return on what they own.

Summed over the 65 industries, excess in 2023 is $4.4 trillion at 4%, $3.7 trillion at 6% and $3.0 trillion at 8%. That total is not a measure of rent. Most of it has ordinary explanations that these files cannot remove:

- Owners' own pay. In legal services, construction, professional services, medical practice, restaurants and much of retail, the earnings of partners and sole proprietors are counted as surplus. This is labour income.
- Capital that is not in the table. Land (most of real estate), inventories (most of what wholesalers, retailers and car dealers own), financial capital (banks and insurers) and unrecorded intangibles such as brands. A normal return on these has not been subtracted.
- Risk. A normal return of 4% to 8% takes no account of how risky an industry is.

What survives those three is the candidate for market power or legal protection. The industries where the known explanations look weakest, and so the first to open at the next level, are publishing with software, data processing and internet publishing, lessors of intangibles, and chemical products (which here includes pharmaceuticals). For banking, insurance, real estate, wholesale and the professions the accounts need the missing capital and the owners' pay taken out before anything can be said.

This remains national accounting with a stated rule, shown under three rates. It ranks industries; it does not identify any organization or person, and it calls no one a rent seeker.

## Result 29: the IRS nonprofit file shows pay, fees and reserves by organization, but not program spending or government money

File: the IRS annual extract of Form 990 returns filed in 2025 (364,125 rows; 338,260 organizations after keeping each one's latest return; mostly tax year 2024). Script: `experiments/nonprofit_pack.py`. Results: `results/nonprofit_pack_v0.31.json`. The data stays outside the repository.

The sector in this file: $4,082bn revenue, $3,811bn spending, $5,402bn net assets. $2,879bn of revenue is fees for services and $865bn is gifts and grants. The 100 largest spenders account for 21.5% of all spending and two thirds of them are hospitals or schools.

What the file cannot show. It carries no split of spending into programs, management and fundraising, and no line for government grants received. The two readings planned first in `BRIEF.md` (share not reaching programs, taxpayer dependence) therefore cannot be computed from it. The category the IRS field guide labels "substantial part of its support from government" corresponds to the Schedule A line for support from government or the general public, so it is no taxpayer link either.

What it does show, for the 113,920 organizations spending at least $1m:

- Pay to officers and insiders is small for most: the median is 4.3% of spending at $1m to $10m, 2.0% at $10m to $100m and 0.7% above $100m. 4,227 organizations pay insiders at least 25% of spending ($9.4bn of pay on $22.9bn of spending).
- 1,305 pay an outside management company at least 25% of spending ($5.8bn of fees).
- 1,811 that are neither hospitals nor schools hold at least ten years of spending in net assets while paying out under 5% of spending in grants. Together they hold $428bn.
- 7,239 organizations (6.4%) meet at least one of the three.

These are leads, and each has an innocent reading: a small professional association is mostly its director's salary, a managed charter school pays a management company by design, and an endowed institution holds reserves on purpose. Nothing here measures value returned. No organization is named; the file holds tax numbers only. The thresholds (25%, ten years, 5%) were picked after seeing the distributions, so this is a first look, not a test.

## Result 30: nonprofits living mostly on federal money look cleaner on pay, fees and reserves than the rest, with 113 exceptions

This adds the taxpayer edge that Result 29 lacked. Source: the Federal Audit Clearinghouse `general` table (public domain), which gives each audited organization's tax number and the federal money it spent in the year. Only organizations spending $750,000 or more in federal awards file. Joined to the Form 990 extract by tax number. Script: `experiments/nonprofit_federal.py`. Results: `results/nonprofit_federal_v0.32.json`.

Two departures from the plan in `BRIEF.md`, both caused by the file. The file named for audit year 2024 holds 36,441 audits with fiscal years ending in 2023 ($1,526bn) and only 10,864 ending in 2024 ($265bn), so the planned 2024-only join matched 4,757 nonprofit filers. The main run therefore uses each organization's latest audit from either year, which can sit one year off the tax return: 42,171 audited organizations, 19,872 matched to a Form 990 filer, $247.6bn of federal money. The 2024-only run is in the results file and points the same way.

Among organizations spending at least $1m, with the Result 29 thresholds unchanged:

| Group | Organizations | Spending | Federal money | Meet any of the three patterns |
|---|---|---|---|---|
| Federal money is 50% to 100% of spending | 4,067 | $95.7bn | $69.1bn | 113 (2.8%) |
| Federal money is 10% to 50% | 7,596 | $403.2bn | $92.5bn | 185 (2.4%) |
| Federal money under 10% | 2,425 | $646.3bn | $20.6bn | 31 (1.3%) |
| No single audit on file | 98,062 | $2,577.8bn | none recorded | 6,821 (7.0%) |

The 113 in the top group received $0.89bn of federal money: 78 pay insiders at least 25% of spending, 22 pay a management company at least 25%, and 13 hold ten years of reserves. Size does not explain the gap between audited and unaudited: at $1m to $10m of spending, 1.9% of audited organizations pay insiders 25% or more against 4.8% of the rest.

Separately, auditors reported a material weakness in financial controls at 9.7% of the top group and 9.3% of the middle group.

Limits. 1,770 matched organizations show federal money above 100% of spending ($53.4bn), which means the audit and the tax return cover different entities or years (parents and subsidiaries, state and local bodies sharing a tax number); they are set aside, not explained. Federal money under $750,000, and all state and local money, is invisible here. And none of these readings measures what the money bought. The finding is narrow: on these three measures, the federally funded and audited nonprofits are not where the outliers concentrate.

## Result 31: a 1 to 10 rating that sets what a sector keeps against how much depends on it, and the eight sectors it leaves standing

The rule was written in `BRIEF.md` before the two measures were combined. Take score (1 to 10) from excess surplus as a share of output (Result 28, 6% rate): 5 means the sector keeps what its capital costs. Dependence from Result 26: output lost elsewhere per dollar of the sector's own output if it were removed, with households counted. The combined rating moves the take score up by as much as 1.5 points for the least depended-on sector and down by as much for the most. Results: `results/combined_rating_v0.33.json`. One departure from the plan: the saved results hold dependence for 2023 only, so 2023 is used and not the seven-year median.

Sixteen of 65 rated sectors score 8 or higher. Eight of them carry a measurement gap named in advance (owners' pay, land, inventories or financial capital not counted): legal services, real estate, banking and credit, insurance, construction, wholesale trade, car dealers and other retail, with $2,254bn of excess surplus between them in 2023. The other eight have no such gap on the list: leasing and licensing (10), publishing and software (9), chemicals and pharmaceuticals (9), internet and data services (8), broadcasting and telecommunications (8), aircraft, ships and other vehicles (8), arts and sports (8) and farms (8), with $678bn between them.

Limits. Take and dependence are only weakly related across sectors (rank correlation minus 0.29), so the adjustment moves 36 sectors by a point or more and the weight of 1.5 matters; it is a judgment. Dependence measures circulation, not the worth of what customers get. The gap list missed farms, which are owner-run and sit on land, so their place among the eight is weaker than the rest. The gaps themselves are still open: closing them needs owners' pay, land, inventories and financial capital by industry.

The map built from this is a separate interactive page (3D, one sphere per sector, sub-industries around it, colored and sized by the rating).

## Result 32: counting reinvestment drops internet services and telecom from the candidates, and leaves six

Result 31 treated all excess surplus as kept. This run applies the ledger written in `BRIEF.md` (received minus put back): from the excess, subtract net reinvestment, which is investment in equipment, structures and intellectual property beyond the replacement of worn capital, capped at the excess. Investment by industry is the Bureau of Economic Analysis table `detailnonres_inv1.xlsx`. The score is what is left as a share of sales in the typical year from 2017 to 2023; the 1 to 10 scaling and the dependence adjustment are unchanged. Results: `results/ledger_rating_v0.34.json`.

In 2023 the rated sectors with an excess held $4.27 trillion of it; $0.54 trillion was reinvested and $3.72 trillion was not put back. Twelve of 65 ratings change, eleven of them downward. Internet and data services falls from 8 to 6: it reinvested $93bn of a $101bn excess in 2023, and its typical-year score falls from 12.6% of sales to 0.9%. Broadcasting and telecommunications falls from 8 to 7, chemicals and pharmaceuticals from 9 to 8 (it reinvested $69bn of $128bn). Construction and other retail leave the known-gap list at 7.

Candidates now, rated 8 or higher with no gap named in advance: leasing and licensing (10), publishing and software (9), chemicals and pharmaceuticals (8), aircraft, ships and other vehicles (8), farms (8), arts and sports (8), with $417bn not put back in 2023. High with a known gap: legal services, real estate, banking and credit, insurance (all 10), wholesale trade and car dealers (8), with $1,530bn.

Limits. Reinvestment here counts only recorded capital; spending on acquisitions, share buybacks and financial assets is not investment in this sense and is correctly left out, but training and unrecorded research are also left out. Costs pushed onto the public (pollution) are still not in the score: no emissions-by-industry table is on hand. Value to buyers above price is not measurable. Farms remain a weak candidate (owner-run, land not counted).

## Result 33: frontier AI labs rate low on the money ledger; what they took unpaid is flagged, not scored

Rule written in `BRIEF.md` before any company figure was looked up. Disclosure: the assistant that built this is made by Anthropic, one of the labs rated. Figures are from secondary compilations of filings and press reports found by web search on 23 December 2026, not from the filings themselves; `results/ai_labs_v0.35.json` lists them with sources.

The money rating uses the operating result as a share of revenue, on the sector scale, with no dependence adjustment. OpenAI: $6.7bn revenue and a $12.3bn operating loss in the second quarter of 2026, rating 1. xAI: $0.82bn revenue and a $2.47bn operating loss in the first quarter of 2026, rating 1. Anthropic: $33.2bn revenue and a $1.26bn operating loss in the first nine months of 2026, rating 4. All three spend more than they receive, so on this ledger nothing is left over to keep. A charge for capital would lower the ratings further.

The hypothesis that the labs extract through training on unpaid material is not testable with this ledger, because that taking has no price. It is shown as a flag with the facts found: one settlement of $1.5bn (Anthropic, authors and publishers, approved July 2026, about $3,000 a book), other cases reported as still open, and licensing deals reported in the millions a year. The value returned to users above price is equally unmeasured.

Limits. Three different periods and three different qualities of source; the ratings are not strictly comparable. Secondary sources disagreed on some figures (for example capital raised), and the filing-based number was used where one existed. Primary filings should replace these before anything is published.

## Result 34: a human return metric built on stated assumptions, and what stays at the top when the assumptions move

Brian's correction to everything above: sales and profit measure what a sector receives, so they cannot stand for what it returns. The question is what each sector claims from humans as a whole and how much comes back to them. That value is in no dataset, so the metric is derived from data plus judgments, and every judgment is a dial on the map. The rule and the defaults were written in `BRIEF.md` before computing. Results at the defaults: `results/human_return_v0.36.json`, which also lists the three assumed numbers for each sector with the reason given.

Claim: the pay, taxes and owner income a sector commands (2023). Income return: the share of the claim that reaches ordinary households (pay and taxes in full, net reinvestment, and 10% of other owner income, higher where owners are mostly the people doing the work). Use return: the share of output that meets a real need, less the share that only moves value between people, less harm to outsiders; all three assumed by sector. Human return is the even mix of the two; the rating is 1 for returning everything and 10 for returning nothing.

At the defaults the 71 sectors claim $23.5 trillion and $6.0 trillion of it is not returned. Ratings run from 1 to 7. The ten that return least: leasing and licensing (7; returns $34 of every $100), real estate, banking and credit, refining, funds and trusts (6), legal services, securities and investments, pipelines (5), wholesale trade and other professional services (4). Education, nursing care, social assistance and federal enterprises rate 1.

How far the list depends on the judgments: changing the weight on income from 0.5 to 0.3 keeps 6 of the 10 (insurance, head offices, internet and data services, and publishing and software come in); to 0.7 keeps 8; tripling the share of owner income counted as reaching households keeps 9; switching the zero-sum judgment off keeps 8; doubling it keeps 7. Leasing and licensing, real estate, banking and credit, and funds and trusts are on the list in every one of those runs.

Limits, and they are large. The need, zero-sum and harm numbers are the assistant's provisional judgments for 71 sectors, not measurements. Pay counts in full although part goes to very high earners, which flatters finance: securities and investments has an income return of 100%. Wealth held through share prices is not counted, which flatters large technology companies and the AI labs; the labs are not rated on this metric. Unpaid use of data, research and nature is not counted. No real outcome (years of life, hours saved, people housed) is measured yet.

## Result 35: the same metric on 398 sub-industries separates what the 71 sectors lump together

Rule in `BRIEF.md`, written before computing. Nodes are the detailed industries of the 2017 use table (the latest year published at that detail). Pay, taxes and surplus are from that table; depreciation and reinvestment shares are taken from the parent sector; need, zero-sum and harm are inherited from the parent, with 28 sub-industries set on their own. Results: `results/human_return_detail_v0.37.json`.

The 398 sub-industries claim $16.6 trillion (2017) and $4.1 trillion is not returned at the default settings. Among the 136 that claim at least $20bn, the ten that return least: lessors of nonfinancial intangible assets (rating 9; returns $16 of every $100; $63bn not returned), tobacco (7), other real estate, depository credit, nondepository credit, advertising and public relations, petroleum refineries, machinery rental and leasing, gambling, and automotive rental and leasing (all 6). Schools, colleges, child day care, residential care and the postal service rate 1.

What the finer level adds: licensing of brands, patents and franchises separates from equipment rental and stands alone at the top; tobacco, advertising and gambling surface from inside food, professional services and recreation; pharmaceutical manufacturing no longer drags basic chemicals with it.

Limits. Six of the ten owe their place partly or wholly to the assistant's own override of the use numbers (licensing, tobacco, nondepository credit, advertising, gambling), so this list reflects those judgments as much as the data. The data is from 2017. Parent-sector ratios stand in for depreciation and reinvestment. All limits of Result 34 apply.

## Result 36: measured wealth shares replace the assumed owner-income shares

The share of owner income counted as reaching ordinary households was an assumption (10%, and 40% to 70% for owner-run sectors and housing). The Federal Reserve Distributional Financial Accounts give a measured basis (third quarter of 2026, `results/fed_wealth_shares_v0.38.json`): the bottom 90% of households hold 11.6% of corporate equities and mutual fund shares (the top 1% hold 46.8%), 19.2% of unincorporated business (top 1%: 49.9%), 59.8% of real estate, and 32.4% of all net worth (top 1%: 29.0%). The defaults are now 12% for corporate sectors, 19% for owner-run sectors, 60% for owner-occupied housing; rent paid to landlords stays at an assumed 15%.

Effect: the earlier owner-run shares were too generous. Not returned rises from $5.97tn to $6.20tn at the sector level (6 ratings change; legal services moves from 5 to 6, construction and farms up one) and from $4.08tn to $4.30tn at the finer level (35 ratings change). The top of both lists is otherwise unchanged.

Limit: these are shares of wealth held, used as a stand-in for shares of the income that wealth earns. Pension funds hold shares on behalf of a broader group (the bottom 90% hold 62.5% of defined-benefit and 42.7% of defined-contribution entitlements), so 12% is a floor for corporate sectors; counting pensions would put it nearer a quarter.

## Result 37: pay to the highest earners no longer counts as return to ordinary households

Rule written in `BRIEF.md` before the file was opened: income return counts pay only up to the national 90th-percentile wage per worker. Data: Bureau of Labor Statistics occupational wage survey, May 2025, by industry (`oesm25in4.zip`, 16,925 usable occupation-by-industry rows, 154.5 million workers). For each row the wage distribution is rebuilt from its published percentiles and mean; the pooled national 90th percentile comes out at $127,186 a year (median $52,488). Results: `results/pay_share_v0.39.json`.

Share of pay at or below that level: securities and investments 67%, air transportation 71%, internet and data services 75%, funds and trusts 77%, oil and gas extraction 78%, publishing and software 78%, head offices 80%, legal and other professional services 82%; restaurants, grocery stores and the postal service over 99%; government 94%. Across all sectors $1.28 trillion of $14.21 trillion of pay (9.0%) lies above the level.

Effect at the defaults: not returned rises from $6.20tn to $6.90tn at the sector level (16 ratings change) and from $4.30tn to $4.80tn at the finer level (93 change). Securities and investments moves from 5 to 6, banking and credit to 6, insurance, head offices, internet and data services, publishing and software and broadcasting to 5. Sector top ten: leasing and licensing (7), real estate, banking and credit, securities and investments, legal services, refining, funds and trusts (6), insurance, head offices, internet and data services (5). Finer top ten: licensing of intangibles (8), tobacco (7), other real estate, depository credit, legal services, nondepository credit, other financial investment activities, insurance agencies and brokerages, securities dealing, advertising (6).

Limits. The wage survey leaves out year-end bonuses and stock pay, and its percentiles are capped at $239,200, so the top is understated exactly where it is largest (finance, technology). The survey is for 2025 and its shares are applied to 2023 and 2017 pay. Farms and housing have no wage data and count in full. The professional-services share is one figure for legal, computer design and other professional services. The cut at the 90th percentile is a choice; the map has a dial for how much of the pay above it counts.

## Result 38: need weights from household spending data do not replace the judged ones, and why

The rule in `BRIEF.md` was written before the file was opened: a spending category's necessity is its budget share among the lowest-income households against the highest (Consumer Expenditure Survey 2023), ranked and mapped onto 0.40 to 0.95; sectors that sell to businesses inherit need from their customers through the 2023 flow table; sales to government carry 0.90. Results: `results/need_from_spending_v0.40.json`. Two departures: where the lowest income class had no published share, the next class was used; and a first run matched the wrong line for one category (a coding slip, corrected before these numbers).

What it gives. Food at home, utilities, medical supplies, drugs and fuel come out as the strongest necessities; fees and admissions, lodging, pensions and education as the weakest. The data-based weights agree only loosely with the judged ones (correlation 0.35). With them, 28 of 71 sector ratings change and value not returned moves from $6.90tn to $7.06tn; 7 of the top 10 stay at both levels.

Why it is not adopted as the default. The rule measures what low-income households pay for, which is not the same as what people need. It scores education at 0.49 and social assistance at 0.49 (judged: 0.95) because tuition is a larger budget share for high-income households and public schooling is not bought by households at all; it scores health care at 0.76; it lifts securities dealing to 0.61 and defense to 0.90 through the customers and the government rule. Those are artefacts of the method. The pre-registered rule said the data would replace the judgments; having run it, that would make the map worse, so the judged weights stay as the default and the data-based weights are on a dial for anyone who wants them. This is a departure from the written plan and is recorded as one.

What would be better evidence of need: the composition of spending at subsistence budgets together with publicly provided services, or direct outcome measures (health, housing, schooling) per dollar claimed.

## Result 39: the Curry ratio, reproducible, and which findings survive when every assumption is redrawn

Names (settled with Brian): Curry Economics is the program, the economics of human return; the Curry ratio is its measure, value returned to humans divided by value claimed from them. The metric of Results 34 to 38 is that ratio. It now runs from one script, `experiments/curry_ratio.py`, on two input files saved in `results/` (`curry_inputs_sectors_2023.json`, `curry_inputs_detail_2017.json`), with tests. The script reproduces the earlier totals: 71 sectors claim $23.46tn and $6.90tn is not returned, an economy-wide Curry ratio of 0.706; 398 sub-industries, $16.60tn and $4.79tn, 0.711.

Robustness, by a rule written in `BRIEF.md` before running: all assumptions redrawn together 2,000 times (weights, shares, strictness, and each sector's own need, zero-sum and harm numbers shifted independently). Results: `results/curry_ratio_v0.41.json`.

At the sector level seven results are robust, in the ten lowest in at least 90% of redraws: rental, leasing and licensing (Curry ratio 0.34, range 0.29 to 0.50, 100%), funds and trusts (0.41, 100%), other real estate (0.42, 100%), legal services (0.45, 99%), banking and credit (0.47, 99%), securities and investments (0.41, 94%), and petroleum and coal products (0.45, 91%). Insurance is in the ten lowest in 52% of redraws; publishing and software in 17%; pipelines in 18%.

At the finer level only two are robust: lessors of nonfinancial intangible assets (0.17, range 0.13 to 0.35, 100%) and other real estate (0.43, 97%). Legal services (87%), tobacco (85%) and depository credit (79%) fall just short; advertising, machinery rental, investment activities and consumer credit sit between 55% and 66%; gambling at 34%. With 398 nodes close together, the tenth place is easily contested.

The typical sector's ratio moves by about 0.18 across the redraws, so differences smaller than that between two sectors should not be read as real.

Limits. The redraws vary the assumptions inside ranges the assistant chose; they do not test the structure of the metric, the data, or anything the metric leaves out (share-price wealth, unpaid commons, outcomes). The two input files are built from the source tables by steps recorded in the notes and earlier results, not yet by one script.

## Result 40: first mechanism test. Routing money back lifts the Curry ratio only so far; the rest sits in what the economy does

The first joining of Brian's earlier prescriptions (levies, a public trust, a dividend) to the measured graph. Rule in `BRIEF.md`, written before running. A mechanism is a levy on a sector's owner income after reinvestment, paid out as an equal dividend; the levied amount counts at 0.90 as reaching ordinary households where before it counted at the owner share. Static: no response in prices, investment or output. Sector level, 2023, default settings. Code: `with_levy` in `experiments/curry_ratio.py`. Results: `results/levy_scenarios_v0.42.json`.

Baseline: economy-wide Curry ratio 0.706; sectors claim $23.46tn; owner income after reinvestment is $6.91tn.

- Corpus levy (2% of AI lab revenue on a $131bn base): $2.6bn a year, $7.71 per resident. It lifts internet and data services from 0.608 to 0.611 and leaves the economy-wide ratio unchanged to four decimals. As a payment for what was used it may matter; as a change to the system it is too small to see.
- A levy on the seven robust sectors: at 10% it moves $140bn ($412 per resident) and lifts the economy-wide ratio to 0.708; at 25%, $351bn ($1,031) and 0.712; at 50%, $701bn ($2,062) and 0.717. At 25%, leasing and licensing rises from 0.34 to 0.41, real estate from 0.42 to 0.49, refining from 0.45 to 0.54; securities and investments does not move because its owner income after reinvestment is near zero.
- A uniform levy on every sector: reaching 0.75 takes 45.7% of all owner income, $3.16tn a year, $9,297 per resident; reaching 0.80 takes 97.5%, $6.74tn. A levy of 100% reaches 0.8025 and no further.

That ceiling is the finding. Half of the ratio is use return, and its claim-weighted average is 0.694. No amount of redistribution raises it. Under this metric, moving the system much above 0.80 requires changing what the economy produces (less zero-sum activity, less harm, more of what meets needs), not only who is paid.

Limits. The test is static, and a levy near half of owner income would change investment and prices, which this cannot see. The ceiling depends on the equal weight given to the two halves and on the judged use numbers. The levy base is 2023 sector data, while the AI revenue figure is from late 2026.

## Result 41: outcome evidence for health care and education lowers the economy-wide Curry ratio to 0.69

First outcome measures in the value half. The rule is in `BRIEF.md`; the headline figures were looked up before it was written, so it is not a blind rule. Where the United States spends more per person than comparable countries and the outcome is no better, the need counted as met is scaled by peer spending over United States spending. Health care: comparable countries average $7,860 per person, about half of United States spending, with life expectancy 3.7 years longer (Peterson-KFF Health System Tracker), factor 0.50, applied to outpatient care, hospitals, and nursing and residential care. Education: $13,601 per student across the OECD (2023) against $15,699 in the United States (2022) with mixed test results (OECD Education at a Glance 2026, PISA 2022), factor 0.87. Results: `results/curry_ratio_v0.43.json`.

Effect at the sector level: the economy-wide Curry ratio falls from 0.706 to 0.689 and value not returned rises from $6.90tn to $7.29tn. Outpatient health care moves from 0.81 to 0.59 (rating 3 to 5; not returned $176bn to $386bn), hospitals from 0.89 to 0.67 (2 to 4), nursing and residential care from 0.96 to 0.72 (1 to 3), education from 0.95 to 0.89 (1 to 2). Outpatient care is now in the ten lowest in 27% of redraws, so it is not a robust member of that list.

With the outcome factor also redrawn (0 to 1), six sector results stay robust: rental, leasing and licensing; other real estate; funds and trusts; legal services; banking and credit; securities and investments. Petroleum and coal products falls to 88% of redraws, just under the bar. At the finer level the same two stay robust (lessors of intangible assets, other real estate). The ceiling from Result 40 falls with it: a 100% levy on all owner income now reaches 0.786, because the claim-weighted use return is 0.661.

Limits. Life expectancy depends on diet, violence, road deaths and drugs as well as on health care, so charging the whole gap to health care overstates the sector's share; the factor is on a dial for that reason. Public schools inside state and local government, health insurance, medicines and housing are not yet covered. Results 39 and 40 were computed before this change and their numbers stand as written for that version.

## Result 42: housing outcome. Renters pay 31% of income against 25% in 1980, and real estate moves to a rating of 7

Rule written in `BRIEF.md` before any figure was looked up. Scope is the US, so the benchmark is the US's own past. Measure: median gross rent as a share of renter household income. Census Bureau figures: 17.9% (1950), 19.7% (1960), 21.0% (1970), 25.0% (1980), 26.4% (1990), 25.5% (2000), 31.0% (2023). The income definition changed in 1980, so 1980 is the earliest year on a consistent basis, as the rule required. Factor = 25.0 / 31.0 = 0.81, applied to tenant-occupied housing and other real estate; the housing sector at the 71-sector level gets 0.956 because tenant-occupied housing is 22.8% of its output. Results: `results/curry_ratio_v0.44.json`.

Effect: other real estate falls from 0.42 to 0.38 (rating 6 to 7; value not returned $415bn to $449bn) and stays in the ten lowest in 100% of redraws; tenant-occupied housing falls from 0.63 to 0.54 (rating 4 to 5). The economy-wide Curry ratio moves from 0.689 to 0.686 and value not returned from $7.29tn to $7.36tn. The same six sector results and two finer-level results stay robust. The levy ceiling is now 0.783.

Limits. Homes are larger and better equipped than in 1980, so part of the higher burden buys more housing. Had the rule taken 1970 as the base the factor would be 0.68, and 1950 would give 0.58; the reference year matters and 1980 is the mildest defensible choice. Owner-occupied housing is not adjusted. The 2023 figure is for renters paying cash rent.

With this, the three largest need-meeting parts of the economy (health care, education, housing) have outcome evidence in the value half. The rest of that half still rests on judgment.

## Result 43: the state test counts against the Curry ratio as built (v0.45)

The bar was set before any state data was opened: across the 50 states and DC, support if the rank correlation between a state's Curry ratio and a composite of human outcomes is +0.30 or higher with p below 0.05, and against if it is zero or negative. The result is against. The rank correlation is -0.248 (p = 0.080) with four outcome measures (life expectancy, poverty rate, real income per person, rent share of income) and -0.239 (p = 0.092) with three (no income measure). Holding output per person constant it is 0.024 (p = 0.87), which is nothing. Dropping Delaware and DC makes it more negative, -0.332 (p = 0.020).

What the test could and could not see. Each state's ratio was built from its own pay, taxes and surplus by 63 industries, but with national figures for how each industry returns value. So the state number is an index of industry mix by place of production. It ranges only from 0.596 (Delaware, where bank surplus is booked) to 0.723 (DC), with a standard deviation of 0.021. States with a lot of government, health care and low-paid work score high and are often poor (Mississippi 0.703, New Mexico 0.711). States with finance and high output score low and are often well off. Output per person correlates +0.645 with the outcome composite and -0.410 with the ratio.

What follows. As a tool for ranking sectors inside one economy the ratio is untouched by this test. As a predictor of where people live well, in this form, it failed, and the write-up must say so. A fair second test needs state-specific return figures (pay by level in each state, each state's own outcomes per dollar of health care, housing and schooling) and income counted where people live, and a bar set in advance again. One departure from the rule is recorded in BRIEF.md: the Census median income file did not arrive, so BEA real income per person stood in. Script: `experiments/state_test.py`; numbers: `results/state_test_v0.45.json`.

## Result 44: second state test, with state figures and the framework's own measures, also counts against (v0.46)

The first new measures of human abundance are built: hours for needs (hours of work at the state median wage to buy one year of a fixed basket of shelter, utilities, food at home, health care and transport at state prices, per adult) and free life (life expectancy minus the working years that basket costs over a 45 year working life). The basket is $43,997 a year per household at national prices (2 adults). Hours for needs run from 631 in DC and 729 in North Dakota to 1,001 in California and 1,021 in Florida, with a median state at 844. Kansas is at 818, twentieth best on the combined index.

The state Curry ratio was rebuilt with each state's own share of pay under the cap, its own health outcome factor (0.35 to 0.69) and its own housing outcome factor (0.69 to 1.00). The bar was the same as before and was written down before computing. The rank correlation of the rebuilt ratio with the abundance index is -0.276 (p = 0.050): against. With industry mix only it is -0.115 (p = 0.42); with state pay shares added, -0.275 (p = 0.051). Holding output per person constant, the rebuilt ratio turns positive, 0.243, but that is not significant (p = 0.090). The abundance index itself tracks output per person at +0.55.

Reading. Two tests set in advance have now failed in the same direction. The ratio is a share: how much of what is claimed comes back. Abundance across states follows the level of output much more than the share returned, and the states with the most output have the most pay above the cap and the most finance, which the ratio marks down. So the claim "a higher Curry ratio goes with more human abundance" is not supported across states, with conventional measures or with the framework's own. What survives is narrower: the ratio as a way to rank sectors inside one economy, which these tests do not address. Limits: wages are May 2025 and prices 2023; owner income is counted where it is produced; the ratio and the index share inputs (wages, rent share, life expectancy); health spending came through a secondary table. Scripts: `experiments/state_test2.py`; numbers: `results/state_test2_v0.46.json`.

## Result 45: value returned per person is now the headline, and the test over time does not show it beats output (v0.47)

Value returned per person is the claim per resident times the Curry ratio. In 2023 it is $47,092 per person, out of $68,950 claimed per person (state accounts, current dollars). By state it runs from $30,309 in Mississippi and $32,152 in West Virginia to $60,470 in Massachusetts and $60,685 in New York; DC shows $160,829 because its output is made largely by commuters, so that figure is not a per-resident fact. Kansas is at $42,391, thirty-first.

Over time. From 1998 to 2000 to 2022 to 2024, the national share returned fell from 0.707 to 0.683, and it fell in every one of the 51 areas (changes from -0.061 in Nebraska to -0.001 in Delaware). Real value returned per person still rose, from $28,037 to $38,404 in 2017 dollars, because real output per person rose from $48,931 to $67,897. These ratios hold the 2023 sector figures fixed, so the fall comes from industry mix and from the split between pay and surplus only.

The test, with the bar written down first: does the change in the ratio go with improvement in a state's poverty rate once growth in real output per person is held constant? The partial rank correlation is 0.029 (p = 0.84). By the rule that is "unclear", and in plain terms it is nothing. Growth in value returned per person does go with falling poverty (0.501), but growth in plain output per person does so slightly better (0.562). So value returned per person has not been shown to carry information beyond output. Limits: the outcome is the official poverty rate, a conventional measure, because no state history exists on hand for hours for needs or free life; sector figures are frozen at 2023; single-state poverty rates are noisy even as three-year means. Script: `experiments/value_returned.py`; numbers: `results/value_returned_v0.47.json`.

## Result 46: owners' gain in market value added to the claim (v0.48)

Until now the claim counted owner income (profit) but not the rise in the market value of ownership. That is now added for the 71 sectors. Owners' gain is the real yearly change in the market value of US-listed firms from the end of 2020 to the end of 2025, by industry, mapped to sectors by hand (source: Damodaran, NYU Stern). Total market value went from $39.59tn to $69.77tn; in 2023 dollars the gain is $4.14tn a year. Of it, 11.6 percent is counted as reaching ordinary households, the share of corporate equities the bottom 90 percent hold.

Effect. Claim rises from $23.46tn to $27.63tn, value not returned from $7.36tn to $9.99tn, and the economy-wide Curry ratio falls from 0.686 to 0.638. The largest gains: computers and electronics $1,514bn a year, internet and data services $553bn, publishing and software $514bn, banking and credit $239bn, securities and investments $189bn. Securities and investments is now the lowest sector at 0.31. Internet and data services falls from 0.61 to 0.41, publishing and software from 0.58 to 0.43, computers and electronics from 0.79 to 0.46 (rank 58 to 10 from the bottom). Sectors robustly in the ten lowest (at least 90 percent of 2,000 redraws, which now also redraw the gain dial from 0 to 1): leasing and licensing, other real estate, securities and investments, banking and credit. Legal services (86 percent), refining (81), internet and data services (80), computers and electronics (75), funds and trusts (72) and publishing and software (70) are below that bar.

How far to trust it. Less than the rest. The window is five boom years. Listed firms earn worldwide while the rest of a sector's claim is domestic: computers and electronics shows a gain ten times its domestic claim, which is mostly chip and device makers selling to the world. Change in market value includes new listings and is lowered by buybacks. Unlisted firms are missing. Eleven sectors lost market value and their ratio rises as a result (apparel 0.68 to 0.82, broadcasting and telecom 0.61 to 0.71), which follows from the rule but is arguable. The gain is a dial (`g`, default 1); at 0 every earlier result is reproduced. The 398 sub-industries carry no gain. Scripts: `experiments/owners_gain.py`, `experiments/curry_ratio.py`; numbers: `results/owners_gain_v0.48.json`, `results/curry_ratio_v0.48.json`.

## Result 47: losses in market value do not count (v0.49)

Brian's decision, 23 December 2026: only gains in market value are added to a sector's claim; a sector whose owners lost market value is left where it was. Eleven sectors lost $234bn a year between them and are now unchanged (apparel stays at 0.68, broadcasting and telecom at 0.61). Gains counted are $4.37tn a year. Claim is $27.83tn, value not returned $10.11tn, and the economy-wide Curry ratio 0.637 (0.686 without owners' gain). The lowest sectors and the robust set are the same as in Result 46: leasing and licensing, other real estate, securities and investments, banking and credit stay in the ten lowest in at least 90 percent of redraws. Numbers: `results/owners_gain_v0.49.json`, `results/curry_ratio_v0.49.json`.

## Result 48: one script from the source tables to the sector inputs (v0.50)

`experiments/build_inputs.py` rebuilds the measured inputs for all 71 sectors from the raw public tables: pay, taxes on production and surplus from the 2023 BEA use table; capital, depreciation and investment from the BEA fixed-asset workbooks; owner income as surplus minus depreciation (zero for government, 70 percent of surplus for housing); net reinvestment as investment above depreciation, capped at surplus above depreciation and a 6 percent return on capital. The rebuilt figures match the file the metric has been using to within $0.1bn in every sector and every field (largest gap $0.097bn, from rounding in the earlier hand-built file), and every sector's Curry ratio to within 0.002. Totals: pay $14,210bn, taxes $1,790bn, owner income $7,456bn, net reinvestment $545bn.

Judged inputs now sit in their own file, `results/judgments_sectors.json` (need, zero-sum share, harm, owner-income share, outcome factor, with the reason given for each sector), so the measured and the assumed are separate and the assumed part can be reviewed line by line. Not yet in the one script: the share of pay under the cap is still read from `results/pay_share_v0.39.json` (built from the BLS wage file in Result 37, and the code for that step was not kept); the 398 sub-industry inputs; and the data-based need figures. A test now checks the rebuilt file against the file in use.

## Result 49: optimization inside the model, and what it can and cannot move (v0.51)

Everything here is static, inside the model, with no response from firms or people, and it is about the measure, not about how people fare (Results 43 to 45 did not show that link). Baseline with owners' gain: $27.83tn claimed, $17.72tn returned, ratio 0.637, value returned per person $53,391 (331.8 million people). Both levers are linear in this model, so they are solved exactly with a linear program; a swarm search would add nothing here.

Embodied return. One dollar of final spending on a sector sets off claims along its whole supply chain. The share of those claims that comes back is lowest for securities and investments (0.41), funds and trusts (0.43), publishing and software (0.45), banking and credit (0.46), internet and data services (0.46), computers and electronics (0.46), leasing and licensing (0.46) and legal services (0.47). It is highest for social assistance (0.79), federal enterprises (0.79), state and local government (0.77), grocery stores (0.77), education (0.76) and housing (0.76). This is the most useful output of the step: it rates what spending supports, supply chain included, not just the sector at the counter.

Lever A, a levy on owner income after reinvestment and on owners' gain, paid out as an equal dividend. Each dollar levied adds $0.39 of value returned, and that figure is nearly the same wherever the levy falls (less for owner-run sectors and housing, where more of owner income already reaches ordinary households). So the choice of sector barely matters to the measure; the solver's picks among corporate sectors are ties. Raising $500bn adds $196bn returned, $591 per person, and moves the ratio from 0.637 to 0.644. Raising $1,000bn gives 0.651. A 50 percent levy on all of it ($5.64tn) gives 0.708, which is the ceiling for this lever.

Lever B, moving final spending by up to 10 percent per sector with the total unchanged. The solver adds $194bn returned, $583 per person, but the ratio only goes from 0.637 to 0.639. It gets there mostly by moving spending toward sectors with more domestic claim per dollar (state and local government, construction, wholesale trade, restaurants) and away from housing, outpatient care and hospitals. That is the objective being gamed: it raises the amount claimed ($223bn more) as much as the share returned. It is not a recommendation, and it shows that "maximize value returned" needs a guard before it is used on spending.

What this says. Inside the model, redistribution moves the ratio by a few points at most, and where it is raised hardly matters. The part of the gap it cannot touch is use return: what the output does for people. That is the judged part of the metric, so the largest lever in the model sits on its least measured inputs. Script: `experiments/optimize.py`; numbers: `results/optimize_v0.51.json` (also run without owners' gain: ratio 0.686, $500bn levy gives 0.694, ceiling 0.734).

## Result 50: first judged numbers replaced with evidence, funds and insurance (v0.53)

The rule was written before any figure was looked up: where a standard published measure exists, it replaces the judged zero-sum share; whatever it gives is used. Funds and trusts: investors paid an asset-weighted average fund fee of 0.34% in 2024, against 0.11% for passive funds (Morningstar), and about 90% of active US equity funds trailed their index over 20 years (S&P SPIVA). The share of the fee that buys nothing an index fund does not give is 1 - 0.11/0.34 = 0.68, in place of the judged 0.40. Insurance: property and casualty insurers paid out 71.2% of premiums in losses and claims handling in 2024 (NAIC); health insurers paid out 85% to 91% across four markets (KFF). Taking traditional Medicare's 1.3% administrative share as the low-overhead benchmark, the share of premiums not paid out beyond that benchmark is 0.275 for property and casualty and 0.102 for health, 0.19 on equal weights, in place of the judged 0.20.

Effect. Funds and trusts moves from 0.41 to 0.36 and is in the ten lowest in 86% of redraws (72% before). Insurance moves from 0.568 to 0.572: the judged number was close to the evidence. The economy-wide ratio is unchanged at 0.637. Securities and investments and banking and credit stay judged; no single standard measure was fixed for them in advance. Limits: life insurance is not in the insurance figure; the fund fee measure covers mutual funds and exchange-traded funds, not private funds; the benchmark choice (passive average, not the cheapest index fund) is a judgment and a cheaper benchmark would give a higher share. Sources and figures are stored in `results/judgments_sectors.json` under `evidence`; the old judged values are kept as `z0`.

## Result 51: banking and securities, and a caution on the banking number (v0.54)

Rule written before lookup. Banking and credit: the price of the service is the spread between what banks pay savers and charge borrowers. World Bank data (bank net interest margin, 2017 to 2021 mean) gives 3.25% for the United States against 1.19% for seven peers (Canada 1.70, France 0.49, Germany 0.90, Japan 0.60, United Kingdom 1.85, Australia 1.64, Netherlands 1.18). The share of the US margin above what peers pay for the same service is 1 - 1.19/3.25 = 0.63, in place of the judged 0.25. Securities and investments: the advice and asset-management part (62% of the sector's claim in the 2017 detail table) takes the fund-fee measure of 0.676 from Result 50; brokerage and dealing keeps its judged 0.50; weighted, 0.61 in place of 0.50.

Effect. Banking and credit falls from 0.42 to 0.31 and securities and investments from 0.31 to 0.30; they are now the two lowest sectors. The economy-wide ratio moves from 0.637 to 0.632, value not returned from $10.11tn to $10.23tn, value returned per person from $53,391 to $53,041. The robust set is the same four sectors. In the detail table both banking lines now sit in the ten lowest in at least 97% of redraws.

Caution. The banking number is the weakest piece of evidence used so far, and it moved the most. US banks do more card and consumer lending, which carries wider margins and higher losses, so part of the gap is a different product, not a higher price for the same one. Margins also follow interest rates, and 2017 to 2021 were years of very low rates in Europe and Japan. Measured against only the two closest systems (Canada and the United Kingdom) the share is 0.45. A fairer measure would net out loan losses and compare like products; until then, treat the banking figure as an upper estimate. The redraws vary it by the usual range, and the old judged value is kept as `z0`.

## Result 52: harm from data. Air-pollution damages put farms at the bottom (v0.55)

Until now harm was a judged number in every sector. Rule written before lookup: where a peer-reviewed national study gives air-pollution damages by industry relative to value added, that quotient replaces the judged harm share, capped at 1, and the higher of judged and measured is kept. Source: Tschofen, Azevedo and Muller (PNAS, 2019), damages from fine particulate matter by industry for 2014, mostly early deaths. The paper reports three models; the sector figures here are the mean of the three, and the industry figures (given for the main model only) are scaled down by the same proportion. That choice was made at lookup, before any effect was computed.

| Sector | Judged harm | Damages per dollar of value added |
|---|---|---|
| Farms | 0.05 | 0.82 |
| Waste management | 0.02 | 0.87 |
| Water transportation | 0.05 | 0.56 |
| Truck transportation | 0.05 | 0.40 |
| Utilities | 0.10 | 0.37 |
| Rail transportation | 0.02 | 0.25 |
| Transit and ground passenger | 0.01 | 0.20 |
| Stone, glass, cement | 0.05 | 0.19 |

Effect. Farms fall from 0.63 to 0.28 and become the lowest sector in the economy, in the ten lowest in 97% of redraws. Waste management falls from 0.77 to 0.38, water transportation from 0.65 to 0.47, trucking from 0.74 to 0.60, utilities from 0.70 to 0.57. The economy-wide ratio moves from 0.632 to 0.626, value not returned from $10.23tn to $10.41tn, value returned per person from $53,041 to $52,495. In the 398-industry table, crop farming takes 0.60 and animal production the cap of 1.0 (the study's figure for animal production is above the value the industry adds).

How to read the farm result. It does not say food is not needed; need for farms is still judged at 0.9. It says the health damage from farm emissions, mostly ammonia from livestock and fertilizer forming fine particles, is about four fifths of the value farms add, on this study's numbers. Limits: one study; 2014 emissions (utilities have cleaned up further since); the dollar figure rests on the value put on a statistical life; the main model gives higher figures than the other two (0.98 against 0.77 and 0.70 for agriculture); about 40% of all damages could not be assigned to an industry; air pollution only. The judged values are kept as `h0`, and the harm dial scales all of it.

Not applied in this step. Real estate brokerage: a 2015 comparison puts typical commissions at 5.5% in the US against a mean of 3.3% in seven peers, a share of 0.40, but there is no current published total of commissions to weight it within the sector, two of the peer figures were hard to read, and the source is a discount brokerage, so it is recorded only. Legal services, advertising, leasing and licensing: no standard neutral measure found; they stay judged.

## Result 53: harm is weighed against need. Feeding people is not set against the pollution of doing it (v0.56)

Brian's objection to Result 52, in substance: there are acceptable environmental impacts that let people live, such as growing food and providing fuel for heat and transport; scoring farms at the bottom sets a side effect against people being able to eat. The objection holds against the old formula. Multiplying need by one minus harm treats the alternative to farming as no harm at all, and it compares damages with the market value added by food, when what food is worth to people is far above its price.

New form, fixed before recomputing: harm counted = harm x (1 - need). The benefit of an essential output is taken to exceed its price by 1 / (1 - need), ten times for a need of 0.9, and damages are weighed against that benefit. Output that meets little need still carries nearly its full harm.

| Sector | Need | Damages per dollar of value added | Harm counted | Ratio, old form | Ratio, new form |
|---|---|---|---|---|---|
| Farms | 0.90 | 0.82 | 0.08 | 0.28 | 0.62 |
| Waste management | 0.90 | 0.87 | 0.09 | 0.38 | 0.74 |
| Utilities | 0.95 | 0.37 | 0.02 | 0.57 | 0.74 |
| Truck transportation | 0.80 | 0.40 | 0.08 | 0.60 | 0.73 |
| Water transportation | 0.70 | 0.56 | 0.17 | 0.47 | 0.61 |
| Refining | 0.80 | 0.15 (judged) | 0.03 | 0.44 | 0.49 |

Farms move from last to twenty-sixth from the bottom. The economy-wide ratio is 0.637, value not returned $10.09tn, value returned per person $53,456. The robust set is back to four sectors, all in finance and property, none of them essential producers. The form is a dial (`hn`), set to 1, and the robustness test redraws it from 0 to 1 because it is itself an assumption; at 0 the Result 52 figures return.

Weakness, stated plainly. As need approaches 1, harm counts for almost nothing, so this form goes easy on avoidable pollution in essential sectors: a farm that could cut its emissions cheaply and does not is scored the same as one that cannot. The better measure is harm above a best-practice benchmark for the same output, the approach already used for health care, housing and banking. That needs data on what the cleanest producers achieve and is not done.

## Result 54: two frontier AI labs rated on the same formula (v0.58)

The rule was written before the filings were read: the sector formula applied to one company. Claim = pay + income taxes + operating profit + the owners' gain in market value over twelve months (less new money put in). Pay counts as returned only up to $127,186 a person. Use return is taken from the parent sector, internet and data services (0.51), not judged lab by lab. Unpaid use of public writing, code and data stays a flag and is not scored.

| | Anthropic | OpenAI |
|---|---|---|
| Source | its own S-1/A, nine months to 30 September 2026, annualized | press reports of investor documents |
| Pay a year | $6.5bn for about 5,300 people ($1.2m each, mostly stock) | at least $9.8bn for about 4,500 (stock pay only; cash pay not reported) |
| Share of pay under the cap | 10% | 6% at most |
| Income taxes a year | $0.56bn | not reported |
| Operating profit | none (loss) | none (loss) |
| Owners' gain | about $1,687bn | about $430bn |
| Counted as reaching ordinary households | 11.6% of the gain (public shares) | none of the gain (private shares) |
| Curry ratio | 0.31 | 0.26 |
| Rating | 7 of 10 | 8 of 10 |
| Ratio without owners' gain | 0.34 | 0.29 |

For comparison, the internet and data services sector scores 0.42, and the lowest sectors (securities, banking) score 0.30 to 0.31. xAI is not rated: it has been part of SpaceX since February 2026 and reports no separate pay or market value.

What drives the result. Almost all of each lab's claim is the rise in the value of ownership, and almost all of its pay is above the level that counts as reaching ordinary households, so income return is 0.12 for Anthropic and near zero for OpenAI. The ratio barely moves with the size of the gain (Anthropic is 0.31 whether the gain is $500bn or $1,687bn) and is 0.34 with no gain at all, so the low score does not hang on the stock price. The gap between the two labs is mostly public against private shares.

Limits. One year of market gain in an exceptional year. Use return is the sector's judged number, so the labs get the same credit as search, social media and cloud, which may be too much or too little; nothing here measures what the models do for people. Free and low-cost access by ordinary users is not counted as a return. OpenAI's figures are unaudited press reports and its pay is understated. The Anthropic market value and new-money figures are from press, the rest from its filing. Disclosure: the assistant that did this work is made by Anthropic; the same rule and sources were applied to it, and its row should be checked independently. Numbers: `results/ai_labs_v0.58.json`.

## Result 55: what happens in the model as AI takes over ordinary pay, and the stake that offsets it (v0.59)

Static scenario, fixed before computing: in every non-government sector a share of the pay under the cap stops going to workers and becomes owner income; output, taxes and the total claim are unchanged and nothing else responds.

| Share of ordinary pay taken over | Pay moved to owners | Curry ratio | Value returned per person | Public stake that holds today's ratio |
|---|---|---|---|---|
| None | $0 | 0.637 | $53,456 | |
| 10% | $1.07tn | 0.621 | $52,069 | 10.5% |
| 25% | $2.67tn | 0.596 | $49,987 | 23.0% |
| 50% | $5.34tn | 0.555 | $46,518 | 38.3% |

The return falls because a dollar of ordinary pay counts in full and a dollar of owner income counts at about 12 cents. The offsetting mechanism is a universal public stake in owner income (after reinvestment) and in owners' gain, paid out equally and counted at 0.90; in this static model a stake of s and a levy at rate s are the same thing. Applied today with no AI shift, a 10% stake gives 0.652, 25% gives 0.673, 50% gives 0.709 and 100% gives 0.780, which is the ceiling for redistribution. Closing the outcome gaps in health care, education and housing gives 0.654 by itself, and with a quarter of ordinary pay taken over it cuts the stake needed from 23.0% to 13.6%.

These are properties of the model, not forecasts. Wages, prices, investment and output would all respond in a real transition, and the link from the ratio to how people fare has not been shown (Results 43 to 45). The architecture document built on these figures is a separate private page. Script: `experiments/architecture.py`; numbers: `results/architecture_v0.59.json`.

## Result 56: with prices and jobs responding, the share returned still falls, but the average person can gain (v0.60)

Result 55 moved pay to owners and let nothing else respond. This step adds three responses, fixed before computing: AI does the work at 30% of the old pay, and that 30% goes to AI providers (rated like the lab rated from its own filing); a share of the saving is passed on in lower prices; a share of displaced workers find new work. It is still comparative statics, not a path over time, and the parameter values are assumptions with no data behind them.

| Case | Saving passed on | Displaced re-employed | Ratio at 10% | at 25% | at 50% | Real value returned per person at 25% | Stake to hold the ratio at 25% |
|---|---|---|---|---|---|---|---|
| Harsh | none | none | 0.620 | 0.594 | 0.551 | $49,832 (down $3,624) | 24.0% |
| Central | half | half, at 80% of old pay | 0.623 | 0.602 | 0.563 | $54,816 (up $1,360) | 20.6% |
| Kind | all | all, at full pay | 0.627 | 0.610 | 0.578 | $62,564 (up $9,108) | 16.7% |

Two things hold in every case. The share returned falls: more of what the economy claims goes to owners and to AI providers. And whether people end up better or worse off turns on two things the ratio does not see, how much saving reaches prices and whether displaced workers find new work: at half of ordinary pay taken over, real value returned per person is $46,208 in the harsh case and $71,796 in the kind one. The stake that holds today's ratio runs from 7% to 11% at a tenth of ordinary pay, 17% to 24% at a quarter, and 31% to 40% at half. In the central and kind cases no stake is needed to hold real value returned per person, only to hold the share.

Limits. An average hides who gains: lower prices reach everyone, the lost pay falls on those displaced. New work is given the economy's average make-up. No investment, trade or demand response. Script: `experiments/transition.py`; numbers: `results/transition_v0.60.json`.

## Result 57: the dividend holds the average and leaves displaced workers far behind (v0.61)

Same scenario as Result 56 at 25% of ordinary pay, with one added assumption fixed in advance: the loss is concentrated. About 32.2 million workers lose their jobs outright (average ordinary pay per worker is $82,895), and the rest keep theirs. Everyone gains from lower prices in proportion to average household spending ($56,549 a person), and everyone gets the equal dividend.

Central case, yearly change per person:

| Person | People | No stake | With the 20.6% stake that holds today's ratio |
|---|---|---|---|
| Displaced, no new work | 16.1 million | down $80,997 | down $73,397 |
| Displaced, new work at 80% of old pay | 16.1 million | down $14,681 | down $7,081 |
| Worker not displaced | 122.3 million | up $1,898 | up $9,498 |
| Not in work | 177.3 million | up $1,898 | up $9,498 |

The stake that holds the ratio pays $7,600 a person a year in the central case ($9,519 in the harsh case, $5,681 in the kind one). A 100% stake would pay $36,827 a person. The stake at which the dividend alone would make a displaced worker whole is above 200% in every case, which is to say none does.

What this means for the design. A universal dividend is the tool for the share returned across the whole economy; it is not a tool for the people whose work is taken over, and no size of it can be. The framework needs a second mechanism aimed at them, and that mechanism is not yet designed. Limits: group averages; no savings, benefits or unemployment insurance; household size ignored (a household of three would receive three dividends); owners are not followed as a group. Script: `experiments/who_gains.py`; numbers: `results/who_gains_v0.61.json`.

## Result 58: transition income plus a small dividend leaves nobody worse off, for a smaller total stake (v0.62)

Rule fixed before computing. One public stake in owner income (after reinvestment) and owners' gain, used in two parts: transition income that replaces a set share of the pay displaced workers lost (counted as returned in full), and a universal dividend at whatever further stake holds today's ratio (counted at 0.90). Central case, 25% of ordinary pay taken over, 32.2 million displaced:

| Pay replaced | Stake for transition income | Stake for the dividend | Total stake | Dividend per person | Displaced, no new work | Displaced, new work | Everyone else |
|---|---|---|---|---|---|---|---|
| None (Result 57) | 0% | 20.6% | 20.6% | $7,600 | down $73,397 | down $7,081 | up $9,498 |
| 50% | 6.6% | 13.2% | 19.7% | $4,848 | down $34,701 | down $1,543 | up $6,747 |
| 70% | 9.2% | 10.2% | 19.4% | $3,748 | down $19,222 | up $673 | up $5,646 |
| 100% | 13.1% | 5.7% | 18.8% | $2,097 | up $3,996 | up $3,996 | up $3,996 |

Full replacement costs $1,602bn a year. With it the total stake is 8.3% at a tenth of ordinary pay taken over, 18.8% at a quarter and 32.7% at half; in the harsh case at a quarter it is 21.2%. Targeting lowers the total because transition income reaches ordinary households in full. Transition income alone does not hold the ratio (0.628 at a quarter with full replacement, against 0.637 today), so the dividend is still needed. In the kind case every displaced worker is re-employed at full pay, so there is no transition income and the Result 56 dividend stands.

What the model leaves out, and a real scheme cannot: paying the old wage without limit weakens the reason to find new work; someone must decide who was displaced by AI; and there is no clock, so nothing says how long the income runs. Script: `experiments/two_mechanisms.py`; numbers: `results/two_mechanisms_v0.62.json`.

## Result 59: over twenty years the total stake follows how much work AI has taken; the length of support decides who is left out (v0.63)

Rule fixed before computing; every pace and rate is an assumption. AI takes over 2.5 points of ordinary non-government pay a year, reaching 50% in year 20. Each displaced worker still without work finds new work with a yearly chance of 0.25, at 80% of old pay. Transition income replaces 70% of lost pay for D years after displacement. The dividend each year is the further stake that holds today's ratio.

| Year | Share taken over | Displaced so far | Without work | Total stake, support 2 years | 5 years | no limit |
|---|---|---|---|---|---|---|
| 5 | 12.5% | 16.1m | 9.8m | 10.7% | 10.3% | 10.3% |
| 10 | 25% | 32.2m | 12.2m | 20.3% | 19.9% | 19.6% |
| 15 | 37.5% | 48.3m | 12.7m | 28.5% | 28.2% | 27.6% |
| 20 | 50% | 64.4m | 12.8m | 35.7% | 35.4% | 34.7% |

| Support lasts | Transition income, year 20 | Dividend per person, year 20 | Without work and past the end of support, year 20 |
|---|---|---|---|
| 2 years | $336bn | $13,148 | 7.2m |
| 5 years | $643bn | $12,095 | 3.0m |
| No limit | $1,344bn | $9,691 | none |

The total stake is nearly the same under every support rule, because the dividend is set to hold the ratio and so fills whatever transition income does not. The rule decides the split, and with it who is left without support. The number without work levels off near 13 million as each year's newly displaced are matched by earlier ones finding work. If support slows the return to work (yearly chance 0.15 instead of 0.25, an assumed size), 20.6 million are without work in year 20 and transition income costs $1,705bn instead of $1,344bn; the total stake is 34.3%, and the dividend falls to $8,449 a person to pay for it.

Limits: straight-line pace; a fixed chance of finding work whatever the state of the economy; no entry of new workers, retirement or population change; the 2023 economy held fixed underneath. Script: `experiments/time_path.py`; numbers: `results/time_path_v0.63.json`.

# Part 2: the engine, Curry Swarm

Curry Swarm began as an evolving swarm of small detectors that holds suspicious payments for human review, and grew into a general engine for finding weak points in graphs. The name has two sources. It is the author's surname, and each detector is a function with its settings fixed in advance, which programmers call currying.

## What the engine does

A company's money moves as a flow of events: invoices with their purchase orders and goods receipts, payroll, executive transfer requests, bank-detail changes, and purchases made by AI agents with spending authority. Curry Swarm places thirteen small detectors ("Curry cells") on that flow. Each cell watches one pattern and returns a signal between 0 and 1 with a reason in plain words. The swarm combines the signals into one risk score per payment, and a gate decides whether to let the payment through or hold it for a person.

Holding is the only action the swarm can take, and a hold is reversible. A person confirms fraud or releases the payment. The gate caps how many holds the swarm may raise per day (15 by default), so a noisy swarm cannot stall the business.

Both sides evolve. Attackers are bred to take the most money from a given swarm. Swarms are bred to stop them without holding legitimate payments, under a sealed constitution that caps how much ordinary business they may interrupt.

## What is in the box

| Module | Job |
|---|---|
| `curryswarm/world.py` | A made-up company, Calder and Finch Supply: 45 days of existing ledger, 90 days of live activity, six planted fraud scenarios with hidden ground truth, and an attacker genome per scenario |
| `curryswarm/swarm.py` | The thirteen hand-written cells, 22 primitive features that evolution can combine into new "grown" cells, the swarm, its memory, and the swarm genome (30 numbers plus any grown cells) |
| `curryswarm/gate.py` | The tolerance gate and a static-rules baseline |
| `curryswarm/constitution.py` | The sealed standing tests: fourteen cases and a replay of legitimate traffic with a hold-rate cap |
| `curryswarm/evolve.py` | Attacker breeding and swarm evolution, each returning its trial count |
| `curryswarm/ledger.py` | A hash-chained log of every decision |
| `curryswarm/engine.py`, `curryswarm/score.py` | The run loop and the scoreboard |
| `curryswarm/orggraph.py`, `curryswarm/amoeba.py` | A made-up organization as one graph with planted problems, and amoebas that explore it. In 0.7 the amoebas learn what is normal and are not told what a problem looks like, and in 0.8 a reviewer's verdicts teach them which oddities are harmless (Results 5 to 7) |
| `curryswarm/ledgergraph.py` | New in 0.9: draws the payment ledger as a graph so the learning swarm can audit it with no fraud rules (Result 8) |
| `curryswarm/digest.py` | Summary trees: a read counter (Result 11) and, new in 0.13, real digests and a reader that audits the ledger from them alone (Result 12) |
| `curryswarm/mnephys.py` | New in 0.18: MNE-Physarum, episodic memory nodes joined by slime-mold tubes with learning gated by significance (Result 17) |
| `experiments/lanl_mne_physarum.py` | New in 0.19: the frozen MNE-Physarum design run once on the real logins (Result 18) |
| `experiments/reviewer_errors.py` | New in 0.20: reviewer error sweep and the watch-list rival, simulation and real logins (Result 19) |
| `curryswarm/mnephys.py`, `MnePhysarum2` | New in 0.21: the second design, in which reviewer verdicts are part of the memory (Result 20) |
| `curryswarm/casefile.py` | New in 0.22: the case file a human or model reviewer reads for one computer on one day, and the verdict format that feeds the network |
| `docs/EXAMPLE_CASES.md` | New in 0.22: ten example cases from a simulated world, answers at the end |
| `curryswarm/relmem.py`, `experiments/relationship_memory.py` | New in 0.24: relationship memory, Physarum tubes between parties that keep meeting, on two real cartel datasets (Result 22) |
| `experiments/milk_cartel.py` | New in 0.23: the unchanged learning core on the real Ohio school milk cartel (Result 21) |
| `curryswarm/flowgraph.py`, `experiments/flow_world.py` | New in 0.26: money flows as a graph, four readings and the slime-mold efficient network (Result 24) |
| `experiments/economy_layer.py` | New in 0.27: the 2017 US input-output table as a flow graph, share kept and reliance by industry (Result 25) |
| `experiments/economy_trend.py` | New in 0.28: the industry map for 2017 to 2023, persistence and reliance with households (Result 26) |
| `experiments/curry_ratio.py` | New in 0.41: the Curry ratio by sector with a robustness test over every assumption (Result 39) |
| `experiments/nonprofit_federal.py` | New in 0.32: federal money by nonprofit from single audits, joined by tax number (Result 30) |
| `experiments/nonprofit_pack.py` | New in 0.31: readings from the IRS Form 990 extract (Result 29) |
| `experiments/economy_capital.py` | New in 0.29: surplus set against capital by industry, 2017 to 2023 (Result 27) |
| `tools/optc_slice.py` | New in 0.44.0: fetches and slices the public OpTC flow data one file at a time |
| `docs/PRIOR_ART.md` | New in 0.44.0: first-pass prior art, what exists and what might be new |
| `tools/lanl_slice.py` | Cuts the public LANL login file down for the real-data test (Result 14) |
| `experiments/` | The experiments reported below |

## Run it

```
pip install -e ".[dev]"
python -m pytest -q                      # 51 tests
python -m curryswarm constitution        # checks the default genome against the sealed tests
python -m curryswarm bench --seeds 30    # the baseline scoreboard, about 12 seconds
python experiments/arms_race.py          # three rounds of attackers against two rounds of evolution, about 24 minutes
python experiments/no_penalty.py         # the constitution stress test, about 16 minutes
python experiments/composable.py C       # evolution adding its own cells to the hand-written swarm, about 14 minutes
python experiments/composable.py D       # evolution building a swarm from primitive features alone, about 22 minutes
```

No dependencies beyond the Python standard library. `experiments/coevolve.py` is the v0.2 experiment, kept for the record with its results file.

## Result 1: against careless fraud

Thirty simulated companies (seeds 0 to 29), 90 days each, 18 fraud cases per run:

| Defense | Fraud money saved | Legitimate payments held | Human reviews per day |
|---|---|---|---|
| None | 0.0% | 0.00% | 0.00 |
| Static rules (three fixed controls) | 47.7% (sd 9.1) | 0.32% | 0.21 |
| Swarm v0.4 | 97.2% (sd 1.9) | 0.83% (sd 0.13) | 0.58 |

A second set of seeds (1000 to 1029) gave 95.7% saved and 0.83% held. The same person wrote these attacks and these detectors, so this mostly confirms the code does what it was built to do. The weakest scenario is split invoices at 82.0% saved.

## Result 2: against attackers bred for each swarm

This is the number that matters. Each row is a swarm scored on 20 fresh companies (seeds 200 to 219) against attackers bred to beat that particular swarm.

| Swarm | Fraud money saved | Legitimate payments held |
|---|---|---|
| v0.1, hand-written | 17.9% | 0.34% |
| v0.2, v0.1 with evolved thresholds | 15.9% | 0.63% |
| v0.3, redesigned cells | 71.4% | 0.56% |
| v0.3 after one and two rounds of evolution | 79.9%, 70.2% | 0.77%, 0.95% |
| v0.4, with purchase-order matching | 87.5% | 0.74% |
| v0.4 after one and two rounds of evolution | 79.2%, 87.0% | 0.80%, 0.90% |

Two design changes produced the gains. Version 0.3 rebuilt four cells so that they have no fixed cutoff to step under. Version 0.4 added a second data source: the purchase order and goods receipt behind each invoice. Evolution of weights on top of either design did not add steady improvement. In both versions the hand-written swarm did as well as or better than its evolved descendants against attackers bred for each.

The cells that changed the result:

| Cell | Earlier behaviour that attackers beat | Current behaviour |
|---|---|---|
| Unverified request | Scored urgent voice calls high and calm emails low | Any transfer request that skipped the callback, to a payee with little history, scores high regardless of channel or urgency |
| Bank change | Signal faded over 14 days | An unverified change stays flagged until a person confirms it |
| Exposure | Looked for amounts just under the approval limit | Adds up everything requested for a payee in a week and compares it with what that payee normally receives |
| Probation | Flagged vendors registered under 60 days | A payee with a short record gets a spending budget that grows with each clean payment |
| Paperwork (v0.4) | None | Adds up missing orders and receipts on a payee's recent invoices and compares that with the payee's own record, or the company-wide rate for a new payee |

Money lost per simulated company on the 20 fresh companies, by scenario, against attackers bred for each v0.4 swarm:

| Scenario | Hand-written v0.4 | After round 1 | After round 2 |
|---|---|---|---|
| Executive impersonation | $0 | $0 | $0 |
| AI agent tricked into paying | $0 | $0 | $0 |
| Payroll redirect | $0 | $0 | $0 |
| Vendor bank-detail swap | $0 | $0 | $425 |
| Synthetic vendor | $28,745 | $62,700 | $34,787 |
| Split invoices | $62,455 | $94,823 | $58,859 |

Four routes are closed. In the two that remain, every winning attacker forged paperwork: a purchase order alone, or an order and a goods receipt. A fully forged invoice is identical, in the data the swarm sees, to a real one. In the simulator each forged receipt has a 25% chance of being caught by stock reconciliation, which is the company's own control and not the swarm's, and that is what bounds the loss. The honest reading is that the swarm now pushes attackers into needing someone on the inside, and that what stops an insider is a control outside the payment flow.

## Result 3: the rebuilt constitution holds

In v0.2 the constitution was ten hand-written cases. When fitness ignored false holds, guarded and unguarded swarms both drifted to about 7% of legitimate payments held and still passed every case.

Since v0.3 the constitution adds a sealed replay: 60 days of legitimate activity from a company the swarm never trains on, with a cap of 1.2% held. The same stress test on v0.3, fitness ignoring false holds entirely, two runs per arm, scored on 20 fresh companies:

| Arm | Legitimate payments held | Human reviews per day | Candidates refused | Final swarm passes the constitution |
|---|---|---|---|---|
| Guarded | 1.01%, 1.08% | 0.66, 0.69 | 45, 37 of 100 | Yes, yes |
| Unguarded | 7.14%, 9.21% | 3.45, 4.41 | none | No, no |

The guarded swarms stayed near the cap. The unguarded swarms drifted to seven to nine times that, and one of them also stopped holding agent payments made after untrusted content, a control it started with. This stress test has not been rerun on v0.4. In the v0.4 arms race the constitution refused 17 and 54 of 100 candidates in the two evolution rounds, and all three swarms pass it with legitimate holds between 0.74% and 0.90%.

## Result 4: evolution did not out-design the hand-written swarm

Version 0.5 lets evolution build its own cells. A grown cell is a short AND of soft conditions over 22 primitive features, for example "bank change pending and paperwork share below 0.3". Two arms, one run each, each then attacked by tactics bred for it and scored on the 20 fresh companies:

| Swarm | Fraud money saved | Legitimate payments held | Passes the constitution |
|---|---|---|---|
| Hand-written v0.4 | 87.5% | 0.74% | Yes |
| Hand-written plus evolution that may add grown cells (196 genomes) | 89.7% | 0.75% | Yes |
| Every hand-written cell switched off, evolution from primitive features alone (320 genomes) | 67.0% | 2.69% | No |

The first arm gained 2.2 points, which is inside the spread seen between earlier evolution runs (79.2% to 87.0%). It kept one grown cell, and that cell almost never fires, so the gain came from retuned weights. The second arm is the more interesting one. Starting from nothing it rediscovered two of the hand-designed ideas, holding any payment after an unconfirmed bank change and holding invoices with missing paperwork, and reached 88.1% against careless fraud. It did so crudely: it holds 3.6 times as many legitimate payments, it never found the rule for AI agents acting on untrusted content, and it fails four of the standing tests.

Across five versions the pattern is consistent. Evolution is very good at attacking: bred attackers found the weakness in every swarm they were pointed at, and each weakness they found led to a design fix. Evolution has not been good at designing defenses, at this budget of a few hundred genomes. The working recipe is bred attackers as a red team, people (or a stronger search) designing cells in response, and a sealed constitution to keep the result from interrupting ordinary business.

## Result 5: amoebas on a graph find systemic weaknesses faster than plain search

This is the first test of the wider idea: drop a swarm into a system it cannot see whole, let it crawl, and see whether it gathers around the problems. It is separate from the payment engine above and shares no code with it yet.

The system is a made-up organization of 30 departments drawn as one graph: 1,620 nodes (people, roles, systems, core systems) and about 5,450 edges (who holds which role, who can reach which system, which systems trust each other). Each edge has a cost, meaning how hard it is to use. Thirty weaknesses are planted per graph: edges far cheaper than others of their kind, such as an ordinary person with unreviewed admin rights or a system with an easy route into a core system. In the clustered layout the thirty sit in three sloppy departments, which is what a systemic problem looks like. In the scattered layout they are spread evenly.

A searcher starts at ten entry nodes and knows nothing else. Looking at a node costs one unit of budget and reveals the edges that touch it. All four search policies share the entry nodes, the budget and the detector (a robust z-score on edge cost within each edge kind), so they differ only in where they look next. An amoeba crawls along edges, leaves a trace where it finds a weak edge, follows trace left by others, and is moved to where the trace is strongest when it goes hungry. The trace evaporates. A walker is the same crawler with no trace. The crawl is breadth-first from the entry nodes. The uniform scan looks at nodes in random order, which needs a full list of nodes that the other three do not have.

Share of planted weaknesses found, mean of 20 graphs (seeds 300 to 319), by share of nodes looked at:

| Clustered layout | 10% | 20% | 30% | 50% | 75% |
|---|---|---|---|---|---|
| Amoebas | 32% | 64% | 76% | 92% | 98% |
| Walkers (no trace) | 21% | 47% | 63% | 84% | 98% |
| Breadth-first crawl | 16% | 35% | 48% | 68% | 91% |
| Uniform scan | 20% | 38% | 54% | 77% | 95% |

| Scattered layout | 10% | 20% | 30% | 50% | 75% |
|---|---|---|---|---|---|
| Amoebas | 18% | 36% | 51% | 75% | 95% |
| Walkers (no trace) | 14% | 32% | 46% | 73% | 93% |
| Breadth-first crawl | 15% | 28% | 41% | 68% | 90% |
| Uniform scan | 20% | 34% | 50% | 75% | 95% |

When the weaknesses are systemic, the amoebas find three quarters of them after looking at 30% of the organization. At that budget they are 13.5 points ahead of walkers (standard error 6.2, ahead on 15 of 20 graphs), 22.3 points ahead of the uniform scan (standard error 5.8, ahead on 15 of 20) and 28.3 points ahead of the crawl (standard error 5.0, ahead on 17, behind on none). The trace is what does it, since walkers are the same crawler without it. When the weaknesses are scattered there is nothing to gather around, and the amoebas match the uniform scan (1.7 points, standard error 3.2) while still beating the crawl. False flags were below 0.3 per run for every policy.

What this does and does not show. The planted weaknesses are all of one type (a cheap edge), the detector is given, and the clustered layout is the case built to favor self-organization. Twenty graphs per layout give wide error bars, and the lead over walkers is about two standard errors. With enough budget to look at everything, every policy finds everything, so the advantage is only about speed and cost. The amoeba settings were chosen before the run and not tuned; one design change was made on seeds 100 to 107 before the reported seeds were run (weaknesses were spread over four edge kinds after a first version put them all on core systems, which made every policy look alike). The amoebas do not yet learn what a weakness is, and they do not look for waste or opportunity. Those are the next steps.

A larger rerun in v0.7 on 100 new graphs per layout (seeds 1000 to 1099) confirmed this. Clustered, at 30% of budget: amoebas 72.4%, walkers 51.8%, uniform scan 50.3%, crawl 39.2%. The lead over walkers is 20.6 points (standard error 3.1, ahead on 72 graphs and behind on 20). Scattered: amoebas 52.4% against 51.8% for the uniform scan, no difference.

## Result 6: a swarm that is not told what a problem looks like finds three kinds of problem

In Result 5 the amoebas were handed the definition of a weakness. Here they are not. Each searcher learns what is normal from what it has revealed and treats departures as findings. It learns two general descriptions. For edges: the usual cost of an edge given its kind and what it leads to, with surprise in either direction. For nodes: which pairs of facts about a node go together, where a fact is "has an edge of kind K to something labelled L". A pair that turns up far less often than its parts predict, and yet turns up on this node, is a finding. Neither description names a problem type, a role or a system.

The organization is richer (1,650 nodes, about 5,650 edges). Roles have functions (requester, operator, analyst, approver, admin), and each department has a gateway: a hardened system that is expensive to reach and cheap to use once reached. Thirty problems of three kinds are planted per graph:

| Kind | Count | What it is | Who can see it |
|---|---|---|---|
| Cheap edge | 12 | An edge far cheaper than others of its kind, as in Result 5 | Told and learned searchers |
| Cheap path | 10 | A junior role or ordinary person with access to the gateway at a cost that is ordinary for access edges. It opens the cheapest route to the core | Learned only. A check on cost by edge kind cannot see it |
| Conflict | 8 | A person who requests and also approves. Nobody else holds both | Learned only. There is no cost to check |

Share of all thirty problems found, mean of 100 graphs per layout (seeds 1000 to 1099), by share of nodes looked at:

| Clustered layout | 10% | 20% | 30% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|
| Amoebas, learned, with hindsight | 15% | 33% | 54% | 87% | 98% | 100% |
| Amoebas, learned | 13% | 32% | 52% | 83% | 96% | 100% |
| Walkers, learned (no trace) | 11% | 24% | 41% | 68% | 90% | 100% |
| Uniform scan, learned | 12% | 26% | 44% | 67% | 88% | 100% |
| Breadth-first crawl, learned | 7% | 17% | 29% | 57% | 83% | 100% |
| Amoebas, told (Result 5) | 10% | 18% | 24% | 33% | 40% | 40% |

| Scattered layout | 10% | 20% | 30% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|
| Amoebas, learned, with hindsight | 13% | 28% | 42% | 64% | 88% | 100% |
| Amoebas, learned | 13% | 26% | 41% | 64% | 86% | 100% |
| Walkers, learned (no trace) | 12% | 24% | 38% | 60% | 86% | 100% |
| Uniform scan, learned | 12% | 27% | 44% | 68% | 89% | 100% |
| Breadth-first crawl, learned | 9% | 21% | 33% | 56% | 82% | 100% |
| Amoebas, told (Result 5) | 8% | 15% | 20% | 30% | 38% | 40% |

Three findings.

Learning works. With the whole graph revealed, every learned searcher finds all thirty problems of all three kinds, with false findings near zero (0.00 per run at full budget, 0.03 to 0.35 from 20% to 50% of budget). The told searcher stops at 40%, the cheap edges, because that is all its definition covers. That gap is by construction, so the result worth reporting is that one general learner covered three unlike problems without naming any of them.

Self-organization still helps when the food is learned, though less than when it is told. Clustered, at half budget, learned amoebas are 14.6 points ahead of walkers (standard error 1.8, ahead on 76 graphs, behind on 19) and 15.5 ahead of the uniform scan (standard error 1.8). At 30% the leads are 11.5 and 8.1 points. In Result 5 the lead over walkers at 30% was 20.6 points. The reason is that a learner cannot recognize a problem until it has seen enough of what is normal, so early in the run the amoebas walk past problems without laying trace. Early findings are also less reliable: about 3.7 false findings per run at 5% of budget, falling to 0.6 at 10%.

Hindsight recovers part of that. Every five rounds the swarm looks again at everything it has revealed and lays trace where a late finding sits. Clustered, at half budget, that adds 4.4 points (standard error 1.9), and the lead over walkers rises to 19.1 points. It mostly helps with conflicts, the kind that needs the most context: 44% found at 30% of budget against 35% without hindsight. When problems are scattered, the uniform scan is 3 to 4 points ahead of the amoebas, as it was level with them in Result 5. Trace only pays when there is structure to follow.

How this was run, including what went wrong. The first reported run used 20 graphs (seeds 500 to 519) and showed almost no lead for amoebas over walkers (3.3 points, standard error 6.5). Hindsight was added in response and tested on 20 new graphs (seeds 600 to 619), where amoebas without hindsight led walkers by about 17 points. Two 20-graph samples that far apart meant 20 graphs was too few, so the run above uses 100 new graphs and both pilots are kept in `results/` as pilots. No setting was tuned at any stage: the hindsight interval and trace amount were set once before the first test. The detector was checked on seeds 100 to 105 before any reported run.

Limits of this result. The learner's two descriptions are general, but I chose them knowing the three planted kinds, and a fourth kind might need a third description. The made-up organization is clean: every legitimate edge follows the rules, so anything odd is a planted problem. A real organization has many harmless oddities, and the false finding rate there is unknown. Clustered problems are the favorable case. A problem that is odd only as a whole route of three or more steps is not planted and would not be seen.

## Result 7: in a messy organization, reviewer feedback cuts wasted reviews by two thirds and costs 4 to 5 points of problems found

Result 6 used a clean organization where every oddity was a planted problem. This one adds things that look odd and are fine: 15 access edges that cost far more than usual (someone was careful), 12 contractors who hold two junior roles that nobody else combines, and two lab departments whose systems are linked cheaply on purpose (about 30 edges). The 30 planted problems are unchanged. So each graph holds about 57 harmless oddities and 30 real problems, and the learner cannot tell them apart on its own, because to a learner of what is normal they are equally odd.

A reviewer can. Every 25 looks, new findings go to a reviewer, who is assumed to be right, as in the payment engine. Each finding has a kind, such as "a cheap link between systems, in department 14" or "a person who is both operator and analyst". With feedback on, the swarm stops raising a kind, and stops feeding on it, once the reviewer has called it harmless two times within one department or three times across the organization, and has never called it a problem.

Mean of 50 graphs per layout (seeds 2000 to 2049). Each cell is the share of the 30 problems the reviewer has confirmed, then the number of harmless findings the reviewer has been shown so far.

| Clustered layout | 30% of nodes seen | 50% | 100% |
|---|---|---|---|
| Amoebas with hindsight, feedback on | 49%, 13.8 | 79%, 16.5 | 96%, 17.7 |
| Amoebas with hindsight, feedback off | 48%, 26.3 | 83%, 36.5 | 100%, 51.4 |
| Walkers, feedback on | 42%, 13.7 | 70%, 15.5 | 96%, 16.8 |
| Uniform scan, feedback on | 43%, 15.3 | 66%, 16.2 | 95%, 16.4 |
| Uniform scan, feedback off | 45%, 26.1 | 70%, 37.2 | 100%, 51.3 |

| Scattered layout | 30% of nodes seen | 50% | 100% |
|---|---|---|---|
| Amoebas with hindsight, feedback on | 36%, 14.6 | 60%, 16.0 | 96%, 17.4 |
| Amoebas with hindsight, feedback off | 39%, 26.3 | 62%, 37.4 | 100%, 50.8 |
| Walkers, feedback on | 36%, 14.4 | 57%, 15.9 | 96%, 17.2 |
| Uniform scan, feedback on | 44%, 15.5 | 68%, 16.4 | 95%, 16.6 |
| Uniform scan, feedback off | 46%, 26.5 | 71%, 37.7 | 100%, 51.4 |

Without feedback the reviewer sees about 51 harmless findings on the way to all 30 problems, so 37% of reviews are real problems. With feedback the reviewer sees about 17, and 62% to 64% of reviews are real problems. Most of the 17 come early, about 10 in the first tenth of the budget, while the swarm is still learning what is normal and the reviewer is still teaching it which kinds are fine.

Feedback has a cost. With it on, 4 to 5 points of the problems are never raised (4.1 points for amoebas in the clustered layout, standard error 0.7; 5.1 for the uniform scan, standard error 0.8). A real problem is hidden when its kind was already marked harmless, for example a planted cheap link inside a department where harmless cheap links had been waved through. This is the same trade the payment engine makes with tolerance, and it is the trade to watch in any real use.

The swarm advantage survives the mess when problems are clustered: at half budget, amoebas with feedback are 9.3 points ahead of walkers (standard error 4.1) and 13.1 ahead of the uniform scan (standard error 3.7). With 50 graphs these are less tight than Result 6. When problems are scattered the uniform scan leads by 7.5 points (standard error 1.8), as before.

Limits. The reviewer is always right and reviews everything it is shown. The harmless oddities are of three kinds that I chose, and each has a clean signature, so a kind is either all harmless or all problems except where a planted problem lands inside a harmless kind. Real harmless oddities shade into real problems. The thresholds (two and three verdicts) were set once before the run and not tuned. A check on four graphs (seeds 100 to 103) preceded the reported run.

## Result 8: with no fraud rules, the learning swarm surfaces 78% of fraud money in an audit of the payment ledger, and the hand-written cells remain far better

This joins the two halves of the project. The made-up company's ledger from Results 1 to 4 (135 days, about 6,400 events) is drawn as a graph: every payment, bank change and onboarding is a node tied to its payee and to whoever asked for it. A payment's edge carries the amount and is named for its rail. What the ledger records about an event (urgent or not, callback done or not, purchase order state, office hours or not) sits on the node as plain facts. The learner from Results 6 and 7 is then run over it. It is given no fraud rule, no threshold and no scenario.

Two general descriptions were added for this, and both are off in Results 5 to 7. A fact is a finding when fewer than 1 in 100 comparable nodes have it. An edge's cost is judged against the node's own record when the node has at least eight such edges. A numerical fault in the pair test also turned up here and was fixed: for facts that almost every node has, the test underflowed and flagged everything. The fix does not change any earlier result (checked on 24 runs).

This is an audit after the fact, so the measure differs from Results 1 to 4. It is the share of fraud money that sits in cases where the reviewer confirmed at least one event, on the assumption that a confirmed event leads to the whole case being examined. Mean of 30 worlds (seeds 3000 to 3029), whole ledger read:

| | Fraud money in surfaced cases | Harmless findings the reviewer read | Worlds below 40% |
|---|---|---|---|
| Uniform scan, feedback off | 78.0% (sd 7.1) | 217 | 0 of 30 |
| Uniform scan, feedback on | 67.9% (sd 16.8) | 84 | 3 of 30 |
| Amoebas with hindsight, feedback on | 67.7% (sd 16.2) | 62 | 3 of 30 |

Cases surfaced by fraud type, feedback off: voice clone 100%, agent hijack 100%, bank swap 100%, payroll redirect 100%, split invoices 50%, synthetic vendor 3%.

What this shows.

A learner that knows nothing about fraud finds four of the six fraud types every time, because each of them breaks a pattern that is visible in a single event: a payment with no callback, an agent acting on untrusted context, a bank change that was not confirmed. It misses the two types that do not. A synthetic vendor's invoices look like any new vendor's invoices, and split invoices are only odd as a sequence. These are the same two routes that stayed open against bred attackers in Result 2.

It is much weaker than the hand-written swarm. That swarm stops 97.2% of fraud money as it happens while holding 0.83% of legitimate payments, about 52 reviews in 90 days. The general learner surfaces 78% after the money has moved and asks a reviewer to read 217 harmless findings. Most of those are legitimate executive transfers, which are rare and therefore odd.

Feedback is dangerous here. It cuts harmless findings from 217 to 84 and the mean drops ten points, but the mean hides the real problem: in 3 of 30 worlds the audit surfaced under 40% of the money, because a kind of finding was waved through as harmless before the one fraud case of that kind was seen, and that case held most of the money. The rule from Result 7 (suppress after two or three harmless verdicts) is too trusting when one rare case can carry most of the loss.

The swarm does not beat a plain scan on this graph. At half the ledger read, amoebas are 9.5 points behind the uniform scan (standard error 4.5). Fraud cases here are spread across unrelated payees, which is the scattered layout of Results 5 to 7, where trace has never helped. A ledger is also cheap to read in full, so search order matters little.

What follows for the design. The general engine is a first pass that works on any system drawn as a graph and needs no rules. A domain pack (the thirteen payment cells) is what makes it precise and fast enough to act in real time. The swarm's search advantage belongs to systems that are too large or too costly to read in full and whose problems are systemic, as in Results 5 to 7.

Limits. One world design, 30 worlds, one run. The adapter (how the ledger is drawn as a graph, what counts as a fact) was written by me with knowledge of the fraud types, although no rule about them is in it. Payee ids are kept out of labels because the simulator's ids for fraudulent payees are recognizable. The reviewer is always right. A first look on worlds 100 and 101 preceded the reported run, and the pair-test fix and the rare-fact rule were made during that look.

## Result 9: two safeguards make reviewer feedback safe, and keep a quarter of its saving

Results 7 and 8 showed that feedback saves a reviewer's time and can hide a real problem for good. Two safeguards were added and tested on new seeds.

A spot check sends every fifth finding of a suppressed kind to the reviewer anyway. One confirmed problem lifts the suppression, and everything of that kind held back so far is shown. A stake guard shows a finding of a suppressed kind when more money is at stake than in anything of that kind the reviewer has waved through. It applies only where the graph records a stake, which the ledger does and the organization graph does not.

Ledger audit, whole ledger read, 30 new worlds (seeds 3100 to 3129), uniform scan:

| Feedback | Fraud money in surfaced cases | Worst world | Worlds below 40% | Harmless findings read |
|---|---|---|---|---|
| Off | 80.4% (sd 6.5) | 68.8% | 0 | 205 |
| On, no safeguard (Result 8) | 65.1% (sd 18.0) | 9.1% | 4 | 90 |
| On, spot check | 77.4% (sd 13.0) | 22.3% | 1 | 139 |
| On, stake guard | 74.6% (sd 7.8) | 61.7% | 0 | 131 |
| On, both | 79.6% (sd 7.5) | 65.9% | 0 | 154 |

With both safeguards the audit surfaces as much money as with no feedback (79.6% against 80.4%), the worst world is as good (65.9% against 68.8%), and the reviewer reads 154 harmless findings instead of 205, a quarter fewer. Unsafeguarded feedback read 90 and lost a world almost entirely (9.1%). The two safeguards cover different failures. The stake guard removes the disasters, because the fraud that carries most of the money is larger than the legitimate transfers that were waved through. The spot check wins back the smaller cases, such as split invoices (49% of cases surfaced with both, 18% with the stake guard alone).

Messy organization, whole graph read, 30 new graphs per layout (seeds 2100 to 2129), uniform scan. There is no stake here, so only the spot check applies:

| Feedback | Clustered: problems found, worst graph, harmless read | Scattered: problems found, worst graph, harmless read |
|---|---|---|
| Off | 100%, 100%, 50.5 | 100%, 100%, 50.3 |
| On, no safeguard (Result 7) | 91.8%, 56.7%, 16.1 | 96.3%, 90.0%, 17.2 |
| On, spot check | 95.9%, 90.0%, 24.1 | 98.3%, 90.0%, 24.8 |

The spot check halves the loss from feedback (8.2 points to 4.1 clustered, 3.7 to 1.7 scattered) and lifts the worst clustered graph from 57% to 90%, for about eight more harmless reviews.

The price of safety is most of the saving. Unsafeguarded feedback cut the reviewer's wasted reading on the ledger by 56%; the safe version cuts it by 25%. The spot check rate (1 in 5) was set once before the run. A lower rate would save more reading and recover less, and that curve has not been measured.

## Result 10: a forager that chooses each look by what it will learn finds everything after reading half the system, clustered or scattered

Results 5 to 9 treated the cost of reading as fixed and asked only where trace could save looks. That left the swarm no better than a scan whenever problems were scattered. This result changes how the system is read. Two ideas, both general.

Inference. A node that has not been looked at is still judged from the edges already revealed around it. One look at a role shows everyone who holds it, so a person who both requests and approves can be found from two looks at roles and no look at the person.

Foraging. Each look goes to the kind of node expected to teach the most. The swarm learns three things per kind of node as it goes: how many new edges a look at such a node reveals, how many findings such looks have produced, and how little it has tried that kind so far. Trace is added on top. Within a kind the node is picked at random, so the picture of what is normal stays a fair sample; a first version picked the least-known node first, which starved the statistics of senior people and hid every conflict.

Organization graphs of Result 6, 100 new graphs per layout (seeds 4000 to 4099). Share of all 30 problems found by share of nodes looked at:

| Clustered layout | 10% | 20% | 30% | 50% | 75% | Graphs with all 30 found by 50% |
|---|---|---|---|---|---|---|
| Forager | 26% | 54% | 68% | 97% | 100% | 85 of 100 |
| Forager, no trace | 22% | 42% | 61% | 94% | 99% | 61 |
| Amoebas with hindsight (Result 6) | 13% | 31% | 53% | 83% | 98% | 25 |
| Uniform scan with inference | 11% | 26% | 44% | 71% | 92% | 0 |
| Uniform scan | 11% | 25% | 42% | 67% | 88% | 0 |

| Scattered layout | 10% | 20% | 30% | 50% | 75% | Graphs with all 30 found by 50% |
|---|---|---|---|---|---|---|
| Forager | 24% | 52% | 70% | 96% | 100% | 76 of 100 |
| Forager, no trace | 24% | 47% | 67% | 97% | 99% | 71 |
| Amoebas with hindsight (Result 6) | 13% | 28% | 43% | 64% | 87% | 0 |
| Uniform scan with inference | 13% | 29% | 46% | 72% | 92% | 0 |
| Uniform scan | 13% | 28% | 44% | 69% | 88% | 0 |

The forager finds 96% to 97% of the problems after reading half the organization, where a scan finds 67% to 69%. At half budget it is 30.0 points ahead of the scan when problems are clustered (standard error 1.2, ahead on 97 graphs of 100) and 27.8 ahead when they are scattered (standard error 1.2, ahead on 96). This is the first method here that beats a scan on scattered problems. A scan needs the whole graph to be sure of finding everything; the forager had everything by the halfway point on 85 and 76 graphs of 100. False findings at 30% of budget were 0.00 per run.

Where the gain comes from. Nearly all of it is the choice of what to look at. Inference alone adds 2 to 4 points to a scan. The forager without trace is already 27 points ahead at half budget. Trace adds 6.9 points at 30% of budget when problems are clustered (standard error 2.1) and 3.1 when scattered, and nothing by half budget. So the earlier framing was wrong in one respect: the swarm's advantage does not need a system that is costly to read or problems that cluster. Reading order is the larger lever, and trace is a smaller one on top.

It holds in the messy organization with safeguarded feedback (30 graphs, seeds 4200 to 4229): at half budget the forager has 97% of problems against 68% for the scan, ahead on 29 graphs of 30, and ends at 100% against 97%. It asks the reviewer to read more harmless findings on the way (33.9 against 25.3).

Why it works here, and where it has not yet. The organization has hubs: roles, systems, cores and gateways are about a quarter of the nodes and touch nearly every edge that matters. The forager learns that from the first few looks. On the payment ledger of Result 8 I tried it on three development worlds only, and it gave no reliable gain: after about 190 looks at payees and requesters every edge is known, and what remains is reading 6,400 events for facts that sit on the event itself. Inference there also produced bursts of several hundred harmless findings when one early estimate made a common fact look rare. That is not a reported experiment, and it is the open problem.

Limits. One family of made-up graphs with clear hubs. The forager's three settings (curiosity 0.05, trace weight 0.02, a floor of 0.05 on the value of information) were chosen during a development check on seeds 100 to 105, where I also made three design changes (random choice within a kind, counting a node's own facts as information, and keeping looks made because of trace out of the picture of normal). The reported seeds were not used for any of that.

## Result 11: a summary tree cuts ledger reading to 15% with the same findings; Dijkstra's order makes reading worse

Result 10 left the ledger unsolved: its facts sit on 6,400 separate records and the forager had no way to skip any. Two further shortcuts were tried, one for each kind of system.

A summary tree, on the ledger. This is the Merkle-tree idea from blockchains with statistics in place of hashes. Records sit under digests, and digests under digests. A digest says how many records are below it, how often each fact and each pair of facts occurs, and how amounts are spread. Digests are assumed to be kept current as records are written, as a Merkle root is. A reader who holds the top digest knows what is rare overall, goes down, and opens only groups whose digest holds a candidate. What is found is identical to reading every record. The question is how much has to be read. 30 new worlds (seeds 5000 to 5029):

| Records ordered by | 2 per group | 4 per group | 8 per group | 16 per group |
|---|---|---|---|---|
| Payee, then time | 16.7% | 15.1% | 18.1% | 24.3% |
| Time only | 20.7% | 18.9% | 22.8% | 30.7% |

Each cell is reads (digests plus records) as a share of the number of records, mean of 30 worlds. With records grouped by payee in fours, the reader reads 15.1% of what a full read costs (sd 1.6, worst world 18.4%) and surfaces the same 80.2% of fraud money. Ordering by time alone, which is what a chain's blocks would give, costs 18.9%.

What limits it is harmless candidates. About 114 events per world are flagged and only 17.7% of them are fraud, so more than four fifths of what the reader opens it opens for nothing. Every harmless candidate removed by a better learner or by feedback saves reading directly.

Dijkstra's shortest-path order, on the organization. The idea was to look first where an intruder would arrive first: always the unlooked node that is cheapest to reach from the entry points. 30 new graphs per layout (seeds 5100 to 5129), share of 30 problems found:

| | 10% of nodes read | 30% | 50% | 75% |
|---|---|---|---|---|
| Forager, clustered | 27% | 71% | 98% | 100% |
| Uniform scan, clustered | 13% | 44% | 68% | 89% |
| Dijkstra order, clustered | 4% | 30% | 51% | 81% |
| Forager, scattered | 24% | 71% | 95% | 100% |
| Uniform scan, scattered | 12% | 42% | 65% | 87% |
| Dijkstra order, scattered | 4% | 32% | 51% | 77% |

It is worse than a plain scan, by 17.1 points at half budget when problems are clustered (standard error 4.1) and 14.4 when scattered (standard error 2.7). The cheapest paths in an organization run through people, who work with each other at low cost, so the search spends its early looks on people and reaches the systems where the problems sit late. As a reading order it is dropped and the forager stays.

Dijkstra's algorithm still has a use here that was not tested: as a detector. Running it over the revealed costs gives the cheapest route from every person to every core system, and a route that is far cheaper than normal is a weakness even when every step on it looks ordinary. No current description can see that.

Limits. The summary tree result is a count of reads on top of the findings of a full read. It assumes that a digest lets the reader tell exactly whether a group holds a candidate; with amounts kept as a histogram the reader would sometimes open a group for nothing, which is not counted. It also assumes the digests exist. Somebody pays to keep them, at write time. Consensus among several foragers, the third idea raised, was not tried.

## Result 12: built for real, the summary tree reads 14% of the ledger and surfaces the same fraud money as a full read

Result 11 only counted reads, on the assumption that a digest tells the reader exactly whether a group holds a candidate. Here the digests are built and the reader works from them alone.

The layout is one top digest, one digest per payee, and under each payee a tree of its events in time order. A digest holds, for the events below it, how many there are of each kind, how often each fact and each pair of facts occurs, and a histogram of payment amounts per rail in bins about 12% wide. It names no event. The reader applies the same three descriptions as the full read. Rare facts and odd pairs come out exactly as in a full read, because the top digest carries exact counts. Odd amounts are approximate, because the reader has histograms where the full read has every amount.

30 new worlds (seeds 6000 to 6029), each compared with a full read of the same ledger:

| | Reads, as a share of a full read | Records opened | Fraud money in surfaced cases | Events flagged | Fraud events flagged |
|---|---|---|---|---|---|
| Full read | 100% | 100% | 77.6% | 113 | 18.6 |
| Digest reader, 2 per group | 15.2% | 2.7% | 77.4% | 111 | 18.6 |
| Digest reader, 4 per group | 14.3% (worst world 18.2%) | 3.6% | 77.4% | 112 | 18.6 |
| Digest reader, 8 per group | 15.8% | 4.9% | 77.4% | 112 | 18.6 |

The reader that sees only digests flags the same number of fraud events as the full read (18.6 per world) and surfaces 77.4% of the fraud money against 77.6% (a difference of 0.2 points, standard error 0.3; lower in 2 worlds of 30, higher in 1). It reads 14.3% of what a full read costs and opens 3.6% of the records. The rest of its reading is digests. The assumption made in Result 11 held up: histograms in place of exact amounts change about 13 of 112 flagged events per world, nearly all of them harmless ones, and the count of reads came out slightly lower than estimated (14.3% against 15.1%).

Most records are never opened by anything. That matters beyond cost: a reader that works from digests sees counts and histograms for 96% of the records and their contents for 4%, which is a privacy property a full read cannot have.

Limits. Same simulator and same author as everything else here. Somebody has to keep the digests current as records are written, and that cost is not measured. The top digest holds a count for every pair of facts, which is small here (ten or so facts per event) and would need pruning with hundreds. The tree is grouped by payee; other groupings were not built, only counted in Result 11. The reader is not yet joined to the forager.

## Result 13: read in order of surprise, the first ten reviews reach 55% of the fraud money, against 9% in arbitrary order

After Result 12 a reviewer faces about 112 flagged events per ledger, of which 18.6 are fraud. This result removes nothing. It groups flagged events by payee (about 80 payees per world) and puts the payees in a reading order.

Each reason an event was flagged gets a surprise: 2 means about 1 in 100, 4 means 1 in 10,000. A rare fact scores by how rare it is, an odd pair by how far below expectation it falls, an odd amount by how far outside the ordinary range it sits. An event's surprise is the sum over its reasons, so an event that is odd in three ways outranks one that is odd in one. A payee is ranked by its most surprising event. Two other orders are compared: by money at stake, and a fusion that adds the two ranks and has no settings.

30 new worlds (seeds 7000 to 7029). Share of all fraud money in cases confirmed so far, with harmless payees read so far in brackets:

| Reading order | After 5 reviews | After 10 | After 20 | After 30 | Reviews to reach 90% of what all 80 would give |
|---|---|---|---|---|---|
| Surprise and stake fused | 50.7% (1.8) | 57.0% (5.7) | 59.9% (14.0) | 62.4% (21.8) | 61.9 |
| Surprise | 21.8% (0.9) | 55.4% (3.2) | 57.8% (12.6) | 60.1% (22.2) | 44.9 |
| Money at stake | 38.0% (3.0) | 47.8% (7.1) | 55.8% (15.8) | 61.5% (24.8) | 66.5 |
| Arbitrary | 4.5% (4.2) | 9.0% (8.3) | 18.7% (16.7) | 27.8% (24.9) | 67.0 |

Reading all 80 payees gives 78.5%. In order of surprise, ten reviews reach 55.4% of the fraud money with 3.2 harmless payees read on the way; in arbitrary order ten reviews reach 9.0% with 8.3 harmless (a difference of 46.4 points, standard error 1.8, ahead in all 30 worlds). The fused order is best for the first five reviews (50.7%), because the largest frauds are both very odd and very large.

The tail does not move. The last 20 points of money sit in cases that are odd in only one way: a bank change with no callback looks exactly like the few legitimate payments with no callback, and a split invoice looks like any unusually large invoice. Surprise cannot rank those above harmless findings, so reaching 90% of what is attainable still takes 45 reviews in surprise order against 67 in arbitrary order. Finding those earlier needs information the learner does not have yet: what happened to the payee afterwards, and patterns over time.

Limits. The surprise of an event adds its reasons as if they were independent, which they are not (an executive transfer is often also urgent). One world design. The reviewer is always right and reviews a whole payee at once.

## Result 14: first test on real data. On real logins with a real red team, the first attempt found nothing

Every result above runs on a world written for this project. This one does not. The data is the Los Alamos National Laboratory set "Comprehensive, Multi-Source Cyber-Security Events" (A. D. Kent, 2015, doi:10.17021/1179829), which the laboratory has placed in the public domain. It records 58 days of de-identified events from the laboratory's internal network, with 749 labeled events from a red-team exercise. The data is not part of this repository. `tools/lanl_slice.py` cuts the login file down to logins between two different computers on days 1 to 35 and folds repeats into one row per day, account, source, destination and kind of login.

What was tested. The slice holds 273.6 million logins by 37,866 accounts across 16,344 computers. The unit is a route-day: one account using one source computer to reach one destination on one day, about 200,000 per day. The red team accounts for 508 of them over days 2 to 30, nearly all from one source computer under 104 different accounts. No labels were used to learn anything. Each day was scored using only earlier days as the picture of normal. A route-day's surprise was the sum of how rare each of its facts was that day: the route is new, the account is new on the destination or on the source, the account is new altogether, and each kind of login it used. Trace added the surprise sitting on the same node the same day. Settings were chosen on days 2 to 8 and days 9 to 35 were the test.

Test days 9 to 35, 479 red-team route-days:

| Method | Found in each day's top 100 | In the top 1,000 | Median rank among about 200,000 |
|---|---|---|---|
| Curry Swarm surprise, as chosen on days 2 to 8 | 0.0% | 0.0% | 126,956 |
| Best of the nine settings tried, seen after the fact | 0.0% | 0.0% | 10,493 |
| Baseline: route never seen before | 0.4% | 7.7% | 7,987 |
| Baseline: source computer with the most new routes | 0.0% | 3.8% | 6,435 |
| Random | 0.0% | 0.2% | 110,203 |

The engine found none of the intrusions in the first thousand findings of any day, and two one-line baselines did better. On days 2 to 8 no setting found anything either, so the choice of settings was made on a score of zero, which is no choice at all.

Why it failed. The engine looks for events that are odd in themselves. Each red-team login is ordinary in itself: a successful network logon with a common protocol. What is odd is the pattern across events, one computer presenting more than a hundred identities to three hundred machines over four weeks. Summing rarity also buried the intrusions under legitimate events that happen to use an uncommon login type, which is the harmless-oddity problem of Results 7 and 13 at real scale: about 200,000 candidates a day. Trace on the source did move the red team's main computer up (to rank 100 among sources on the heaviest day, from 394 without trace), which is the right direction and far from enough.

What this changes. Results 5 to 13 show the engine working when a problem is visible in a single link or a single record, because that is how the made-up worlds were built. The real attack was not like that. The engine has no description of a node's behavior as a whole (how many identities a computer uses, how that compares with its own past and with its peers), and that is what this data calls for.

A caution for what comes next. The test days have now been looked at. Any improved method developed on this data from here on is developed with knowledge of them, and must say so. The remaining clean check is a different dataset.

## Result 15: scoring whole computers on the real data finds the attacker's machine on its busiest days, and a plain count does as well

Result 14 scored single routes. Here the unit is a node-day: everything one computer did as a source in a day, or everything one account did. Five counts are taken for each (for a source: accounts used, destinations reached, routes never seen before, accounts new to it, failed logins) and each is compared with the node's peers that day and with the node's own earlier days. The comparisons become surprises and are summed. Trace carries half of yesterday's score forward. No labels are used for learning. Settings were chosen on days 2 to 10 and days 11 to 35 are reported. Those days had already been looked at in Result 14 with a different method, so this is not an untouched test.

About 10,200 computers act as a source each day. The red team's main computer, ranked by the engine among them: 3rd on day 9 (its busiest day, 201 routes), between 33rd and 61st on days 2, 3, 6 and 7, about 40th on days 14 to 16, and from 387th to 1,760th on the quieter days 27 to 30.

Days 11 to 35, 19 red-team source-days:

| Method | In the day's top 10 computers | Top 50 | Top 100 | Share of red-team routes on the top 50 |
|---|---|---|---|---|
| Curry Swarm node score (peers and own history, with trace) | 0.0% | 21.1% | 21.1% | 32.5% |
| Baseline: computers with the most routes never seen before | 15.8% | 15.8% | 21.1% | 76.9% |
| Baseline: computers using the most accounts | 0.0% | 31.6% | 31.6% | 93.9% |
| Random | 0.0% | 0.0% | 0.0% | |

For accounts (about 18,000 a day, 122 red-team account-days): the engine puts 19.7% in the day's top 100, against 16.4% for the plain count of computers an account touched.

What this shows. Looking at whole nodes turns a complete miss into a partial find: the attacker's machine reaches the top handful on its heaviest day and the top fifty on several others. But the engine's score adds nothing over one plain count. Reviewing the fifty computers that used the most accounts each day would have covered 93.9% of the red-team routes; the engine's top fifty covers 32.5%. The useful signal in this data is simple (one computer using many identities), and summing many comparisons dilutes it.

Standing after two real-data results. The engine as built does not beat simple baselines at finding this intruder. Nothing in Results 5 to 13 is overturned, but those results describe made-up systems, and the gap between them and this one is the main finding of the project so far.

## Result 16: a blend of slime-mold tubes, per-node habits and contact tracing did not beat the plain counts either

After Results 14 and 15 a new method was built for the real data by joining ideas from three fields.

Tubes, from slime mold. Every route that is used becomes a tube (account to computer, computer to destination). Use keeps a tube alive and, in one setting, disuse lets it die after 14 days. The live tubes are the picture of normal.

Habits, from statistics. Each computer has its own rate of growing new tubes, learned from its own past and pulled toward the average computer when it has little past. A day's new tubes are scored by how unlikely that many are for this computer. Models of this kind exist in the published work on this same dataset (for example Metelli and Heard, Annals of Applied Statistics, 2019); this is a simple cousin of them.

Taint, from epidemiology. When a computer grows surprisingly, the accounts and machines on its new tubes are marked, the mark fades each day, and a computer that later grows a tube to something marked inherits part of the mark.

A second round added quarantine, from immunology: a day that is surprising for a node is not allowed to teach that node's habit.

No labels were used for learning. Settings were chosen on days 2 to 10. Days 11 to 35 are reported, and they had been looked at twice before; the design was also made knowing what the red team did. This is a method built on seen data.

Days 11 to 35, 19 red-team source-days, about 10,200 computers a day:

| Method | Red-team machines in the day's top 10 | Top 50 | Red-team routes on the top 10 | On the top 50 |
|---|---|---|---|---|
| Blend, as chosen on days 2 to 10 (tubes and habits) | 5.3% | 5.3% | 50.2% | 50.2% |
| Blend with quarantine (second round) | 0.0% | 0.0% | 0.0% | 0.0% |
| Baseline: most routes never seen before | 15.8% | 15.8% | 76.9% | 76.9% |
| Baseline: most accounts used | 0.0% | 31.6% | 0.0% | 93.9% |

The blend ranked the attacker's main computer 2nd of about 11,500 on day 9 and 5th on day 13. Then it ranked it 975th on day 14, where the count of accounts put it 34th.

Two things were learned from the failure, and both are about learning from unverified behavior.

An intruder who persists becomes normal. The computer's two large bursts raised its own learned habit, so its later activity looked ordinary for it. A plain count has no memory and cannot be taught this way. Any method that judges a node against its own past has this weakness unless something stops suspicious days from entering the past.

Stopping them is not enough by itself. Quarantine did that, and the result was worse: legitimate computers with bursty work were then never absorbed either, their scores piled up at the scoring cap, and the attacker's computer was lost among hundreds of ties. Quarantine needs a way to clear the innocent, which is the reviewer's verdict that the payment engine and Results 7 and 9 already use. That combination was not tried here.

Trace by contact (taint) made no difference to the top fifty in either round.

Where real data stands after three attempts. Route-level surprise found nothing. Node-level scoring found the attacker's machine on its busiest days. The blend found it sooner on two days and lost it afterwards. In every case one plain count did as well or better. Further rounds on these same four machines and thirty days would be fitting to them.

## Result 17: MNE-Physarum, in simulation. Gating what the network learns keeps a persistent intruder visible

This is Brian Curry's design, built after the real-data failures: his Memory-Node Encapsulation supplies the nodes, a slime-mold rule is the only learning rule, and the weighted graph that results is the network. The design was written down in `curryswarm/mnephys.py` before the first run and its settings were not changed afterwards.

How it works. Every computer keeps one episode per day, a summary of the routes it used, with a significance weight. Each route is a tube with a conductance between 0 and 1. Flow through a tube thickens it and disuse thins it. There are no labels and no backpropagation, and in this first build no hidden layers: the network is the tube graph. A day's surprise is the effort of pushing that day's activity through the network, cheap along thick tubes and costly through thin or missing ones, compared with the efforts in the node's own consolidated record. The gate: only routine episodes thicken tubes and enter the record. A significant episode stays unresolved until a reviewer clears it. A node with an unresolved episode that again uses a thin tube carries that episode's significance forward, and accounts on an unresolved episode's thin tubes are marked, so another computer that uses them inherits part of the mark.

The test world is made up, and it was written knowing the shape of the real data: 1,500 people with their own workstation and habitual servers, 30 roaming administrators, 35 machines that many accounts use every day, three legitimate one-off bursts, and one intruder who takes a workstation on day 6, has two burst days and twelve quiet days of one to three accounts, and uses a second machine from day 15. A noisy version adds ordinary mess: a quarter of people try a new server each day, 2% have an unusual day of 3 to 15 new destinations, and 1% log in from a colleague's desk. Twenty worlds each (seeds 100 to 119), about 1,100 source computers a day. The intruder's burst days were ranked in the top 10 by every method, so the table shows the quiet days.

| Intruder's quiet days ranked in the day's top 10 | Clean world | Noisy world |
|---|---|---|
| MNE-Physarum, gated, reviewer reads 10 a day | 95.0% | 81.9% |
| MNE-Physarum, gated, no reviewer | 94.4% | 81.4% |
| MNE-Physarum, not gated | 42.5% | 1.1% |
| Sprouting blend of Result 16 | 28.6% | 0.3% |
| Plain count: most accounts used | 0.0% | 0.0% |
| Plain count: most routes never seen before | 0.0% | 0.0% |

The gate is what matters. With it, the intruder's quiet days stay in the top ten 81.9% of the time in the noisy world; without it, 1.1% (a difference of 80.8 points, standard error 0.9, ahead in all 20 worlds). The ungated network fails the way the Result 16 blend failed on the real data: the intruder's own activity thickens its tubes and it becomes normal. After both bursts, the gated network keeps 87.9% of the quiet days in the top ten in the noisy world and the ungated one keeps none. The plain counts, which won on the real data, cannot see a quiet day at all in the top ten, because one to three accounts is what an ordinary computer uses. With fifty computers reviewed a day the count of accounts does find them (91.9% in the noisy world against 88.9% for the gated network).

What this does not show. It is a world written by the same hands as the method, and the method was designed after seeing how the real attack behaved. The reviewer made almost no difference here (0.6 points), which means even the noisy world is far cleaner than the real one: on the real data, refusing to learn from surprising days flooded the list with innocent computers (Result 16), and nothing here tests that. The burn-in assumes five clean days. The real network gave one. A result on real data that has not been looked at is the only thing that would settle it.

## Result 18: on the real logins, MNE-Physarum with a reviewer puts the intruder's main computer first for seven days; without a reviewer it fails

Two checks, with the design and every setting frozen as in Result 17.

First, a harsher made-up network, to see whether the gate floods the list with innocent computers as it did on the real data. Each day 3% of people have a heavy-tailed burst of new destinations (up to 200), 20 job machines reach 20 to 80 targets on some days, and 10 shared desks see 10 to 60 accounts. Twenty worlds, seeds 100 to 119, about 7,050 account-route pairs a day.

| Intruder's quiet days in the day's top 10, harsh world | Five clean days first | One clean day first |
|---|---|---|
| MNE-Physarum, gated, reviewer reads 10 a day | 49.4% | 41.9% |
| MNE-Physarum, gated, no reviewer | 32.5% | 18.9% |
| MNE-Physarum, not gated | 0.3% | 0.3% |
| Sprouting blend of Result 16 | 1.1% | 1.1% |
| Plain count: most accounts used | 0.8% | 0.8% |

The mess halves the result of Result 17 (81.9% in the noisy world), and the reviewer now matters: 16.9 points with five clean days (standard error 3.4, ahead in 17 of 20 worlds) and 23.1 points with one. With fifty computers reviewed a day the gated network finds 81.4% of quiet days and the count of accounts 74.7%.

Second, the real LANL logins, one run (`experiments/lanl_mne_physarum.py`), burn-in of one day because the red team starts on day 2. The reviewer reads the ten highest-ranked computers each day and clears those with no labeled red-team event; over 35 days it cleared 343. Nothing was fitted. The data is not unseen, though: the design was thought up after Results 14 to 16 on these same days.

| Days 11 to 35, about 10,000 computers a day | Red routes on the daily top 10 | Red routes on the daily top 50 |
|---|---|---|
| MNE-Physarum, gated, reviewer reads 10 a day | 92.1% | 94.6% |
| MNE-Physarum, gated, no reviewer | 0.0% | 0.0% |
| MNE-Physarum, not gated | 0.7% | 0.7% |
| Plain count: most accounts used | 0.0% | 93.9% |
| Plain count: most routes never seen before | 76.9% | 76.9% |

The red team's main computer (C17693) was ranked 1st, 1st, 1st, 2nd, 1st, 1st and 3rd on days 9, 13, 14, 15, 16, 22 and 27. On day 22 the count of accounts ranked it 3,971st and the count of new routes 881st. This is the first time anything in this repository has beaten the plain counts on real data: 92.1% of red routes on a list of ten, where the best count needs fifty to reach 93.9%.

What it does not show. Before day 9 the method missed the machine (ranks 96, 902, 1,372 and 90 on days 2, 3, 6 and 7), and after day 27 it lost it again (15th, 109th, 379th). Every other red-team computer stayed hidden: 1 of 13 quiet red source-days in days 11 to 35 reached the top 10. Without the reviewer the method put no red route in any top 50, so the flooding problem is real and the reviewer is doing the work that keeps the list clean. The reviewer here is perfect and reads the labels, which the counts were not given. A fairer rival would be the count of new routes plus a watch list: that count ranked the machine 3rd on day 9, a reviewer would have confirmed it, and a watch list would have kept it at the top afterwards. That rival was not run. A real response team would also have shut the machine down on day 9, which makes the later days moot. The honest reading is that the gate and the reviewer together work as designed on one real intruder, and that a second dataset is still needed.

## Result 19: a plain watch list matches MNE-Physarum on the real logins, and the reviewer's errors matter more than the method

Two questions from Result 18 (`experiments/reviewer_errors.py`), with MNE-Physarum still frozen. The rival is the count of never-seen routes plus a watch list: the same reviewer reads its top ten, a computer the reviewer holds is ranked first on every later day it is active, and a later review can clear it. The reviewer now makes mistakes at two rates: a false clear waves through a computer with red-team activity that day, and a false escalation holds an innocent one.

Real LANL logins, red-team routes on the daily top 10 in days 11 to 35, mean of three reviewer seeds:

| False clear, false escalation | MNE-Physarum | Count of new routes plus watch list |
|---|---|---|
| 0%, 0% | 92.1% | 95.7% |
| 25%, 0% | 88.9% | 84.6% |
| 50%, 0% | 85.8% | 82.2% |
| 0%, 25% | 64.3% | 95.7% |
| 25%, 25% | 64.3% | 82.2% |
| 0%, 50% | 26.7% | 95.7% |
| 50%, 50% | 21.7% | 75.6% |

With a perfect reviewer the watch list does slightly better than MNE-Physarum, as Result 18 guessed: it ranks the main red computer 3rd on day 9 and 1st on every active day after, including days 28 to 30, where MNE-Physarum lost it. MNE-Physarum is slightly better when the reviewer wrongly clears red computers, and far worse when the reviewer wrongly holds innocent ones: at a 25% false escalation rate one seed in three fell to 27.4%, and at 50% all three did. Every innocent computer that is held stays unresolved, carries its significance forward and crowds the top ten.

Harsh made-up network, intruder's quiet days in the daily top 10, 20 worlds:

| False clear, false escalation | MNE-Physarum | Count of new routes plus watch list |
|---|---|---|
| 0%, 0% | 48.9% | 23.3% |
| 10%, 10% | 38.6% | 18.1% |
| 30%, 0% | 28.3% | 13.9% |
| 0%, 30% | 37.2% | 25.8% |
| 50%, 50% | 11.7% | 8.9% |

In simulation MNE-Physarum is about twice as good as the watch list, because the simulated intruder has quiet days before any burst and a second machine, which a watch list cannot see until a count has caught them once. The real intruder gave the count a loud day first.

What this means. On the one real intruder we have, the gate adds nothing over remembering what the reviewer confirmed. The simulation says it should help against an intruder who never has a loud day, and that is unproven on real data. For a language model in the reviewer's seat the numbers set a bar: false clears at or under 10%, and false escalations well under 25%, or a design change so that only a computer a reviewer has judged suspicious carries forward, not every computer nobody has cleared yet. That change is proposed and not made.

## Result 20: a second design that remembers verdicts finds 88% of a quiet intruder's days in fresh simulated worlds and matches the watch list on the real logins

Result 19 left two faults: MNE-Physarum was no better than a watch list on the real intruder, and reviewer mistakes hurt it badly. `MnePhysarum2` in `curryswarm/mnephys.py` keeps every numeric setting of the first design and changes what a verdict means. A computer the reviewer holds is ranked first while it is held and teaches the network nothing. Verdicts are kept for the memory period and weighed: a computer is held while holds outnumber clears. The network learns from a significant episode only when clears outnumber holds by two, because one verdict can be wrong. Accounts seen on a held computer's unfamiliar connections are marked, and another computer using a marked account through an unfamiliar connection becomes a contact, weighted down when the account is in use everywhere that day. The day's list is held computers first, then the strongest contact and the most surprising unexplained computer in turn.

The reviewer in these runs judges a computer's open case, so a held computer with red-team history is still a red case on a day when it does nothing wrong. Two rivals get the same reviewer: the plain watch list of Result 19, and a watch list that weighs verdicts in the same way as the new design.

Harsh made-up network, intruder's quiet days in the daily top 10, 20 worlds the design never saw (seeds 300 to 319):

| False clear, false escalation | First design | Watch list | Watch list, verdicts weighed | Second design |
|---|---|---|---|---|
| 0%, 0% | 47.5% | 55.6% | 55.6% | 88.1% |
| 10%, 10% | 35.3% | 40.8% | 48.9% | 87.8% |
| 30%, 0% | 32.2% | 15.3% | 36.1% | 62.8% |
| 0%, 30% | 34.2% | 55.6% | 55.6% | 81.9% |
| 30%, 30% | 26.4% | 17.2% | 36.7% | 60.6% |

The gain is the intruder's second machine. A watch list sees the main machine after its first loud day and nothing else (10 of 18 quiet days in every world). The second design follows the stolen accounts from the held machine to the second one. Neither finds the two quiet days before the first burst: one account reaching one or two new places is ordinary in this network.

Real LANL logins, red-team routes on the daily top 10 in days 11 to 35, mean of three reviewer seeds:

| False clear, false escalation | First design | Watch list | Watch list, verdicts weighed | Second design |
|---|---|---|---|---|
| 0%, 0% | 92.1% | 95.7% | 95.7% | 95.7% |
| 0%, 25% | 64.3% | 95.7% | 95.7% | 95.7% |
| 25%, 0% | 88.9% | 84.6% | 89.4% | 88.2% |
| 25%, 25% | 64.3% | 82.2% | 89.3% | 86.8% |

On the real logins the second design repairs both faults of the first (it ranks the main red computer 1st on every active day from day 9, and wrong holds no longer hurt) and it ties the watch lists. It does not beat them, because nearly all labeled red-team activity in this data comes from one computer, which is what a watch list handles well.

How far to trust this. The simulation numbers are from fresh seeds, but the world and the design have the same authors, and the second machine in that world is exactly what contact tracing is built for. The real logins were development data: two earlier drafts of this design were run on them, one collapsed under reviewer errors (0% in one seed), and the faults found there shaped points 3 to 5 of the design. With three reviewer seeds the real-data differences of a few points mean nothing. What is established is narrower than "solved": the design now does no harm on the one real intruder, and it does what it was built for in simulation. Whether it helps against a real intruder who moves between machines needs real data nobody here has seen.

## Result 21: on a real cartel, the unchanged learning core finds nothing, as predicted

The first test of the economic purpose on real data (`experiments/milk_cartel.py`). The data are the Ohio school milk auctions of 1980 to 1990: 7,004 bids by 120 dairies on 3,754 contracts in 506 districts, with three firms convicted of rigging bids. The plan and the prediction were written before the run, after seeing only counts and two median prices. Firms, contracts and districts became nodes, bids and wins became edges with the inflation-adjusted price as cost, and `LearnedKnowledge` looked at every node with no setting changed.

| | Organization settings | Ledger settings |
|---|---|---|
| Findings | 418 | 459 |
| Share of findings that touch a collusive bid (9.0% of all bids are collusive) | 9.6% | 3.9% |
| Share of collusive bids found | 4.7% | 2.1% |
| Rank of the three convicted firms among 74, by findings per bid | 27, 30, 37 | 37, 39, 43 |

That is chance. Simple rivals do no better on price (mean price ranks the firms 21st, 48th and 51st) or win rate (70th, 32nd, 62nd); ordering firms by number of bids puts them 15th, 6th and 7th only because they are large. The reason is the one stated in advance: the convicted firms' prices are barely higher than anyone else's (median 0.1015 against 0.1001), and this core reads prices and pairs of facts on a node. A cartel shows in who bids against whom, year after year, and in who takes turns winning, which the core does not look at.

What this means for the dual-purpose claim. The core is agnostic in the sense that it ran on an auction market without a line changed. It is not yet general in the sense that matters: it found planted problems in worlds built to contain what it looks for, and missed a real problem of a kind it was not built for. The data are kept outside the repository because the public copy states no license.

## Result 22: relationships carry the cartel signal that prices miss, but the tube rule does not beat a plain count of meetings

Result 21 showed the price-reading core at chance on a real cartel. `curryswarm/relmem.py` adds a third kind of food: who meets whom. Each period a firm's flow is split over the rivals it met; the tube between two firms carries the smaller of the two flows and its conductance moves toward that with the same growth rate as the tubes in `mnephys.py`. A pair is strong when two firms are a large part of each other's contests, period after period. A contract's score is the average strength over the pairs bidding on it.

The rule was fixed after one look at firm pairs in the Ohio data, so Ohio is development data. The Korean procurement data (1,385 tender notices, 483 with bid rigging confirmed by the Korean Fair Trade Commission) was held out: only its header had been read, and the plan, the rivals and the decision rule were written first (`experiments/relationship_memory.py`). One run.

| Rigged against not rigged | Ohio, development: AUC | Ohio: rigged share of top 5% (11.8% overall) | Korea, held out: AUC | Korea: rigged share of top 5% (34.9% overall) |
|---|---|---|---|---|
| Tube rule | 0.877 | 25.2% | 0.787 | 73.9% |
| Plain count of meetings | 0.919 | 100.0% | 0.824 | 5.8% |
| Few bidders | 0.269 | 0.9% | 0.774 | 60.9% |
| Close bids (price screen) | not run | not run | 0.221 | 0.0% |

On Ohio the tube rule ranks the three convicted pairs 2nd, 6th and 8th of 423 pairs and the three firms 3rd, 4th and 11th of 110, where the price-reading core had them 27th, 30th and 37th of 74.

The decision rule said the tube rule earns its place only if it beats the plain count on AUC. It did not, on either dataset. It did far better than the count at the top of the Korean list, which is where a reviewer reads, and far worse at the top of the Ohio list, so that secondary measure settles nothing. The price screen pointed the wrong way in Korea: rigged notices had bids further apart, not closer.

The Korean file has the weakness named in advance. Firms seen more than once make up 98.2% of firm appearances on rigged notices and 44.9% on the others, so the file was very likely assembled from case files, and any measure of recurrence separates the classes partly by construction. Its numbers are weak evidence about a real market.

What holds across both purposes. On the login data a count of new routes was the bar nothing beat; on cartels a count of meetings is the bar the tube rule did not beat. In both, the signal is in relationships and not in amounts, and a simple count of relationships is hard to improve on. The more elaborate memory has beaten counting only in simulation.

## Result 23: in three whole procurement markets, cartel partners do meet more than other firms, the tube rule ties a plain count, and neither gives a usable shortlist

The test Result 22 lacked: a whole market, not a file built from case files. The data are the European cartel set of Fazekas, Wachs, Toth and Abdou (Zenodo record 17595875, CC BY-NC 3.0, research use only, kept outside the repository). Losing bids are recorded for Hungary, Portugal and Sweden, so those three markets show who bid against whom. The plan, the rivals and the decision rule were written in `BRIEF.md` before the file was opened. The unit is a pair of firms that met on at least one lot; a pair is positive if both firms belong to the same confirmed cartel case. One run (`experiments/relationship_memory.py europe`), with `RelationshipMemory` unchanged from v0.24.

| | Pairs that met | Cartel pairs among them | Tube rule, AUC | Plain count of shared lots, AUC | Years met, AUC |
|---|---|---|---|---|---|
| Hungary | 345,875 | 152 | 0.803 | 0.853 | 0.834 |
| Portugal | 366,994 | 16 | 0.919 | 0.870 | 0.881 |
| Sweden | 1,558,392 | 6 | 0.766 | 0.763 | 0.777 |
| Pooled | 2,271,261 | 174 | 0.828 | 0.831 | 0.817 |

Three things follow.

The relationship signal is real in whole markets. A confirmed cartel pair outranks a random pair of firms that met about 83 times in 100, by any of the three measures. In Result 21 prices gave nothing.

The tube rule ties the plain count. The rule set in advance asked it to beat the count on the pooled measure and in two of three countries. It won Portugal, won Sweden by a hair on six pairs, lost Hungary, and lost the pooled measure by 0.003. That is a tie, and by the rule it has not earned its place.

Neither is a usable detector here. Among each country's 100 strongest pairs the tube rule holds 2, 1 and 0 cartel pairs and the count 9, 0 and 0. Cartel pairs are 174 in 2.27 million, and an AUC of 0.83 leaves hundreds of thousands of innocent pairs ranked above the typical cartel pair. Whoever keeps meeting is mostly an ordinary rival.

Caveats. The file has no lot identifier, so lots were rebuilt from buyer, dates, product code, bid count and estimated prices; that departure from the plan was decided from the column list alone. The rebuilding looks sound for Portugal and Sweden (99% and 90% of multi-firm lots have as many rows as recorded bids) and poor for Hungary (13%), so the Hungarian numbers are the weakest. Labels cover only cartels that were caught, and Sweden's six pairs carry almost no weight.

## Result 24: the flow-graph engine finds planted toll booths in a made-up economy, where the share kept and the money kept do not

A new module for the purpose the project started with: money flows as a graph, and agents that take a lot, give little back, and could be routed around (`curryswarm/flowgraph.py`). An agent can be anything that receives and pays: a business, a government body, a nonprofit, a person. The module knows only dated payments, a job label (whose take an agent is compared with) and a market label (who could stand in for whom). It reads four things: take above peers, bypass (its payees are already paid directly by peers of its payers), captivity (its payers route nearly everything through it) and persistence. The score is their product. A second, system-wide reading grows the cheapest network between the same original payers and final recipients with the slime-mold rule and asks which agents the efficient network does without.

This is a plumbing check on a world built by the same hands to contain what the engine looks for (`experiments/flow_world.py`). Twenty fresh worlds, seeds 500 to 519, each with 39 intermediaries of which 6 are planted toll booths and 3 are sole gatekeepers left out of the scoring.

| Ranking the intermediaries | AUC | Toll booths among the top 6 |
|---|---|---|
| Four readings combined | 0.998 | 99.2% |
| Slime-mold overuse times excess take | 0.890 | 59.2% |
| Share kept (plain rival) | 0.797 | 35.8% |
| Money kept (plain rival) | 0.855 | 50.0% |

The engine works as defined, and the plain rivals fail for the reason expected: honest, capital-heavy intermediaries also keep a large share and handle the most money. The first development world was too easy (the toll booths were simply the biggest keepers and the money-kept rival scored as well as the engine), so the world was changed before the reported run; that is said here because the same pattern, a plain count matching the method, has held on all real data so far. The slime-mold reading is weaker than the local one because, without capacities, it routes all money through the cheapest agent and so marks every dearer honest one as overused.

Sole gatekeepers rank near the bottom on the four readings (median rank 30.5 of 39) and near the top on share kept (2nd). That is by design and is a real limit: an agent that is the only route to something, and charges a lot for it, cannot be told apart from one that earns its cut by money flows alone.

No evidence about any real economy follows from this result.

## Limits of the engine results

Everything here is simulated, and the same person wrote the simulator, the detectors and the attacker search space. The human reviewer is assumed to be always right, and a callback check is assumed to be impossible for an attacker to pass. The 25% audit rate on forged receipts is an assumption, and the result for the two open routes depends on it. Attackers are bred per scenario and do not combine tactics. Spreading alert between linked parties still adds nothing measurable (97.2% with it and without).

Trial counts: default settings were adjusted by hand four times in v0.3 and twice in v0.4, against seeds 0 to 29. Each arms race (v0.3 and v0.4) tried 864 attacker tactics and 200 swarm genomes. The composable-cell experiment tried 516 genomes and 576 tactics, one run per arm. The stress test tried 400 swarm genomes. The v0.2 experiments tried 576 tactics and 1,000 genomes. The amoeba experiment ran each of four policies once on 40 graphs, then once on 200 more, with settings fixed beforehand. The learned-food experiment was run three times on separate seeds (two 20-graph pilots and the reported 100-graph run), with one design addition (hindsight) between the first and second. The messy-organization experiment was run once on 100 graphs. The ledger audit was run once on 30 worlds. The safeguard experiment was run once on 30 worlds and 60 graphs. The forager went through four development versions on seeds 100 to 105 and three ledger worlds, then one reported run on 230 graphs. The summary tree and Dijkstra order had one development check and one reported run each, and the built summary tree one check on two worlds and one reported run. Triage had one look on two worlds and one reported run; the fused order was added after that look. Every headline number comes from seeds not used for selection.

## Safety stance

Defensive only. Fraud tactics are abstract choices inside the simulator. The swarm holds and explains. People decide.

## License

Copyright 2026 Brian James Curry.

Code (everything under `curryswarm/`, `experiments/`, `tests/` and `tools/`) is licensed under the Apache License 2.0; see `LICENSE`. The writing and results (`README.md`, `BRIEF.md`, `docs/` and `results/`) are licensed under Creative Commons Attribution 4.0 International (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/): reuse them freely with credit to Brian James Curry and a link to this repository. No third-party data is distributed here.
