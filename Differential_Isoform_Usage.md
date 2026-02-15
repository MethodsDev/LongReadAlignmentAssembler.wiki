# Differential Isoform Usage

Method for differential isoform usage testing inspired by 

    Jogelkar et al. (2021) "A spatially resolved brain region- and cell type-specific isoform 
    atlas of the postnatal mouse brain" Nature Communications, volume 12, Article number: 463
    https://www.nature.com/articles/s41467-020-20343-5

which we extended here with reciprocal delta-pi testing, cell detection fraction filtering, and additional quality control criteria.

## Differential splice pattern usage

To detect differential splice pattern usage, we evaluate the splice-pattern collapsed cell expression matrix, which is ideally annotated for gene symbols.

Prep the data for analysis of differential isoform usage. This computes cell-cluster expression matrices and evaluates what fractions of cells in each cluster are expressing isoforms.

      util/sc/diff_iso_usage/prep_sparse_matrix_for_diff_iso_usage_analysis.py  \
            --sparseM_dir LRAA.sc^splice_pattern-sparseM \
            --clusters cell_clusters.tsv \
            --gene_transcript_splicehash LRAA.gene_transcript_splicehashcode.withGeneSymbols.tsv

The above cell_clusters.tsv file is formatted like so:

    x
    AAACAACGACAGTCTA        3
    AAACACCTGCTTCCAC        0
    AAACACCTGGAGGAGG        5
    AAACACCTGGTACCTA        4
    AAACACCTGTCTGGCG        2
    AAACACGCTAACCTAC        6
    AAACACGCTACAAAGT        11
    ...

with just cell barcode and cluster ID. The header line just has a single 'x' - it's an R thing.

The 'LRAA.gene_transcript_splicehashcode.withGeneSymbols.tsv' file was generated earlier as part of process involving [gene symbol integration for the sparse matrices](https://github.com/MethodsDev/LongReadAlignmentAssembler/wiki#optional-incorporate-gene-symbols-into-sparse-matrices-and-gtf-files).

Now, test for differential isoform usage:

      util/sc/diff_iso_usage/sc_pseudobulk_test_isoform_DiffUsage.py \
          --resources_dir LRAA.sc^splice_pattern-sparseM.resources \
          --top_isoforms_each 1 \
          --min_delta_pi 0.1 \
          --reciprocal_delta_pi \
          --ignore_unspliced \
          --min_cell_fraction 0.05 \
          --splice_hashcode_id_mappings ../data/PBMCs_pbio.gene_transcript_splicehashcode.withGeneSymbols.tsv   \
          --output_prefix LRAA.sc^splice_pattern.top_only_w_recip_delta_pi.minCF0.05 \
          --CPU 11 

>grouping happens by the gene_id by default. Include '--group_by_feature gene_symbol' to group by the annotated gene symbol instead.

The above settings require that an isoform switches by at least a gene-level isoform fraction (pi) of 0.1 between cell clusters, evaluates only the top expressed isoform in a cluster, and requires that the alternative isoform that is switching also shift in usage by at least 0.1 isoform fraction. At least 5% of the cells in the cluster must be expressing the dominant isoform in the cluster.


## Differential termini (TSS, TES) usage

For testing differential transcriptional start site (TSS) or end site (TES), we use the isoform sparse matrix (not collapsed by splice pattern as in the above!).

First prep the data for differential isoform testing like so:

    util/sc/diff_iso_usage/prep_sparse_matrix_for_diff_iso_usage_analysis.py \
         --sparseM_dir LRAA.sc^isoform-sparseM \
         --clusters cell_clusters.tsv  \
         --gene_transcript_splicehash LRAA.gene_transcript_splicehashcode.withGeneSymbols.tsv

>see documentation at top for an explanation of what the prep step yields and formatting of the cell clusters file.

Now test for differential isoform usage:

     util/sc/diff_iso_usage/sc_pseudobulk_test_isoform_DiffUsage.py \
          --resources_dir LRAA.sc^isoform-sparseM.resources \
          --top_isoforms_each 1 \
          --min_delta_pi 0.1 \
          --reciprocal_delta_pi 
          --ignore_unspliced \
          --min_cell_fraction 0.05 \
          --splice_hashcode_id_mappings LRAA.gene_transcript_splicehashcode.withGeneSymbols.tsv \
          --output_prefix LRAA.sc^isoform.top_only_w_recip_delta_pi.minCF0.05 \
          --CPU 11

>grouping happens by the gene_id by default. Include '--group_by_feature gene_symbol' to group by the annotated gene symbol instead.

The above tests for all cases of dominant isoform switiching between cell clusters. For cases where the isoforms are differentially spliced, this test is less powerful than the one at top where splice patterns are first collapsed and counts are aggregated according to splice patterns, so use that instead for splice pattern switching.  To identify cases where the isoform switching involves identical splice patterns but alternative TSS or TES usage, explore those examples in the output where both isoforms have identical splice pattern hash codes assigned.

# Visualizing best examples

We have a Rmd notebook that shows how we explore the results generated here including various plots for visualization differences: [sc_diff_SplicePattern_usage_analysis.Rmd](https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/main/util/sc/notebook_templates/sc_diff_SplicePattern_usage_analysis.Rmd)

Note, additional segmented gtf files are needed to generate some of the visualizations.  You can generate the segmented gtfs for the isoforms and splice pattern collapsed gtfs using:

    util/segment_LRAA_GTF_by_shared_exon_intervals.py  \
          --gtf LRAA.withGeneSymbols.gtf \
          --output_gtf LRAA.withGeneSymbols.segmented.gtf

Just run that on each of the gtf files that have been annotated with gene symbols earlier.



