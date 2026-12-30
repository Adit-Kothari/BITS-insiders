# BITS Insider

A question-answering assistant for students considering BITS Pilani (Pilani, Goa and Hyderabad campuses). It is being built to answer from official documents, cite its sources, and say so when it doesn't know.

> **Unofficial student project.** Not affiliated with or endorsed by BITS Pilani. Always confirm fees, cutoffs and deadlines on the [official admissions site](https://admissions.bits-pilani.ac.in/).

**Status: early development.** Data collection, keyword and meaning search, and written answers with sources work from the command line. The chat interface is not built yet.

**Accuracy so far:** 88 of 100 correct, 7 declined and 5 wrong (31 December 2026), after checking every answer by hand. The earlier version without a language model got 40. It is not ready for real applicants. See [TEST_RESULTS.md](TEST_RESULTS.md) for every question and answer.

## Why this project

General chatbots often mix up years, campuses and placement phases. This project handles the two kinds of question separately:

- **Text questions**, such as "What is Practice School?", will use retrieval-augmented generation (RAG): find the relevant passage, then answer only from it.
- **Number questions**, such as "What was the CSE cutoff at Goa?", will use a facts table in which every value has a year, campus and source.

## How it will work

```mermaid
flowchart LR
    A[Official pages, PDFs and student video notes] --> B[Extract and clean]
    B --> C[Split into chunks]
    C --> D[Keyword search]
    C --> E[Meaning search]
    Q[Question] --> D
    Q --> E
    D --> F[Best 10 passages]
    E --> F
    T[Facts table] --> G[Gemini writes a short answer]
    F --> G
    G --> H{"Is every number in the cited sources?"}
    H -->|yes| I[Answer with sources]
    H -->|no| J["I don't have a reliable answer"]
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

Extract text from a PDF, page by page. Download the [2025-26 Bulletin](https://www.bits-pilani.ac.in/wp-content/uploads/uploadsnew/Academic-Bulletin-2025-26.pdf) as `data\bulletin.pdf` first:

```powershell
.\.venv\Scripts\python.exe extract.py data\bulletin.pdf data\bulletin_pages.json
```

Split everything into chunks, then read a few:

```powershell
.\.venv\Scripts\python.exe make_chunks.py
.\.venv\Scripts\python.exe make_chunks.py --find "EEE F342"
```

Build the index for searching by meaning. The model runs on your computer and is downloaded once (about 70 MB):

```powershell
.\.venv\Scripts\python.exe embed.py
```

Create a [Gemini API key](https://aistudio.google.com/apikey) and save it in a file named `.env`, which Git ignores:

```
GEMINI_API_KEY=your-key
```

On Gemini's free tier, Google may use what you send to improve its products. This project sends the question and passages from its own data.

Ask a question and get a short answer with its source. Without a key, or with `--simple`, a simpler rule-based version answers:

```powershell
.\.venv\Scripts\python.exe ask.py "cse cutoff goa"
.\.venv\Scripts\python.exe ask.py "mess timings" --campus hyderabad
```

Measure accuracy. The first command runs the questions used during development; the second runs the 100-question test and rewrites `TEST_RESULTS.md`; the third checks whether search finds the answers, and needs no key:

```powershell
.\.venv\Scripts\python.exe evaluate.py
.\.venv\Scripts\python.exe evaluate.py --hundred
.\.venv\Scripts\python.exe evaluate.py --sources
```

See the raw search results:

```powershell
.\.venv\Scripts\python.exe search.py "hostel rooms for first year" --campus goa
```

## Files

| File | Purpose |
|---|---|
| `sources.csv` | Pages to collect, with campus, category, source tier and the year each applies to |
| `scrape.py` | Downloads pages, removes menus, and records what changed |
| `extract.py` | Extracts text from a PDF |
| `pdf_text.py` | Reads two-column pages in the correct order |
| `show.py` | Finds a phrase in extracted text |
| `make_chunks.py` | Splits the text into chunks by course, semester table, question or section |
| `search.py` | Finds the best chunks for a question by keyword (BM25) |
| `ask.py` | Answers a question. Also holds the simple version that needs no language model |
| `embed.py` | Search by meaning, with a local embedding model |
| `rag.py` | Finds sources, asks Gemini, and checks the numbers in its answer |
| `llm.py` | The only file that talks to Gemini |
| `evaluate.py` | Scores `ask.py` on the test questions |
| `data/facts.csv` | Fees, cutoffs, scholarships, placements and Practice School figures, with sources |
| `TEST_RESULTS.md` | Latest result of the 100-question test |
| `data/hand_checks.csv` | Marks corrected by hand, with reasons |
| `data/test_100.csv` | 100 applicant questions with correct answers and where each is found |
| `data/test_questions.csv` | 50 questions with expected answers, split into dev and test |
| `data/applicant_questions.csv` | Draft questions for testing |
| `data/text/` | Hand-written explanations with source links. Files starting with `vlog_` are short notes on student YouTube videos |

## Data rules

- The scraper follows `robots.txt`, pauses between requests and stops when a site refuses.
- Official documents are not stored in this repository, because BITS owns them. The scripts download them again.
- Every number keeps its source. Placement figures also keep their phase, because early-phase figures are not full-year results.
- Notes on student videos are paraphrased, link to the video, and are labelled `student experience`. Where a claim differs from an official document, the note says so.
- No personal data about students is collected.

## Roadmap

- [x] PDF text extraction
- [x] Web scraper
- [x] Split documents into chunks
- [x] Test set of 100 questions
- [x] Keyword search
- [x] Embedding search
- [x] Cited answers, with "I don't know" when evidence is missing
- [x] Reach at least 85 of 100 on the test
- [ ] Test on questions from real applicants
- [ ] Web interface and launch
- [ ] Student contributions with moderation

## Contributing

Found a wrong or outdated number? Open an issue with a link to the official source.
