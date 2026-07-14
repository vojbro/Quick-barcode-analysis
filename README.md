# Quick barcode analysis

## Introduction
Python and R scripts for analysis of single-locus barcode data. From the source sequences in FASTA format, a maximum likelihood tree is automatically inferred and visualised. The code is intended to facilitate routine identification of barcoded samples using a custom selection of reference sequences.

Reference sequences can be added using the ```genbank_download.py``` script, which downloads sequences listed in a CSV file from the GenBank database.

For multiple sequence alignment, mafft software is used, the alignment is trimmed by TrimAl and used as an input dataset for IQTree2. The tree is visualised using ggtree package in R.

## Installation

### Requirements
First, install the requirements:
* [mafft](https://mafft.cbrc.jp/alignment/software/) -- with its installation location added to PATH
* [trimAl](https://trimal.readthedocs.io/en/latest/) -- path to the executable is set within the Python script
* [IQ-TREE 2](https://iqtree.github.io/) -- with its installation location added to PATH
* Python 3
* R

### Setting up the environment
Create a virtual environment, activate it, and install the required Python packages:
```
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
```
Install the required R packages:
```
Rscript requirements_R.r
```

## Usage
Activate the virtual environment:
```
source venv/bin/activate
```

Configure the Python scripts:
* In the ```CONFIG``` section of ```phylogeny.py``` set:
    * input/output directories
    * bootstrap options
    * trimAl path
    * names of output files (optional)
* In ```genbank_download.py``` set:
    * the email address used for GenBank authentication

Prepare sequence data:
* Sequences can be placed into any folder listed in the ```sequence_sources``` variable in ```phylogeny.py```.
* Typically, I use one folder for my own sequences and a second for reference data downloaded from GenBank. The default configuration and folders reflect that.
* Reference sequences can be downloaded from GenBank based on a CSV list (without header, ```accession_number;label``` format; example given in ```sequence_list```):
```
python3 genbank_download.py sequence_list 01_reference
```

When ready, run the script:
```
python3 phylogeny.py
```

Results are saved to the files and folders defined in the ```CONFIG``` section. All intermediate files are saved for further analysis. The tree is plotted automatically using the ```ggtree``` package; further tweaking of the R code may be necessary depending on the dataset.