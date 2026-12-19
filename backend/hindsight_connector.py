"""Hindsight integration boundary.

Mohitha must replace or complete the TODO section when the Hindsight SDK/module
and its exact function signatures are available. This module intentionally does
not guess those APIs or fabricate incident search results.
"""

from importlib import import_module
from typing import Any, Dict, List, Optional


class HindsightIntegrationUnavailable(RuntimeError):
    """Raised when an Hindsight integration is not configured."""


class HindsightConnector:
    """Thin adapter for Mohitha's Hindsight implementation."""

    def __init__(self) -> None:
        # Mohitha should provide these environment variable names and the
        # target module contract when the Hindsight SDK is chosen.
        import os

        self.module_name = os.getenv("HINDSIGHT_MODULE")
        self.retrieve_method = os.getenv("HINDSIGHT_RETRIEVE_METHOD")
        self.store_method = os.getenv("HINDSIGHT_STORE_METHOD")

        self._module: Optional[Any] = None
        if self.module_name:
            try:
                self._module = import_module(self.module_name)
            except (ImportError, ModuleNotFoundError):
                self._module = None

    def is_available(self) -> bool:
        return bool(
            self._module
            and self.retrieve_method
            and callable(getattr(self._module, self.retrieve_method, None))
        )

    def retrieve_similar_incidents(
        self, incident: Dict[str, Any], limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Retrieve real historical incidents from Hindsight.

        The configured method is called as:
            module.<HINDSIGHT_RETRIEVE_METHOD>(incident=incident, limit=limit)

        Mohitha must document that method's return shape and normalize it
        before this backend exposes it. Until it is configured, this returns [].
        """
        if not self.is_available():
            return []

        method = getattr(self._module, self.retrieve_method)
        results = method(incident=incident, limit=limit)
        if results is None:
            return []
        if not isinstance(results, list):
            raise RuntimeError("Hindsight retrieve method must return a list.")
        return results

    def store_confirmed_incident(
        self, incident: Dict[str, Any], solution: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Store a confirmed incident and its solution in Hindsight.

        This intentionally fails until Mohitha provides the configured SDK
        module and store method.
        """
        if not self._module or not self.store_method:
            raise HindsightIntegrationUnavailable(
                "Hindsight storage is not configured."
            )

        method = getattr(self._module, self.store_method, None)
        if not callable(method):
            raise HindsightIntegrationUnavailable(
                "The configured Hindsight storage method is unavailable."
            )

        return method(incident=incident, solution=solution)

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get history through Hindsight when configured.

        No API shape is assumed because Mohitha has not supplied it. An
        implementation may call a Hindsight SDK's history method here.
        """
        if not self.is_available():
            return []

        history_method = getattr(self._module, "get_history", None)
        if not callable(history_method):
            return []
        results = history_method(limit=limit)
        return results if isinstance(results, list) else []

    def retrieve_confirmed_solutions(
        self, incident: Dict[str, Any], limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Retrieve confirmed solutions once Mohitha provides the SDK contract."""
        if not self.is_available():
            return []

        method = getattr(self._module, "retrieve_confirmed_solutions", None)
        if not callable(method):
            return []
        results = method(incident=incident, limit=limit)
        return results if isinstance(results, list) else []
