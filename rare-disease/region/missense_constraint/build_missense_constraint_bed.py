#!/usr/bin/env python3
"""Convert gnomAD regional missense constraint tables to coloured BED9+ files for IGV.

Each region is coloured by the missense O/E cut-offs that Wang et al. (2026) calibrated against
the ClinGen framework (bioRxiv 10.1101/2024.04.11.588920):

    O/E <= 0.36  PP2 moderate
    O/E <= 0.59  PP2 supporting
    O/E >  1.23  BP1 moderate
    O/E >  0.97  BP1 supporting
    otherwise    no evidence

The cut-offs were calibrated on the gnomAD v4.1.1 regions (GRCh38). The GRCh37 file is built
from the older gnomAD v2.1.1 regions with the same colours, which is an extrapolation.

Usage:
    build_missense_constraint_bed.py v4 MCRS_TSV CONSTRAINT_TSV_BGZ OUT_BED
    build_missense_constraint_bed.py v2 WITH_RMC_TSV WITHOUT_RMC_TSV V2_CONSTRAINT_TXT_BGZ OUT_BED

For v2, transcripts without regional constraint are added as one region spanning the whole
transcript, using coordinates from the v2.1.1 per-transcript constraint table.

Convert the output with bedToBigBed -type=bed9+6 -as=missense_constraint.as -tab.
"""

import csv
import gzip
import sys
from decimal import ROUND_CEILING, Decimal

# (max O/E, label, itemRgb), checked in order. The last band catches everything above 1.23.
BANDS = [
    (0.36, "PP2 moderate (O/E <= 0.36)", "178,24,43"),
    (0.59, "PP2 supporting (O/E <= 0.59)", "239,138,98"),
    (0.97, "No evidence (O/E 0.59-0.97)", "160,160,160"),
    (1.23, "BP1 supporting (O/E > 0.97)", "103,169,207"),
    (float("inf"), "BP1 moderate (O/E > 1.23)", "33,102,172"),
]


def band(oe: float) -> tuple[str, str]:
    for max_oe, label, rgb in BANDS:
        if oe <= max_oe:
            return label, rgb
    raise ValueError(oe)


def bed_line(chrom, start_1based, end, gene, transcript, obs, exp, oe, p_value, coverage):
    """Return a BED9+6 line. Input coordinates are 1-based inclusive, oe is the O/E as given.

    The O/E in the name is rounded up to two decimals, so that it agrees with the band at the
    cut-offs: 0.3604 is shown as 0.37, not as a 0.36 coloured as PP2 supporting.
    """
    label, rgb = band(float(oe))
    start = start_1based - 1
    name = f"{gene} O/E {Decimal(oe).quantize(Decimal('0.01'), rounding=ROUND_CEILING)}"
    return "\t".join(
        [
            chrom,
            str(start),
            str(end),
            name,
            "0",
            ".",
            str(start),
            str(end),
            rgb,
            label,
            gene,
            transcript,
            f"{obs} / {exp:.1f}",
            "no regional split" if p_value is None else f"{p_value:.3g}",
            coverage,
        ]
    )


def read_tx2gene(constraint_tsv_bgz: str) -> dict[str, str]:
    with gzip.open(constraint_tsv_bgz, "rt") as handle:
        return {row["transcript"]: row["gene"] for row in csv.DictReader(handle, delimiter="\t")}


def v4_lines(mcrs_tsv: str, constraint_tsv_bgz: str):
    tx2gene = read_tx2gene(constraint_tsv_bgz)
    with open(mcrs_tsv) as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            yield bed_line(
                chrom=row["chr"],
                start_1based=int(row["region_start"]),
                end=int(row["region_end"]),
                gene=tx2gene[row["transcript"]],
                transcript=row["transcript"],
                obs=int(row["region_obs"]),
                exp=float(row["region_exp"]),
                oe=row["region_oe"],
                p_value=float(row["region_oe_chisq_p"]),
                coverage="high" if row["is_high_coverage"] == "true" else "low (AN < 90%)",
            )


def v2_lines(with_rmc_tsv: str, without_rmc_tsv: str, constraint_txt_bgz: str):
    yield from v2_rmc_lines(with_rmc_tsv)
    yield from v2_no_rmc_lines(without_rmc_tsv, constraint_txt_bgz)


def v2_no_rmc_lines(without_rmc_tsv: str, constraint_txt_bgz: str):
    with gzip.open(constraint_txt_bgz, "rt") as handle:
        spans = {
            row["transcript"]: (
                row["chromosome"],
                int(row["start_position"]),
                int(row["end_position"]),
            )
            for row in csv.DictReader(handle, delimiter="\t")
        }
    with open(without_rmc_tsv) as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            chrom, start, end = spans[row["transcript"]]
            yield bed_line(
                chrom=chrom,
                start_1based=start,
                end=end,
                gene=row["gene_name"],
                transcript=row["transcript"],
                obs=int(row["obs"]),
                exp=float(row["exp"]),
                oe=row["oe"],
                p_value=None,
                coverage="not reported",
            )


def v2_rmc_lines(rmc_tsv: str):
    with open(rmc_tsv) as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            chrom, first = row["start_coordinate"].split(":")
            chrom_stop, second = row["stop_coordinate"].split(":")
            assert chrom == chrom_stop, row
            start, end = sorted((int(first), int(second)))
            yield bed_line(
                chrom=chrom,
                start_1based=start,
                end=end,
                gene=row["gene_name"],
                transcript=row["transcript"],
                obs=int(row["obs"]),
                exp=float(row["exp"]),
                oe=row["oe"],
                p_value=float(row["p_value"]),
                coverage="not reported",
            )


def main(argv: list[str]) -> None:
    version, *paths = argv
    if version == "v4":
        mcrs_tsv, constraint_tsv_bgz, out_bed = paths
        lines = v4_lines(mcrs_tsv, constraint_tsv_bgz)
    elif version == "v2":
        with_rmc_tsv, without_rmc_tsv, constraint_txt_bgz, out_bed = paths
        lines = v2_lines(with_rmc_tsv, without_rmc_tsv, constraint_txt_bgz)
    else:
        sys.exit(__doc__)

    def sort_key(line):
        chrom, start, end = line.split("\t")[:3]
        return chrom, int(start), int(end)

    with open(out_bed, "w") as out:
        for line in sorted(lines, key=sort_key):
            out.write(line + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
