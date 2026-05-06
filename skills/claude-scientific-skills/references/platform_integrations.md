# Scientific Platform Integrations Guide

## Overview

This reference covers integration with major scientific research platforms, laboratory automation
systems, and cloud services. Use this file when the user needs to interact with Benchling,
LatchBio, Opentrons, DNAnexus, OMERO, LabArchives, or other scientific platforms.

---

## Benchling Integration

**Purpose**: Access and manage R&D data on the Benchling platform -- registry (DNA, proteins),
inventory, ELN entries, and workflows.

### Key Capabilities

- **Registry Operations**: Create/search DNA sequences, proteins, and other biological entities
- **Inventory Management**: Query and manage samples, containers, and plates
- **ELN Access**: Read and create notebook entries
- **Workflow Execution**: Build and run Benchling Apps
- **Data Warehouse**: Query structured data for analysis

### Authentication

Benchling uses API tokens generated from user settings. Store tokens securely as environment variables.

### Common Operations

```
# API Base URL format: https://{tenant}.benchling.com/api/v2

# Search for DNA sequences
GET /api/v2/dna-sequences?schemaId={schema_id}&name={search_term}

# Get folder contents
GET /api/v2/folders/{folder_id}

# Create a notebook entry
POST /api/v2/entries
{
    "name": "Experiment: {title}",
    "folderId": "{folder_id}",
    "fields": {...}
}
```

---

## LatchBio Integration

**Purpose**: Build, deploy, and execute bioinformatics workflows on the Latch cloud platform.

### Key Capabilities

- **Workflow Development**: Create workflows using Latch SDK (Python-based)
- **Task Execution**: Run bioinformatics pipelines (alignment, variant calling, etc.)
- **Data Management**: Access and manage large-scale genomics data in Latch Data
- **Visualization**: Launch interactive notebooks and visualization tools

### Workflow Structure

Latch workflows are defined as Python functions with type annotations:
```python
from latch import small_task, workflow

@small_task
def align_reads(sample_id: str, fastq_path: str) -> str:
    """Align sequencing reads using BWA-MEM2."""
    # Implementation
    return bam_path

@workflow
def alignment_pipeline(sample_sheet: str, output_dir: str) -> str:
    """End-to-end alignment pipeline."""
    # Orchestrate tasks
    return final_output
```

---

## Opentrons Integration

**Purpose**: Create, edit, and debug Python protocols for the Opentrons liquid handling robot.

### Protocol Structure

```python
from opentrons import protocol_api

metadata = {"apiLevel": "2.16"}

def run(protocol: protocol_api.ProtocolContext):
    # Labware
    tiprack = protocol.load_labware("opentrons_96_tiprack_300ul", "1")
    plate = protocol.load_labware("corning_96_wellplate_360ul", "2")
    reservoir = protocol.load_labware("nest_12_reservoir_15ml", "3")

    # Pipettes
    p300 = protocol.load_instrument("p300_single_gen2", "right", tip_racks=[tiprack])

    # Commands
    p300.transfer(100, reservoir["A1"], plate.wells_by_name()["A1"])
```

### Best Practices

1. Always specify `apiLevel` in metadata
2. Use `transfer()` for simple liquid moves, `aspirate()/dispense()` for complex ones
3. Set appropriate flow rates and blow-out settings for viscous liquids
4. Include a tip blowout step when accuracy is critical
5. Test protocols with water before using valuable reagents

---

## DNAnexus Integration

**Purpose**: Genomics and biomedical data analysis on the DNAnexus cloud platform.

### Key Capabilities

- **Job Execution**: Run bioinformatics tools (GATK, BWA, Samtools, etc.) on cloud compute
- **Data Management**: Upload/download genomic data, manage projects
- **Workflow Automation**: Build and run WDL/CWL workflows
- **Collaboration**: Share data and results across teams

### Typical Workflow

1. Upload sequencing data (FASTQ/BAM) to DNAnexus project
2. Run alignment pipeline (BWA-MEM2 -> SAMtools -> Picard)
3. Execute variant calling (GATK HaplotypeCaller)
4. Annotate variants (VEP, ANNOVAR)
5. Download results for local analysis or visualization

---

## OMERO Integration

**Purpose**: Interact with the OMERO microscopy data management system using Python.

### Key Capabilities

- **Image Access**: Browse and retrieve images from OMERO server
- **Metadata Extraction**: Extract acquisition metadata (channels, timestamps, pixel size)
- **ROI Management**: Create, read, update regions of interest
- **Annotation**: Attach measurements and annotations to images

```python
import omero.gateway as gateway

# Connect to OMERO
conn = gateway.connect("host", port, "username", "password")

# Browse images
images = conn.getObjects("Image", opts={"project": project_id})
for img in images:
    print(f"Image: {img.getName()}, Size: {img.getSizeX()}x{img.getSizeY()}")
    pixels = img.getPrimaryPixels()
    # Process image data
```

---

## LabArchives Integration

**Purpose**: Interact with LabArchives Electronic Lab Notebook via REST API.

### Key Capabilities

- **Entry Management**: Create, read, update, delete notebook entries
- **Attachment Handling**: Upload and download files attached to entries
- **Search**: Search across notebooks for specific content
- **Version Control**: Access entry version history

---

## Protocols.io Integration

**Purpose**: Manage and share scientific protocols using the protocols.io API.

### Key Capabilities

- **Protocol Search**: Find published protocols by keyword, method, or category
- **Protocol Management**: Create and version protocols
- **Step Management**: Define protocol steps with detailed instructions
- **Sharing**: Control protocol visibility and collaboration settings

---

## Ginkgo Cloud Lab

**Purpose**: Submit and manage protocols on the Ginkgo Bioworks cloud laboratory platform.

### Key Capabilities

- **Protocol Submission**: Submit wet-lab protocols for automated execution
- **Status Tracking**: Monitor protocol execution progress
- **Result Retrieval**: Download experimental results and data

---

## General Integration Best Practices

1. **Secure Credential Storage**: Always use environment variables or secure vaults for API keys, never hardcode them.
2. **Rate Limiting**: Respect API rate limits; implement exponential backoff for retries.
3. **Error Handling**: Wrap API calls in try/except blocks with meaningful error messages.
4. **Data Validation**: Validate data before submission to external platforms.
5. **Batch Operations**: Use batch endpoints when available to reduce API calls.
6. **Logging**: Log API interactions for debugging and audit trails.
7. **Timeout Handling**: Set appropriate timeouts for long-running operations.
8. **Data Caching**: Cache frequently accessed data to reduce redundant API calls.
