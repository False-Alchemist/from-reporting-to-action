import json
import unittest

import pandas as pd

from research.analyze import BASE, OUT, build, summarize, literature, load
from research.collect import parse


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.clusters = pd.read_csv(BASE / "clusters.csv")

    def test_source_cell_and_weighting(self):
        data = self.clusters
        htc = data[(data.program == "HTC") & (data.year == 2018)]
        self.assertEqual(htc.n.tolist(), [3403, 1334, 899, 1026])
        expected = (3403*88.48 + 1334*52.68 + 899*26.87 + 1026*77.35) / 6662
        row = summarize(data).set_index(["program", "year"]).loc[("HTC", 2018)]
        self.assertAlmostEqual(row.completeness, expected)
        self.assertEqual(row.facilities, 6662)

    def test_no_imputed_years_or_zero_group_effect(self):
        other = self.clusters.copy()
        other.loc[other.n == 0, "completeness"] = 90
        result = summarize(other)
        pd.testing.assert_frame_equal(result, summarize(self.clusters))
        self.assertEqual(len(result), 46)
        self.assertEqual(result[result.program == "BS"].year.min(), 2012)
        self.assertTrue((result.timeliness + result.gap_pp + result.missing_pct - 100).abs().lt(1e-8).all())

    def test_reject_bad_groups(self):
        for column, value in [("n", -2), ("timeliness", 110), ("cluster", "Poor")]:
            data = self.clusters.copy()
            data.loc[0, column] = value
            with self.assertRaises(ValueError):
                summarize(data)

    def test_parser_and_privacy(self):
        xml = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID>
        <Article><Journal><JournalIssue><PubDate><Year>2020</Year></PubDate></JournalIssue>
        </Journal><ArticleTitle>Incompleteness and <i>feedback</i></ArticleTitle>
        <Abstract><AbstractText>Mentoring, mentors and timely updates.</AbstractText></Abstract>
        </Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""
        row, = parse(xml)
        self.assertEqual([row[k] for k in ["completeness", "feedback", "mentorship", "timeliness"]],
                         [1, 1, 1, 0])
        self.assertNotIn("title", row)
        self.assertNotIn("abstract", row)

    def test_id_mismatch(self):
        papers, meta = load("papers.csv", "manifest.json")
        with self.assertRaises(ValueError):
            literature(papers.iloc[1:], meta)

    def test_committed_results(self):
        tables, audit = build()
        self.assertEqual(audit, json.loads((OUT / "audit.json").read_text()))
        for name, frame in tables.items():
            self.assertEqual(frame.to_csv(index=False, float_format="%.4f"),
                             (OUT / f"{name}.csv").read_text())
