"""Tests for biokit.blast."""

from __future__ import annotations

import pytest
from biokit.blast import (
    HSP,
    BlastHit,
    BlastRecord,
    filter_hits,
    parse_blast_tabular,
    parse_blast_xml,
    run_blast_local,
)
from biokit.exceptions import BlastError, InvalidFormatError


def test_hsp_percent_identity():
    hsp = HSP(
        query_id="q",
        subject_id="s",
        query_start=1,
        query_end=1,
        subject_start=1,
        subject_end=1,
        alignment_length=0,
    )
    assert hsp.percent_identity == 0.0


def test_blast_record_defaults():
    rec = BlastRecord(query_id="q1")
    assert rec.hits == []
    hit = BlastHit(subject_id="s1")
    assert hit.best_evalue == float("inf")
    assert hit.best_score == 0.0


def test_parse_blast_xml_missing_file():
    with pytest.raises(InvalidFormatError):
        parse_blast_xml("/nonexistent/blast.xml")


def test_parse_blast_xml_invalid(tmp_path):
    bad = tmp_path / "bad.xml"
    bad.write_text("<<<not xml>>>")
    with pytest.raises(InvalidFormatError):
        parse_blast_xml(bad)


def test_parse_blast_tabular_bad_columns(tmp_path):
    bad = tmp_path / "bad.tsv"
    bad.write_text("a\tb\tc\n")
    with pytest.raises(InvalidFormatError):
        parse_blast_tabular(bad)


def test_filter_hits_drops_all():
    records = [
        BlastRecord(
            query_id="q1",
            hits=[
                BlastHit(
                    subject_id="s1",
                    hsps=[
                        HSP(
                            "q1",
                            "s1",
                            1,
                            10,
                            1,
                            10,
                            score=100,
                            evalue=1e-100,
                            identity=10,
                            alignment_length=10,
                        ),
                    ],
                )
            ],
        )
    ]
    filtered = filter_hits(records, max_evalue=1e-200)
    assert filtered == []


def test_run_blast_local_missing_exec():
    with pytest.raises(BlastError):
        run_blast_local(
            "/tmp/dummy_query.fa",
            db="dummy",
            blast_executable="nonexistent_blast_executable_xyz",
        )


def test_parse_blast_tabular_golden_multiple_hsps(tmp_path):
    tsv = tmp_path / "hits.tsv"
    tsv.write_text(
        "# BLASTN 2.16.0\n"
        "q1\ts1\t99.50\t200\t1\t0\t1\t200\t1\t200\t1e-90\t350.5\n"
        "q1\ts1\t95.00\t100\t5\t0\t201\t300\t201\t300\t1e-40\t180.0\n"
        "q1\ts2\t80.00\t50\t10\t0\t10\t59\t100\t149\t0.001\t45.2\n"
        "q2\ts3\t100.00\t30\t0\t0\t1\t30\t5\t34\t1e-12\t60.0\n",
        encoding="utf-8",
    )
    records = parse_blast_tabular(tsv)
    assert [r.query_id for r in records] == ["q1", "q2"]
    q1 = records[0]
    assert len(q1.hits) == 2
    hit_s1 = q1.hits[0]
    assert hit_s1.subject_id == "s1"
    assert len(hit_s1.hsps) == 2
    first, second = hit_s1.hsps
    assert first.query_start == 1 and first.query_end == 200
    assert first.subject_start == 1 and first.subject_end == 200
    assert first.score == pytest.approx(350.5)
    assert first.evalue == pytest.approx(1e-90)
    assert first.identity == 199  # round(99.50 * 200 / 100)
    assert first.alignment_length == 200
    assert second.identity == 95
    hit_s2 = q1.hits[1]
    assert hit_s2.subject_id == "s2"
    assert hit_s2.hsps[0].identity == 40
    assert hit_s2.hsps[0].evalue == pytest.approx(0.001)
    assert records[1].hits[0].hsps[0].identity == 30


def test_parse_blast_xml_golden(tmp_path):
    xml = tmp_path / "blast.xml"
    xml.write_text(
        """<?xml version="1.0"?>
<BlastOutput>
  <BlastOutput_program>blastn</BlastOutput_program>
  <BlastOutput_iterations>
    <Iteration>
      <Iteration_query-def>query_one description text</Iteration_query-def>
      <Iteration_query-len>120</Iteration_query-len>
      <Iteration_hits>
        <Hit>
          <Hit_id>gnl|db|hit1</Hit_id>
          <Hit_def>Hit one description</Hit_def>
          <Hit_len>500</Hit_len>
          <Hit_hsps>
            <Hsp>
              <Hsp_bit-score>250.5</Hsp_bit-score>
              <Hsp_evalue>1.2e-60</Hsp_evalue>
              <Hsp_query-from>1</Hsp_query-from>
              <Hsp_query-to>100</Hsp_query-to>
              <Hsp_hit-from>20</Hsp_hit-from>
              <Hsp_hit-to>119</Hsp_hit-to>
              <Hsp_qseq>ACGT</Hsp_qseq>
              <Hsp_hseq>ACGT</Hsp_hseq>
              <Hsp_midline>||||</Hsp_midline>
              <Hsp_identity>98</Hsp_identity>
              <Hsp_positive>99</Hsp_positive>
              <Hsp_gaps>1</Hsp_gaps>
              <Hsp_align-len>100</Hsp_align-len>
            </Hsp>
            <Hsp>
              <Hsp_bit-score>80.0</Hsp_bit-score>
              <Hsp_evalue>2e-10</Hsp_evalue>
              <Hsp_query-from>10</Hsp_query-from>
              <Hsp_query-to>60</Hsp_query-to>
              <Hsp_hit-from>200</Hsp_hit-from>
              <Hsp_hit-to>250</Hsp_hit-to>
              <Hsp_identity>40</Hsp_identity>
              <Hsp_gaps>0</Hsp_gaps>
              <Hsp_align-len>51</Hsp_align-len>
            </Hsp>
          </Hit_hsps>
        </Hit>
      </Iteration_hits>
    </Iteration>
  </BlastOutput_iterations>
</BlastOutput>
""",
        encoding="utf-8",
    )
    records = parse_blast_xml(xml)
    assert len(records) == 1
    rec = records[0]
    assert rec.query_id == "query_one"
    assert rec.query_length == 120
    assert len(rec.hits) == 1
    hit = rec.hits[0]
    assert hit.subject_id == "gnl|db|hit1"
    assert hit.subject_title == "Hit one description"
    assert hit.subject_length == 500
    assert len(hit.hsps) == 2
    first, second = hit.hsps
    assert first.query_id == "query_one" and first.subject_id == "gnl|db|hit1"
    assert first.query_start == 1 and first.query_end == 100
    assert first.subject_start == 20 and first.subject_end == 119
    assert first.query_seq == "ACGT"
    assert first.subject_seq == "ACGT"
    assert first.midline == "||||"
    assert first.score == pytest.approx(250.5)
    assert first.evalue == pytest.approx(1.2e-60)
    assert first.identity == 98
    assert first.positives == 99
    assert first.gaps == 1
    assert first.alignment_length == 100
    # Missing Hsp_positive defaults to identity; missing sequences become "".
    assert second.positives == 40
    assert second.query_seq == ""
    assert second.subject_seq == ""
    assert second.midline == ""
    assert second.alignment_length == 51

