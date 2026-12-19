# Evaluating policy answers with Python and Azure AI Search

[Python evaluator](evaluate.py) for source accuracy and abstention in a retrieval-augmented generation system. Try a deterministic extractive baseline using two fictional policies, or retrieve documents from an existing Azure AI Search index.

## Run locally

```sh
python -m unittest -v
python evaluate.py
python evaluate.py --ask "When is a travel receipt required?"
python evaluate.py --ask "What is the hotel cap?" 
```

Use Python 3.11+. Expect above 40 USD from travel.txt and no answer for the hotel question. A tie or missing match leads to abstention. The local baseline uses word overlap and two extraction patterns. It does not call an LLM. To grade your own model, copy cases.json and replace the answer and sources while retaining the reference and citation. Set expected to true for each result that must pass. Run `python evaluate.py --cases observations.json`.

### Optional cloud retrieval

Install `python -m pip install -r requirements.txt`. Use an existing test index with a searchable content string and a retrievable source filename. Set AZURE_SEARCH_ENDPOINT and AZURE_SEARCH_INDEX, then sign in with an identity that has Search Index Data Reader access. Run `python evaluate.py --azure --ask "When is a travel receipt required?"`. This sends the question to Azure and reranks up to five hits locally. Cloud queries may incur costs.

## Scenario

```mermaid
flowchart TD
  A[Question] --> B[Retrieve policy excerpts]
  B --> C{Evidence available?}
  C -->|Yes| D[Answer with source]
  C -->|No| E[Abstain]
  D --> F[Check fact and citation]
  E --> F
```

## Test data and credits

The examples in [cases.json](cases.json) include both accepted and rejected outcomes. The original jq check is optional. The application runs independently.

The [upstream project](https://github.com/Azure-Samples/azure-search-openai-demo-csharp) retains its own license and notices. The implementation here is a separate demonstration using synthetic data. No production service or real transaction is involved.
