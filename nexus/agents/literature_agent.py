"""Literature Agent — retrieve and synthesize scientific literature."""

from __future__ import annotations

from typing import Any

from nexus.agents.base import AgentBase
from nexus.core.types import Interpretation
from nexus.intelligence.grounding import check_citations, sanitize_untrusted_text
from nexus.intelligence.interpretation import InterpretationModule


class LiteratureAgent(AgentBase):
    """Find and synthesize literature relevant to a question.

    The LiteratureAgent uses the RAG retriever to find relevant
    documents, then invokes the :class:`InterpretationModule` to
    produce a synthesis that cites the retrieved documents.
    """

    name = "literature"

    async def run(
        self,
        question: str,
        context: dict[str, Any] | None = None,
    ) -> Interpretation:
        retrieved = self._retrieve(question, limit=5)
        raw_knowledge = [r.get("title", "") + ": " + r.get("snippet", "") for r in retrieved]
        sanitized = [sanitize_untrusted_text(k) for k in raw_knowledge]
        retrieved_knowledge = [s.text for s in sanitized]
        citations = [r.get("source_uri", "") for r in retrieved]

        module = self._module(self.engine, self.provider, InterpretationModule)
        result = await module.run(
            question=question,
            context=self._make_module_context(
                retrieved_knowledge=retrieved_knowledge,
                citations=citations,
                **(context or {}),
            ),
        )
        report = check_citations(result.answer, retrieved)
        if not report.valid:
            result.explanation += (
                f" Citation warning: PMID(s) absent from retrieved evidence "
                f"{report.missing_pmids}."
            )
            result.confidence = result.confidence.model_copy(
                update={"value": result.confidence.value * 0.5}
            )
        if any(s.flagged for s in sanitized):
            result.explanation += " Untrusted retrieved text contained removed instructions."
        return result


__all__ = ["LiteratureAgent"]
