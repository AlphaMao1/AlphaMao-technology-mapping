from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import academic_lookup
import wikidata_client
from render_techmap import (
    TechMapValidationError,
    load_data,
    render_techmap,
    select_view_data,
    validate_canonical_data,
    validate_png,
)
from render_techmap_slide import render_techmap_slide


TEMPLATE = ROOT / "assets" / "techmap_data_template.json"
PROFILE = ROOT / "profiles" / "magnetic-confinement-fusion.json"
FULL_FUSION_PROFILE = ROOT / "profiles" / "fusion-energy-full.json"


class TechnologyMappingContractTests(unittest.TestCase):
    def test_historical_examples_do_not_contain_competing_generators(self) -> None:
        generators = sorted((ROOT / "examples").glob("**/generate_techmap*.py"))
        self.assertEqual([], generators)

    def test_project_profile_is_data_only(self) -> None:
        for prof_path in (PROFILE, FULL_FUSION_PROFILE):
            profile = json.loads(prof_path.read_text(encoding="utf-8"))
            self.assertTrue(profile["target_entity_types"])
            self.assertTrue(profile["target_relations"])
            self.assertTrue(profile["report_view_selection"]["required"])
            forbidden = {"script", "prompt", "workflow", "branches", "command"}
            self.assertFalse(forbidden.intersection({key.casefold() for key in profile}))

    def test_relation_strength_and_evidence_confidence_are_separate_required_fields(self) -> None:
        data = load_data(TEMPLATE)
        edge = data["edges"][0]
        edge["confidence"] = 0.95
        del edge["evidence_confidence"]

        with self.assertRaisesRegex(TechMapValidationError, "ambiguous field|evidence_confidence"):
            validate_canonical_data(data)

    def test_profiles_are_views_over_one_immutable_dataset_and_tier3_is_not_rendered(self) -> None:
        data = load_data(TEMPLATE)
        before = copy.deepcopy(data)

        vc = select_view_data(data, "vc")
        china = select_view_data(data, "china")
        genealogy = select_view_data(data, "genealogy")

        self.assertEqual(data, before)
        self.assertIn("company-a", {node["id"] for node in vc["nodes"]})
        self.assertNotIn("company-a", {node["id"] for node in genealogy["nodes"]})
        self.assertTrue(all("china" in node["profiles"] for node in china["nodes"]))
        self.assertNotIn("edge-public-citation", {edge["id"] for edge in genealogy["edges"]})

    def test_wikidata_not_found_and_network_error_have_distinct_statuses(self) -> None:
        not_found_response = Mock(status_code=200)
        not_found_response.json.return_value = {"results": {"bindings": []}}
        with patch.object(wikidata_client.requests, "get", return_value=not_found_response):
            not_found = wikidata_client._sparql_query_status("SELECT * WHERE {}", use_cache=False)

        with (
            patch.object(wikidata_client, "MAX_RETRIES", 1),
            patch.object(wikidata_client, "REQUEST_DELAY", 0),
            patch.object(
                wikidata_client.requests,
                "get",
                side_effect=wikidata_client.requests.exceptions.Timeout("offline"),
            ),
        ):
            network_error = wikidata_client._sparql_query_status("SELECT * WHERE { ?s ?p ?o }", use_cache=False)

        self.assertEqual(not_found.status, "not_found")
        self.assertEqual(network_error.status, "network_error")

    def test_openalex_lookup_preserves_not_found_vs_network_error(self) -> None:
        empty_resp = Mock(status_code=200)
        empty_resp.json.return_value = {"results": []}
        with patch.object(academic_lookup.requests, "get", return_value=empty_resp):
            nf = academic_lookup.query_openalex_author_status("Nonexistent Scholar XYZ", use_cache=False)
        self.assertEqual(nf["status"], "not_found")

        with (
            patch.object(academic_lookup, "MAX_RETRIES", 1),
            patch.object(academic_lookup, "REQUEST_DELAY", 0),
            patch.object(
                academic_lookup.requests,
                "get",
                side_effect=academic_lookup.requests.exceptions.ConnectionError("down"),
            ),
        ):
            ne = academic_lookup.query_openalex_author_status("Dennis Whyte", use_cache=False)
        self.assertEqual(ne["status"], "network_error")

    def test_lab_nodes_and_slide_swimlane_renderer_work_from_same_canonical_data(self) -> None:
        data = load_data(TEMPLATE)
        data["eras"] = [
            {"id": "upstream", "label": "学术源头"},
            {"id": "midstream", "label": "母体实验室"},
            {"id": "downstream", "label": "商业公司"},
        ]
        data["nodes"].append(
            {
                "id": "lab-a",
                "label": "National Lab A\n母体大装置",
                "node_type": "lab",
                "group_id": data["groups"][0]["id"],
                "era": "midstream",
                "profiles": ["overview", "vc", "china"],
                "evidence_confidence": {"level": "verified", "score": 0.95, "source_refs": ["SRC-001"]},
            }
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            atlas_res = render_techmap(data, "overview", root / "atlas.svg", root / "atlas.qa.png")
            slide_res = render_techmap_slide(data, "overview", root / "slide.svg", root / "slide.qa.png")
            self.assertEqual(atlas_res["status"], "passed")
            self.assertEqual(slide_res["status"], "passed")
            self.assertIn(b"<svg", (root / "slide.svg").read_bytes()[:1000])
            self.assertGreaterEqual(slide_res["png"]["width"], 1200)

    def test_html_output_and_invalid_png_qa_are_rejected(self) -> None:
        data = load_data(TEMPLATE)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            with self.assertRaisesRegex(TechMapValidationError, "must use .svg"):
                render_techmap(data, "overview", root / "map.html", root / "qa.png")
            bad_png = root / "qa.png"
            bad_png.write_text("<html>not png</html>", encoding="utf-8")
            with self.assertRaisesRegex(TechMapValidationError, "invalid"):
                validate_png(bad_png)

    def test_canonical_renderer_outputs_reopenable_svg_and_png_qa(self) -> None:
        data = load_data(TEMPLATE)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            result = render_techmap(data, "overview", root / "map.svg", root / "map.qa.png")

            self.assertEqual(result["status"], "passed")
            self.assertIn(b"<svg", (root / "map.svg").read_bytes()[:1000])
            self.assertGreaterEqual(result["png"]["width"], 800)
            self.assertGreaterEqual(result["png"]["height"], 600)
            self.assertFalse(list(root.glob("*.html")))


if __name__ == "__main__":
    unittest.main()
