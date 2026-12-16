# Privacy

This plugin sends the text you pass in `state`, your question and your options or levels, together with your Decision Models API key as a Bearer token, to `https://api.decisionmodels.io/v1/systemone` over HTTPS (30 second timeout). New connections use processing hosted in the EU under the Decision Models data processing agreement. Connections saved before version 0.1.1 retain their previous routing while their account allows it. Validating the key sends one short fixed test sentence.

The plugin does not store requests, results or keys, does not log request content, and makes no other network calls. What Decision Models retains is governed by its own terms and the account's retention setting: https://decisionmodels.io/legal
