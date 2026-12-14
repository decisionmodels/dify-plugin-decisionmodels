# Decision Models for Dify

Decision Models provides Dify tools for classification, scoring and yes/no decisions with probabilities.

**Status: source preview.** This repository holds the plugin source only. There is no release, no packaged `.difypkg` and no Dify Marketplace listing yet. The Choice, Score and Yes/No request payloads were tested against the Decision Models EU API and the helper unit tests pass (`python tests/test_api.py`); running and packaging the plugin inside Dify is still pending.

For questions about the plugin, email info@decisionmodels.io.

| Tool | Inputs | Outputs |
| --- | --- | --- |
| Decide - choose one option | `state`, `question`, `options` (one per line, optional `label: description`), `model`, `min_confidence` | `choice`, `confidence`, `probabilities`, `needs_review`, `decision_id` |
| Decide - score on levels | `state`, `question`, `levels` (lowest first) | `score`, `level`, `confidence`, `probabilities`, `decision_id` |
| Decide - yes or no | `state`, `question`, optional `yes_means` / `no_means` | `answer`, `probability`, `confidence`, `decision_id` |

## Setup after installation
1. Create an API key in the Decision Models dashboard and accept the DPA there (EU tier requests fail with HTTP 403 `dpa_acceptance_required` until it is accepted).
2. In Dify, open Plugins, select Decision Models, and choose Authorize. Enter the key and select "EU only" to use the EU tier. The plugin needs outbound HTTPS access to `api.decisionmodels.io`.

## Example: shared-inbox triage
User Input > Decide - choose one option (`state` = email text, `options` = billing / technical_support / sales / cancellation) > IF/ELSE on `needs_review` (human queue) else on `choice`.
