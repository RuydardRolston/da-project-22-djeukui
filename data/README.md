# Data

## Source: SIMULATED DATA
`incidents.csv` is **simulated** with `src/simulate_data.py` (random seed 42).
The neighbourhood names are real places of Yaounde, used only to make the case
realistic. **The counts are not official statistics.**

## Generating assumptions
- Each neighbourhood has an expected total number of incidents (80 to 220),
  depending on its size and activity.
- Each neighbourhood has a typical profile of incident types:
  - Wealthy residential areas (Bastos, Nlongkak): more burglary and vandalism.
  - Market and commercial areas (Mokolo, Mvog-Mbi, Briqueterie): more theft and assault.
  - Major road areas (Mvan, Mendong, Nkolbisson): more road accidents.
  - Dense housing areas (Melen, Essos, Ekounou): more fires.
- Each count is drawn from a Poisson distribution: expected total x profile weight.
- No personal data is used.

## File: `incidents.csv`
Contingency table: 12 rows (neighbourhoods) x 6 columns (incident types).
Grand total: 1562 incidents.

| Column | Type | Description |
|---|---|---|
| Neighbourhood | text | Name of the neighbourhood (row label) |
| Theft | integer | Number of theft incidents recorded |
| Burglary | integer | Number of break-ins into homes or shops |
| Assault | integer | Number of physical assaults |
| Road accident | integer | Number of road traffic accidents |
| Fire | integer | Number of fire incidents |
| Vandalism | integer | Number of damage-to-property incidents |

## Limits
- Simulated data: conclusions describe the model, not the real city.
- 12 neighbourhoods and 6 incident types only.
