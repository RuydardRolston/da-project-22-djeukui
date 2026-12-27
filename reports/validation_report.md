# Validation report

## 1. Known neighbourhoods
12/12 known neighbourhoods are projected onto their own position (coordinates identical, nearest neighbourhood = itself).

## 2. Leave-one-out

Same most over-represented incident type: 12/12.
Same nearest neighbourhood: 11/12.
Mean distance between the projected and the true position: 0.239 (average distance between two neighbourhoods on the map: 0.836).

| Left-out neighbourhood | Top incident (full model) | Top incident (LOO) | Nearest (full map) | Nearest (LOO map) | Distance to true position |
|---|---|---|---|---|---|
| Bastos | Burglary | Burglary | Nlongkak | Nlongkak | 0.552 |
| Nlongkak | Burglary | Burglary | Bastos | Bastos | 0.262 |
| Mokolo | Theft | Theft | Briqueterie | Briqueterie | 0.147 |
| Mvog-Mbi | Assault | Assault | Mokolo | Mokolo | 0.071 |
| Briqueterie | Theft | Theft | Mokolo | Mokolo | 0.069 |
| Mvan | Road accident | Road accident | Nkolbisson | Nkolbisson | 0.534 |
| Mendong | Road accident | Road accident | Nkolbisson | Nkolbisson | 0.156 |
| Nkolbisson | Road accident | Road accident | Mendong | Mendong | 0.100 |
| Biyem-Assi | Road accident | Road accident | Nkolbisson | Nkolbisson | 0.032 |
| Melen | Fire | Fire | Ekounou | Ekounou | 0.583 |
| Essos | Fire | Fire | Melen | Ekounou | 0.258 |
| Ekounou | Fire | Fire | Melen | Melen | 0.102 |

## 3. Example cases

### Typical (road-accident area)
Input: {'Theft': 30, 'Burglary': 10, 'Assault': 15, 'Road accident': 55, 'Fire': 6, 'Vandalism': 9}

- Prediction: **Road accident**
- Coordinates (axes 1-3): [-0.588, -0.0212, 0.0604]
- Standardised residuals: {'Theft': -0.66, 'Burglary': -1.74, 'Assault': -1.26, 'Road accident': 5.83, 'Fire': -2.2, 'Vandalism': -1.19}
- Closest neighbourhoods: ['Nkolbisson', 'Mendong', 'Mvan']
- Explanation: Road accident is clearly over-represented: 44.0% of incidents versus 20.4% on average (standardised residual +5.83). Closest known neighbourhood: Nkolbisson.
- Warnings: none

### Borderline (close to the average profile)
Input: {'Theft': 27, 'Burglary': 14, 'Assault': 17, 'Road accident': 20, 'Fire': 12, 'Vandalism': 10}

- Prediction: **No significant over-represented incident type**
- Coordinates (axes 1-3): [0.0142, 0.0143, -0.0025]
- Standardised residuals: {'Theft': -0.02, 'Burglary': 0.06, 'Assault': 0.1, 'Road accident': -0.09, 'Fire': 0.16, 'Vandalism': -0.21}
- Closest neighbourhoods: ['Biyem-Assi', 'Mvog-Mbi', 'Briqueterie']
- Explanation: The profile is close to the average profile: no standardised residual reaches 1.96. Closest known neighbourhood: Biyem-Assi.
- Warnings: none

### Unusual (almost only vandalism, few incidents)
Input: {'Theft': 2, 'Burglary': 1, 'Assault': 1, 'Road accident': 0, 'Fire': 3, 'Vandalism': 40}

- Prediction: **Vandalism**
- Coordinates (axes 1-3): [0.2533, -0.4377, -0.6451]
- Standardised residuals: {'Theft': -3.01, 'Burglary': -2.15, 'Assault': -2.43, 'Road accident': -3.1, 'Fire': -1.03, 'Vandalism': 15.6}
- Closest neighbourhoods: ['Bastos', 'Nlongkak', 'Essos']
- Explanation: Vandalism is clearly over-represented: 85.1% of incidents versus 10.7% on average (standardised residual +15.60). Closest known neighbourhood: Bastos.
- Warnings: ['Poorly represented on axes 1-2 (quality < 0.5): read the map with care.']
