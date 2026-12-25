"""Regression tests for SEC-002/SCI-006: XML entity hardening with NCBI DOCTYPEs."""

from __future__ import annotations

from pathlib import Path

import pytest
from biokit.blast import parse_blast_xml
from biokit.exceptions import InvalidFormatError
from nexus.core.exceptions import PubMedError
from nexus.knowledge.pubmed import PubMedClient

_BLAST_INTERNAL_ENTITY = """<?xml version="1.0"?>
<!DOCTYPE BlastOutput [<!ENTITY a "AAAA"><!ENTITY b "&a;&a;&a;&a;">]>
<BlastOutput>
  <Iteration>
    <Iteration_query-def>&b;</Iteration_query-def>
    <Iteration_query-len>4</Iteration_query-len>
  </Iteration>
</BlastOutput>
"""

_BLAST_EXTERNAL_ENTITY = """<?xml version="1.0"?>
<!DOCTYPE BlastOutput [<!ENTITY xxe SYSTEM "file:///C:/Windows/win.ini">]>
<BlastOutput>
  <Iteration>
    <Iteration_query-def>&xxe;</Iteration_query-def>
    <Iteration_query-len>4</Iteration_query-len>
  </Iteration>
</BlastOutput>
"""

_NORMAL_BLAST = """<?xml version="1.0"?>
<BlastOutput>
  <Iteration>
    <Iteration_query-def>query1 description</Iteration_query-def>
    <Iteration_query-len>12</Iteration_query-len>
  </Iteration>
</BlastOutput>
"""

_BLAST_WITH_DOCTYPE = """<?xml version="1.0"?>
<!DOCTYPE BlastOutput PUBLIC "-//NCBI//NCBI BlastOutput/EN" "http://www.ncbi.nlm.nih.gov/dtd/NCBI_BlastOutput.dtd">
<BlastOutput>
  <Iteration>
    <Iteration_query-def>query1 description</Iteration_query-def>
    <Iteration_query-len>12</Iteration_query-len>
  </Iteration>
</BlastOutput>
"""

_PUBMED_INTERNAL_ENTITY = """<?xml version="1.0"?>
<!DOCTYPE PubmedArticleSet [<!ENTITY a "AAAA"><!ENTITY b "&a;&a;&a;&a;">]>
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>1</PMID>
      <Article><ArticleTitle>&b;</ArticleTitle></Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""

_NORMAL_PUBMED = """<?xml version="1.0"?>
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>1</PMID>
      <Article>
        <ArticleTitle>BRCA1 and DNA repair</ArticleTitle>
        <Abstract><AbstractText>BRCA1 is required for homologous recombination.</AbstractText></Abstract>
      </Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""

_PUBMED_WITH_DOCTYPE = """<?xml version="1.0"?>
<!DOCTYPE PubmedArticleSet PUBLIC "-//NLM//DTD PubMedArticle, 1st January 2025//EN" "https://dtd.nlm.nih.gov/ncbi/pubmed/out/pubmed_250101.dtd">
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>1</PMID>
      <Article>
        <ArticleTitle>BRCA1 and DNA repair</ArticleTitle>
        <Abstract><AbstractText>BRCA1 is required for homologous recombination.</AbstractText></Abstract>
      </Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""

_PUBMED_EXTERNAL_ENTITY = """<?xml version="1.0"?>
<!DOCTYPE PubmedArticleSet [<!ENTITY xxe SYSTEM "file:///C:/Windows/win.ini">]>
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>1</PMID>
      <Article><ArticleTitle>&xxe;</ArticleTitle></Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""


def test_blast_internal_entity_is_rejected(tmp_path: Path) -> None:
    payload = tmp_path / "internal.xml"
    payload.write_text(_BLAST_INTERNAL_ENTITY, encoding="utf-8")

    with pytest.raises(InvalidFormatError):
        parse_blast_xml(payload)


def test_blast_external_entity_is_rejected(tmp_path: Path) -> None:
    payload = tmp_path / "external.xml"
    payload.write_text(_BLAST_EXTERNAL_ENTITY, encoding="utf-8")

    with pytest.raises(InvalidFormatError):
        parse_blast_xml(payload)


def test_normal_blast_xml_still_parses(tmp_path: Path) -> None:
    payload = tmp_path / "normal.xml"
    payload.write_text(_NORMAL_BLAST, encoding="utf-8")

    records = parse_blast_xml(payload)

    assert records[0].query_id == "query1"
    assert records[0].query_length == 12


def test_pubmed_internal_entity_is_rejected() -> None:
    with pytest.raises(PubMedError):
        PubMedClient()._parse_articles(_PUBMED_INTERNAL_ENTITY)


def test_pubmed_external_entity_is_rejected() -> None:
    with pytest.raises(PubMedError):
        PubMedClient()._parse_articles(_PUBMED_EXTERNAL_ENTITY)


def test_normal_pubmed_xml_still_parses() -> None:
    records = PubMedClient()._parse_articles(_NORMAL_PUBMED)

    assert records[0].source_id == "1"
    assert "BRCA1" in records[0].title


def test_blast_doctype_without_entities_parses(tmp_path: Path) -> None:
    payload = tmp_path / "doctype.xml"
    payload.write_text(_BLAST_WITH_DOCTYPE, encoding="utf-8")

    records = parse_blast_xml(payload)

    assert records[0].query_id == "query1"
    assert records[0].query_length == 12


def test_pubmed_doctype_without_entities_parses() -> None:
    records = PubMedClient()._parse_articles(_PUBMED_WITH_DOCTYPE)

    assert records[0].source_id == "1"
    assert "BRCA1" in records[0].title
