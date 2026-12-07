"""audit-integrite / audit_doi.py — existence et métadonnées des DOI auprès de leur agence (F15, F16).

Pour chaque DOI :
  1. agence d'enregistrement : https://doi.org/doiRA/<doi> ;
  2. interrogation de CETTE agence (Crossref : api.crossref.org ; DataCite : api.datacite.org) ;
  3. seconde voie indépendante : négociation de contenu CSL-JSON sur https://doi.org/<doi>.
Existence :
  PASS          l'agence ET la seconde voie renvoient la notice ;
  FAIL          doiRA déclare le DOI inexistant ET l'agence ET la seconde voie échouent (trois négatifs) ;
  NON VÉRIFIÉ   tout autre cas (réseau, agence non prise en charge, voies discordantes).
Métadonnées (si titre / premier auteur / année attendus sont fournis), comparées à la notice de l'agence :
  PASS          tous les champs fournis concordent (titre : similarité normalisée ≥ 0,90 ; auteur : nom de famille,
                sans accents ni casse ; année : égale à l'une des dates de l'agence, en ligne, imprimée ou de numéro) ;
  FAIL          au moins un champ fourni diffère (année : écart de deux ans ou plus) ;
  NON VÉRIFIÉ   aucun champ attendu fourni, notice indisponible, ou seul écart une année à ±1 (date en ligne
                contre année de volume), à confirmer par une autre source.
Verdict par référence : FAIL si un volet est FAIL ; PASS si les deux sont PASS ; NON VÉRIFIÉ sinon.
Ce script ne juge PAS si la source soutient l'affirmation du texte (F16, volet sémantique) : ce triage est
humain ou assisté, et reste NON VÉRIFIÉ jusqu'au contrôle humain.

Entrées : --doi D [D ...]  ou  --refs refs.csv (colonnes : cle,doi,titre,premier_auteur,annee ; seules doi est requise).
Aide : --extraire fichier.md écrit sur la sortie standard un refs.csv à compléter, avec les DOI trouvés.
Code de sortie : 0 si tout PASS, 1 si au moins un FAIL, 2 sinon.

Usage : python audit_doi.py (--doi D ... | --refs refs.csv | --extraire f.md) [--json SORTIE.json]
"""
import sys, re, csv, json, time, hashlib, argparse, unicodedata, difflib, datetime as dt
import urllib.request, urllib.error, urllib.parse

VERSION = "1.2"
UA = "audit-integrite/1.0 (multiia-method; verification de references)"
RX_DOI = re.compile(r"\b10\.\d{4,9}/[^\s\"'<>\]\)]+", re.IGNORECASE)

def sha256(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def get(url, accept="application/json", essais=2):
    for k in range(essais):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, None
        except Exception as e:  # réseau, JSON illisible
            err = e
            time.sleep(2)
    return None, repr(err)

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"<[^>]+>|\$[^$]*\$|[{}\\]", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def notice_agence(ra, doi):
    q = urllib.parse.quote(doi, safe="/")
    if ra == "Crossref":
        st, js = get(f"https://api.crossref.org/works/{q}")
        if st == 200 and js:
            m = js["message"]
            au = (m.get("author") or [{}])[0]
            ans = []
            for k in ("issued", "published-print", "published-online", "published"):
                y = ((m.get(k) or {}).get("date-parts") or [[None]])[0][0]
                if y and y not in ans:
                    ans.append(y)
            y = (((m.get("journal-issue") or {}).get("published-print") or {}).get("date-parts") or [[None]])[0][0]
            if y and y not in ans:
                ans.append(y)
            return st, dict(titre=(m.get("title") or [""])[0], premier_auteur=au.get("family") or au.get("name") or "",
                            annee=ans[0] if ans else None, annees=ans)
        return st, None
    if ra == "DataCite":
        st, js = get(f"https://api.datacite.org/dois/{q}")
        if st == 200 and js:
            at = js["data"]["attributes"]
            cr = (at.get("creators") or [{}])[0]
            an = at.get("publicationYear")
            return st, dict(titre=(at.get("titles") or [{}])[0].get("title", ""),
                            premier_auteur=cr.get("familyName") or cr.get("name") or "", annee=an, annees=[an] if an else [])
        return st, None
    return None, None

def notice_csl(doi):
    st, js = get("https://doi.org/" + urllib.parse.quote(doi, safe="/"), accept="application/vnd.citationstyles.csl+json")
    if st == 200 and isinstance(js, dict):
        au = (js.get("author") or [{}])[0]
        an = ((js.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        return st, dict(titre=js.get("title") if isinstance(js.get("title"), str) else (js.get("title") or [""])[0],
                        premier_auteur=au.get("family") or au.get("literal") or "", annee=an)
    return st, None

def audit(ref):
    doi = ref["doi"].strip().rstrip(".,;")
    r = dict(cle=ref.get("cle", ""), doi=doi)
    st, js = get("https://doi.org/doiRA/" + urllib.parse.quote(doi, safe="/"))
    ra = None
    if st == 200 and isinstance(js, list) and js:
        ra = js[0].get("RA") or None
        if not ra and "does not exist" in (js[0].get("status") or "").lower():
            ra = "INEXISTANT"
    r["agence"] = ra or f"inconnue ({st})"
    st_a, na = notice_agence(ra, doi)
    st_c, nc = notice_csl(doi)
    r["notice_agence"], r["notice_seconde_voie"] = na, nc
    if na and nc:
        r["existence"] = "PASS"
    elif ra == "INEXISTANT" and st_a in (None, 404) and st_c == 404:
        r["existence"] = "FAIL"
    else:
        r["existence"] = "NON VÉRIFIÉ"
    r["motif_existence"] = f"agence {r['agence']} -> {st_a} ; doi.org CSL -> {st_c}"
    attendu = {k: (ref.get(k) or "").strip() for k in ("titre", "premier_auteur", "annee")}
    ecarts, doux, compares = [], [], 0
    if na:
        if attendu["titre"]:
            compares += 1
            sim = difflib.SequenceMatcher(None, norm(attendu["titre"]), norm(na["titre"])).ratio()
            if sim < 0.90:
                ecarts.append(f"titre (similarité {sim:.2f}) : attendu « {attendu['titre']} », agence « {na['titre']} »")
        if attendu["premier_auteur"]:
            compares += 1
            if norm(attendu["premier_auteur"]) != norm(na["premier_auteur"]):
                ecarts.append(f"premier auteur : attendu « {attendu['premier_auteur']} », agence « {na['premier_auteur']} »")
        if attendu["annee"]:
            compares += 1
            if str(attendu["annee"]) not in [str(y) for y in na["annees"]]:
                txt = f"année : attendue {attendu['annee']}, agence {', '.join(map(str, na['annees'])) or 'aucune'}"
                try:
                    proche = min(abs(int(attendu["annee"]) - int(y)) for y in na["annees"]) == 1
                except ValueError:
                    proche = False
                if proche:
                    doux.append(txt + " (écart d'un an, fréquent entre date en ligne et année de volume : à confirmer, par ex. sur ADS)")
                else:
                    ecarts.append(txt)
    r["metadonnees"] = "FAIL" if ecarts else ("NON VÉRIFIÉ" if doux or not (compares and na) else "PASS")
    r["ecarts"] = ecarts + doux if (ecarts or doux) else ([] if compares else ["aucun champ attendu fourni" if na else "notice indisponible"])
    v = (r["existence"], r["metadonnees"])
    r["verdict"] = "FAIL" if "FAIL" in v else ("PASS" if v == ("PASS", "PASS") else "NON VÉRIFIÉ")
    return r

def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--doi", nargs="+")
    g.add_argument("--refs")
    g.add_argument("--extraire")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.extraire:
        txt = open(a.extraire, encoding="utf-8").read()
        vus = []
        for m in RX_DOI.finditer(txt):
            d = m.group(0).rstrip(".,;")
            if d.lower() not in [v.lower() for v in vus]:
                vus.append(d)
        w = csv.writer(sys.stdout)
        w.writerow(["cle", "doi", "titre", "premier_auteur", "annee"])
        for d in vus:
            w.writerow(["", d, "", "", ""])
        return
    refs = [dict(doi=d) for d in a.doi] if a.doi else list(csv.DictReader(open(a.refs, encoding="utf-8")))
    rows = []
    for ref in refs:
        r = audit(ref)
        rows.append(r)
        print(f"{r['verdict']:<12} {r['doi']}  [existence {r['existence']} ; métadonnées {r['metadonnees']}]  {r['motif_existence']}")
        for e in r["ecarts"]:
            print(f"             - {e}")
        time.sleep(0.3)
    c = {s: sum(r["verdict"] == s for r in rows) for s in ("PASS", "FAIL", "NON VÉRIFIÉ")}
    print(f"BILAN audit_doi v{VERSION} : {c['PASS']} PASS, {c['FAIL']} FAIL, {c['NON VÉRIFIÉ']} NON VÉRIFIÉ "
          f"(volet sémantique F16 non couvert : à trier à la main)")
    if a.json:
        json.dump(dict(outil="audit_doi.py", version=VERSION, script_sha256=sha256(__file__),
                       date_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                       entree=a.refs or "--doi", entree_sha256=sha256(a.refs) if a.refs else None,
                       bilan=c, references=rows), open(a.json, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    sys.exit(0 if c["FAIL"] == 0 and c["NON VÉRIFIÉ"] == 0 else (1 if c["FAIL"] else 2))

if __name__ == "__main__":
    main()
