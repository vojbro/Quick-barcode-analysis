#!/usr/bin/env python3
from Bio import Entrez, SeqIO
Entrez.email = ''
import os
from io import StringIO
from argparse import ArgumentParser
import re
from unidecode import unidecode

def parse_sequence_names(seqname):
    char_replacement_dict = {
        ">": "_",
        ":": "_",
        ";": "_",
        ",": "_",
        "(": "_",
        ")": "_",
        "[": "_",
        "]": "_",
        "'": "",
        '"': "",
        "/": "_",
        "\\": "_",
        "|": "_",
        "*": "_",
        "?": "_",
        "<": "_",
        "\t": "_",
        "\n": "_",
        "\r": "",
        " ": "_",
        "#": "_",
    }
    for orig,new in char_replacement_dict.items():
        seqname = seqname.replace(orig, new)
    seqname = seqname.strip()
    seqname = re.sub("_+","_",seqname).strip("_")
    seqname = unidecode(seqname)
    return seqname

def download_genbank(accession, label,outdir, overwrite = False):
    """Download FASTA, rename FASTA header to the label."""
    safe_label = label.replace(" ", "_")
    safe_label = safe_label.replace(".", "")
    # -------------------------
    # Download FASTA
    # -------------------------
    try:
        fasta_file = os.path.join(outdir, f"{safe_label}.fasta")
        if os.path.exists(fasta_file) and not overwrite:
            print(f"Following sequence already downloaded: {accession}: {safe_label}\nUse -f if you want to overwrite it.")
            return None
        with Entrez.efetch(db="nucleotide", id=accession,
                           rettype="fasta", retmode="text") as handle:
            fasta_text = handle.read()

        # Parse FASTA, modify header
        fasta_record = SeqIO.read(StringIO(fasta_text), "fasta")
        fasta_record.id = safe_label
        fasta_record.description = ""  # Optional: nicer description
        with open(fasta_file, "w") as f:
            SeqIO.write(fasta_record, f, "fasta")

        print(f"[FA]  {accession} → {safe_label}.fasta")

    except Exception as e:
        print(f"Failed to download FASTA for {accession}: {e}")




def batch_fasta_download(infile,outdir,overwrite = False):
    if not os.path.exists(outdir):
        os.makedirs(outdir)
    with open(infile) as f:
        for line in f:
            if ";" not in line:
                continue
            accession, label = line.strip().split(";", 1)
            accession = accession.strip()
            label = parse_sequence_names(label)
            download_genbank(accession, label,outdir, overwrite)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("-f","--force-overwrite",dest="overwrite",default=False, action='store_true', help="If label of a downloaded sequence matches already existing fasta file in OUTPUT_DIR, the file will be overwritten.")
    parser.add_argument(dest="infile", help="Semicolon separated file with accession numbers and desired labels of the sequences.",metavar="INPUT_FILE")
    parser.add_argument(dest="output_path", help="Output directory, where the sequences should be saved.", metavar="OUTPUT_DIR")
    args = parser.parse_args()
    overwrite = args.overwrite
    infile = args.infile
    outdir = args.output_path
    batch_fasta_download(infile,outdir,overwrite)
