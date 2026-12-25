"""Path policy for file-reading BioKit programs exposed through the API.

Library and CLI callers may pass arbitrary paths to BioKit parsers: they run
with the caller's own privileges in-process.  The REST API is different — its
inputs come from the network — so file-reading programs are confined to
``config.api.input_root`` with a per-program extension allowlist.

Inline payloads (raw FASTA/GFF3/BED text) are passed through unchanged; they
never touch the filesystem.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from biokit.constants import FASTA_EXTENSIONS

from nexus.core.config import config
from nexus.core.exceptions import ValidationError

# program name -> (input key, allowed extensions)
_FILE_INPUTS: dict[str, tuple[str, frozenset[str]]] = {
    "parse_fasta": ("source", FASTA_EXTENSIONS),
    "parse_gff3": ("source", frozenset({".gff3", ".gff"})),
    "parse_bed": ("source", frozenset({".bed"})),
    "parse_blast_xml": ("path", frozenset({".xml"})),
}


def _is_inline_payload(program: str, value: str) -> bool:
    """Return True when *value* is parser text rather than a path."""
    if program == "parse_fasta":
        return value.lstrip().startswith(">")
    if program == "parse_gff3":
        return value.startswith("##gff-version") or "\t" in value
    if program == "parse_bed":
        return "\t" in value
    # parse_blast_xml only accepts a path at present.
    return False


def _resolve_confined(path_value: str, allowed_extensions: frozenset[str]) -> Path:
    """Resolve *path_value* under the configured root or raise ValidationError.

    Error messages deliberately do not echo the resolved location, so a
    client cannot use the endpoint as a filesystem oracle.
    """
    root = config.api.input_root.expanduser().resolve(strict=False)
    candidate = Path(path_value)
    if not candidate.is_absolute():
        candidate = root / candidate
    try:
        resolved = candidate.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise ValidationError(
            "Input file is not available under the configured API input root."
        ) from exc
    if not resolved.is_relative_to(root):
        raise ValidationError(
            "Input file is outside the configured API input root."
        )
    if not resolved.is_file():
        raise ValidationError("Input path is not a regular file.")
    if resolved.suffix.lower() not in allowed_extensions:
        allowed = ", ".join(sorted(allowed_extensions))
        raise ValidationError(f"Input file extension is not allowed; expected one of: {allowed}")
    return resolved


def sanitize_biokit_inputs(program: str, inputs: dict[str, Any]) -> dict[str, Any]:
    """Return API inputs with file paths confined to the configured root.

    Programs without file inputs are returned unchanged.  A missing or
    non-string value is left for the program itself to reject.
    """
    spec = _FILE_INPUTS.get(program)
    if spec is None:
        return inputs
    key, allowed_extensions = spec
    value = inputs.get(key)
    if not isinstance(value, str) or not value or _is_inline_payload(program, value):
        return inputs
    resolved = _resolve_confined(value, allowed_extensions)
    return {**inputs, key: str(resolved)}


__all__ = ["sanitize_biokit_inputs"]
