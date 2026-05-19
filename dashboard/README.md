# EL FLOUDAH — Tableau de bord des alarmes Four-Poche

Tableau de bord industriel permettant au management d'El Floudah d'analyser
en profondeur les événements remontés par l'automate du four à arc (alarmes,
verrouillages, acquittements et durées d'indisponibilité).

```
dashboard/
├── backend/      Node.js + Express — parse le CSV et expose une API REST
│   └── data/alarms.csv
└── frontend/     React + Vite + Recharts — interface du dashboard
```

## Source de données

Le CSV brut exporté de la supervision (`FP_05_05_26.csv`) est encodé en
**UTF-16 LE** avec `;` comme séparateur et 6 colonnes :

| Colonne | Description |
|---------|-------------|
| `Etat` | `+` apparition, `-` disparition, `Acquittement - Système`, `Verrouillage` |
| `Numéro` | Date `JJ/MM/AA` |
| `Heure` | Heure `HH.MM.SS AM/PM` |
| `Durée` | Durée de l'alarme `HH.MM.SS` |
| `Lieu incident` | Code zone (SID, SST, ADD, GEN, FUM, REL, RAF, TRF, COM) |
| `Texte alarme` | Description avec préfixe `[code]` |

Le parseur (`backend/src/parseCsv.js`) gère le BOM UTF-16, les champs entre
guillemets, les durées qui peuvent dépasser 24 h (`139.49.33`) et normalise
les états.

### Modèle métier — du `Etat` brut au `Etat` à 2 valeurs

L'IHM remonte 4 codes d'état différents. Pour le tableau de bord
*management* ce qui compte est binaire : l'équipement est-il actuellement
en défaut, ou est-il à l'état nominal ? On collapse donc les 4 codes en 2 :

| Etat IHM (original) | Etat simplifié | Pourquoi |
|---|---|---|
| `+` Apparition | **`ALARME`** | Un défaut vient d'apparaître |
| `Verrouillage` | **`ALARME`** | Verrouillage = même défaut, escaladé en arrêt sécurité |
| `-` Disparition | **`NORMAL`** | Le défaut a disparu |
| `Acquittement - Système` | **`NORMAL`** | L'opérateur a pris en charge → événement clos |

Cette projection suit la convention ISA-18.2 (gestion des alarmes) :
les sous-états « unack / ack » et « active / cleared » sont aplatis en un
seul axe « plant disturbed / plant restored » que les KPI métier utilisent.

Deux fichiers CSV sont donc maintenus en parallèle :

| Fichier | Rôle |
|---|---|
| `FP_05_05_26.csv` | Export IHM original, 4 états, archive de référence |
| `FP_05_05_26_simplified.csv` | Copie générée avec 2 états (`ALARME`, `NORMAL`) — alimente le dashboard et tout outil aval |

Le fichier simplifié est strictement identique en encodage (UTF-16 LE +
BOM, `;` séparateur, CRLF) — l'IHM peut l'utiliser sans rien changer en
aval. Le parseur du dashboard accepte les deux formats indifféremment.

### Régénérer le CSV simplifié

```bash
cd dashboard/backend
npm run simplify
# -> dashboard/backend/data/alarms_simplified.csv
# -> FP_05_05_26_simplified.csv  (à côté de l'original)
```

Ou en pointant explicitement les chemins :

```bash
node scripts/simplify-etats.js /chemin/vers/Export.csv /chemin/vers/Export_simplified.csv
```

## KPIs et visualisations

Le dashboard expose :

- **8 KPI cards** — total événements, apparitions, alarmes ouvertes,
  verrouillages, indisponibilité totale, durée moyenne d'arrêt, arrêt le plus
  long, zone la plus critique.
- **Évolution journalière** — apparitions / disparitions / verrouillages
  par jour (aires empilées).
- **Alarmes par zone** — barres empilées par état pour chaque zone.
- **Distribution horaire** — apparitions par tranche horaire (gradient rouge).
- **Heatmap jour × heure** — concentration des défauts dans la semaine.
- **Top alarmes** — top 10 des défauts les plus récurrents.
- **Distribution des durées** — `<1 min`, `1-5 min`, … `> 8 h`.
- **Répartition par état** — pie chart apparition/disparition/lock/ack.
- **Journal des alarmes** — tableau paginé avec recherche.

Tout est filtrable par **plage de dates / zone / état / recherche libre**.

## API (backend)

| Endpoint | Description |
|----------|-------------|
| `GET /api/health` | Healthcheck |
| `GET /api/meta` | Zones, états, période disponible |
| `GET /api/kpis` | KPIs globaux filtrés |
| `GET /api/by-zone` | Agrégation par zone |
| `GET /api/by-day` | Agrégation journalière |
| `GET /api/by-hour` | Distribution horaire |
| `GET /api/heatmap` | Grille `7 × 24` |
| `GET /api/top-alarms?limit=10` | Top alarmes |
| `GET /api/duration-buckets` | Distribution des durées |
| `GET /api/alarms?page=&pageSize=` | Journal paginé |
| `POST /api/reload` | Recharger le CSV à chaud |

Tous les endpoints acceptent les query params : `from`, `to` (`YYYY-MM-DD`),
`zone` (code), `state` (`+`, `-`, `ACK`, `LOCK`), `search`.

## Démarrage

### 1. Backend

```bash
cd dashboard/backend
npm install
npm start          # http://localhost:4000
```

Pour pointer vers un autre fichier CSV :

```bash
CSV_PATH=/chemin/vers/Export.csv npm start
```

### 2. Frontend

```bash
cd dashboard/frontend
npm install
npm run dev        # http://localhost:5173
```

Vite proxifie automatiquement `/api/*` vers `http://localhost:4000`.

### Build production

```bash
cd dashboard/frontend
npm run build      # génère dist/
npm run preview
```

## Mise à jour des données

1. Remplacer `dashboard/backend/data/alarms.csv` par le nouvel export.
2. Soit redémarrer le backend, soit appeler :
   ```bash
   curl -X POST http://localhost:4000/api/reload
   ```
