"""Test that the public API is importable from the package root."""


def test_top_level_imports() -> None:
    from eda_cdm import (  # noqa: PLC0415
        Component,
        CurrentBudgetEntry,
        Design,
        Net,
        NetRole,
        Pin,
        PinRef,
        PowerDomain,
        ProjectConfig,
        ProjectMeta,
        ProjectSources,
        load_design,
        load_project_config,
        save_design,
    )

    # Smoke: instantiating one model from the top-level import works
    meta = ProjectMeta(name="X", description="Y")
    Design(project=meta)
    assert (
        Component.__module__,
        Net.__module__,
        PowerDomain.__module__,
    ) != (None, None, None)
    # Just touch every imported name to silence unused-warning if any
    _ = (
        Pin,
        PinRef,
        NetRole,
        CurrentBudgetEntry,
        ProjectConfig,
        ProjectSources,
        load_design,
        load_project_config,
        save_design,
    )
