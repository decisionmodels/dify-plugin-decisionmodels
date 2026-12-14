# Privacy

This plugin sends the text you pass in `state`, your question and your options or levels, together with your Decision Models API key as a Bearer token, to `https://api.decisionmodels.io/v1/systemone` over HTTPS (30 second timeout). With the region setting "EU only" it sends the header `S1-Region: eu` and the request is processed on the EU tier under the Decision Models data processing agreement. Validating the key sends one short fixed test sentence.

The plugin does not store requests, results or keys, does not log request content, and makes no other network calls. What Decision Models retains is governed by its own terms and the account's retention setting: https://decisionmodels.io/legal
