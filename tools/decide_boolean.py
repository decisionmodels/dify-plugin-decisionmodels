from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from decisionmodels_api import ask, boolean_question


class DecideBooleanTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        question = boolean_question(tool_parameters["question"], tool_parameters.get("yes_means"), tool_parameters.get("no_means"))
        answer = ask(self.runtime.credentials, tool_parameters["state"], question, tool_parameters.get("model", "s1-fast"))
        probability = float(answer["noul"])
        yield self.create_variable_message("answer", "yes" if probability >= 0.5 else "no")
        yield self.create_variable_message("probability", probability)
        yield self.create_variable_message("confidence", max(probability, 1 - probability))
        yield self.create_variable_message("decision_id", answer["decision_id"] or "")
        yield self.create_text_message("yes" if probability >= 0.5 else "no")
