import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from http.server import ThreadingHTTPServer

from curbsense.dataset import DatasetRecord, grouped_split, manifest_stats, validate_manifest
from curbsense.evaluation import evaluate_predictions
from curbsense.geometry import assign_detections_to_spaces, bbox_iou, point_in_polygon, validate_polygon
from curbsense.geospatial import to_geojson
from curbsense.inference import GaussianFeatureClassifier, MajorityClassifier, extract_features, predict_batch
from curbsense.temporal import TemporalObservation, occupancy_durations, stabilize, transitions
from curbsense.web import _safe_path, make_handler


class CvTests(unittest.TestCase):
    def test_geometry_boundaries_and_conflicting_assignments(self):
        square = [(0, 0), (10, 0), (10, 10), (0, 10)]
        self.assertEqual(validate_polygon(square), [])
        self.assertTrue(point_in_polygon((0, 5), square))
        self.assertFalse(point_in_polygon((11, 5), square))
        self.assertEqual(validate_polygon([(0, 0), (1, 1), (2, 2)]), ["zero_area"])
        self.assertAlmostEqual(bbox_iou((0, 0, 10, 10), (5, 5, 15, 15)), 25 / 175)
        assignments = assign_detections_to_spaces(
            [{"space_id": "a", "polygon": square}, {"space_id": "b", "polygon": [(12, 0), (22, 0), (22, 10), (12, 10)]}],
            [{"detection_id": "car-1", "bbox": (0, 0, 10, 10), "confidence": 0.9}, {"detection_id": "car-2", "bbox": (1, 1, 9, 9), "confidence": 0.7}],
        )
        self.assertEqual([item.status for item in assignments], ["occupied", "vacant"])

    def test_manifest_group_split_prevents_camera_leakage(self):
        records = [DatasetRecord(f"{camera}/free/{index}.jpg", "vacant", "fixture", camera, "lot", str(index)) for camera in ("A", "B", "C") for index in range(2)]
        self.assertEqual(validate_manifest(records), [])
        train, test = grouped_split(records, fold=0, folds=2)
        self.assertTrue({record.camera_id for record in train}.isdisjoint({record.camera_id for record in test}))
        self.assertEqual(manifest_stats(records)["records"], 6)

    def test_feature_model_and_metrics_on_real_png_pixels(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "A" / "vacant").mkdir(parents=True)
            (root / "B" / "busy").mkdir(parents=True)
            vacant_path = root / "A" / "vacant" / "0.png"
            occupied_path = root / "B" / "busy" / "1.png"
            Image.new("RGB", (24, 24), (220, 220, 220)).save(vacant_path)
            image = Image.new("RGB", (24, 24), (35, 35, 35))
            for x in range(4, 20):
                for y in range(4, 20):
                    image.putpixel((x, y), (35, 70, 110))
            image.save(occupied_path)
            records = [DatasetRecord("A/vacant/0.png", "vacant", "fixture", "A", "lot", "0"), DatasetRecord("B/busy/1.png", "occupied", "fixture", "B", "lot", "1")]
            self.assertEqual(extract_features(vacant_path).brightness > extract_features(occupied_path).brightness, True)
            model = GaussianFeatureClassifier().fit(records, root)
            predictions = predict_batch(model, records, root, min_confidence=0.5)
            report = evaluate_predictions(predictions)
            self.assertEqual(report["samples"], 2)
            self.assertIn("brier_score", report["calibration"])
            self.assertEqual(MajorityClassifier().fit(records, root).label, "occupied")

    def test_temporal_is_past_only_and_geojson_is_explicitly_image_space(self):
        values = [TemporalObservation("2026-01-01T00:00:00+00:00", "a", "vacant", 0.9), TemporalObservation("2026-01-01T00:01:00+00:00", "a", "occupied", 0.9), TemporalObservation("2026-01-01T00:02:00+00:00", "a", "occupied", 0.9)]
        stable = stabilize(values, window=2)
        self.assertEqual([item.label for item in stable], ["vacant", "occupied", "occupied"])
        self.assertEqual(len(transitions(values)), 1)
        self.assertEqual(occupancy_durations(values)["a"], 60.0)
        document = to_geojson([{"space_id": "a", "polygon": [(0, 0), (1, 0), (1, 1), (0, 1)], "status": "vacant"}])
        self.assertEqual(document["features"][0]["properties"]["coordinate_space"], "image_pixels")

    def test_api_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                _safe_path(root, "../secret.png")
            self.assertEqual(_safe_path(root, "camera/image.png"), (root / "camera" / "image.png").resolve())

    @unittest.skipUnless(os.environ.get("CURBSENSE_ENABLE_NETWORK_TESTS"), "network binding disabled by default")
    def test_api_health_manifest_and_inference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image_path = root / "A" / "free" / "sample.png"
            image_path.parent.mkdir(parents=True)
            Image.new("RGB", (16, 16), (200, 200, 200)).save(image_path)
            manifest_path = root / "manifest.json"
            records = [
                DatasetRecord("A/free/sample.png", "vacant", "fixture", "A", "lot", "0"),
                DatasetRecord("B/busy/sample.png", "occupied", "fixture", "B", "lot", "1"),
            ]
            (root / "B" / "busy").mkdir(parents=True)
            Image.new("RGB", (16, 16), (20, 20, 20)).save(root / "B" / "busy" / "sample.png")
            manifest_path.write_text(json.dumps({"schema_version": "1.0", "records": [record.__dict__ for record in records]}), encoding="utf-8")
            server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(root, manifest_path))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                with urllib.request.urlopen(base + "/api/health") as response:
                    self.assertEqual(json.loads(response.read())["status"], "ok")
                request = urllib.request.Request(base + "/api/infer", data=json.dumps({"image_path": "A/free/sample.png"}).encode(), headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(request) as response:
                    self.assertIn("predicted_label", json.loads(response.read()))
                escaped = urllib.request.Request(base + "/api/infer", data=json.dumps({"image_path": "../secret.png"}).encode(), headers={"Content-Type": "application/json"})
                with self.assertRaises(urllib.error.HTTPError):
                    urllib.request.urlopen(escaped)
            finally:
                server.shutdown()
                thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
