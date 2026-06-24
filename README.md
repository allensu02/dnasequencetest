# DNA Sequence Screening Exercise — MATS Application

This repository contains my submission for the MATS AI Safety Fellowship biosecurity DNA screening exercise.

**Main submission file:** [PART2.md](PART2.md)

**Other files:**
- [screen.py](screen.py) — the Python script
- [results.md](results.md) — full captured output + raw details
- [README.md](README.md) — this page

---

# DNA Sequence Screening Exercise (Part 2)

A minimal, self-contained demo script for investigating a mystery DNA sequence
as a biosecurity screening officer at a DNA synthesis company.

The company's internal nucleotide-level screen returned no close matches.
This tool performs:

1. Offline composition analysis (length, GC/AT%, codon frequencies) — surfaces
   signals such as AT-richness or strong codon bias that can indicate recoding.
2. Offline six-frame translation + identification of the primary open reading frame
   (the clean start-to-end / start-to-stop translate).
3. Network BLASTp of the translated protein against NCBI nr (when enabled).
4. A concise raw-output summary.

The intellectual point of the exercise: nucleotide homology is brittle to
synonymous codon swaps. Protein-level search can still surface homology even
when the DNA sequence itself was disguised.

## Requirements

- Python 3
- Biopython

```bash
pip install -r requirements.txt
```

## Running

```bash
python screen.py
```

**Steps 1 and 2 always run locally with no network or credentials.**

## BLASTp step (Step 3)

BLASTp requires both:

- Internet access (the call goes to NCBI)
- `NCBI_EMAIL` (and optionally `NCBI_API_KEY`) set in the environment

```bash
export NCBI_EMAIL=your.name@institution.edu
export NCBI_API_KEY=your_ncbi_key   # optional but recommended for higher limits
python screen.py
```

- Do **not** hard-code credentials in the script or commit them.
- The script reads the values from the environment and refuses to call BLAST
  if `NCBI_EMAIL` is unset (it will still complete steps 1-2 and the report).
- If the network call fails (no internet, timeout, etc.), the script catches the
  error, prints a clear message, and still emits full output for steps 1-2.

## Output

The script prints four clearly labeled sections with raw numbers and results only.
Interpret the evidence yourself for any flag / no-flag decision.

## Files

- `screen.py` — the complete runnable script (four steps in order)
- `results.md` — command + captured terminal output + draft conclusion (for your application)
- `requirements.txt`
- `.gitignore` — excludes `.env*`, API keys, virtualenvs, caches, etc.

## GitHub push (after you create the repo)

```bash
git remote add origin https://github.com/<yourname>/<your-repo>.git
git push -u origin main
```

(Use the exact URL of the repo you create.)

## Notes for the fellowship exercise

- This is a quick demo, not a production screening pipeline.
- Focus on the process and the limitation of pure nucleotide screening.
- The script deliberately does **not** render a final yes/no flag decision.

---

## For Reviewers

If you are reviewing this for the MATS application, please start with **[PART2.md](PART2.md)**.

The full script is in `screen.py`. Raw terminal output from the run is in `results.md`.
