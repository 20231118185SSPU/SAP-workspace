# Scientific Database Lookup Guide

## Overview

This guide covers querying 78+ public scientific databases via REST API. Use this reference when
the user needs to search compounds, genes, proteins, diseases, pathways, clinical trials, or any
other scientific entity.

## Query Workflow

1. Parse the user's query to identify the entity type (compound, gene, protein, disease, etc.)
2. Match to the appropriate database(s) using the selection guide below
3. Use `web_fetch` or `execute_command` (with `curl`) to call the REST API
4. Return structured results with the raw JSON, database name, and endpoint used

## Database Selection Guide

### Chemistry and Drug Discovery

| Query Intent | Primary Database | Secondary |
|-------------|-----------------|-----------|
| Compound properties, structure, names | **PubChem** (PUG REST) | ChEMBL |
| Bioactivity, assay data, targets | **ChEMBL** | PubChem BioAssay |
| Drug information, approvals, interactions | **DrugBank** (requires key) | PubChem |
| ADMET properties | **ChEMBL** | PubChem |
| Similar compounds, substructure search | **PubChem** | ChEMBL |
| Natural products | **PubChem** | NPAtlas |

**PubChem API** (free, no key required):
```
Base URL: https://pubchem.ncbi.nlm.nih.gov/rest/pug
Compound by name: /compound/name/aspirin/JSON
Compound by CID: /compound/cid/2244/JSON
Substructure search: POST /compound/fastidentity/smiles/{smiles}/JSON
Property lookup: /compound/cid/2244/property/MolecularWeight,LogP,XLogP3/JSON
```

**ChEMBL API** (free, no key required):
```
Base URL: https://www.ebi.ac.uk/chembl/api/data
Molecule search: /molecule/search.json?q=aspirin
Target search: /target/search.json?q=EGFR
Activity: /activity/search.json?q=molecule_chembl_id:CHEMBL25
```

### Biology and Genomics

| Query Intent | Primary Database | Secondary |
|-------------|-----------------|-----------|
| Gene information, sequences | **NCBI Gene** | Ensembl |
| Protein sequences, structures, function | **UniProt** | NCBI Protein |
| Gene expression, single-cell reference | **CELLxGENE Census** | GEO |
| Pathway information | **KEGG** | Reactome |
| Gene regulation, transcription factors | **ENCODE** | JASPAR |
| Protein-protein interactions | **STRING** | BioGRID |
| Genomic variants, clinical significance | **ClinVar** | COSMIC |
| Population allele frequencies | **gnomAD** (POST) | 1000 Genomes |
| Somatic mutations in cancer | **COSMIC** (requires key) | cBioPortal |
| Gene dependency in cancer cell lines | **DepMap** | Project SCORE |
| Protein structures (predicted) | **AlphaFold DB** | PDB |

**UniProt API** (free, no key required):
```
Base URL: https://rest.uniprot.org/uniprotkb
Search: /search?query=gene:BRCA1+AND+organism_id:9606&format=json&size=10
By accession: /P38398?format=json
Batch: /batch?format=json&ids=P38398,P04637
```

**NCBI Gene API** (free, API key recommended for higher rate):
```
Base URL: https://ncbi.nlm.nih.gov/oauth/request_token
Search: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gene&term=BRCA1[Gene]+AND+human[Organism]
Summary: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gene&id=672
```

**Ensembl API** (free, no key required):
```
Base URL: https://rest.ensembl.org
Gene lookup: /lookup/symbol/homo_sapiens/BRCA1?content-type=application/json
Sequence: /sequence/id/ENSG00000012048?type=genomic;content-type=application/json
Variant: /vep/human/hgvs/BRCA1:c.68_69delAG?content-type=application/json
Overlap: /overlap/region/human/17:43044295-43125364?feature=gene;content-type=application/json
```

### Clinical Research and Medicine

| Query Intent | Primary Database | Secondary |
|-------------|-----------------|-----------|
| Clinical trials | **ClinicalTrials.gov** | EU Clinical Trials |
| Drug-gene interactions, dosing | **PharmGKB** | CPIC |
| Variant pathogenicity | **ClinVar** | LOVD |
| Pharmacogenomics | **PharmGKB** | CPIC |
| Disease-gene associations | **Open Targets** | DisGeNET |
| Cancer driver genes | **COSMIC Cancer Gene Census** | OncoKB |
| Tumor mutational burden benchmarks | **TCGA via GDC** | cBioPortal |

**ClinicalTrials.gov API** (free, no key required):
```
Base URL: https://clinicaltrials.gov/api/v2
Search: /studies?query.term=cancer+immunotherapy&pageSize=20
By NCT ID: /studies/NCT00001172
Full study: /studies/NCT00001172?format=json
```

**PharmGKB API** (free, requires registration for full access):
```
Base URL: https://api.pharmgkb.com/v1
Chemicals: /data/chemical
Genes: /data/gene
Drug labels: /data/label
Clinical annotations: /data/clinicalAnnotation
```

**Open Targets API** (free, no key required):
```
Base URL: https://api.platform.opentargets.org/api/v4/graphql
GraphQL queries for targets, diseases, associations, evidence
Example: query { target(ensemblId: "ENSG00000133703") { id approvedName associatedDiseases { count rows { disease { id name } score } } } }
```

### Multi-Omics and Knowledge Graphs

| Query Intent | Database |
|-------------|----------|
| Precision medicine knowledge graph | **PrimeKG** |
| Multi-scale biological data | **PrimeKG** |
| Cancer dependencies | **DepMap** |
| Cancer imaging data | **NCI Imaging Data Commons** |

**DepMap API** (free, requires registration):
```
Base URL: https://depmap.org/portal/api
Gene dependency: /download?file=CRISPR_Achilles_gene_effect.csv
Cell line info: /download?file=cell_line_info.csv
Drug sensitivity: /download?file=PRISM_replicated_collapsed_score.csv
```

### Economics and Social Sciences

| Query Intent | Database |
|-------------|----------|
| Economic time series, GDP, inflation | **FRED** (requires free API key) |
| Financial data, treasury | **U.S. Treasury Fiscal Data** |
| Population demographics | **US Census Bureau API** |

**FRED API** (free API key):
```
Base URL: https://api.stlouisfed.org/fred
Series: /series/observations?series_id=UNRATE&api_key=YOUR_KEY&file_type=json
Search: /series/search?search_text=unemployment&api_key=YOUR_KEY&file_type=json
Categories: /category?api_key=YOUR_KEY&file_type=json
```

## Identifier Format Reference

| Entity | Identifier | Format Example | Database |
|--------|-----------|---------------|----------|
| Compound | PubChem CID | 2244 (numeric) | PubChem |
| Compound | CAS Number | 50-78-2 | PubChem/ChemSpider |
| Compound | InChIKey | BQJCRHHNABKAKU-KBQPJGBKSA-N | PubChem/ChEMBL |
| Compound | SMILES | CC(=O)Oc1ccccc1C(=O)O | Universal |
| Gene | NCBI Gene ID | 672 (numeric) | NCBI Gene |
| Gene | Ensembl ID | ENSG00000012048 | Ensembl |
| Gene | HGNC Symbol | BRCA1 | Universal |
| Protein | UniProt Accession | P38398 | UniProt |
| Protein | PDB ID | 1TUP | PDB |
| Variant | HGVS | BRCA1:c.68_69delAG | ClinVar |
| Variant | rsID | rs80357713 | dbSNP |
| Variant | gnomAD ID | 1-11839899-C-T | gnomAD |
| Disease | OMIM | 113705 | OMIM |
| Disease | MeSH | D001932 | PubMed |
| Clinical Trial | NCT Number | NCT00001172 | ClinicalTrials.gov |
| Pathway | KEGG ID | hsa05200 | KEGG |
| Taxonomy | NCBI TaxID | 9606 | NCBI Taxonomy |

## Identifier Cross-Reference Workflow

To convert between identifier types:
1. Use UniProt ID mapping: `https://rest.uniprot.org/idmapping/run`
2. Use NCBI eutils for Gene <-> Protein mapping
3. Use Ensembl lookup with external references
4. Use MyGene.info for quick gene/protein cross-references

## Cross-Database Query Strategy

For complex queries spanning multiple databases:
1. Start with the primary database for the entity type
2. Extract cross-references (e.g., UniProt accessions from NCBI Gene results)
3. Use those identifiers to query secondary databases
4. Merge and deduplicate results

Example -- "Find everything about EGFR inhibitor gefitinib":
1. PubChem: search "gefitinib" -> get CID, SMILES, properties
2. ChEMBL: search gefitinib -> get bioactivity, targets (EGFR)
3. UniProt: lookup EGFR -> get protein structure, function
4. ClinicalTrials.gov: search "gefitinib" -> get clinical trials
5. COSMIC: check EGFR mutations -> get resistance mutations

## API Key Management

**Free registration required**:
- DrugBank (academic license)
- FRED (free API key at fred.stlouisfed.org)
- NCBI E-utilities (free key for 10 requests/second)
- DepMap (free registration)
- PharmGKB (free registration)

**Paid/academic license required**:
- COSMIC (Sanger Institute subscription)

When API keys are needed, inform the user and suggest registration if not available.
Proceed without key if a free tier exists with limited functionality.

## Error Handling

1. Verify identifier format before querying (e.g., HGNC symbols should be uppercase)
2. Try alternative identifiers if primary lookup fails
3. If one database returns no results, try a secondary database
4. For rate-limited APIs, space out requests or use batch endpoints
5. Always report the database queried, endpoint, and whether results were found
