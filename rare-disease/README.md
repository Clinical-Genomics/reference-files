# Rare disease

`rare-disease/region/grch38_cytosure_exclusionlist_encode_-1.0-.bed` was downloaded from [hg38-blacklist.v2.bed.gz](https://github.com/Boyle-Lab/Blacklist/raw/master/lists/hg38-blacklist.v2.bed.gz) (ENCODE/Boyle Lab blacklist), decompressed, and had the `chr` prefix stripped from the chromosome column to match CytoSure's naming convention.

## gnomAD regional missense constraint IGV tracks

`rare-disease/region/grch38_gnomad_v4.1.1_missense_constraint_regions.bb` and
`rare-disease/region/grch37_gnomad_v2.1.1_regional_missense_constraint.bb` are bigBed tracks for the
Scout IGV viewer. They show regions of a transcript with their missense observed/expected (O/E)
ratio, coloured by the cut-offs that Wang et al. (2026) calibrated against the ClinGen framework for ACMG
PP2 and BP1 ([bioRxiv 10.1101/2024.04.11.588920](https://www.biorxiv.org/content/10.1101/2024.04.11.588920)):

| O/E | Evidence | Colour |
|---|---|---|
| ≤ 0.36 | PP2 moderate | dark red |
| ≤ 0.59 | PP2 supporting | orange |
| 0.59–0.97 | none | grey |
| > 0.97 | BP1 supporting | light blue |
| > 1.23 | BP1 moderate | blue |

The cut-offs were calibrated on the v4.1.1 regions. The GRCh37 file uses the same colours for the
older v2.1.1 regions, which is an approximation. Regions span the genomic coordinates of their first
and last coding bases, so they include introns.

Sources, from the public gnomAD bucket `https://storage.googleapis.com/gcp-public-data--gnomad/`:

- GRCh38: `papers/2026-rmc/gnomad_v4.1.1_all_mcrs.tsv`, with gene symbols from
  `release/4.1.1/constraint/gnomad.v4.1.1.constraint_metrics.tsv.bgz`.
- GRCh37: `release/2.1.1/regional_missense_constraint/gnomAD_v2.1.1_transcripts_with_rmc.tsv`, plus
  `gnomAD_v2.1.1_transcripts_without_rmc.tsv` as one region per transcript, using the transcript
  coordinates in `release/2.1.1/constraint/gnomad.v2.1.1.lof_metrics.by_transcript.txt.bgz`.

Rebuild with the script and autoSql file in `rare-disease/region/missense_constraint/`, and the UCSC
`bedToBigBed` tool with UCSC `hg38.chrom.sizes` and `hg19.chrom.sizes` (`chr` prefix removed for
GRCh37). The committed files were built with `bedToBigBed` version 502 (bioconda
`ucsc-bedtobigbed=502`). The same version is available as a container:

```bash
singularity exec docker://quay.io/biocontainers/ucsc-bedtobigbed:502--ha7d8dd5_0-amd64 bedToBigBed ...
```

```bash
python build_missense_constraint_bed.py v4 gnomad_v4.1.1_all_mcrs.tsv gnomad.v4.1.1.constraint_metrics.tsv.bgz grch38.bed
bedToBigBed -type=bed9+6 -as=missense_constraint.as -tab grch38.bed hg38.chrom.sizes grch38_gnomad_v4.1.1_missense_constraint_regions.bb

python build_missense_constraint_bed.py v2 gnomAD_v2.1.1_transcripts_with_rmc.tsv gnomAD_v2.1.1_transcripts_without_rmc.tsv gnomad.v2.1.1.lof_metrics.by_transcript.txt.bgz grch37.bed
bedToBigBed -type=bed9+6 -as=missense_constraint.as -tab grch37.bed grch37.chrom.sizes grch37_gnomad_v2.1.1_regional_missense_constraint.bb
```
