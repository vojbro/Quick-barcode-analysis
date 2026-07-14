#!/usr/bin/env python3
import sys, os
import subprocess
from Bio import SeqIO
import re
from unidecode import unidecode

def clear_files(files, force=False):
    atleastone = False
    for file in files:
        if os.path.isfile(file):
            if not force:
                print(f"File {file} already exists.")
            atleastone = True
    if atleastone and not force:
        input("The files will be overwritten. If you need them, make a backup while you still can.\nContinue? [Enter]")
    for file in files:
        with open(file,"w") as con:
            con.write("")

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

def import_folder(indir,outfile):
    sequences = []
    for filename in os.listdir(indir):
        if not filename.lower().endswith((".fa",".fas",".fasta")):
            continue
        content = SeqIO.parse(os.path.join(indir,filename),"fasta")
        for seq in content:
            seq.id = parse_sequence_names(seq.id)
            seq.description = parse_sequence_names(seq.description)
            sequences.append(seq)
    with open(outfile,"a") as file:
        for i in sequences:
            SeqIO.write(i ,file, "fasta-2line")
    print(f"Sequences from {indir} saved to {outfile}.")

def align(infile, outfile):
    print(f"Aligning {infile}. Output will be saved in {outfile}.")
    outfile_temp = "".join([outfile,"_temp"])
    with open(outfile_temp,"w") as file:
        subprocess.run(["mafft", "--maxiterate", "1000", "--adjustdirection", infile], stdout=file)
    rename_reverse(outfile_temp,outfile)
    os.remove(outfile_temp)

def rename_reverse(infile, outfile):
    sequences = SeqIO.parse(infile,"fasta")
    for seq in sequences:
            label = seq.description.replace("_R_","")
            seq.id = label
            with open(outfile,"a") as file:
                SeqIO.write(seq, file,"fasta-2line")

def trim(infile,outfile,trimal_path):
    print(f"Trimming alignment {infile}. Output will be saved in {outfile}.")
    try:
        subprocess.run([trimal_path, "-in", infile, "-out", outfile, "-keepheader", "-fasta", "-gt", "0.6"]) # or automated1
    except subprocess.CalledProcessError as e:
        print(f"TrimAl failed with error: {e}")
    except FileNotFoundError:
        print("Error: TrimAl command not found. Ensure it is in your PATH.")

def infer_phylogeny(infile, outprefix, bootstrap=False, iterations = 1000):
    directory = os.path.dirname(outprefix)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
    if bootstrap:
        call = ["iqtree2", "-redo","-s", infile, "-B" ,str(iterations),"--prefix", outprefix]
    else:
        call = ["iqtree2", "-redo","-s", infile, "--prefix", outprefix]
    if bootstrap:
        call.extend(["-B", str(iterations)])
    try:
        subprocess.run(call, check=True)
        print(f"Phylogeny inference complete. Results in: {directory}")
    except subprocess.CalledProcessError as e:
        print(f"IQ-TREE failed with error: {e}")
    except FileNotFoundError:
        print("Error: iqtree2 command not found. Ensure it is in your PATH.")

def run_visualisation(visualisation_script, tree_prefix, outfile , outgroup_name):
    tree_path = tree_prefix + ".treefile"
    try:
        subprocess.run(["Rscript", visualisation_script , tree_path, outfile, outgroup_name])
    except subprocess.CalledProcessError as e:
        print(f"Rscript failed with error: {e}")
    except FileNotFoundError:
        print("Error: Rscript command not found. Ensure it is in your PATH.")

if __name__=="__main__":
    #### CONFIG ####
    # input config
    sequence_sources = ["01_sequences/","01_reference/"]
    bootstrap_yes = True
    bootstrap_iter = 1000
    trimal_path= "/mnt/data/apps/trimAl/trimal"
    outgroup_name = "Gammarus_fossarum"
    # output config
    sequence_file = "02_all_sequences.fas"
    alignment_file = "03_alignment.fas"
    trimmed_file = "04_alignment_tr.fas"
    phylogeny_prefix = "05_phylo/sequences"
    visualisation_script = "draw_tree.R"
    visualisation_path =  "06_tree.pdf"
    #### ####
    clear_files([sequence_file,alignment_file,trimmed_file])
    for source_dir in sequence_sources:
        import_folder(source_dir,sequence_file)
    align(sequence_file,alignment_file)
    trim(alignment_file,trimmed_file,trimal_path)
    infer_phylogeny(trimmed_file,phylogeny_prefix, bootstrap=bootstrap_yes, iterations = bootstrap_iter)
    run_visualisation(visualisation_script, phylogeny_prefix, visualisation_path, outgroup_name)
