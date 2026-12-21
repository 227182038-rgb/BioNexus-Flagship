from __future__ import annotations

from enum import Enum


class EntityType(str, Enum):
    GENE = "gene"
    PROTEIN = "protein"
    DISEASE = "disease"
    PATHWAY = "pathway"
    DRUG = "drug"
    VARIANT = "variant"
    PUBLICATION = "publication"
    STRUCTURE = "structure"
    ORGANISM = "organism"
    CELL = "cell"
    TISSUE = "tissue"
    ONTOLOGY = "ontology"
    COMPOUND = "compound"
    UNKNOWN = "unknown"

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return format(self.value, format_spec)

    @classmethod
    def from_string(cls, value: str) -> "EntityType":
        value = value.strip().lower()

        for member in cls:
            if member.value == value:
                return member

        return cls.UNKNOWN
