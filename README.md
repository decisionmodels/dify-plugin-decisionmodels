# Decision Models for Dify

Decision Models provides Dify tools for classification, scoring and yes/no decisions with probabilities.

Source code and helper tests: [github.com/decisionmodels/dify-plugin-decisionmodels](https://github.com/decisionmodels/dify-plugin-decisionmodels).

For questions about the plugin, email info@decisionmodels.io.

| Tool | Inputs | Outputs |
| --- | --- | --- |
| Decide - choose one option | `state`, `question`, `options` (one per line, optional `label: description`), `model`, `min_confidence` | `choice`, `confidence`, `probabilities`, `needs_review`, `decision_id` |
| Decide - score on levels | `state`, `question`, `levels` (lowest first) | `score`, `level`, `confidence`, `probabilities`, `decision_id` |
| Decide - yes or no | `state`, `question`, optional `yes_means` / `no_means` | `answer`, `probability`, `confidence`, `decision_id` |

## Setup after installation
1. Create an API key in the Decision Models dashboard and accept the DPA there (EU tier requests fail with HTTP 403 `dpa_acceptance_required` until it is accepted).
2. In Dify, open Plugins, select Decision Models, and choose Authorize. Enter the key and select "EU only" to use the EU tier. Authorizing makes one short connection-test decision, which uses API credit. An empty balance or missing EU DPA acceptance can prevent authorization.

## Connection requirements
The plugin needs outbound HTTPS (port 443) access from the Dify plugin daemon to the endpoint `https://api.decisionmodels.io` (the only network host it contacts). If your Dify installation routes traffic through a proxy or firewall, allow that host.

[Decision Models API documentation](https://decisionmodels.io/docs?utm_source=dify&utm_medium=docs&utm_campaign=integ-dify)

## Example: shared-inbox triage
User Input > Decide - choose one option (`state` = email text, `options` = billing / technical_support / sales / cancellation) > IF/ELSE on `needs_review` (human queue) else on `choice`.
