# RSVideo Figure Archive

This directory contains the companion figures for the RSVideo source release.

- The PDF files are the original, full-resolution figure artifacts.
- The `preview/` directory contains cropped PNGs intended for GitHub README rendering.
- The `leaf/` directory contains one PDF example for each of the 26 fine-grained tasks.
- The source-only code release does not include the private/media-heavy data, checkpoints, or experiment scripts required to regenerate the plotted benchmark values.

## Main Figures

| Figure | Description | Preview | Original |
|---|---|---|---|
| Method overview | Evidence-aware visual token selection, spatiotemporal evidence focusing, and sparse background compression | [PNG](preview/RSVideo.png) | [PDF](RSVideo.pdf) |
| Dataset pipeline | Source registration, cleaning, evidence annotation, QA correction, review, and split release | [PNG](preview/PIPELINE.png) | [PDF](PIPELINE.pdf) |
| Dataset overview | Task taxonomy, evidence examples, clip-duration statistics, and source composition | [PNG](preview/rsv10k-overview.png) | [PDF](rsv10k-overview.pdf) |
| Evidence focusing | Qualitative evidence or attention maps across visual information and training stages | [PNG](preview/hot.png) | [PDF](hot.pdf) |
| Benchmark comparison | RSVideo-Bench and Video-MME comparison visualization | [PNG](preview/fig1.png) | [PDF](fig1.pdf) |
| Capability breakdown | Radar summary across perception and reasoning dimensions | [PNG](preview/radar.png) | [PDF](radar.pdf) |

## Task Gallery

The contact sheet provides a compact visual index of all task examples:

![RSVideo task examples](preview/leaf_contact_sheet.png)

| ID | Task | Taxonomy | PDF |
|---:|---|---|---|
| 01 | Scene type | L1 Perception / Scene Perception | [PDF](leaf/01_Scene_type.pdf) |
| 02 | Viewpoint type | L1 Perception / Scene Perception | [PDF](leaf/02_Viewpoint_type.pdf) |
| 03 | Spatial relation between static land objects | L1 Perception / Scene Perception | [PDF](leaf/03_Spatial_relation_between_static_land_objects.pdf) |
| 04 | Target identification | L1 Perception / Target Perception | [PDF](leaf/04_Target_identification.pdf) |
| 05 | Target counting | L1 Perception / Target Perception | [PDF](leaf/05_Target_counting.pdf) |
| 06 | Reference-image target localization | L1 Perception / Target Perception | [PDF](leaf/06_Reference-image_target_localization.pdf) |
| 07 | Action recognition | L1 Perception / Action Perception | [PDF](leaf/07_Action_recognition.pdf) |
| 08 | Action transition | L1 Perception / Action Perception | [PDF](leaf/08_Action_transition.pdf) |
| 09 | Action counting | L1 Perception / Action Perception | [PDF](leaf/09_Action_counting.pdf) |
| 10 | Environmental constraint reasoning | L2 Reasoning / Complex-environment Reasoning | [PDF](leaf/10_Environmental_constraint_reasoning.pdf) |
| 11 | Target state inference | L2 Reasoning / Complex-environment Reasoning | [PDF](leaf/11_Target_state_inference.pdf) |
| 12 | Main visible activity recognition | L2 Reasoning / Complex-environment Reasoning | [PDF](leaf/12_Main_visible_activity_recognition.pdf) |
| 13 | Disaster evidence monitoring | L2 Reasoning / Complex-environment Reasoning | [PDF](leaf/13_Disaster_evidence_monitoring.pdf) |
| 14 | Abnormal behavior | L2 Reasoning / Complex-environment Reasoning | [PDF](leaf/14_Abnormal_behavior.pdf) |
| 15 | Long-term trajectory summary for small moving targets | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/15_Long-term_trajectory_summary_for_small_moving_targets.pdf) |
| 16 | Displacement and speed estimation | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/16_Displacement_and_speed_estimation.pdf) |
| 17 | Temporal ordering | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/17_Temporal_ordering.pdf) |
| 18 | Action-duration comparison | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/18_Action-duration_comparison.pdf) |
| 19 | Concurrent visibility interval for multiple targets | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/19_Concurrent_visibility_interval_for_multiple_targets.pdf) |
| 20 | Single-event spatiotemporal localization | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/20_Single-event_spatiotemporal_localization.pdf) |
| 21 | Regional trajectory co-occurrence | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/21_Regional_trajectory_co-occurrence.pdf) |
| 22 | Relation-constrained candidate localization | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/22_Relation-constrained_candidate_localization.pdf) |
| 23 | Reasoned counting of small moving targets | L2 Reasoning / Spatiotemporal Reasoning | [PDF](leaf/23_Reasoned_counting_of_small_moving_targets.pdf) |
| 24 | Cross-window constraint satisfiability | L2 Reasoning / Target Consistency | [PDF](leaf/24_Cross-window_constraint_satisfiability.pdf) |
| 25 | Target re-identification after occlusion | L2 Reasoning / Target Consistency | [PDF](leaf/25_Target_re-identification_after_occlusion.pdf) |
| 26 | Minimal constraint relaxation | L2 Reasoning / Target Consistency | [PDF](leaf/26_Minimal_constraint_relaxation.pdf) |

## Recommended Reading Order

1. Start with [`RSVideo.pdf`](RSVideo.pdf) for the model-level overview.
2. Read [`PIPELINE.pdf`](PIPELINE.pdf) and [`rsv10k-overview.pdf`](rsv10k-overview.pdf) for dataset construction and task coverage.
3. Inspect [`hot.pdf`](hot.pdf) for qualitative evidence focusing.
4. Use the task PDFs above to inspect the concrete question formats and evidence layouts.
