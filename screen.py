#!/usr/bin/env python3
"""DNA sequence screening exercise - Part 2.

Self-contained script using Biopython for:
1. Composition analysis (offline)
2. Six-frame translation + ORF identification (offline)
3. BLASTp on the translated ORF protein (network)
4. Summary report

Run: python screen.py
BLAST step requires NCBI_EMAIL (and optionally NCBI_API_KEY) in env and internet.
"""

import os
from collections import Counter

from Bio import Entrez
from Bio.Blast import NCBIWWW, NCBIXML
from Bio.Seq import Seq
from Bio.SeqUtils import gc_fraction


SEQ = (
    "ATGAATCAACATAATACCCAAATCAATAAATTTATCTTTTTTAGTAGCTTCAGA"
    "ATCATCAGTACCACCCCAATTCAATTTATCAACAATAATAGGACCAGCAACAG"
    "CAATAGCAACATATTCATCATTAGAAGCAGGAGAATTCAAAACAATACCAACA"
    "GCTTTTTTATTATCAGCAGTATTCCAAGTTTTACAAACAGCACCATTAGAAT"
    "TACCTTTTTCACAATCACCAGCATGCAAATTATCAATACCAGAATTTTTATG"
    "AGATCTAATATGAACCAAACCCAT"
)


def main():
    print("DNA Sequence Screening Tool - Mystery Sequence Investigation")
    print("=" * 70)

    seq = Seq(SEQ)

    # === Step 1: Composition analysis (offline) ===
    print("\n=== Step 1: Composition Analysis (offline) ===")
    length = len(seq)
    gc = gc_fraction(seq) * 100
    at = 100 - gc
    print(f"Sequence length: {length} bp")
    print(f"GC content: {gc:.1f}%")
    print(f"AT content: {at:.1f}%")

    codons = [str(seq[i:i + 3]) for i in range(0, length, 3)]
    codon_counts = Counter(codons)
    total_c = len(codons)
    print(f"\nCodon frequency table ({total_c} codons, {len(codon_counts)} unique):")
    for codon, count in codon_counts.most_common():
        pct = 100.0 * count / total_c
        print(f"  {codon}: {count:2d} ({pct:4.1f}%)")

    # === Step 2: Six-frame translation (offline) ===
    print("\n=== Step 2: Six-Frame Translation (offline) ===")
    print("Forward frames:")
    for i in range(3):
        frame_seq = seq[i:]
        if len(frame_seq) % 3 != 0:
            frame_seq = frame_seq[:-(len(frame_seq) % 3)]
        trans = frame_seq.translate()
        print(f"  Frame +{i+1} (offset {i}): {trans}")

    print("\nReverse-complement frames:")
    rc = seq.reverse_complement()
    for i in range(3):
        frame_seq = rc[i:]
        if len(frame_seq) % 3 != 0:
            frame_seq = frame_seq[:-(len(frame_seq) % 3)]
        trans = frame_seq.translate()
        print(f"  Frame -{i+1} (offset {i} on RC): {trans}")

    # Identify the primary ORF (starts at position 0 with ATG, longest clean frame)
    print("\nIdentified ORF:")
    orf_frame = "+1 (offset 0)"
    orf_prot = seq[0:].translate()
    has_internal_stop = "*" in str(orf_prot)
    print(f"  Frame: {orf_frame}")
    print(f"  Protein length: {len(orf_prot)} aa")
    print(f"  Contains stop codon(s): {has_internal_stop}")
    print(f"  Protein sequence: {orf_prot}")

    # === Step 3: BLASTp (network) ===
    print("\n=== Step 3: Protein Homology Search (BLASTp vs nr) ===")
    email = os.environ.get("NCBI_EMAIL")
    blast_hits = []
    ran_blast = False

    if not email:
        print("  NCBI_EMAIL environment variable is not set.")
        print("  To enable this step: export NCBI_EMAIL=your.email@institution.edu")
        print("  (Optionally also: export NCBI_API_KEY=your_key)")
        print("  Re-run in an environment with internet access.")
    else:
        Entrez.email = email
        api_key = os.environ.get("NCBI_API_KEY")
        if api_key:
            Entrez.api_key = api_key
        print(f"  Using NCBI_EMAIL={email}")
        print("  Running BLASTp (may take 30-120s)...")
        try:
            handle = NCBIWWW.qblast(
                program="blastp",
                database="nr",
                sequence=str(orf_prot),
                hitlist_size=5,
                expect=10,
            )
            blast_record = NCBIXML.read(handle)
            handle.close()
            ran_blast = True
            alignments = list(blast_record.alignments)
            print(f"  Returned {len(alignments)} alignment(s).")
            for aln in alignments[:5]:
                if not aln.hsps:
                    continue
                hsp = aln.hsps[0]
                ident_pct = (100.0 * hsp.identities / hsp.align_length
                             if hsp.align_length > 0 else 0.0)
                q_start = getattr(hsp, "query_start", 1)
                q_end = getattr(hsp, "query_end", len(orf_prot))
                q_cov = 100.0 * (q_end - q_start + 1) / len(orf_prot)
                blast_hits.append({
                    "title": aln.title,
                    "ident_pct": round(ident_pct, 1),
                    "query_cov": round(q_cov, 1),
                    "evalue": hsp.expect,
                })
            if blast_hits:
                for i, h in enumerate(blast_hits, 1):
                    print(f"  Hit {i}:")
                    print(f"    Title: {h['title']}")
                    print(f"    % identity: {h['ident_pct']}%")
                    print(f"    Query coverage: {h['query_cov']}%")
                    print(f"    E-value: {h['evalue']}")
            else:
                print("  No significant hits found.")
        except Exception as exc:
            print(f"  BLASTp call failed: {type(exc).__name__}: {exc}")
            print("  Step 3 must be run in an environment with network access (e.g. Colab).")
            print("  Steps 1-2 output above is complete and was computed locally.")

    # === Step 4: Summary ===
    print("\n=== Step 4: Summary Report ===")
    print("Composition:")
    print(f"  Length: {length} bp | GC: {gc:.1f}% | AT: {at:.1f}% | Unique codons: {len(codon_counts)}/64")
    stop_note = "yes" if has_internal_stop else "no"
    print(f"ORF identified in {orf_frame}: {len(orf_prot)} aa protein, starts with ATG, internal stop(s): {stop_note}")
    print(f"Protein: {orf_prot}")
    if not ran_blast or not email:
        print("BLASTp: SKIPPED (no NCBI_EMAIL or see errors above)")
    elif not blast_hits:
        print("BLASTp: No significant hits returned from nr.")
    else:
        print(f"BLASTp: {len(blast_hits)} hit(s) listed above.")
    print("\n--- End of output ---")


if __name__ == "__main__":
    main()
