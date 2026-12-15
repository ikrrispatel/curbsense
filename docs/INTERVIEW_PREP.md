# CurbSense interview preparation

## Why this model?

The first release targets CNRPark's labeled 150×150 slot patches, not full-frame vehicle detection. A diagonal Gaussian classifier is deliberately transparent, fast on Apple Silicon CPU, and easy to audit. The majority classifier is a useful lower bound. A CNN or detector would be a follow-up experiment only after license, weight, and compute constraints are explicit.

## How is leakage prevented?

Frames from a fixed camera are correlated across time. CurbSense groups by camera and location before splitting, so an entire camera is held out. A random patch split would overstate generalization. The current CNRPark subset has two cameras at one location, so this is camera generalization, not city generalization.

## Why unknown?

False-vacant reports can be operationally more harmful than a review queue. The model returns `unknown` below a confidence threshold; reports separate abstention from a forced binary score. Threshold tables show how false-vacant, false-occupied, and unknown costs change under explicit hypothetical weights.

## What does calibration measure?

Brier score measures squared probability error. ECE compares mean predicted probability with observed frequency in fixed bins. The calibration report is held out with the classifier, and no threshold is tuned against a hidden test label. A future release should add temperature scaling on a validation camera, not tune on the reported test fold.

## What are the geometry assumptions?

Polygons are simple image-space rings. Boundary points count as inside. The assignment method scores detection-box intersection over the parking-space bounding-box area and greedily resolves conflicts by overlap and confidence. It is deterministic and conservative, but not a substitute for polygon clipping or 3-D occlusion reasoning.

## What are the main failure modes?

The measured fold gap indicates camera dependence. The feature model's held-out B result has higher false-vacant and false-occupied rates than its A result, while the majority baseline collapses to the dominant class. Confidence is not perfectly calibrated, particularly in low-probability bins. CNRPark's patch subset cannot test vehicle localization, weather/night coverage, or real geographic generalization.

## What would production require?

Per-camera validation, full-frame annotations, weather/night coverage, drift monitoring, calibrated abstention policies, access-controlled image retention, human review, and an explicit operational policy. A detected empty patch must not be presented as legally available parking without authoritative curb rules.
