"""Final application smoke tests for import and configuration integrity."""

import importlib

import pytest


APPLICATION_MODULES = (
    "app",
    "config.settings",
    "modules.upload",
    "modules.profiling",
    "modules.cleaning",
    "modules.eda",
    "modules.anomaly_detection",
    "modules.ai_analyst",
    "modules.reports",
    "modules.powerbi",
    "services.profiling_service",
    "services.cleaning_service",
    "services.eda_service",
    "services.anomaly_service",
    "services.ollama_service",
    "services.ai_analyst_service",
    "services.insights_service",
    "services.report_service",
    "services.powerbi_service",
    "services.dashboard_service",
    "utils.file_handler",
    "utils.validators",
    "utils.ui",
)


@pytest.mark.parametrize("module_name", APPLICATION_MODULES)
def test_application_module_imports(module_name: str) -> None:
    """Every runtime module should import in the configured environment."""

    assert importlib.import_module(module_name) is not None
