---
name: scientific-computing
description: |
  通用科研计算技能集。A comprehensive collection of 134+ agent skills for research, science, engineering, analysis,
  and scientific writing. This skill should be used when the user's task involves ANY scientific
  computing domain including bioinformatics (sequence analysis, single-cell RNA-seq, gene regulation),
  cheminformatics (molecular properties, virtual screening, ADMET), computational physics/materials
  (molecular dynamics, DFT, finite element analysis), machine learning (deep learning, Bayesian
  methods, survival analysis), data analysis (statistics, visualization, network analysis),
  scientific writing (literature reviews, reports, posters), or querying public scientific databases
  (PubChem, ChEMBL, UniProt, GEO, arXiv, etc.). Also trigger when users mention specific tools like
  RDKit, Scanpy, PyTorch Lightning, BioPython, PyMC, SHAP, Matplotlib, Polars, or scientific
  platforms like Benchling, LatchBio, Opentrons. Keywords: scientific computing, bioinformatics,
  cheminformatics, computational materials, genomics, proteomics, molecular dynamics, quantum
  computing, geospatial analysis, phylogenetics, single-cell, mass spectrometry, microscopy,
  docking, data analysis, statistical modeling, research computing.
---

# Scientific Computing Skills

## Overview

Scientific Computing Skills is a comprehensive, open-source collection of 134+ ready-to-use agent skills
following the Agent Skills open standard. Originally developed by K-Dense-AI for Claude Code / Cursor,
this adapted version brings the full suite of scientific capabilities to WorkBuddy. These skills
cover biology, chemistry, physics, materials science, engineering, finance, and scientific
communication -- transforming WorkBuddy into a specialized AI research assistant.

## Architecture

This skill uses a **hub-and-spoke reference architecture**: the main SKILL.md serves as a routing
hub that directs WorkBuddy to the appropriate specialized reference document based on the user's task.
Each reference document provides deep, actionable knowledge for a specific scientific domain.

```
SKILL.md (this file) -- routing hub
  |
  +-- references/database_lookup.md       -- 78+ public scientific databases via REST API
  +-- references/scientific_packages.md   -- 70+ Python packages (RDKit, Scanpy, PyMC, etc.)
  +-- references/data_analysis_viz.md     -- Data analysis, statistics, visualization
  +-- references/research_workflows.md    -- Scientific writing, research workflows, lab automation
  +-- references/platform_integrations.md -- Benchling, LatchBio, Opentrons, etc.
```

## Skill Routing Decision Tree

When a user makes a request, route to the appropriate reference document using this decision tree:

### 1. Database / Lookup Queries
Route to `references/database_lookup.md` when the user:
- Wants to search or query any scientific database
- Asks about compounds, genes, proteins, pathways, materials properties, or research datasets
- Needs data from PubChem, ChEMBL, UniProt, GEO, arXiv, Materials Project, etc.
- Mentions identifiers like PubChem CID, UniProt accession, Ensembl ID, CAS number, DOI
- Trigger keywords: "search database", "look up", "query", "find compound", "gene info",
  "protein data", "material properties", "pathway analysis"

### 2. Scientific Computing / Python Package Tasks
Route to `references/scientific_packages.md` when the user:
- Wants to use a specific scientific Python package (RDKit, Scanpy, PyTorch Lightning, etc.)
- Needs to perform computations in bioinformatics, cheminformatics, ML, or other scientific domains
- Asks about molecular operations, sequence analysis, statistical modeling, or numerical computing
- Trigger keywords: specific package names (rdkit, scanpy, pymc, biopython, deepchem, etc.),
  "molecular properties", "sequence alignment", "machine learning", "Bayesian", "quantum",
  "molecular dynamics", "docking", "pharmacophore"

### 3. Data Analysis and Visualization
Route to `references/data_analysis_viz.md` when the user:
- Needs to analyze, clean, or visualize scientific data
- Wants statistical analysis, EDA (exploratory data analysis), or publication-quality plots
- Asks about data processing pipelines or large-scale data handling
- Trigger keywords: "analyze data", "visualize", "plot", "statistics", "EDA", "clean data",
  "scatter plot", "heatmap", "correlation", "distribution", "outlier detection"

### 4. Research Workflows and Scientific Communication
Route to `references/research_workflows.md` when the user:
- Needs to write a literature review, scientific paper, or research report
- Wants to generate hypotheses, design experiments, or write grant proposals
- Asks about peer review, poster/presentation generation, or citation management
- Trigger keywords: "literature review", "write paper", "research report", "hypothesis",
  "grant proposal", "peer review", "poster", "scientific writing", "figure legend"

### 5. Platform Integrations
Route to `references/platform_integrations.md` when the user:
- Wants to interact with Benchling, LatchBio, Opentrons, DNAnexus, or other scientific platforms
- Needs to automate lab workflows or manage scientific data in cloud platforms
- Trigger keywords: "Benchling", "LatchBio", "Opentrons", "DNAnexus", "LabArchives",
  "protocols.io", "OMERO", "Ginkgo"

## Cross-Domain Workflows

Many real-world scientific tasks span multiple domains. For these, load multiple reference documents
sequentially. Common cross-domain patterns include:

**Drug Discovery Pipeline**: database_lookup (find compounds) + scientific_packages (RDKit/DiffDock for screening) + data_analysis_viz (visualize results) + research_workflows (write report)

**Computational Materials Design**: database_lookup (Materials Project/AFlow) + scientific_packages (pymatgen/ASE for simulation) + data_analysis_viz (visualize results) + research_workflows (write report)

**Single-Cell Analysis**: scientific_packages (Scanpy/scvi-tools) + database_lookup (cellxgene) + data_analysis_viz (visualization)

**Literature Review**: research_workflows (review methodology) + database_lookup (PubMed/Semantic Scholar/arXiv) + data_analysis_viz (citation networks, summary charts)

## General Best Practices

1. **Always check dependencies** before executing code. Install required Python packages via `pip install` or `uv pip install` when missing.
2. **Prefer established scientific Python packages** over writing from scratch (e.g., use BioPython for sequence parsing, not custom regex).
3. **Validate input data** before analysis -- check file formats, identifiers, and data quality.
4. **Return structured results** with clear sections: Methods, Results, Interpretation, Limitations.
5. **Cite databases and tools** used in any analysis output.
6. **Handle errors gracefully** -- scientific data is often messy; provide clear error messages and suggest fixes.
7. **Use GPU acceleration** when available for large-scale computations (see `references/scientific_packages.md` for GPU optimization guidance).

## Quick Reference: Major Skill Categories

| Category | Count | Key Skills | Reference File |
|----------|-------|------------|----------------|
| Scientific Databases | 5 | Database Lookup (78 DBs), DepMap, Imaging Data Commons, PrimeKG, U.S. Treasury | database_lookup.md |
| Bioinformatics | 18 | BioPython, Scanpy, pysam, PyDESeq2, scvi-tools, deepTools, gget | scientific_packages.md |
| Cheminformatics | 9 | RDKit, DeepChem, DiffDock, MedChem, Datamol, Molfeat, TorchDrug | scientific_packages.md |
| Machine Learning | 18 | PyTorch Lightning, scikit-learn, PyMC, SHAP, Transformers, aeon | scientific_packages.md |
| Data Analysis | 10 | Matplotlib, Plotly, Seaborn, Polars, Dask, NetworkX, GeoPandas | data_analysis_viz.md |
| Research Workflows | 15 | Research Reports, Decision Support, Project Plans, Pharmacogenomics | research_workflows.md |
| Scientific Writing | 8 | Literature Review, Peer Review, Citation Management, Scientific Writing | research_workflows.md |
| Platform Integrations | 9 | Benchling, LatchBio, Opentrons, DNAnexus, OMERO, LabArchives | platform_integrations.md |
| Other Sciences | 15+ | Pymatgen, Astropy, COBRApy, FluidSim, SymPy, ETE Toolkit | scientific_packages.md |

## Resources

### references/
- `database_lookup.md` -- Comprehensive guide to querying 78+ public scientific databases via REST API, including identifier formats, endpoint documentation, and cross-database workflows
- `scientific_packages.md` -- Detailed usage guides for 70+ scientific Python packages organized by domain (bioinformatics, cheminformatics, ML, physics, engineering)
- `data_analysis_viz.md` -- Data analysis workflows, statistical methods, visualization best practices, and EDA guidelines for 200+ scientific file formats
- `research_workflows.md` -- Scientific communication, research workflows, hypothesis generation, literature review methodology, and grant writing
- `platform_integrations.md` -- Integration guides for Benchling, LatchBio, Opentrons, DNAnexus, OMERO, LabArchives, protocols.io, and other scientific platforms
