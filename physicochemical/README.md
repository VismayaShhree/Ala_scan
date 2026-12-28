# Physicochemical analysis of antimicrobial peptides PN3 and PN5

Code and data reproducing the physicochemical descriptors and the
structure-activity correlations reported for PN3, PN5 and their
alanine-scanning analogues.

## Contents

| File | Description |
| --- | --- |
| `peptide_descriptors.py` | Calculates every descriptor and runs the correlations |
| `cfu_counts.csv` | Viable counts, two biological replicates per peptide |
| `requirements.txt` | Pinned package versions |

Running the script writes `table_S1_properties.csv` and `correlations.csv`.

## Running it

    pip install -r requirements.txt
    python peptide_descriptors.py

## Method

Descriptors are calculated with `peptides` 0.5.0 and Biopython 1.89.
Net charge at pH 7.4 uses the Lehninger pKa set and isoelectric point the
EMBOSS set. GRAVY uses the Kyte-Doolittle scale; the hydrophobic moment uses
the Eisenberg scale over an 11-residue window at a 100 degree angle. Helix,
sheet and turn fractions use the Chou-Fasman residue classification.

All peptides are treated as free acids with unmodified termini. A
C-terminally amidated peptide carries one more positive charge than the value
reported here, so confirm the terminal chemistry of the synthesised material
before comparing these numbers with another calculation.

Activity is the change in mean log10 CFU/mL relative to the native parent.
A count of zero has no logarithm and is excluded from the mean, so some
peptides rest on a single replicate. PN3-T9A and PN3-I12A were assayed on the
PN5 plate and are referenced to the PN3 parent run on that same plate.
PN3-K10A, PN3-P11A and PN5-K12A were not assayed and carry no activity value.

Correlations are Spearman rank over the 19 analogues with matched counts,
pooling both peptide series.

## Citation

<add the paper once it is published>

## Licence

<choose one, for example MIT for the code and CC BY 4.0 for the data>
