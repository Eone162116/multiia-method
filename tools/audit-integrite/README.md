# audit-integrite (v1)

Scripts déterministes de l'audit d'intégrité, cantonnés au **triage** (protocole v2.3 DRAFT, §1 et item 20 de la checklist) :
ils rapportent `PASS`, `FAIL` ou `NON VÉRIFIÉ` et ne valident rien scientifiquement. Bibliothèque standard Python 3 seule.

| Script | Contrôle | Réseau |
|---|---|---|
| `audit_sha.py` | SHA-256 des fichiers (ou d'une copie, `--copie`) contre un manifeste au format `sha256sum` | non |
| `audit_doi.py` | DOI : agence (`doi.org/doiRA`), notice de l'agence, seconde voie CSL-JSON, titre / premier auteur / année (F15, F16) | oui |
| `audit_marqueurs.py` | inventaire des marqueurs ouverts `[TO …]` d'un manuscrit | non |

Codes de sortie : 0 = tout `PASS`, 1 = au moins un `FAIL`, 2 = sinon. `--json` écrit un rapport avec la version et le SHA-256 du script.
Le volet sémantique de F16 (la source soutient-elle l'affirmation ?) n'est couvert par aucun script : il reste `NON VÉRIFIÉ`
jusqu'au contrôle humain. Aucun script ne modifie un fichier audité.
