# Scientific Research Workflows Guide

## Overview

This reference covers scientific communication, clinical research workflows, hypothesis generation,
literature review methodology, and other research processes. Use this file when the user needs to
write papers, review literature, generate hypotheses, design experiments, or create clinical documents.

---

## Literature Review

### 7-Step Systematic Review Process

1. **Planning and Scoping**: Define the research question using PICO framework (Population, Intervention, Comparison, Outcome). Establish inclusion/exclusion criteria.

2. **Systematic Search**: Query multiple databases in parallel:
   - PubMed (biomedical): use MeSH terms + free text
   - Semantic Scholar (broad academic): use natural language queries
   - arXiv (preprints): for physics, CS, math, biology
   - Google Scholar (supplementary): for grey literature

3. **Screening**: Three-stage filtering:
   - Title screening (broad inclusion)
   - Abstract screening (relevance assessment)
   - Full-text review (detailed eligibility)

4. **Data Extraction**: Create a structured extraction form capturing: study design, sample size, key findings, limitations, and quality indicators.

5. **Quality Assessment**: Use appropriate tools per study type:
   - RCTs: Cochrane Risk of Bias Tool
   - Cohort studies: Newcastle-Ottawa Scale
   - Case-control: Newcastle-Ottawa Scale
   - Qualitative: CASP checklist

6. **Synthesis**: Organize findings THEMATICALLY, not chronologically. Identify patterns, contradictions, and knowledge gaps.

7. **Report Generation**: Produce a structured document with: Executive Summary, Background, Methods, Findings (by theme), Discussion, Conclusion, References.

### Literature Search Query Construction

```python
# PubMed search via E-utilities
import requests

def search_pubmed(query, max_results=50):
    """Search PubMed and return structured results."""
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    # Search
    search_url = f"{base}/esearch.fcgi"
    params = {"db": "pubmed", "term": query, "retmax": max_results, "retmode": "json"}
    ids = requests.get(search_url, params=params).json()["esearchresult"]["idlist"]
    # Fetch details
    fetch_url = f"{base}/esummary.fcgi"
    params = {"db": "pubmed", "id": ",".join(ids), "retmode": "json"}
    results = requests.get(fetch_url, params=params).json()["result"]
    return results

# Semantic Scholar search
def search_semantic_scholar(query, limit=50):
    """Search Semantic Scholar for academic papers."""
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query, "limit": limit,
        "fields": "title,year,authors,abstract,citationCount,openAccessPdf"
    }
    return requests.get(url, params=params).json()
```

---

## Hypothesis Generation

### Systematic Hypothesis Development

Follow this 8-step process:

1. **Understand the Phenomenon**: Clearly define the observation or data pattern to explain.

2. **Literature Review**: Search PubMed (biomedical) and web (other sciences) for relevant prior work.

3. **Evidence Synthesis**: Analyze and integrate literature findings. Identify contradictions and gaps.

4. **Generate Competing Hypotheses**: Formulate 3-5 distinct hypotheses explaining the phenomenon. Each should be:
   - Testable (specify what would confirm/reject it)
   - Falsifiable (specify what would disprove it)
   - Specific (avoid vague or overly broad claims)
   - Mechanistic (propose a biological/physical mechanism)

5. **Evaluate Hypothesis Quality**: Score each hypothesis on:
   - Plausibility (consistent with known science?)
   - Testability (can it be experimentally tested?)
   - Parsimony (simplest sufficient explanation?)
   - Novelty (does it advance beyond existing knowledge?)
   - Predictive power (does it make specific predictions?)

6. **Design Experimental Tests**: For each hypothesis, propose:
   - Key experiment(s) with controls
   - Expected outcomes if hypothesis is correct
   - Alternative outcomes and their interpretation
   - Required resources and timeline

7. **Formulate Testable Predictions**: Generate quantitative, specific predictions for each hypothesis.

8. **Generate Structured Report**: Produce a report with: Executive Summary, Competing Hypotheses (with mechanisms), Experimental Designs, Testable Predictions, Priority Ranking.

---

## Clinical Research

### Clinical Variant Interpretation Pipeline

```
Raw VCF/BAM → Variant QC → Functional Annotation → Pathogenicity Assessment → Therapeutic Implications → Clinical Report
```

**Steps**:
1. Parse variant calls from VCF files using pysam
2. Query ClinVar for clinical significance classifications
3. Query COSMIC for somatic mutation data (cancer)
4. Query gnomAD for population allele frequencies
5. Use ACMG/AMP guidelines for variant classification (Pathogenic, Likely Pathogenic, VUS, Likely Benign, Benign)
6. Cross-reference with DrugBank/PharmGKB for therapeutic implications
7. Search ClinicalTrials.gov for relevant clinical trials
8. Generate a structured clinical report

### Clinical Report Generation

A clinical report should include:
- Patient/demographic identifiers (de-identified)
- Specimen information and test methodology
- Variants detected with classification (ACMG 5-tier)
- Therapeutic implications and approved therapies
- Clinical trial recommendations
- Methodology description and limitations
- References to databases and guidelines used

### Pharmacogenomics Workflow

1. Identify pharmacogenes from patient genotype data
2. Query PharmGKB for drug-gene interactions and dosing guidelines
3. Check CPIC for genotype-phenotype translations
4. Generate personalized dosing recommendations based on:
   - Star allele diplotype
   - Metabolizer phenotype (ultrarapid, extensive, intermediate, poor)
   - Drug-specific guidelines from CPIC

---

## Scientific Writing

### Research Paper Structure

1. **Title**: Concise, specific, includes key findings
2. **Abstract**: 250 words max; Background, Methods, Results, Conclusion
3. **Introduction**: Problem statement, knowledge gap, research question, approach
4. **Methods**: Detailed, reproducible; include statistical methods and software versions
5. **Results**: Present findings without interpretation; use tables/figures
6. **Discussion**: Interpret findings, compare with literature, acknowledge limitations
7. **Conclusion**: Direct answer to research question, future directions
8. **References**: Consistent citation format (APA, Nature, Vancouver, IEEE)

### Citation Management

**Reference Formatting by Style**:
- **APA 7th**: Author, A. A. (Year). Title. Journal, Volume(Issue), Pages. DOI
- **Nature**: Author, A. Title. Journal Year, Volume, Pages.
- **Vancouver**: Author AA. Title. Journal. Year;Vol(Issue):Pages.
- **IEEE**: [Num] A. Author, "Title," Journal, vol. X, no. Y, pp. Z, Year.

**DOI Validation**: Use `https://doi.org/{doi}` to verify DOIs resolve correctly.

---

## Grant Proposal Writing

### Standard Grant Structure

1. **Specific Aims** (1 page): 2-3 aims, each with hypothesis, approach, and expected outcome
2. **Significance** (1-2 pages): Knowledge gap, importance, impact
3. **Innovation** (1 page): What is novel, conceptual/technical/methodological advances
4. **Approach** (6-12 pages): Detailed methodology per aim, preliminary data, statistical plan
5. **Timeline and Milestones**: Gantt chart with quarterly milestones
6. **Budget Justification**: Personnel, equipment, supplies, travel

---

## Peer Review Framework

When reviewing scientific papers, evaluate on these criteria:

1. **Originality**: Does it advance knowledge beyond existing work?
2. **Methodology**: Are methods appropriate, rigorous, and reproducible?
3. **Results**: Are findings supported by the data? Are statistics appropriate?
4. **Interpretation**: Are conclusions justified? Are limitations acknowledged?
5. **Presentation**: Is the writing clear? Are figures/tables informative?
6. **Reproducibility**: Could another researcher replicate this work?
7. **Ethics**: Are ethical considerations addressed (IRB, animal welfare, data privacy)?

---

## Poster and Presentation Generation

### Scientific Poster Layout

- **Size**: Typically A0 (841 x 1189 mm) or 48" x 36"
- **Columns**: 2-3 column layout
- **Sections**: Title/Authors, Abstract, Introduction, Methods, Results, Discussion, Conclusions, References
- **Design**: High contrast, large fonts (title 72pt+, body 24-36pt), minimal text per section
- **Figures**: Large, self-explanatory, with brief captions
- **Color**: Use a consistent palette, avoid red-green (colorblind-unfriendly)
