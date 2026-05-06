# Scientific Python Packages Guide

## Overview

This reference provides usage guidance for 70+ scientific Python packages across multiple domains.
Load this file when the user's task involves scientific computing, molecular operations, sequence
analysis, statistical modeling, machine learning, or numerical simulation.

## Installation Convention

Use `uv pip install` for fast, reliable package installation. For GPU-dependent packages, first
check GPU availability and suggest the appropriate CUDA version. Always verify imports after
installation.

```bash
# Standard installation
uv pip install scanpy rdkit-pypi biopython

# GPU-accelerated (check CUDA version first)
uv pip install torch --index-url https://download.pytorch.org/whl/cu121
```

---

## Bioinformatics and Genomics

### BioPython
**Purpose**: Comprehensive bioinformatics library for sequence analysis, structure parsing, and database access.

**Key Modules**:
- `Bio.SeqIO` -- Read/write sequence files (FASTA, FASTQ, GenBank)
- `Bio.PDB` -- Protein structure parsing and analysis
- `Bio.Blast` -- NCBI BLAST interface
- `Bio.Entrez` -- NCBI Entrez database access

**Common Patterns**:
```python
from Bio import SeqIO
# Read sequences
for record in SeqIO.parse("sequences.fasta", "fasta"):
    print(f"{record.id}: length={len(record.seq)}, GC={record.seq.count('G')+record.seq.count('C')}/{len(record.seq)}")

from Bio.PDB import PDBParser
parser = PDBParser(QUIET=True)
structure = parser.get_structure("1TUP", "1tup.pdb")
for model in structure:
    for chain in model:
        for residue in chain:
            if residue.id[0] == " ":  # Skip heteroatoms
                print(f"Residue {residue.resname}{residue.id[1]}")
```

### Scanpy
**Purpose**: Single-cell RNA-seq data analysis built on AnnData.

**Standard 7-Step Workflow**:
1. Quality control and filtering
2. Normalization and log-transformation
3. Highly variable gene selection
4. PCA and neighborhood graph construction
5. UMAP/t-SNE embedding
6. Leiden clustering
7. Marker gene identification and cell type annotation

```python
import scanpy as sc
import pandas as pd

# Load data
adata = sc.read_h5ad("data.h5ad")

# QC
adata.obs["pct_counts_mt"] = (adata[:, adata.var_names.str.startswith("MT-")].X.sum(1) / adata.X.sum(1)).A1
sc.pp.filter_cells(adata, min_genes=200)
sc.pp.filter_genes(adata, min_cells=3)

# Normalize
sc.pp.normalize_total(adata, target_sum=1e4)
sc.pp.log1p(adata)
sc.pp.highly_variable_genes(adata, n_top_genes=2000)
adata = adata[:, adata.var.highly_variable]

# Cluster and visualize
sc.pp.scale(adata, max_value=10)
sc.tl.pca(adata, n_comps=50)
sc.pp.neighbors(adata, n_neighbors=15, n_pcs=30)
sc.tl.umap(adata)
sc.tl.leiden(adata, resolution=0.5)
sc.tl.rank_genes_groups(adata, "leiden", method="wilcoxon")

# Plot
sc.pl.umap(adata, color=["leiden", "CD3D", "CD14"])
```

**Data Formats**: `.h5ad` (primary), 10X `.mtx`, CSV, `.loom`

### pysam
**Purpose**: Read, write, and manipulate genomic data files (SAM, BAM, VCF, FASTA, BED).

```python
import pysam

# Read BAM file
bamfile = pysam.AlignmentFile("aligned.bam", "rb")
for read in bamfile.fetch("chr17", 43044295, 43125364):
    if not read.is_unmapped:
        print(f"Read {read.query_name} at {read.reference_start}")

# Read VCF file
vcf = pysam.VariantFile("variants.vcf.gz")
for record in vcf.fetch("chr17", 43044295, 43125364):
    print(f"Variant {record.chrom}:{record.pos} {record.ref}->{record.alts}")
```

### PyDESeq2
**Purpose**: Differential gene expression analysis (Python port of Bioconductor DESeq2).

```python
from pydeseq2 import DESeq2, Counts
import pandas as pd

counts = pd.read_csv("counts.csv", index_col=0)
col_data = pd.read_csv("metadata.csv", index_col=0)

dds = DESeq2(counts=counts, col_data=col_data, design="~ condition")
dds.run_deseq()
results = dds.results_df
sig_genes = results[(results.padj < 0.05) & (abs(results.log2FoldChange) > 1)]
```

### scvi-tools
**Purpose**: Probabilistic deep learning models for single-cell omics analysis (batch correction, integration, label transfer).

### scVelo
**Purpose**: RNA velocity analysis for inferring cellular dynamics from scRNA-seq data.

### deepTools
**Purpose**: NGS data exploration and visualization (BAM coverage, peak analysis, GC bias).

### gget
**Purpose**: Efficient command-line tool to query genomic databases (Ensembl, UniProt, NCBI).

### Cellxgene Census
**Purpose**: Query and analyze massive single-cell reference atlases from CZ CELLxGENE Discover.

---

## Cheminformatics and Drug Discovery

### RDKit
**Purpose**: Open-source cheminformatics toolkit for molecular manipulation and analysis.

**Core Operations**:
```python
from rdkit import Chem
from rdkit.Chem import Descriptors, AllChem, rdMolDescriptors
from rdkit.Chem import Draw

# Parse molecules
mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O")  # Aspirin
mol = Chem.MolFromMolFile("compound.mol")
suppl = Chem.SDMolSupplier("database.sdf")  # Batch read

# Molecular descriptors
mw = Descriptors.MolWt(mol)
logp = Descriptors.MolLogP(mol)
tpsa = Descriptors.TPSA(mol)
hbd = Descriptors.NumHDonors(mol)
hba = Descriptors.NumHAcceptors(mol)

# Fingerprints
fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
similarity = DataStructs.TanimotoSimilarity(fp1, fp2)

# Substructure search
pattern = Chem.MolFromSmarts("c1ccccc1")  # Benzene ring
matches = mol.GetSubstructMatches(pattern)

# 3D conformation
mol_3d = Chem.AddHs(mol)
AllChem.EmbedMolecule(mol_3d, AllChem.ETKDG())
AllChem.UFFOptimizeMolecule(mol_3d)

# Lipinski Rule of Five
passes_lipinski = (mw < 500 and logp < 5 and hbd <= 5 and hba <= 10)
```

**Error Handling**: All `MolFrom*` functions return `None` on failure. Always check.

### DiffDock
**Purpose**: Diffusion-based molecular docking for predicting protein-ligand binding poses.

### DeepChem
**Purpose**: Deep learning framework for drug discovery and molecular machine learning.

### MedChem
**Purpose**: Medicinal chemistry analysis -- toxicity alerts, drug-likeness, PAINS filters.

### Datamol
**Purpose**: Simplified RDKit wrapper with enhanced workflows and performance optimizations.

### Molfeat
**Purpose**: 100+ molecular featurizers for ML model training.

### TorchDrug
**Purpose**: PyTorch-based drug discovery platform with GNN models.

### PyTDC
**Purpose**: Access to Therapeutics Data Commons benchmark datasets.

---

## Machine Learning and Deep Learning

### PyTorch Lightning
**Purpose**: Organize PyTorch code by eliminating boilerplate while maintaining flexibility.

```python
import pytorch_lightning as pl
import torch.nn as nn

class LitModel(pl.LightningModule):
    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(nn.Linear(100, 50), nn.ReLU(), nn.Linear(50, 1))

    def training_step(self, batch, batch_idx):
        x, y = batch
        y_hat = self.model(x)
        loss = nn.functional.mse_loss(y_hat, y)
        return loss

    def configure_optimizers(self):
        return torch.optim.Adam(self.parameters(), lr=1e-3)
```

### scikit-learn
**Purpose**: Industry-standard library for classical machine learning.

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import classification_report

model = RandomForestClassifier(n_estimators=500, random_state=42)
scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
model.fit(X_train, y_train)
print(classification_report(y_test, model.predict(X_test)))
```

### PyMC
**Purpose**: Bayesian statistical modeling and probabilistic programming.

```python
import pymc as pm
import arviz as az

with pm.Model() as model:
    mu = pm.Normal("mu", mu=0, sigma=10)
    sigma = pm.HalfNormal("sigma", sigma=1)
    obs = pm.Normal("obs", mu=mu, sigma=sigma, observed=data)
    trace = pm.sample(2000, tune=1000, cores=4)
az.plot_posterior(trace)
```

### SHAP
**Purpose**: Model interpretability using Shapley values.

```python
import shap
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)
shap.summary_plot(shap_values, X_test)
shap.force_plot(explainer.expected_value, shap_values[0], X_test.iloc[0])
```

### scikit-survival
**Purpose**: Survival analysis and time-to-event modeling (Cox, Random Survival Forests, Gradient Boosting).

### Transformers (HuggingFace)
**Purpose**: State-of-the-art models for NLP, computer vision, audio, and multimodal tasks.

### aeon
**Purpose**: scikit-learn compatible toolkit for time series machine learning.

### Statsmodels
**Purpose**: Statistical modeling and econometrics (regression, ANOVA, time series).

### Stable Baselines3
**Purpose**: Reliable implementations of reinforcement learning algorithms.

---

## Physics, Engineering, and Materials Science

### Pymatgen
**Purpose**: Materials genome Python library for crystal structure analysis, phase diagrams, and DFT data.

### SymPy
**Purpose**: Symbolic mathematics library for exact computation (calculus, algebra, differential equations).

### COBRApy
**Purpose**: Constraint-based reconstruction and analysis of metabolic networks.

### FluidSim
**Purpose**: CFD simulation using FFT pseudo-spectral methods.

### SimPy
**Purpose**: Discrete-event simulation framework for process modeling.

### Astropy
**Purpose**: Comprehensive astronomy and astrophysics library.

### Molecular Dynamics (OpenMM + MDAnalysis)
**Purpose**: Run and analyze molecular dynamics simulations.

```python
from openmm.app import PDBFile, ForceField, Simulation
from openmm import LangevinIntegrator, unit

pdb = PDBFile("protein.pdb")
forcefield = ForceField("amber14-all.xml", "amber14/tip3pfb.xml")
system = forcefield.createSystem(pdb.topology, nonbondedMethod=forcefield.PME)
integrator = LangevinIntegrator(300*unit.kelvin, 1/unit.picosecond, 2*unit.femtoseconds)
simulation = Simulation(pdb.topology, system, integrator)
simulation.context.setPositions(pdb.positions)
simulation.minimizeEnergy()
simulation.step(10000)
```

### Quantum Computing (Qiskit, Cirq, PennyLane, QuTiP)
**Purpose**: Quantum circuit design, simulation, quantum ML, and quantum chemistry.

---

## GPU Optimization

When working with large datasets or models, suggest GPU acceleration:

```python
# Check GPU availability
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")

# For Polars: pip install polars[gpu] -- requires CUDA
# For cuML: pip cuml -- replaces scikit-learn with GPU versions
# For RAPIDS: conda install -c rapidsai cuml cudf
```

**GPU optimization checklist**:
1. Verify CUDA version matches package requirements
2. Move tensors/models to GPU with `.to("cuda")`
3. Use mixed precision training (`torch.cuda.amp`)
4. Batch operations when possible
5. Use `polars` instead of `pandas` for large DataFrames
6. Use `cuml` instead of `sklearn` for large datasets
