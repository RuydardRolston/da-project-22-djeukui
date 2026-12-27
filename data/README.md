# Dataset: justification, assumptions and dictionary

**The data in this repository are SIMULATED.** They are not official statistics and they
do not describe the real number of incidents in any neighbourhood. This is announced here,
in the main README and in the report.

## 1. Why simulated data

1. **No open data at the right level.** The project needs a contingency table
   *neighbourhood x incident type*. To my knowledge, no open dataset with incident counts by
   neighbourhood and type is publicly available for Yaounde. This statement should be checked
   by the author; if such a source is found, it should replace the simulation (see section 8).
2. **Personal and sensitive information.** Police and emergency records describe real people
   and events. Even aggregated, they are normally not released freely. Simulated data contain
   no personal data at all, as the course rules require.
3. **Allowed by the course rules.** The project description allows simulated data if
   (a) the random seed is fixed, (b) the generating assumptions are written, (c) the data look
   like a real situation and (d) they are announced as simulated. All four are done here.
4. **The aim of the project is the method.** The project assesses correspondence analysis
   (AFC), the prediction for a new case and the software around it. A simulated table with a known
   structure lets us check that the method finds what was put in it.

## 2. How the data were produced
Script: `src/simulate_data.py`. Random seed: **42** (running it again gives the same file).

For each neighbourhood *i* and incident type *j*, the count is drawn from a Poisson law:

`count(i, j) ~ Poisson( T_i x w_ij )`

- `T_i` = expected total number of incidents of neighbourhood *i* over the period
  (80 to 220), meant to reflect its size and activity.
- `w_ij` = share of incident type *j* in neighbourhood *i* (the weights of each row sum to 1).

**Why Poisson:** incident counts are non-negative integers, and events that happen
independently at a given average rate follow a Poisson law. This also adds natural random
variation, so the table is not a perfect copy of the weights.

## 3. Assumptions on the neighbourhoods
The characteristics below are general impressions used as **assumptions**. They are not
measured facts. Order of the weights: theft, burglary, assault, road accident, fire, vandalism.

| Neighbourhood | Expected total | Weights | Assumption behind the weights |
|---|---|---|---|
| Bastos | 90 | .15 .40 .05 .15 .05 .20 | Upper-class residential area: homes attract burglary and vandalism, little street assault |
| Nlongkak | 120 | .20 .30 .10 .20 .05 .15 | Mixed residential area: burglary above average |
| Mokolo | 220 | .45 .10 .20 .10 .05 .10 | Large market and crowds: theft dominates, many incidents |
| Mvog-Mbi | 160 | .35 .10 .25 .10 .10 .10 | Dense, busy commercial area: theft and assault |
| Briqueterie | 140 | .40 .10 .20 .15 .05 .10 | Commercial area: theft and assault |
| Mvan | 130 | .15 .05 .10 .55 .05 .10 | Major road junction and entry point: road accidents dominate |
| Mendong | 110 | .15 .10 .15 .40 .10 .10 | Busy road corridor: many road accidents |
| Nkolbisson | 80 | .10 .10 .15 .45 .10 .10 | Peripheral road axis: road accidents, few incidents overall |
| Biyem-Assi | 150 | .25 .15 .15 .25 .10 .10 | Large mixed area: fairly balanced profile with some road accidents |
| Melen | 140 | .20 .10 .20 .10 .30 .10 | Densely built area: fire risk above average |
| Essos | 130 | .25 .10 .20 .10 .25 .10 | Densely built area: fire and theft |
| Ekounou | 100 | .15 .10 .20 .15 .30 .10 | Densely built area: fire risk above average |

The four groups (residential, market, road, dense housing) give the table a structure
that AFC can discover. A realistic table is not uniform: it must contain over- and
under-representations, otherwise the chi-square test would not reject independence.

## 4. Realism checks
- **Size:** 12 rows x 6 columns, grand total 1562 (course minimum: 4x4 and 200).
- **Margins:** smallest row total 78 (Nkolbisson), smallest column total 167 (vandalism),
  so no row or column is almost empty. `src/preparation.py` checks this automatically.
- **Orders of magnitude:** between 78 and 223 incidents per neighbourhood, with theft the
  most frequent type (27%) and vandalism the least (11%): plausible for urban incidents.
- **No perfect pattern:** the realised counts differ from the expected ones because of the
  Poisson noise (expected total 1570, realised 1562).

## 5. Dictionary: `incidents.csv`
One row per neighbourhood (12 rows), one column per incident type, plus the label column.

| Column | Type | Description |
|---|---|---|
| Neighbourhood | text | Name of the neighbourhood (row label) |
| Theft | integer >= 0 | Number of theft incidents over the period |
| Burglary | integer >= 0 | Number of break-ins into homes or shops |
| Assault | integer >= 0 | Number of physical assaults |
| Road accident | integer >= 0 | Number of road traffic accidents |
| Fire | integer >= 0 | Number of fire incidents |
| Vandalism | integer >= 0 | Number of damage-to-property incidents |

The period is not specified: the counts are meant as one comparable observation period
(for example one year) for all neighbourhoods.

## 6. Data preparation
Cleaning is coded in `src/preparation.py`: trim labels, remove duplicate neighbourhoods,
convert to numbers, replace missing counts by 0 (no incident recorded), reject negative counts,
round to integers, drop empty rows and columns, then check the AFC size rules. The simulated file
is already clean, but the same code is needed if a real file is used.

## 7. Limits
- **Conclusions describe the model, not the city.** A statement such as "Mvan has more road
  accidents" is true here only because it was assumed in the simulation.
- **The structure was put in by design,** so the AFC results are cleaner than real data would be.
  What is being tested is the method and the software, not an urban discovery.
- Only 12 neighbourhoods and 6 incident types; no time dimension.
- The expected totals and weights are judgement values, not estimated from observations.

## 8. How to replace the simulation by real data
Prepare a CSV with the same shape: first column = neighbourhood name, then one column of integer
counts per incident type (at least 4x4 and 200 observations in total). Save it as
`data/incidents.csv`, then run:

```bash
python src/analysis.py
python src/validation.py
python -m pytest
```
The tests that depend on the simulated structure (for example the road-accident case) may need
new example values. Update this file with the real source, the collection method, the period and
the licence.
