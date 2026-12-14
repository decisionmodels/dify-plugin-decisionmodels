from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from decisionmodels_api import ask, choice_question


class DecideChoiceTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        question = choice_question(tool_parameters["question"], tool_parameters["options"])
        answer = ask(self.runtime.credentials, tool_parameters["state"], question, tool_parameters.get("model", "s1-fast"))
        configured_minimum = tool_parameters.get("min_confidence")
        minimum = 0.7 if configured_minimum is None else float(configured_minimum)
        yield self.create_variable_message("choice", answer["choice"])
        yield self.create_variable_message("confidence", answer["confidence"])
        yield self.create_variable_message("probabilities", answer["probabilities"])
        yield self.create_variable_message("needs_review", answer["confidence"] < minimum)
        yield self.create_variable_message("decision_id", answer["decision_id"] or "")
        yield self.create_text_message(answer["choice"])
