"""audit-integrite / audit_marqueurs.py — inventaire des marqueurs ouverts d'un manuscrit.

Cherche les marqueurs du motif (par défaut « [TO ...] », insensible à la casse, par ex. [TO VERIFY], [TO DECIDE])
dans les fichiers texte donnés, avec fichier:ligne et extrait.
  PASS          aucun marqueur ;
  FAIL          au moins un marqueur ouvert (le texte n'est pas prêt au gel) ;
  NON VÉRIFIÉ   fichier absent ou illisible.
Code de sortie : 0 si PASS, 1 si FAIL, 2 si NON VÉRIFIÉ.

Usage : python audit_marqueurs.py <fichier.md> [...] [--motif REGEX] [--json SORTIE.json]
"""
import sys, os, re, json, hashlib, argparse, datetime as dt

VERSION = "1.0"

def sha256(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fichiers", nargs="+")
    ap.add_argument("--motif", default=r"\[TO\b[^\]]*\]")
    ap.add_argument("--json")
    a = ap.parse_args()
    rx = re.compile(a.motif, re.IGNORECASE)
    trouves, fichiers, statut = [], [], "PASS"
    for p in a.fichiers:
        try:
            txt = open(p, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"NON VÉRIFIÉ  {p}  {e}")
            fichiers.append(dict(fichier=p, sha256=None, erreur=str(e)))
            statut = "NON VÉRIFIÉ"
            continue
        fichiers.append(dict(fichier=p, sha256=sha256(p)))
        for n, line in enumerate(txt.splitlines(), 1):
            for m in rx.finditer(line):
                s = max(0, m.start() - 60)
                trouves.append(dict(fichier=p, ligne=n, marqueur=m.group(0), extrait=line[s:m.end() + 60].strip()))
    for t in trouves:
        print(f"{os.path.basename(t['fichier'])}:{t['ligne']}  {t['marqueur']}  … {t['extrait']} …")
    if statut == "PASS" and trouves:
        statut = "FAIL"
    print(f"BILAN audit_marqueurs v{VERSION} : {statut} ({len(trouves)} marqueur(s) ouvert(s) dans {len(fichiers)} fichier(s))")
    if a.json:
        json.dump(dict(outil="audit_marqueurs.py", version=VERSION, script_sha256=sha256(__file__),
                       date_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), motif=a.motif,
                       statut=statut, fichiers=fichiers, marqueurs=trouves), open(a.json, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    sys.exit({"PASS": 0, "FAIL": 1, "NON VÉRIFIÉ": 2}[statut])

if __name__ == "__main__":
    main()
