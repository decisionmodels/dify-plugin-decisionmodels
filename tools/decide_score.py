from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from decisionmodels_api import ask, score_question, split_lines


class DecideScoreTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        levels = split_lines(tool_parameters["levels"])
        question = score_question(tool_parameters["question"], tool_parameters["levels"])
        answer = ask(self.runtime.credentials, tool_parameters["state"], question, tool_parameters.get("model", "s1-fast"))
        nearest = levels[min(max(round(answer["score"]), 0), len(levels) - 1)]
        yield self.create_variable_message("score", answer["score"])
        yield self.create_variable_message("level", nearest)
        yield self.create_variable_message("confidence", answer["confidence"])
        yield self.create_variable_message("probabilities", answer["probabilities"])
        yield self.create_variable_message("decision_id", answer["decision_id"] or "")
        yield self.create_text_message(nearest)
