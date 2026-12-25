# Ala_scan

Draws an alanine-scan figure for a peptide, in your web browser or in a Jupyter notebook.

Type in a peptide sequence and the tool swaps each residue for alanine, one position at a time. Every variant is drawn as a row of circles coloured by amino acid class, with each row labelled by its substitution (for example D8A). The figure is saved as a 600 dpi TIFF, ready for a paper.

**[Open the tool](https://vismayashhree.github.io/Ala_scan/ala_scan.html)** (nothing to install)

![Example alanine-scan figure](ala_scan.png)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/VismayaShhree/Ala_scan/blob/main/Alanin_sca.ipynb)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23483270.svg)](https://doi.org/10.5281/zenodo.23483270)

## Use the web tool

1. Open **[the Alanine Scan tool](https://vismayashhree.github.io/Ala_scan/ala_scan.html)**.
2. **Sequence:** type your peptide in one-letter codes, e.g. `VQAAQAGDTKPIEV`.
3. **Peptide name:** e.g. `PN3`. This becomes the title and file name.
4. **Don't swap:** residues to leave as they are. The default is `G, I`. Clear the box to scan every residue.
5. **Original row label:** `WT` by default. You can type `Native` instead.
6. Click **Save TIFF** or **Save PNG**. The figure is saved at 600 dpi.

The figure is made on your own computer, and your sequence is not sent anywhere. To use the tool offline, download `ala_scan.html` from this page and double-click it. Use a recent version of Chrome, Edge, Firefox or Safari.

## Run the notebook in Google Colab

Click the **Open in Colab** badge above. You only need a Google account.

1. In the first code cell, type your sequence and a name for the peptide.
2. Choose **Runtime → Run all**.
3. The last cell downloads the figure to your computer.

## Notebook settings

All settings are in the first code cell.

| Setting | What it does | Default |
|---|---|---|
| `original_sequence` | Your peptide, one-letter codes | `"VQAAQAGDTKPIEV"` |
| `peptide_name` | Figure title and file name | `"PN3"` |
| `skip_residues` | Residues not swapped to alanine | `["G", "I"]` |
| `show_title` | Show the peptide name above the figure | `True` |
| `original_label` | Label for the original row, e.g. `"WT"` or `"Native"` | `"WT"` |
| `show_labels` | Show row labels such as WT, D8A | `True` |
| `file_format` | `"tif"` or `"png"` | `"tif"` |
| `dpi` | Image resolution | `600` |

Glycine and isoleucine are skipped by default because swapping them to alanine usually changes little. Set `skip_residues = []` to scan every residue. Residues that are already alanine are always skipped.

## Colour scheme

| Class | Residues | Colour |
|---|---|---|
| Polar | N, C, Q, S, T, Y | Purple |
| Non-polar | A, V, L, I, M, F, P, G, W | Orange |
| Anionic | D, E | Red |
| Cationic | R, H, K | Green |

## Run the notebook on your computer

You need Python 3.10 or newer.

```bash
git clone https://github.com/VismayaShhree/Ala_scan.git
cd Ala_scan
pip install -r requirements.txt
jupyter notebook Alanin_sca.ipynb
```

## Citation

If you use this tool or notebook, please cite the archived code:

> Lokesh, Dhanashree (2026). Ala_scan: alanine-scan visualisation notebook. Zenodo. https://doi.org/10.5281/zenodo.23483270

The associated article is in preparation.

## License

MIT. See [LICENSE](LICENSE).
