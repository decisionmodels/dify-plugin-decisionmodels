from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from decisionmodels_api import DecisionModelsError, ask, boolean_question


class DecisionModelsProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # No key-only endpoint exists (/v1/balance needs a dashboard session, /v1/models is public),
        # so validate with one real, tiny decision (about 40 input tokens). It also surfaces
        # 402 insufficient_credit and 403 dpa_acceptance_required / tier_not_allowed at connect time.
        try:
            ask(credentials, "Connection check.", boolean_question("Is this sentence a test?"), model="s1-fast")
        except DecisionModelsError as error:
            raise ToolProviderCredentialValidationError(str(error)) from None
