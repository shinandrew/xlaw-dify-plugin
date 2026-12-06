from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.xlaw_client import XLawError, call


class XLawProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        key = str(credentials.get("api_key") or "").strip()
        if not key:
            raise ToolProviderCredentialValidationError("The X-Law API key is missing.")
        try:
            call(key, "GET", "/v1/balance", timeout=20)   # free: checks the key only
        except XLawError as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
