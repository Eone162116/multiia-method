"""audit-integrite / audit_sha.py — empreintes SHA-256 contre un manifeste de gel.

Manifeste : format `sha256sum` (une ligne « <64 hex>  <chemin relatif> », '*' binaire toléré, '#' commentaire).
Pour chaque entrée :
  PASS          fichier présent, SHA-256 identique au manifeste ;
  FAIL          fichier présent, SHA-256 différent ;
  NON VÉRIFIÉ   fichier absent ou illisible (on ne peut rien conclure sur son contenu).
Option --copie DIR : compare une copie (DIR) au manifeste au lieu de la racine du manifeste.
Le script ne modifie rien. Code de sortie : 0 si tout PASS, 1 si au moins un FAIL, 2 sinon.

Usage : python audit_sha.py <manifeste> [--racine DIR | --copie DIR] [--json SORTIE.json]
"""
import sys, os, re, json, hashlib, argparse, datetime as dt

VERSION = "1.0"

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifeste")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--racine")
    g.add_argument("--copie")
    ap.add_argument("--json")
    a = ap.parse_args()
    base = a.copie or a.racine or os.path.dirname(os.path.abspath(a.manifeste))
    rx = re.compile(r"^([0-9a-fA-F]{64}) [ *](.+)$")
    rows, bad = [], []
    with open(a.manifeste, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            m = rx.match(line)
            if not m:
                bad.append(n)
                continue
            attendu, chemin = m.group(1).lower(), m.group(2)
            p = os.path.join(base, chemin)
            if not os.path.isfile(p):
                rows.append(dict(statut="NON VÉRIFIÉ", chemin=chemin, attendu=attendu, obtenu=None, motif="absent"))
                continue
            try:
                h = sha256(p)
            except OSError as e:
                rows.append(dict(statut="NON VÉRIFIÉ", chemin=chemin, attendu=attendu, obtenu=None, motif=f"illisible : {e}"))
                continue
            rows.append(dict(statut="PASS" if h == attendu else "FAIL", chemin=chemin, attendu=attendu, obtenu=h,
                             motif="" if h == attendu else "empreinte différente"))
    for n in bad:
        rows.append(dict(statut="NON VÉRIFIÉ", chemin=f"(ligne {n} du manifeste)", attendu=None, obtenu=None, motif="ligne illisible"))
    if not rows:
        rows.append(dict(statut="NON VÉRIFIÉ", chemin="(manifeste)", attendu=None, obtenu=None, motif="aucune entrée"))
    for r in rows:
        o = (r["obtenu"] or "-")[:16]
        print(f"{r['statut']:<12} {r['chemin']}  attendu {(r['attendu'] or '-')[:16]}  obtenu {o}  {r['motif']}".rstrip())
    c = {s: sum(r["statut"] == s for r in rows) for s in ("PASS", "FAIL", "NON VÉRIFIÉ")}
    print(f"BILAN audit_sha v{VERSION} : {c['PASS']} PASS, {c['FAIL']} FAIL, {c['NON VÉRIFIÉ']} NON VÉRIFIÉ")
    if a.json:
        json.dump(dict(outil="audit_sha.py", version=VERSION, script_sha256=sha256(__file__),
                       date_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                       manifeste=os.path.abspath(a.manifeste), manifeste_sha256=sha256(a.manifeste), base=os.path.abspath(base),
                       bilan=c, lignes=rows), open(a.json, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    sys.exit(0 if c["FAIL"] == 0 and c["NON VÉRIFIÉ"] == 0 else (1 if c["FAIL"] else 2))

if __name__ == "__main__":
    main()
