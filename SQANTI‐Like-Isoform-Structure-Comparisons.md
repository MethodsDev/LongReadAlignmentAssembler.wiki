LRAA includes a [SQANTI](https://github.com/ConesaLab/SQANTI3)-like isoform structure comparative analysis utility for comparing aligned reads or reconstructed transcripts to a reference isoform structure database (such as using GENCODE annotations for the human transcriptome).

>Note, our SQANTI-like annotation system is available for convenience to users of LRAA and not meant to be a substitute to using [SQANTI3](https://github.com/ConesaLab/SQANTI3). Users are encouraged to explore the more feature-filled [SQANTI3](https://github.com/ConesaLab/SQANTI3) system as well.

Our SQANTI-like classifications are illustrated below.

<img src="https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/devel/testing/read_to_isoform_class_assignments/docs/SQANTI-like_cats.png" alt="SQANTI-like categories illustration" width=800/>

To capture category assignments for individual reads, run the following:

```
    LongReadAlignmentAssembler/util/SQANTI-like_cats_for_reads_or_isoforms.py \
           --ref_gtf ${reference_gtf_file} \
           --bam ${minimap2_aligned_reads.bam} \
           --output_prefix sqanti-like

```

Outputs include:

-  ${output_prefix}.iso_cats.tsv.gz : every read name and SQANTI3-like category assignment.
-  ${output_prefix}.iso_cats.summary_counts.tsv.gz : totals for read counts according to each category
-  ${output_prefix}.iso_cats.bam : annotations included in the bam file:  CL:Z:${SQANTI3-like_category} CI:Z:${isoform_ids_comma_delim}
-  ${output_prefix}.iso_cats.summary_counts.pdf : plots summarizing the counts according to multi-exon and single-exon read categories.

An example ${output_prefix}.iso_cats.summary_counts.pdf is shown below:

<img src="https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/devel/testing/read_to_isoform_class_assignments/docs/SQANTI3-like_sample_summary.png" alt="iso_cats.summary_counts.pdf" width=800 />



