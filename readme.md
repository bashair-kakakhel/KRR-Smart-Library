
# RDF Smart Library Ontology

## Course Information

- Course: Knowledge Representation and Reasoning (KRR)
- Program: BS Artificial Intelligence
- Semester: 5th Semester
- Project: RDF Smart Library Ontology

## Project Overview

The RDF Smart Library Ontology is a knowledge representation system that organizes library information using RDF and OWL.

The system represents books, authors, categories, library members and loans as RDF resources and triples.

## Technologies

- Python
- Streamlit
- RDFLib
- OWL-RL
- SPARQL
- Pandas
- RDF Turtle

## Ontology Classes

1. Book
2. Author
3. Category
4. LibraryMember
5. Loan

## Main Features

- RDF knowledge graph
- OWL ontology schema
- Object and datatype properties
- SPARQL query interface
- OWL-RL reasoning
- Application-level data validation
- Eight automated test cases
- Turtle and CSV exports

## Dataset

The application currently includes demonstration book, author, category, member and loan records.

The project instructions identify Open Library Data Dumps as the proposed external catalogue source:

https://openlibrary.org/developers/dumps

The demonstration records are not claimed to have been downloaded from Open Library.

## Installation

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run Application

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## Project Outputs

The application creates a `smart_library_outputs` directory containing exported ontology and test results.

## Testing

Open the Test Cases section and run all eight test cases.

## Important Note

OWL-RL reasoning and application-level validation are separate operations. The validation checks do not constitute a complete OWL 2 DL consistency proof.
