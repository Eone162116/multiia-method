# Errata

Corrections to files in this repository that are frozen or hashed in `SHA256SUMS.txt`. The original files are left unchanged, so their hashes still verify; the corrections below take precedence.

## E1 (19 December 2026): two preregistrations conflated in the protocol files

**Where.** `protocol/protocole_recherche_multiIA_v2.2_FINAL_2026-08-31.md`, line 212 ("Exception de provenance prereg"), and the same paragraph in `protocol/protocole_recherche_multiIA_v2.3_DRAFT_2026-11-09.md`, line 243, read together with the v2.3 provenance update at line 131.

**What is wrong.** These paragraphs say that the original artefact `PREREG_baseline_L0_ng_v1.md` was expected under the SHA-256 prefix `2a64a52a…`. That prefix belongs to a different file, `PREREG_controls_L0_v1.md`, the preregistration of the confirmatory controls C1–C3 (full hash `2a64a52aa20fc92669681a182ad2f16325daf2c109f3e56886527e61bddc6104`). The manuscript (section 3.2) attributes it correctly. Because of the conflation, the v2.3 update at line 131, which lifts the provenance exception for the controls preregistration, can be read as if the B2 preregistration had been recovered. It has not.

**Correct record.**

- `PREREG_controls_L0_v1.md` (C1–C3): recovered on 31 August 2026 and verified by its full hash. Its exception is lifted, as v2.3 states.
- `PREREG_baseline_L0_ng_v1.md` (the B1/B2/B3 rule of the forward-model test): **still missing**. It was written and frozen in an AI working environment on 27 August 2026 at 06:41:23 UTC, and only the analysis module was exported. Its full SHA-256, recorded at freeze time in the author's notes, is `1025fc9ec394da4e8b5a0329879e8bb8060d146e5c47d2c34996ba393e91490b`. No file with that hash has been found. The module frozen at the same time, `instrumental_baseline_ng.py`, SHA-256 `cbfadce2211431a5b8510a415471310e1c5ee9c16e8620f5d65f3b3c3701eeac`, matches its recorded hash; its header declares conformity with that preregistration.
- The dated working log of 27 August 2026 states the B1/B2/B3 rule before the calibration and baseline runs (06:54 to 06:57 UTC). This supports the prospective ordering of rule and run; it does not prove the exact content of the missing file.

**Consequence.** The B2 verdict stands as recorded, with a permanent provenance exception for its preregistration, as v2.2 FINAL already concluded. Only the attribution of the hash changes.
