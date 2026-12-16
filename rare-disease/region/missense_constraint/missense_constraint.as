table missenseConstraint
"gnomAD regional missense constraint, coloured by ClinGen-calibrated O/E bands"
    (
    string chrom;      "Chromosome"
    uint   chromStart; "Region start (0-based)"
    uint   chromEnd;   "Region end"
    string name;       "Gene and region missense O/E"
    uint   score;      "Unused"
    char[1] strand;    "Unused"
    uint   thickStart; "Same as chromStart"
    uint   thickEnd;   "Same as chromEnd"
    uint   reserved;   "Colour (itemRgb)"
    string evidence;   "ACMG band from the Wang et al. 2026 calibration"
    string gene;       "Gene symbol"
    string transcript; "Ensembl transcript"
    string obsExp;     "Observed / expected missense variants"
    string pValue;     "Chi-squared p-value of the region split"
    string coverage;   "Coverage of the region in gnomAD"
    )
