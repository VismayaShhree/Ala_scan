"""
Physicochemical descriptors and structure-activity correlations for the
antimicrobial peptides PN3 and PN5 and their alanine-scanning analogues.

Reproduces Supplementary Table S1 and the Spearman correlations reported in
the Results.

Usage
-----
    pip install -r requirements.txt
    python peptide_descriptors.py

Inputs
------
    cfu_counts.csv   viable counts, two replicates per peptide

Outputs
-------
    table_S1_properties.csv   descriptors for every peptide, with the change
                              from each native parent
    correlations.csv          Spearman rho and p for each descriptor change
                              against the change in log10 CFU
"""

import math

import numpy as np
import pandas as pd
import peptides
from Bio.SeqUtils.ProtParam import ProteinAnalysis
from scipy.stats import spearmanr

# --------------------------------------------------------------------------
# Peptide sequences
# --------------------------------------------------------------------------

PARENTS = {
    "PN3": "VQAAQAGDTKPIEV",
    "PN5": "VTDTSGKAGTTKISNV",
}

SUBSTITUTIONS = {
    "PN3": ["V1A", "Q2A", "Q5A", "D8A", "T9A", "K10A", "P11A", "I12A", "E13A", "V14A"],
    "PN5": ["V1A", "T2A", "D3A", "T4A", "S5A", "K7A", "T10A", "T11A", "K12A",
            "S14A", "N15A", "V16A"],
}

# Descriptor settings, stated here so they appear in the Methods.
# Stated explicitly rather than left to library defaults, because different
# pKa sets and hydrophobicity scales give materially different numbers.
# Peptides are treated as free acids: neither terminus is modified. If the
# synthesised peptides are C-terminally amidated, raise CHARGE_PK_SCALE
# results by one unit, or recompute with an amidation-aware tool.
PH = 7.4                        # pH for net charge
CHARGE_PK_SCALE = "Lehninger"   # pKa set for net charge
PI_PK_SCALE = "EMBOSS"          # pKa set for isoelectric point
HYDRO_SCALE = "KyteDoolittle"   # scale for GRAVY
MOMENT_SCALE = "Eisenberg"      # scale used internally by hydrophobic_moment
MOMENT_ANGLE = 100              # degrees per residue, alpha-helix
MOMENT_WINDOW = 11              # residues


def apply_substitution(sequence, code):
    """Return `sequence` with the single substitution given as e.g. 'D8A'."""
    wild_type, position, mutant = code[0], int(code[1:-1]), code[-1]
    if sequence[position - 1] != wild_type:
        raise ValueError(
            f"{code}: parent carries {sequence[position - 1]} at position {position}"
        )
    return sequence[:position - 1] + mutant + sequence[position:]


def descriptors(sequence):
    """Physicochemical descriptors for one peptide sequence."""
    pep = peptides.Peptide(sequence)
    analysis = ProteinAnalysis(sequence)
    helix, turn, sheet = analysis.secondary_structure_fraction()
    window = min(MOMENT_WINDOW, len(sequence))
    return {
        "length": len(sequence),
        "mw_da": round(pep.molecular_weight(), 1),
        "net_charge_ph74": round(pep.charge(pH=PH, pKscale=CHARGE_PK_SCALE), 2),
        "pi": round(pep.isoelectric_point(pKscale=PI_PK_SCALE), 2),
        "gravy": round(pep.hydrophobicity(scale=HYDRO_SCALE), 3),
        "hydrophobic_moment": round(
            pep.hydrophobic_moment(window=window, angle=MOMENT_ANGLE), 3
        ),
        "aliphatic_index": round(pep.aliphatic_index(), 1),
        "boman_index": round(pep.boman(), 2),
        "helix_fraction": round(helix, 3),
        "sheet_fraction": round(sheet, 3),
        "turn_fraction": round(turn, 3),
    }


def build_property_table():
    """Descriptors for both parents and all 22 alanine analogues."""
    rows = []
    for family, parent_sequence in PARENTS.items():
        rows.append({
            "family": family,
            "peptide": f"{family} (parent)",
            "sequence": parent_sequence,
            **descriptors(parent_sequence),
        })
        for code in SUBSTITUTIONS[family]:
            sequence = apply_substitution(parent_sequence, code)
            rows.append({
                "family": family,
                "peptide": f"{family}-{code}",
                "sequence": sequence,
                **descriptors(sequence),
            })
    table = pd.DataFrame(rows)

    # Change from each peptide's own native parent.
    changed = ["net_charge_ph74", "gravy", "hydrophobic_moment",
               "boman_index", "helix_fraction"]
    for family in PARENTS:
        mask = table["family"] == family
        is_parent = table["peptide"].str.contains(r"\(parent\)", regex=True)
        baseline = table.loc[mask & is_parent, changed].iloc[0]
        for column in changed:
            table.loc[mask, f"delta_{column}"] = (
                table.loc[mask, column] - baseline[column]
            ).round(3)
    return table


def log10_or_none(value):
    """log10 of a viable count; a count of zero has no log and is dropped."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return math.log10(value) if value > 0 else None


def build_activity_table(path="cfu_counts.csv"):
    """Mean log10 CFU per peptide and its change from the matching parent.

    PN3-T9A and PN3-I12A were assayed on the PN5 plate. They are referenced to
    the PN3 parent run on that same plate, not to the PN3 plate parent.
    """
    counts = pd.read_csv(path)
    mean_log = {}
    for _, row in counts.iterrows():
        logs = [log10_or_none(row["rep1_cfu_per_ml"]),
                log10_or_none(row["rep2_cfu_per_ml"])]
        logs = [value for value in logs if value is not None]
        if logs:
            mean_log[row["peptide"]] = (float(np.mean(logs)), len(logs))

    cross_plate = {"PN3-T9A", "PN3-I12A"}
    deltas = {}
    for peptide, (value, n) in mean_log.items():
        if "(parent" in peptide:
            continue
        if peptide in cross_plate:
            reference = mean_log["PN3 (parent, PN5 plate)"][0]
        elif peptide.startswith("PN3-"):
            reference = mean_log["PN3 (parent)"][0]
        else:
            reference = mean_log["PN5 (parent)"][0]
        deltas[peptide] = {"mean_log10_cfu": round(value, 3),
                           "n_replicates": n,
                           "delta_log10_cfu": round(value - reference, 2)}
    return pd.DataFrame(deltas).T.rename_axis("peptide").reset_index()


def correlate(table):
    """Spearman correlation of each descriptor change with the activity change."""
    paired = table.dropna(subset=["delta_log10_cfu"])
    results = []
    for column in ["delta_net_charge_ph74", "delta_gravy",
                   "delta_hydrophobic_moment", "delta_boman_index",
                   "delta_helix_fraction"]:
        rho, p_value = spearmanr(paired[column], paired["delta_log10_cfu"])
        results.append({"descriptor": column,
                        "spearman_rho": round(rho, 3),
                        "p_value": round(p_value, 4),
                        "n": len(paired)})
    return pd.DataFrame(results)


def main():
    properties = build_property_table()
    activity = build_activity_table()
    merged = properties.merge(activity, on="peptide", how="left")

    merged.to_csv("table_S1_properties.csv", index=False)
    correlations = correlate(merged)
    correlations.to_csv("correlations.csv", index=False)

    print(merged[["peptide", "sequence", "net_charge_ph74", "pi", "gravy",
                  "hydrophobic_moment", "boman_index", "helix_fraction",
                  "delta_log10_cfu"]].to_string(index=False))
    print()
    print(correlations.to_string(index=False))


if __name__ == "__main__":
    main()
