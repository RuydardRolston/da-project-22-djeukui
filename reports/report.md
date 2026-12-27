# Short report: incidents by neighbourhood (AFC)

Author: DJEUKUI TANKOUA Ruydard Rolston (N° 22). **Data are simulated** (seed 42).

## 1. Problem and data
Which incident types are over-represented in which neighbourhoods? The table has 12
neighbourhoods of Yaounde (rows) and 6 incident types (columns), with 1562 incidents. Row totals
range from 78 (Nkolbisson) to 223 (Mokolo); column totals from 167 (vandalism) to 423 (theft), so
no margin is almost empty. Missing values: none. Cleaning rules (trimming labels, removing duplicates
and empty rows/columns, rejecting negative counts) are in `src/preparation.py`.

## 2. Association between neighbourhoods and incident types
Chi-square test: χ² = 568.55, 55 degrees of freedom, p < 0.001. The independence hypothesis is
rejected. Cramér's V = 0.27: a moderate association. Largest standardised residuals:
burglary in Bastos (+7.44), road accidents in Mvan (+7.95), fire in Melen (+7.70), theft in Mokolo (+5.61).

## 3. Inertia and number of axes
Total inertia = χ²/n = 0.364.

| Axis | Eigenvalue | Inertia (%) | Cumulative (%) |
|---|---|---|---|
| 1 | 0.1478 | 40.6 | 40.6 |
| 2 | 0.1179 | 32.4 | 73.0 |
| 3 | 0.0850 | 23.4 | 96.3 |
| 4 | 0.0099 | 2.7 | 99.1 |
| 5 | 0.0034 | 0.9 | 100.0 |

The mean eigenvalue is 0.0728; three axes are above it, and they hold 96.3% of the inertia.
The map shows axes 1-2 (73.0%); axis 3 completes the reading.

![Scree plot](figures/scree.png)

## 4. Interpretation of the axes
**Axis 1 (40.6%)** opposes **road accidents** (coordinate -0.74, 75% of the axis) to all other incidents.
On the left, Mvan (-0.84), Mendong (-0.60) and Nkolbisson (-0.58) are very well represented
(cos² above 0.8): busy road areas. On the right, Essos, Mvog-Mbi and Melen have few accidents.

**Axis 2 (32.4%)** opposes **fire** (+0.72, 50% of the axis) at the top to **burglary** (-0.56, 37%) at the bottom.
At the top are Melen (+0.65), Ekounou (+0.47) and Essos (+0.28): densely built areas with more fires.
At the bottom are Bastos (-0.69) and Nlongkak (-0.52): residential areas with more burglary and vandalism.

**Axis 3 (23.4%)** opposes **theft** (+0.37, 43% of the axis) to **burglary** and **fire** (-0.38 each).
Mokolo (+0.42) and Briqueterie (+0.40), market areas, are on the theft side; Bastos (-0.55) is on the other.
This axis separates the commercial areas from the residential ones, which are mixed on axes 1-2.

![Factorial map](figures/ca_map.png)

Typology: (a) road-accident areas (Mvan, Mendong, Nkolbisson, Biyem-Assi);
(b) fire areas (Melen, Essos, Ekounou); (c) burglary areas (Bastos, Nlongkak);
(d) theft and assault areas (Mokolo, Briqueterie, Mvog-Mbi).

## 5. Prediction and validation
A new neighbourhood is projected with the transition formula; the application returns its position,
the over-represented incidents (|residual| > 1.96) and the closest known neighbourhoods.
- Known neighbourhoods: 12/12 land on their own position.
- Leave-one-out: most over-represented incident correct 12/12; nearest neighbourhood correct 11/12;
  mean distance to the true position 0.24 versus 0.84 between two neighbourhoods on average.
- Three cases (typical, borderline, unusual) are in `validation_report.md`.

## 6. Limits
Simulated data with a clear built-in structure (real data would be noisier); only 12 neighbourhoods;
a neighbourhood with fewer than 30 incidents, or very different from the known ones, is projected with low
reliability. Correspondence analysis describes associations, not causes.
