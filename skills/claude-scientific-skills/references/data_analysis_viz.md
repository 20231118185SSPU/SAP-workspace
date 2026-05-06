# Data Analysis and Visualization Guide

## Overview

This reference covers data analysis workflows, statistical methods, and publication-quality
visualization. Use this file when the user needs to analyze, clean, visualize, or explore
scientific data of any type.

---

## Exploratory Data Analysis (EDA)

### General EDA Workflow

For any scientific data file, follow this systematic approach:

1. **Load and Inspect**: Read the file, check dimensions, data types, and first few rows
2. **Missing Values**: Identify patterns of missingness, calculate completion rates per column
3. **Distribution Analysis**: Examine distributions, skewness, and outliers for key variables
4. **Correlation Analysis**: Compute correlation matrices, identify strong relationships
5. **Quality Assessment**: Flag anomalies, duplicates, or data integrity issues
6. **Summary Report**: Generate a structured markdown report with findings and recommendations

### Supported File Formats (200+)

**Tabular**: CSV, TSV, Excel (.xlsx, .xls), Parquet, Feather, HDF5, JSON, XML
**Genomics**: FASTA, FASTQ, SAM, BAM, VCF, BED, GFF, GTF, BigWig, .h5ad, .loom
**Chemistry**: PDB, SDF, MOL, MOL2, SMILES, CIF, XYZ, .gro, .log
**Imaging**: TIFF, ND2, LIF, CZI, DCM (DICOM), NIfTI, MRC, OME-TIFF
**Spectroscopy**: mzML, mzXML, MGF, .fid, .spc, .jdx
**Arrays**: NPY, NPZ, Zarr, MATLAB .mat, FITS, NetCDF

### Automated EDA with Python

```python
import pandas as pd
import numpy as np

def perform_eda(filepath, format_hint=None):
    """Perform comprehensive EDA on a scientific data file."""
    # Load data based on format
    if filepath.endswith('.csv'):
        df = pd.read_csv(filepath)
    elif filepath.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(filepath)
    elif filepath.endswith('.parquet'):
        df = pd.read_parquet(filepath)
    elif filepath.endswith('.h5ad'):
        import scanpy as sc
        adata = sc.read_h5ad(filepath)
        return scRNA_eda(adata)
    else:
        raise ValueError(f"Unsupported format. Try reading with appropriate library.")

    # Basic inspection
    print(f"Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"Data types:\n{df.dtypes}")
    print(f"Missing values:\n{df.isnull().sum() / len(df) * 100}%")
    print(f"Duplicates: {df.duplicated().sum()}")

    # Statistical summary
    print(f"\nNumeric summary:\n{df.describe()}")
    print(f"\nCategorical summary:\n{df.describe(include='object')}")

    return df
```

---

## Statistical Analysis

### Hypothesis Testing Decision Tree

| Data Type | Comparison | Test | Requirements |
|-----------|-----------|------|-------------|
| Continuous, 2 groups | Independent | Student's t-test or Mann-Whitney U | Normality check first |
| Continuous, 2 groups | Paired | Paired t-test or Wilcoxon signed-rank | Normality check first |
| Continuous, 3+ groups | Independent | ANOVA or Kruskal-Wallis | Normality, equal variance |
| Categorical, 2 groups | Independent | Chi-square or Fisher's exact | Expected counts >= 5 |
| Categorical, 3+ groups | Independent | Chi-square test | Expected counts >= 5 |
| Continuous | Correlation | Pearson (linear) or Spearman (rank) | Linearity for Pearson |
| Time-to-event | 2+ groups | Log-rank test (survival analysis) | Censored data |

### Statistical Best Practices

1. **Check assumptions** before choosing tests (normality with Shapiro-Wilk, equal variance with Levene's)
2. **Correct for multiple testing** (Bonferroni, Benjamini-Hochberg FDR) when running many comparisons
3. **Report effect sizes** alongside p-values (Cohen's d, odds ratio, hazard ratio)
4. **Use non-parametric tests** when assumptions are violated
5. **Bootstrap** for robust confidence intervals when sample sizes are small

```python
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

# Normality test
stat, p = stats.shapiro(data)

# Two-group comparison (with normality check)
if p > 0.05:  # Normal
    stat, p = stats.ttest_ind(group1, group2)
else:
    stat, p = stats.mannwhitneyu(group1, group2)

# Multiple testing correction
reject, corrected_p, _, _ = multipletests(p_values, method='fdr_bh')
```

---

## Publication-Quality Visualization

### Visualization Library Selection

| Library | Best For | Style | Interactivity |
|---------|---------|-------|--------------|
| **Matplotlib** | Full control, complex multi-panel figures | Customizable | Static |
| **Seaborn** | Statistical plots, built-in themes | Publication-ready | Static |
| **Plotly** | Interactive exploration, dashboards | Modern | Interactive |
| **NetworkX + Matplotlib** | Network/graph visualization | Customizable | Static |

### Key Visualization Types by Domain

**Bioinformatics**: UMAP scatter, heatmaps, volcano plots, dot plots, Sankey diagrams
**Cheminformatics**: Molecule grids, scaffold trees, activity cliffs, ADMET radar charts
**Clinical Research**: Kaplan-Meier curves, forest plots, waterfall plots, swimmer plots
**Genomics**: Manhattan plots, coverage tracks, Circos plots, ideograms
**General Science**: Box plots, violin plots, correlation matrices, PCA biplots

### Plotting Best Practices

```python
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set publication defaults
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 10,
    'axes.titlesize': 12,
    'axes.labelsize': 10,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
})

# Colorblind-safe palette
palette = ['#0072B2', '#E69F00', '#009E73', '#CC79A7', '#56B4E9', '#D55E00', '#F0E442']

# Volcano plot (common in genomics)
def volcano_plot(results, log2fc_col='log2FoldChange', pval_col='padj',
                 fc_threshold=1, pval_threshold=0.05, title='Volcano Plot'):
    results = results.copy()
    results['-log10_pval'] = -np.log10(results[pval_col].replace(0, np.nan))
    results['significant'] = (abs(results[log2fc_col]) > fc_threshold) & (results[pval_col] < pval_threshold)

    fig, ax = plt.subplots(figsize=(8, 6))
    colors = results['significant'].map({True: '#E64B35', False: '#4DBBD5'})
    ax.scatter(results[log2fc_col], results['-log10_pval'], c=colors, alpha=0.5, s=20)
    ax.axvline(x=fc_threshold, color='gray', linestyle='--', alpha=0.5)
    ax.axvline(x=-fc_threshold, color='gray', linestyle='--', alpha=0.5)
    ax.axhline(y=-np.log10(pval_threshold), color='gray', linestyle='--', alpha=0.5)
    ax.set_xlabel('Log2 Fold Change')
    ax.set_ylabel('-Log10 Adjusted P-value')
    ax.set_title(title)
    plt.tight_layout()
    return fig
```

### Multi-Panel Figure Layout

```python
from matplotlib.gridspec import GridSpec

fig = plt.figure(figsize=(16, 12))
gs = GridSpec(2, 3, figure=fig, hspace=0.35, wspace=0.3)

ax1 = fig.add_subplot(gs[0, 0])  # Top-left
ax2 = fig.add_subplot(gs[0, 1])  # Top-center
ax3 = fig.add_subplot(gs[0, 2])  # Top-right
ax4 = fig.add_subplot(gs[1, :])  # Bottom spanning all columns

# Use seaborn themes
sns.set_style("whitegrid")
sns.set_palette(palette)
```

---

## Large-Scale Data Processing

### Polars for Fast Data Operations

```python
import polars as pl

# Read data (10-100x faster than pandas)
df = pl.read_csv("large_file.csv")
df = pl.scan_csv("very_large_file.csv")  # Lazy evaluation

# Operations
result = (
    pl.scan_csv("data.csv")
    .filter(pl.col("value") > 0)
    .groupby("category")
    .agg([
        pl.col("value").mean().alias("mean"),
        pl.col("value").std().alias("std"),
        pl.count().alias("n")
    ])
    .collect()
)
```

### Dask for Out-of-Core Computing

```python
import dask.dataframe as dd

ddf = dd.read_csv("very_large_*.csv")  # Multiple files
result = ddf.groupby("category").value.mean().compute()
```

### Network Analysis

```python
import networkx as nx

G = nx.from_pandas_edgelist(df, source='source', target='target')
# Community detection
communities = nx.community.louvain_communities(G)
# Centrality
centrality = nx.betweenness_centrality(G)
# Visualization
pos = nx.spring_layout(G, k=0.5)
nx.draw(G, pos, node_size=50, alpha=0.6)
```

### Geospatial Analysis

```python
import geopandas as gpd

gdf = gpd.read_file("spatial_data.geojson")
gdf.plot(column='value', cmap='viridis', legend=True)
```

---

## Data Cleaning Checklist

1. Check for and handle missing values (impute, drop, or flag)
2. Verify data types match expectations
3. Remove exact duplicates
4. Standardize categorical labels (e.g., "Male"/"M"/"male" -> "Male")
5. Check for outliers using IQR or Z-score methods
6. Validate date/time formats and time zones
7. Ensure numeric ranges are within expected bounds
8. Cross-reference identifiers against reference databases when applicable
