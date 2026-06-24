# MATS Application — Part 2

**Note:** This is my response to Part 2 of the DNA Sequence Screening Exercise.

---

## Overview

In Part 1, I outlined the following investigation steps:

1. Inspect the sequence (GC/AT content, codon usage, ORF detection) to look for signs of recoding or synthetic design.
2. Translate the DNA across six frames and identify the main clean coding stretch.
3. Search the resulting protein using homology tools such as BLASTp.
4. If no clear match, use structure-based methods (e.g. ESMFold + Foldseek) and domain detection (HMMER/InterPro) to identify function.

For this quick demo, I implemented the first three steps using a short Python script with Biopython.

---

## Script

The complete script is available in this repository as [`screen.py`](screen.py).

It accepts the DNA sequence as input and performs:
- Composition analysis (length, GC/AT%, codon frequency table)
- Six-frame translation and identification of the primary open reading frame
- BLASTp search of the translated protein against NCBI’s `nr` database (when `NCBI_EMAIL` and optionally `NCBI_API_KEY` are provided as environment variables)

The script handles credentials securely via environment variables and gracefully degrades when network access or credentials are unavailable.

---

## Input

The mystery sequence (288 bp):

```
ATGAATCAACATAATACCCAAATCAATAAATTTATCTTTTTTAGTAGCTTCAGAATCATCAGTACCACCCCAATTCAATTTATCAACAATAATAGGACCAGCAACAGCAATAGCAACATATTCATCATTAGAAGCAGGAGAATTCAAAACAATACCAACAGCTTTTTTATTATCAGCAGTATTCCAAGTTTTACAAACAGCACCATTAGAATTACCTTTTTCACAATCACCAGCATGCAAATTATCAATACCAGAATTTTTATGAGATCTAATATGAACCAAACCCAT
```

---

## Outputs

### Composition Analysis
- Length: 288 bp
- GC content: 31.2%
- AT content: 68.8%
- Codon usage: Only **19 of 64** codons used, with strong bias  
  (top: ACC 10.4%, AAT/ATC/TTT/AGC/ATT ≈ 9.4% each)

### Open Reading Frame
- A single clean 96 aa ORF in forward frame +1 (offset 0)
- Starts with ATG, no internal stop codons within the sequence
- Protein sequence:  
  `MNQHNTQINKFIFFSSFRIISTTPIQFINNNRTSNSNSNIFIIRSRRIQNNTNSFFIISSIPSFTNSTIRITFFTITSMQIINTRIFMRSNMNQTH`

### Protein Homology Search (BLASTp vs nr)
- No significant hits returned.

---

## Conclusion

The sequence displays several of the features I described in Part 1 as potential indicators of a disguised sequence:

- Unusually high AT content (68.8%)
- A single clean, long open reading frame starting at the 5' end
- Extreme codon bias (only 19 codons used)

Despite these signals, BLASTp of the translated protein returned no matches in NCBI’s nr database.

Per the logic in Part 1: when there is no homology match, the sequence could be either an unusual uncatalogued natural sequence or a known hazard that has been recoded using synonymous codons. The compositional anomalies are consistent with the latter possibility, but homology-based screening alone is insufficient to distinguish between the two cases.

This outcome demonstrates the core limitation I identified in Part 1: nucleotide-level screening is brittle to synonymous codon swaps, and even protein-level BLAST can fail to detect a disguised hazard.

Additional steps from my Part 1 approach (structure-based search with ESMFold + Foldseek, or domain detection with HMMER/InterPro) would be the logical next actions if this were a real screening decision.

---

**Repository:** This file, the script, and raw run details are available at the root of this repository.

**No credentials** are included in any file.