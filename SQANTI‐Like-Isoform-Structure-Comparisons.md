LRAA includes a SQANTI-like isoform structure comparative analysis utility for comparing aligned reads or reconstructed transcripts to a reference isoform structure database (such as using GENCODE annotations for the human transcriptome).

<img src="https://github.com/MethodsDev/LongReadAlignmentAssembler/blob/devel/testing/read_to_isoform_class_assignments/docs/SQANTI-like_cats.png" alt="SQANTI-like categories illustration" width=800/>

To capture category assignments for individual reads, run the following:

```
    LongReadAlignmentAssembler/util/SQANTI-like_cats_for_reads_or_isoforms.py \
           --ref_gtf ${reference_gtf_file} \
           --bam ${minimap2_aligned_reads.bam} \
           --output_prefix sqanti-like

```


