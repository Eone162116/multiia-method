# multiia-method

**A preregistered multi-agent workflow for empirical inference under degeneracy: how to use several AI systems in research without letting them rescue a dead hypothesis.**

Working draft of a methods manuscript (v0.5.2-draft, December 2026), the protocol that governed its cases, and deterministic audit scripts. Not submitted, not peer reviewed; this repository is the only place it is published.

## The question

Generative AI makes another analysis almost free. That is a problem for inference: a null result can quietly trigger a new statistic, a benchmark can be selected with the classifier it later evaluates, and the archived script can drift from the code that produced the number. This project asks whether a multi-AI research workflow can be structured so that rejection, ambiguity and non-identifiability stay terminal outcomes instead of prompts for a rescue.

## Method

Generation and validation are separated; truth must come from an exogenous source where possible; degeneracy is tested by passing ordinary (null) models through the identical code and observational operator; stopping rules are frozen before data; and the executable path (code, inputs, seeds, environment, hashes) is part of the result.

## Results

| Case | Data | Preregistered outcome |
|---|---|---|
| Galaxy kinematics | MaNGA DR17, 195 disc galaxies | Observed median n_g = +0.766 (95 % CI [+0.617, +0.985]). An ordinary disc with no intrinsic gradient, forward-modelled through the same pipeline, gives +0.752. Claim **closed as non-identifiable**, not rescued. The companion paper was rejected by MNRAS. |
| Particle physics benchmark | CMS open dimuon data | First benchmark **rejected before analysis** as circular; corrected exogenous benchmark passed 3/3 constraints. |
| Exoplanet candidate | TESS TOI 7698.01 | Frozen verdict SURVIVE; **pending** external adjudication, not counted as evidence. |
| Gravitational waves | GWOSC O4b strain, PyCBC matched filter | **Failed** its transfer criterion; failure accepted, no post hoc rescue. |

What this supports is narrow: not that one method transfers across domains (it did not), but that the workflow kept every outcome, including its own failures, auditable. Section 1.2 of the manuscript lists every application of the protocol, including those not retained.

## What is in the repository

- `manuscript/`: the draft (Markdown). Open items are marked `[TO CONFIRM]`, `[TO INSERT]`, etc.
- `protocol/`: protocol v2.2 FINAL (governed the principal cases) and v2.3 DRAFT (proposed revision, not frozen).
- `tools/audit-integrite/`: deterministic checks for DOIs, open-item markers and SHA-256 manifests.
- `SHA256SUMS.txt`: hashes of the manuscript, protocols and audit tools.
- `ERRATA.md`: corrections to hashed files, which are left unchanged so their hashes still verify.

## Reproduce / check

```bash
python tools/audit-integrite/audit_sha.py SHA256SUMS.txt        # 7 PASS expected
python tools/audit-integrite/audit_marqueurs.py manuscript/*.md  # lists open [TO ...] items
```

The case analyses themselves (MaNGA, CMS, TESS, GWOSC) are not yet published.

## Caveats a reader should know

The protocol history is not linear: an amendment of 29 July 2026 was merged only on 9 November 2026, after the principal cases were closed. All work was designed by one author and executed with several AI systems (declared in the manuscript). Nothing has been independently reproduced.

## Author

Enguerrand Michon, independent researcher, Lyon. Profile: [github.com/Eone162116](https://github.com/Eone162116).

## Licence

Text (manuscript, protocols, README): [CC BY 4.0](LICENSE). Code in `tools/`: [MIT](tools/audit-integrite/LICENSE).
