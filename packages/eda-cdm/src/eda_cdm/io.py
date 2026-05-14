"""YAML serialization for Canonical Design Model objects."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import yaml

from eda_cdm.design import Design


def load_design(path: Path) -> Design:
    """Load a Design from a YAML file.

    Raises:
        FileNotFoundError: if ``path`` does not exist.
        pydantic.ValidationError: if YAML does not match the Design schema.
    """
    if not path.exists():
        msg = f"Design file not found: {path}"
        raise FileNotFoundError(msg)
    with path.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    return Design.model_validate(raw)


def save_design(design: Design, path: Path) -> None:
    """Write a Design to YAML.

    Output is deterministic (sorted keys) so file diffs are meaningful.
    """
    data = design.model_dump(mode="json", exclude_none=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(
            cast("dict[str, object]", data),
            fh,
            sort_keys=True,
            default_flow_style=False,
            allow_unicode=True,
        )
