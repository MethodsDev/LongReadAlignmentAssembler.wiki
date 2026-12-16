# Predicting coding regions (ORFs) in LRAA isoforms

LRAA reports isoform structures, not proteins. To find the coding region of each isoform, LRAA includes an ORF prediction step built on [pyTransdecoder](https://github.com/TransDecoder/PyTransDecoder) (pyTD), the Python port of [TransDecoder](https://github.com/TransDecoder/TransDecoder). It works on any LRAA GTF: de novo, reference-guided, quant-only, or the final GTF of the single-cell workflow.

> This page describes the pyTD version of the ORF pipeline. It is on the LRAA `devel` branch now and will be in the next release; the `lraa-orf:latest` image already runs it. Earlier releases of the workflow and script ran TransDecoder v6, with other options and defaults (minimum length 100, every ORF per isoform, no start refinement).

## What it does

1. **Isoform sequences.** `gffread` writes the spliced sequence of each isoform in the GTF, oriented on the isoform's strand and named by its `transcript_id`.
2. **ORF prediction.** pyTD finds candidate ORFs on those sequences and scores them with a coding model it trains on the input. It keeps an ORF when its target-decoy q-value is at most 0.05, or when it has a homology hit (optional: diamond or blastp against a protein FASTA, and/or hmmsearch against Pfam). It then refines start codons and reports the single best ORF per isoform.
3. **Genome coordinates.** pyTD maps each ORF back to the genome through the isoform structures in the GTF. The genome BED12 is sorted, bgzipped and tabix-indexed for IGV and region queries.

LRAA isoforms are stranded, so by default only the isoform's own strand is searched.

## Running it on Terra or another WDL engine

Use the workflow [WDL/LRAA-ORF-prediction.wdl](https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/devel/WDL/LRAA-ORF-prediction.wdl), also on Dockstore as [LRAA-ORF-prediction](https://dockstore.org/workflows/github.com/MethodsDev/LongReadAlignmentAssembler/LRAA-ORF-prediction?tab=info). Until the next release, choose the `devel` version there: the `main` version still has the TransDecoder-era inputs. It runs in the `us-central1-docker.pkg.dev/methods-dev-lab/lraa/lraa-orf` image, which has pyTD, gffread, diamond, blastp and hmmer.

Required inputs:

| input | meaning |
|---|---|
| `sample_id` | prefix of the output files |
| `input_gtf` | LRAA isoforms (GTF) |
| `genome_fasta` | the genome the GTF is on |

Optional inputs, with their defaults:

| input | default | meaning |
|---|---|---|
| `min_prot_length` | 50 | minimum protein length (amino acids) |
| `max_qvalue` | 0.05 | keep ORFs without homology support whose target-decoy q-value is at most this |
| `retain_multiple_orfs` | false | report every non-overlapping ORF that passes, not just the best one per isoform |
| `complete_orfs_only` | false | keep only ORFs with both a start and a stop codon |
| `no_refine_starts` | false | skip start-codon refinement |
| `both_strands` | false | also search the reverse complement of each isoform |
| `preset` | none | use a bundled pyTD model (e.g. `mammal`) instead of training on the input; pyTD recommends this for fewer than about 1,000 isoforms |
| `cpu` | 4 | worker processes for ORF scoring (results do not depend on it) |
| `blast_search_pep` | none | protein FASTA for the homology search (e.g. GENCODE or UniProt proteins); ORFs with a hit are kept whatever their q-value, and hits help place start codons |
| `blast_tool` | `diamond` | `diamond` or `blastp` |
| `blast_evalue` | 1e-5 | e-value cutoff for a homology hit |
| `blast_threads` | 4 | threads for the homology search |
| `pfam_search_db` | none | Pfam HMM file; ORFs with a Pfam domain are kept |
| `docker` | `lraa-orf:latest` | image |

Outputs:

| output | file |
|---|---|
| `genome_gff3` | ORFs in genome coordinates (gene, mRNA, exon, CDS, five_prime_UTR and three_prime_UTR features) |
| `genome_bed_gz`, `genome_bed_tbi` | the same as an indexed BED12 |
| `transdecoder_pep`, `transdecoder_cds` | protein and coding sequences |
| `transdecoder_gff3`, `transdecoder_bed` | ORFs in isoform (cDNA) coordinates |
| `blastp_outfmt6` | homology hits (when `blast_search_pep` is given), gzipped |
| `pfam_domtblout` | Pfam hits (when `pfam_search_db` is given) |
| `transdecoder_dir_tar_gz` | pyTD's working directory (training ORFs, decoy q-values, search database) |

The output names keep TransDecoder's `*.transdecoder.*` naming, which pyTD also uses.

Each ORF is named `<transcript_id>.p<N>`. Its header in the `.pep` file gives its type (`complete`, `5prime_partial`, `3prime_partial` or `internal`), score, length, and position on the isoform:

    >ISOFORM_ID.p1 GENE.ISOFORM_ID~~ISOFORM_ID.p1 ORF type:complete (+),score=4.53 len:80 ISOFORM_ID:758-1000(+)

## Running it locally

With pyTD and gffread installed (`pip install pytransdecoder`; for homology also diamond or blastp, and hmmer for Pfam):

    util/LRAA_isoforms_to_ORFs.py \
        --genome genome.fasta \
        --gtf LRAA.gtf \
        --output_prefix sample_name \
        --blast_search_pep proteins.fasta --blast_threads 8 --cpu 8

The command-line options match the WDL inputs above (`--min_prot_length` / `-m`, `--max_qvalue`, `--retain_multiple_orfs`, `--complete_orfs_only`, `--no_refine_starts`, `--both_strands`, `--preset`, `--cpu`, `--blast_search_pep`, `--blast_tool`, `--blast_evalue`, `--blast_threads`, `--pfam_search_db`). Use `--pytd_exe` if `pyTransdecoder` is not on your PATH. Steps that finished are checkpointed in `__chckpts/`, so a rerun resumes where it stopped.
