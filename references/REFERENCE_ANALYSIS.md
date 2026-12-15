# Reference and dataset analysis

Research date: 2026-12-15. No reference code was copied. The implementation is independently authored around the legacy repository's existing safety contract.

## Engineering references

| Reference | License/source finding | Relevant behavior | CurbSense decision |
|---|---|---|---|
| [Ultralytics](https://github.com/ultralytics/ultralytics) | AGPL-3.0; official docs state YOLO software/models use AGPL-3.0, with separate enterprise licensing. | Broad detection, segmentation, classification, tracking, export. | Not bundled; licensing and weight provenance are a release risk for this repository's existing license boundary. |
| [MMDetection](https://github.com/open-mmlab/mmdetection) | Apache-2.0. | Modular detection toolbox, multiple detection/segmentation tasks, model zoo. | Reference only; heavier than the CPU patch-classification scope. |
| [OpenCV](https://github.com/opencv/opencv) | Apache-2.0. | Low-level image processing and geometry primitives. | Independent Python geometry keeps the core deterministic and dependency-light; OpenCV remains a documented alternative. |
| [TorchVision](https://github.com/pytorch/vision) | BSD-3-Clause. | Dataset/model/transforms utilities and pretrained vision models. | Not bundled; a transfer-learning path is a future experiment, not a measured release claim. |
| [Supervision](https://github.com/roboflow/supervision) | MIT. | Model-agnostic detection container, zones, tracking, dataset/evaluation helpers. | Spatial API concepts informed the local typed records; no code copied. |
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) | MIT. | Cross-platform inference and hardware execution providers. | Optional future serving path; no ONNX artifact is needed for the transparent baseline. |
| [GeoPandas](https://github.com/geopandas/geopandas) | BSD-3-Clause. | GeoDataFrame and CRS-aware geospatial operations. | Image-space GeoJSON is implemented without inventing CRS; GeoPandas is an optional downstream consumer. |
| [deck.gl](https://github.com/visgl/deck.gl) | MIT. | WebGL layers and geographic visualization. | No frontend dependency; the evidence UI exposes JSON/GeoJSON that can be consumed by deck.gl later. |

## Dataset comparison

| Dataset | Provenance and license | Strength | Constraint / use |
|---|---|---|---|
| [PKLot](https://www.inf.ufpr.br/lesoliveira/download/pklot-readme.pdf) | UFPR/PUCPR, 12,417 frames and about 695,899 labeled spaces; the original document says research use by request. Third-party mirrors report CC BY 4.0, which must not be treated as a substitute for the original terms. | Full-frame polygons, three lots, weather, five-minute sequences. | 4.6 GB and original access/licensing workflow; adapter documented but not downloaded in this release. |
| [CNRPark+EXT](https://cnrpark.it/) | CNR Research Area, Pisa; official site describes 12,584 CNRPark patches and 144,965 CNR-EXT patches, with labels, camera/time/weather metadata and full-frame option. Dataset cards identify ODbL 1.0 for CNRPark-EXT. The legacy official HTTP URL returned 404 during this run; the publisher-linked [deep-parking release asset](https://github.com/fabiocarrara/deep-parking/releases/download/archive/CNRPark-Patches-150x150.zip) was used locally and no bytes are committed. | Small 36.6 MB CNRPark patch archive enables real local CPU evaluation; CNR-EXT adds nine cameras/weather. | Patch subset is not a full-frame spatial benchmark; this release uses image-space per-slot classification and records the limitation. |
| [MetaPKLot](https://github.com/DSBD-Research/MetaPKLot-Dataset) | Harmonizes PKLot/CNRPark-EXT/PLds; source licenses remain applicable and PLds images are not redistributed. | Newer annotations and split protocols. | Too large and mixed-license for an initial repository release; future research input only. |
| [Geelong parking occupancy](https://discover.data.vic.gov.au/dataset/parking-sensor-occupancy) | Municipal ground-sensor records, CC BY 3.0. | Operational occupancy and GeoJSON metadata. | Sensor data, not images; useful future cross-modal validation, not CV training. |
| [San Diego parking study](https://data.sandiego.gov/datasets/parking-study-occupancy/) | Municipal hourly occupancy counts, published 2025, license linked by city portal. | Location/time aggregates for operational analysis. | No images or per-space labels; not used for inference. |

## Improvement matrix

| Baseline deficiency | Implemented improvement | Evidence |
|---|---|---|
| Synthetic-only task packets | CNRPark download/manifest adapter with provenance and no-data-in-Git policy | `scripts/download_cnrpark.py`, `curbsense/dataset.py`, `reports/` |
| Generic model wrapper | Real image feature extraction and trained occupancy classifier | `curbsense/inference.py` |
| No spatial reasoning | Polygon validation, IoU/intersection and one-to-one assignment | `curbsense/geometry.py` |
| No held-out evaluation | Camera-grouped folds with explicit leakage checks | `curbsense/dataset.py`, `curbsense/evaluation.py` |
| No calibration/cost analysis | Reliability bins, ECE, Brier, abstention and cost tables | `curbsense/evaluation.py` |
| No temporal/geospatial layer | Past-only smoothing and image-space GeoJSON | `curbsense/temporal.py`, `curbsense/geospatial.py` |
| No application path | Secure JSON API, batch CLI, static evidence viewer | `curbsense/web.py`, `scripts/` |
