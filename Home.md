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

    LRAA --genome genome.fasta --bam aligned_IsoSeq.mm2.bam --gtf reference_annotation.gtf --HiFi

>Note that input reference annotations not found with evidence of expression are excluded from the output. Also, reference annotation structures may be extended if evidence supports alternative TSS or PolyA sites. Transcript identifiers will all be reassigned. Use GFFcompare to the reference to determine relationships to the input ref annotations.


## Isoform Quantification Only

    LRAA --genome genome.fasta --bam aligned_IsoSeq.mm2.bam --gtf target_isoforms.gtf --quant_only --HiFi

>No novel isoform detection is performed. All original gene_id and transcript_ids are retained in the final output, including those with no evidence of expression (0 reads and 0 TPM).
    

# Isoform ID and/or Quant for single cell analyses

<img src="images/LRAA_single_cell_workflow.png" alt="LRAA_single_cell_workflow" width=600 />


When using LRAA with single cell data, default settings are that the cell barcodes and UMIs are encoded as 'CB' and 'XM' annotations, respectively, in the minimap2 aligned bam file. Use '--cell_barcode_tag' and '--read_umi_tag' to modify these settings.


## Option 1: Simple pseudobulk-based single cell workflow

Run LRAA in (pseudo)bulk mode (only current execution mode). Once LRAA completes, one of the output files will be a '*.tracking' file that includes read assignments and incorporates the cell barcode and UMI tags.

To construct a cell-by-transcript expression matrix, run the included script:

    util/sc/singlecell_tracking_to_sparse_matrix.py --tracking LRAA.tracking --output_prefix sample_name

Alternatively, if you have run PacBio's 'isoseq bcstats', you can run the script that constructs a filtered and raw cell-by-transcript expression similar to what CellRanger does, this using EmptyDroplet's approach. This script also has the option to produce QC plots, summary statistics and sequencing saturation for the "real cells" similar to CellRangers out.

    util/sc/singlecell_tracking_to_sparse_matrix_with_filter_and_qc_options.R --working_dir ./ --tracking LRAA.tracking --bstats_file bstats.output.tsv --sample_name my_precious_sample --create_filtered 1

Optionally - to incorporate reference annotation gene symbols into the gene and isoform feature names, run the following:

     # use gffcompare to map LRAA isoform structures to GENCODE reference annotation structures
     gffcompare -r GENCODE_ref_annot.gtf LRAA.gtf 

     # update the LRAA gene symbols
     util/sc/incorporate_gene_symbols_in_sc_features.py \
           --LRAA_gtf LRAA.gtf  --ref_gtf GENCODE_ref_annot.gtf \
        --gffcompare_tracking gffcmp.tracking \
        --sparseM_dirs 'sample_name^gene-sparseM' 'sample_name^isoform-sparseM'

     # Note, the above will also generate a new GTF file "*.updated.gtf" that will include the revised gene and transcript identifiers.


The resulting sparse matrix can be used with tools such as [Seurat](https://satijalab.org/seurat/) for single cell analyses. An R notebook that uses Seurat for filtering cells, defining cell clusters, annotating cell types, and performing cell expression analyses is available [here](https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/main/util/sc/notebook_templates/Seurat_get_cell_clusters.Rmd).

## Option 2: More Comprehensive Cell-cluster-based Isoform Identification and Quantification

A more thorough single cell based LRAA workflow for single cell data is available as a WDL workflow [here: LRAA-singlecell.wdl](https://dockstore.org/workflows/github.com/MethodsDev/LongReadAlignmentAssembler/LRAA-singlecell:main?tab=info).

This workflow involves:

- LRAA-init: initial pseudobulk-based reference-guided or de novo isoform identification.
- defining cell clusters based on computed cellular gene expression
- LRAA-sc-cluster-guided: reference-guided isoform identification and quantification performed for each cell cluster separately, leveraging the LRAA-init isoforms as the guide.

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