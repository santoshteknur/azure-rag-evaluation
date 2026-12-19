# Can the answer cite the right policy?

**Can a policy assistant distinguish a documented rule from a plausible guess?**

A C# and Azure AI Search evaluation set for grounded answers and missing information.

## Scope

This is a companion lab for [Azure-Samples/azure-search-openai-demo-csharp](https://github.com/Azure-Samples/azure-search-openai-demo-csharp). The application and its history belong to the upstream contributors. The lab adds synthetic examples, a decision rule and a procedure for evaluating observations. The examples are test inputs, not measured results from a running application. The upstream project does not promise this lab's proposed behavior.

```mermaid
flowchart TD
  A[Question] --> B[Retrieve policy excerpts]
  B --> C{Evidence available?}
  C -->|Yes| D[Answer with source]
  C -->|No| E[Abstain]
  D --> F[Check fact and citation]
  E --> F
```

## Try the rule offline

With jq 1.6 or newer, run the following in this directory.

```sh
jq -e -f check.jq cases.json
```

All 6 cases should match their expected verdicts. A mismatch exits with an error. To evaluate your own observations, copy the JSON, keep each case ID unique and set `expected` to `true` for every outcome that must satisfy the rule. Keep test data fictional.

The reference fields are the answer key. Edit only answer and sources for a live run. The check requires exact normalized facts and a single correct source, or abstention with no sources. It does not score free-form prose.

## Collect observations

1. Read the two synthetic policies in this lab. Use an isolated test index containing only these documents if running the upstream sample. Follow its ingestion guide. Azure resources may incur costs.
2. Ask each question in a fresh conversation. Normalize the answer to the requested short phrase or null when the model explicitly abstains. Record cited filenames without paths. Disregard any citation added by the evaluator.
3. Judge factual support manually before normalizing. Repeat with the relevant document removed and update the reference answer and citation to null for that test.
4. Remove any temporary billable resources when done.


Record the upstream revision, runtime, input, observed outcome and any limitations in a separate results file. Never commit credentials, real customer records or raw private traces. If the sample lacks a required observation, record that gap instead of treating it as a pass.

## Attribution

The [upstream project](https://github.com/Azure-Samples/azure-search-openai-demo-csharp) retains its own license and notices. Follow the linked project README for setup instructions. The offline check needs no cloud services.
