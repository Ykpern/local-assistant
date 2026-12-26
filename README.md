# Local Knowledge Assistant

A local knowledge assistant can answer only from the material it can retrieve. This repository intentionally demonstrates lexical retrieval with an explicit no-match path rather than inventing answers.

[![Tests](https://github.com/Ykpern/local-assistant/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/local-assistant/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/local-assistant.git
cd local-assistant
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Two known questions and one unanswered question

The local knowledge base contains Python testing and SQLite entries. Both related questions receive matches; the weather question enters the review queue. Coverage is two thirds and the independent retriever abstains once.

`knowledge` maps question-like text to supplied answers; `questions` are queries and `threshold` configures the main workflow's review queue.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "knowledge": {
    "python test": "Run python test_lexical_assistant.py",
    "database sqlite": "Use sqlite3"
  },
  "questions": [
    "python test",
    "database sqlite",
    "unrelated weather"
  ],
  "threshold": 0.5
}
```

- Core response coverage: `0.6666666666666666` (`coverage`)
- Questions requiring review: `["unrelated weather"]` (`review_queue`)
- Queries with no matching terms: `1` (`engineering_analysis.abstentions`)

## An answer should be backed by a match

The core assistant compares sets of query terms and known question keys. The workflow measures coverage based on a confidence threshold. The independent retrieval experiment weights matching terms using smoothed inverse document frequency and provides term contributions as an explanation for the selected answer.

Weighted lexical overlap makes rare matching terms more informative. Keep the threshold-based abstention rather than inventing a reply when no entry provides sufficient overlap.

### Lexical retrieval and answer explanations

The TF-IDF branch scores known keys by matching vocabulary; it returns an abstention when there is no positive match.

```mermaid
flowchart TD
    A["Knowledge entries"] --> B["Tokenize document keys"]
    B --> C["Calculate inverse-document frequencies"]
    D["Incoming question"] --> E["Tokenize query"]
    E --> F["Calculate matched-term contributions per entry"]
    C --> F
    F --> G["Rank candidate entries"]
    G --> H{"Positive matching score?"}
    H -->|No| I["Return no answer"]
    H -->|Yes| J["Retrieve supplied answer"]
    J --> K["Include matched-term contributions"]
    I --> L["Append response"]
    K --> L
    L --> M["Report responses and abstentions"]
```

### Source paths

- [`lexical_assistant.py`](lexical_assistant.py) — Retrieve by lexical overlap. Code: `words`, `answer`.
- [`question_evaluation.py`](question_evaluation.py) — Answers and abstention report (scenario orchestration). Code: `base_run`, `run`.
- [`retrieval_explanations.py`](retrieval_explanations.py) — Calculate TF-IDF contributions. Code: `analyze`.

## Try another case

Add a similarly worded knowledge entry and inspect how matching vocabulary and explanation scores differ.

## Check the implementation

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_lexical_assistant.py
python test_question_evaluation.py
python test_server.py
python test_retrieval_explanations.py
python test_client.py
python test_batch_runner.py
```

[`test_retrieval_explanations.py`](test_retrieval_explanations.py) checks the sample invariants, including:

```python
self.assertEqual(report['abstentions'], 1)
```

## Known limitations

This is deterministic information retrieval, not a generative LLM or an expert assistant. It does not infer answers missing from the supplied knowledge.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
