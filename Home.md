# LRAA - Long Read Alignment Assembler

<img src="images/LRAA_logo_blue.png" width=600 alt="lraa logo" />


Isoform discovery and quantification based on long read isoform sequence alignments (PacBio or ONT). 

LRAA has three modes, described below:

- De novo (reference annotation-free) isoform identification and quantification
- Reference-guided isoform detection and quantification
- Isoform expression quantification only

>LRAA also includes functionality to annotate reads or isoform structures according to SQANTI3-like categories. Visit [SQANTI‐Like-Isoform-Structure-Comparisons](SQANTI‐Like-Isoform-Structure-Comparisons) for details.

## Isoform Discovery

### De novo Reference Annotation-free Isoform Discovery (and quantification)

Given a bam file from aligned reads (using minimap2), perform isoform discovery like so:

    LRAA --genome genome.fasta --bam aligned_IsoSeq.mm2.bam --HiFi

>The --HiFi setting is used with reads that are PacBio HiFi and have error rates that are < 2%.  If using ONT, drop the --HiFi parameter.

### Reference Annotation-guided Isoform Discovery (and quantification)

    LRAA --genome genome.fasta --bam aligned_IsoSeq.mm2.bam --gtf reference_annotation.gtf --HiFi --num_parallel_contigs 4

>Note that input reference annotations not found with evidence of expression are excluded from the output. Also, reference annotation structures may be extended if evidence supports alternative TSS or PolyA sites. Transcript identifiers will all be reassigned. Use GFFcompare to the reference to determine relationships to the input ref annotations.


## Isoform Quantification Only

    LRAA --genome genome.fasta --bam aligned_IsoSeq.mm2.bam --gtf target_isoforms.gtf --quant_only --HiFi --num_parallel_contigs 4

>No novel isoform detection is performed. All original gene_id and transcript_ids are retained in the final output, including those with no evidence of expression (0 reads and 0 TPM).
    

# Isoform ID and/or Quant for single cell analyses

When using LRAA with single cell data, default settings are that the cell barcodes and UMIs are encoded as 'CB' and 'XM' annotations, respectively, in the minimap2 aligned bam file. Use '--cell_barcode_tag' and '--read_umi_tag' to modify these settings.

The most rigorous execution of LRAA on single cell data involves the cell-cluster-guided approach illustrated below.

<img src="images/LRAA_single_cell_workflow.png" alt="LRAA_single_cell_workflow" width=900 />

This involves LRAA running in a cascade of executions: it first processes all reads as one pseudobulk, then defines cell clusters by automated clustering, then reruns isoform discovery separately on the reads of each cell cluster (each run guided by the pooled isoforms), and merges the per-cluster isoforms with the pooled ones. A final quantification of all cells together against the merged isoforms gives the single-cell expression matrices, and summing each cluster's cells gives the per-cluster pseudobulk expression. This 'cluster-guided' approach is orchestrated in this WDL workflow: [LRAA-singlecell.wdl](https://dockstore.org/workflows/github.com/MethodsDev/LongReadAlignmentAssembler/LRAA-singlecell:main?tab=info). An example config for this workflow is available: [LRAA-singlecell.inputs.json](https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/devel/WDL/example_inputs/LRAA-singlecell.inputs.json).  The cluster-guided single cell workflow is indicated here via the config setting {"LRAA_singlecell_wf.single_cell_pipe_mode":"cluster-guided"}

This workflow is most efficiently run on a cloud platform such as [Terra](https://terra.bio/).  You can instead run it locally using 'miniwdl run /path/to/LRAA-singlecell.wdl -i /path/to/LRAA-singlecell.inputs.json' using a sufficiently powerful machine. Given the complexity of the workflow, it can take a while to run and complete (hours to over a day).

### Simpler 'Basic' single-cell LRAA workflow

The above cluster-guided workflow is optimal for capturing isoforms expressed uniquely by certain cell clusters, especially if the signal for those isoforms gets drowned out in the full pseudobulk context. However, the basic execution of the LRAA single-cell workflow can still prove useful for isoforms that are sufficiently represented in the pseudobulk context (min 1% gene-level pseudobulk isoform fraction). Basic mode is many times faster and involves just a single execution of LRAA, skipping the cluster-guided (orange part in above figure) but still providing isoform structures and single cell expression matrices as output. Enable 'basic' mode by setting configuration: {"LRAA_singlecell_wf.single_cell_pipe_mode":"basic"}


### 'Basic' mode without using WDL - the more manual approach

Simply run LRAA with the single cell minimap2-aligned bam file (LRAA execution runs in pseudobulk mode). Once LRAA completes, one of the output files will be a '*.tracking' file that includes read assignments and incorporates the cell barcode and UMI tags.

To construct a cell-by-transcript expression matrix, run the included script:

    util/sc/singlecell_tracking_to_sparse_matrix.py --tracking LRAA.tracking --output_prefix sample_name

This will create the separate gene, isoform-level, and splice-pattern-level sparse matrices.

#### [Optional] filter out empty droplets

Optionally, remove empty droplets using DropletUtils emptyDrops via this script:

    util/sc/filter_good_cells.R \
         --matrix_dir gene-sparseM-input \
         --output_dir gene-sparseM-filtered \
         --isoform_matrix_dir isoform-sparseM-input \
         --isoform_output_dir isoform-sparseM-filtered \
         --splice_pattern_matrix_dir splice_pattern-sparseM-input \
         --splice_pattern_output_dir splice_pattern-sparseM-filtered \
         --fdr_threshold 0.01


<a id="incorporate-gene-symbols"></a>
#### [Optional] Incorporate gene symbols into sparse matrices and GTF files

Optionally, to incorporate reference annotation gene symbols into the gene and isoform feature names, run the following:

     # use gffcompare to map LRAA isoform structures to GENCODE reference annotation structures
     gffcompare -r GENCODE_ref_annot.gtf LRAA.gtf 

     # update the LRAA gene symbols (use the empty droplet filtered matrices if you have them)
     util/sc/incorporate_gene_symbols_in_sc_features.py \
           --LRAA_gtf LRAA.gtf  --ref_gtf GENCODE_ref_annot.gtf \
           --gffcompare_tracking gffcmp.tracking \
           --sparseM_dirs 'sample_name^gene-sparseM' 'sample_name^isoform-sparseM' 

     # Note, the above will also generate a new GTF file "*.updated.gtf" that will include the revised gene and transcript identifiers.


The resulting sparse matrix can be used with tools such as [Seurat](https://satijalab.org/seurat/) for single cell analyses. An R notebook that uses Seurat for filtering cells, defining cell clusters, annotating cell types, and performing cell expression analyses is available [here](https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/main/util/sc/notebook_templates/Seurat_get_cell_clusters.Rmd).

## Cell-type annotations

For cell type annotations, we recommend [Cellarium's Cell Annotation Service](https://cellarium.ai/tool/cellarium-cell-annotation-service-cas/) and have integrated support for using it within the LRAA software package. We run it via a docker image.

To use CAS, you need to sign up and get an API token (all free).

Once you have your CAS API token, you can run the following, giving your gene-symbol annotated gene-level sparse matrix as input:

    docker run --rm -it -v `pwd`:/data \
         us-central1-docker.pkg.dev/methods-dev-lab/lraa/cas \
         --matrix-dir /data/sample_name-with_gene_symbols^gene-sparseM \
         --api-token ${PRIVATE_TOKEN} \
         --output-prefix /data/cas.annotations.out

This submits your gene sparse matrix to the CAS server and downloads the cell type annotations, writing them to the 'cas.annotations.out' file.

>The LRAA suite includes support for [Differential Isoform Usage](Differential_Isoform_Usage) based on splice patterns or alternative transcriptional starts or polyadenylation.

# Maximizing parallel execution 

LRAA run on each chromosome and strand (+/-) combination independently. LRAA has several options for parallelization and your choice will depend largely on the hardware that you have available. 

By default (beginning with LRAA-v0.10.0), the --num_parallel_contigs parameter determines the number of chromosome/strand combinations to be run in parallel. Note that on average with a typical PacBio IsoSeq data set, LRAA uses ~4G RAM per chromosome/strand combination being executed. If you have 32G RAM available on your machine, a conservative --num_parallel_contigs 7 should be fine. To make use of additional multithreading per contig, you can set --num_threads_per_worker (default 1) which will enable additional multithreading within each contig/strand job.

If RAM is limited, you can run LRAA with --no_parallelize_contigs but still leverage the --num_threads_per_worker parameter, in which case each chromosome/strand combination will be run sequentially but a maximum of --num_threads_per_worker read clusters will be assembled simultaneously.


## Cloud computing (Terra, DNA-Nexus, etc.): LRAA is available on Dockstore

Find LRAA on Dockstore [here](https://dockstore.org/workflows/github.com/MethodsDev/LongReadAlignmentAssembler/LRAA:main?tab=info).

The Docker image is available as: "us-central1-docker.pkg.dev/methods-dev-lab/lraa/lraa:latest"

For maximum parallelization using cloud computing, use our [LRAA WDL workflow](https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/main/WDL/LRAA.wdl) and specifying the main_chromosomes parameter with the list of chromosomes to scatter LRAA computes across.  An example input json file for doing reference-guided isoform construction might look like so:

```
    {

    "LRAA_wf.sample_id" : "sample_id",
    "LRAA_wf.inputBAM" : "minimap2.bam",
    "LRAA_wf.annot_gtf" : "Gencode.gtf",
    "LRAA_wf.referenceGenome" : "GRCh38.genome.fa",
    "LRAA_wf.oversimplify" : "chrM",
        
    "LRAA_wf.main_chromosomes" : "chr1 chr2 chr3 chr4 chr5 chr6 chr7 chr8 chr9 chr10 chr11 chr12 chr13 chr14 chr15 chr16 chr17 chr18 chr19 chr20 chr21 chr22 chrX chrY chrM"
  }

```

If running locally, [miniwdl](https://miniwdl.readthedocs.io/en/latest/) could be used like so:

```
    miniwdl run LRAA.wdl -i input.json 

```

>a robust alternative to miniwdl is [cromwell](https://github.com/broadinstitute/cromwell)


# Other notable LRAA runtime options or behaviours

- The mitochondrial transcriptome: LRAA is focused on identifying and quantifying eukaryotic nuclear genome isoforms.  Transcription that occurs in the mitochondria is very different and, by default, LRAA will not attempt to do novel isoform identification on the mitochondrial genome.  This is set via the --oversimplify parameter (default: "chrM,M"). What happens here is that, given a reference guide annotation, LRAA will simply assign reads to the known mitochondrial transcripts.  If a reference annotation is not provided (full de novo discovery), LRAA will create placeholder transcripts that correspond to the +/- strands of the mitochondrial genome and report the number of reads that map to it.  We use these data to inform fraction of mitochondrial transcripts in a sample or in a cell for single cell data.


# Miscellaneous

## Predicting coding regions (ORFs) in LRAA isoforms

To predict the protein-coding region of each LRAA isoform, with pyTransdecoder, see [ORF prediction](ORF-Prediction).

## Consensus LRAA isoforms cross multiple samples

You could run LRAA separately on each sample and then merge the resulting sample-specific GTFs via:

    util/merge_LRAA_GTFs.py --genome genome.fasta --gtf *.LRAA.gtf --output_gtf LRAA.MERGED.GTF  [--ignore_TSS_POLYA] 

This will generate a new gtf file with new isoform identifiers and gene groupings. It will also provide a tracking file that describes which input isoforms were merged into the resulting merged isoform structures.  By default (beginning with LRAA-v0.42.0), TSS and PolyA sites defined in the input GTFs are respected during the merge, for both HiFi and ONT data; the former --HiFi option has been removed. Use --ignore_TSS_POLYA to merge on intron structure alone, ignoring those TSS and PolyA annotations.

Finally, you should rerun the original sample LRAA quantifications in --quant_only mode leveraging the new merged gtf file so that you'll have individual sample-level quantifications that correspond to this merged gtf.  If you are doing single cell analyses, be sure to run the quant-only in single cell mode and consider the cell-cluster-guided option.


# Reference

Accurate strand-specific long-read transcript isoform discovery and quantification at bulk, single-cell, and single-nucleus resolution. Yu, Georgescu, ..., Haas, and Al'Khafaji. 2026. [Preprint on BioRxiv](https://www.biorxiv.org/content/10.64898/2026.02.12.705617v1)