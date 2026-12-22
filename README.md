# reference-files

Small reference files

This repository is for storing small custom reference files created locally.

## rare-disease

File provenance for select files is tracked in the rare-disease [README](rare-disease/README.md).

### annotation

[VCFanno](https://github.com/brentp/vcfanno/) config, lua and specifically converted files (malformated CADD).

### disease_loci

Definition files for callers, currently extensions to [ExpansionHunter](https://github.com/Illumina/ExpansionHunter/tree/master/variant_catalog), mirrored and archived from our [Stranger](https://github.com/moonso/stranger) resource [variant catalogs](https://github.com/moonso/stranger/tree/master/stranger/resources).

### frequency

Frequency type small references. Currently GenBank haplogroups.

### gene_panel

Manual edits and archive exports to gene panel realated files, bed and tsv.

### rank_model

[Genmod](https://github.com/moonso/genmod) model files, divided into SV and SNV/indel type of variants. See [Genmod documentation](http://moonso.github.io/genmod/).

### region

Region type small reference files, mostly BED. vcf2cytosure difficult region exclusion files, cytoband definitions, repeat element locations, manta call regions.

## cancer

### Somalier

Somalier sites files mirrored from [v0.2.16](https://github.com/brentp/somalier/releases/tag/v0.2.16)

## nallo

See Nallo [README](nallo/README.md).


## CI checks

### Rank model version check

Pull requests that modify an existing rank model (`**/rank_model/*.ini`) must also update the `version` under `[Version]` in that file. Newly added files are not checked. If a change does not warrant a version bump (e.g. fixing a comment), add the `skip-version-check` label to the PR to bypass the check.
