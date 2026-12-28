# BITS Insider

A question-answering assistant for students considering BITS Pilani (Pilani, Goa and Hyderabad campuses). It is being built to answer from official documents, cite its sources, and say so when it doesn't know.

> **Unofficial student project.** Not affiliated with or endorsed by BITS Pilani. Always confirm fees, cutoffs and deadlines on the [official admissions site](https://admissions.bits-pilani.ac.in/).

**Status: early development.** Data collection scripts are written. Search and the chat interface are not built yet.

## Why this project

General chatbots often mix up years, campuses and placement phases. This project handles the two kinds of question separately:

- **Text questions**, such as "What is Practice School?", will use retrieval-augmented generation (RAG): find the relevant passage, then answer only from it.
- **Number questions**, such as "What was the CSE cutoff at Goa?", will use a facts table in which every value has a year, campus and source.

## How it will work

```mermaid
flowchart LR
    A[Official pages and PDFs] --> B[Extract and clean]
    B --> C[Split into chunks]
    C --> D[(Search index)]
    B --> E[(Facts table)]
    Q[Question] --> R{Text or number?}
    R --> D
    R --> E
    D --> G[Answer with citations]
    E --> G
```

## Setup

Requires Python 3 and Git. These commands are for Windows PowerShell:

```powershell
git clone https://github.com/Adit-Kothari/BITS-insiders.git
cd BITS-insiders
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Usage

Download and clean the pages listed in `sources.csv`:

```powershell
.\.venv\Scripts\python.exe scrape.py
```

List more BITS links worth adding (nothing is downloaded):

```powershell
.\.venv\Scripts\python.exe scrape.py --discover
```

Extract text from a PDF, page by page:

```powershell
.\.venv\Scripts\python.exe extract.py data\ar.pdf data\ar_pages.json
```

## Files

| File | Purpose |
|---|---|
| `sources.csv` | Pages to collect, with campus, category and source tier |
| `scrape.py` | Downloads pages, removes menus, and records what changed |
| `extract.py` | Extracts text from a PDF |
| `show.py` | Finds a phrase in the text extracted to `data/ar_pages.json` |
| `try_regex.py` | Tests the pattern used to split the regulations into clauses |
| `data/facts.csv` | Fees, cutoffs, scholarships, placements and Practice School figures, with sources |
| `data/applicant_questions.csv` | Draft questions for testing |
| `data/text/` | Hand-written explanations with source links |

## Data rules

- The scraper follows `robots.txt`, pauses between requests and stops when a site refuses.
- Official documents are not stored in this repository, because BITS owns them. The scripts download them again.
- Every number keeps its source. Placement figures also keep their phase, because early-phase figures are not full-year results.
- No personal data about students is collected.

## Roadmap

- [x] PDF text extraction
- [x] Web scraper
- [ ] Split documents into chunks
- [ ] Test set of 100 questions
- [ ] Keyword and embedding search
- [ ] Cited answers, with "I don't know" when evidence is missing
- [ ] Web interface and launch
- [ ] Student contributions with moderation

## Contributing

Found a wrong or outdated number? Open an issue with a link to the official source.
