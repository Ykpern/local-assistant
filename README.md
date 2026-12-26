# Local Knowledge Assistant

[![Tests](https://github.com/Ykpern/local-assistant/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/local-assistant/actions/workflows/tests.yml)

A local knowledge assistant can answer only from the material it can retrieve. This repository intentionally demonstrates lexical retrieval with an explicit no-match path rather than inventing answers.

## How it works

The core assistant compares sets of query terms and known question keys. The workflow measures coverage based on a confidence threshold. The independent retrieval experiment weights matching terms using smoothed inverse document frequency and provides term contributions as an explanation for the selected answer.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/local-assistant.git
cd local-assistant
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`knowledge` maps question-like text to supplied answers; `questions` are queries and `threshold` configures the main workflow's review queue.

| Field | Shape in the fixture |
| --- | --- |
| `knowledge` | object (2 keys) |
| `questions` | array (3 items; string) |
| `threshold` | number |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `coverage` | Core response coverage | `0.6666666666666666` |
| `review_queue` | Questions requiring review | `["unrelated weather"]` |
| `engineering_analysis.abstentions` | Queries with no matching terms | `1` |

The `engineering_analysis` section comes from `retrieval_explanations.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a similarly worded knowledge entry and inspect how matching vocabulary and explanation scores differ.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`lexical_assistant.py`](lexical_assistant.py) | Retrieve by lexical overlap. |
| [`question_evaluation.py`](question_evaluation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`retrieval_explanations.py`](retrieval_explanations.py) | Calculate TF-IDF contributions. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `retrieval_explanations.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_retrieval_explanations.py`](test_retrieval_explanations.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['abstentions'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_lexical_assistant.py
python test_question_evaluation.py
python test_server.py
python test_retrieval_explanations.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is deterministic information retrieval, not a generative LLM or an expert assistant. It does not infer answers missing from the supplied knowledge.
