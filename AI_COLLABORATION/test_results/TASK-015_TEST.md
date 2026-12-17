# TASK-015 — TEST RESULTS

- **TASK_ID:** `TASK-015`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **BASE_COMMIT:** `8120c9d235fb355497587d39f78e6f6607e126ca`
- **IMPLEMENTATION_COMMIT:** `fc6f73aeb0e10e96309162c1fadbb89c76a846fe`
- **TEST_TIME:** `2026-12-17T21:43:23+07:00`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits (offline only; no render, no Google Flow, no paid API, no full test suite)

## 1. Targeted Offline Pytest (`5 passed, 1 warning in 0.77s`)

```bash
.venv/bin/pytest -v \
  tests/test_flow_prompt_general.py::test_2_liquid_wand_lipstick_3_scenes_ingredients_ftv_nospeech_and_stick_lip \
  tests/test_flow_prompt_general.py::test_5_compact_copy_output_lipstick_and_shirt_offline \
  tests/test_flow_prompt_general.py::test_6_ingredients_independent_start_and_ftv_unchanged \
  tests/test_flow_prompt_general.py::test_lip_clay_with_food_default_create_edit_and_export \
  tests/test_simple_flow_prompts.py::test_1_boss_makeup_fixture_concise_dialogue_and_clean_3_scene_prompts
```

- `test_2_liquid_wand_lipstick_3_scenes_ingredients_ftv_nospeech_and_stick_lip`: **PASSED**
- `test_5_compact_copy_output_lipstick_and_shirt_offline`: **PASSED**
- `test_6_ingredients_independent_start_and_ftv_unchanged`: **PASSED**
- `test_lip_clay_with_food_default_create_edit_and_export`: **PASSED**
- `test_1_boss_makeup_fixture_concise_dialogue_and_clean_3_scene_prompts`: **PASSED**

## 2. Offline Lite `Ingredients` `3×8s` Temp-DB Verification

- Real DB (`data/affili_studio.db`): untouched (`40` projects).
- Copied prompt lengths (Lite `Ingredients` `3×8s`): Scene 1 = `1957` chars, Scene 2 = `2069` chars, Scene 3 = `1771` chars.
- Single-scene copy (`scene_id` for Scene 2) == Scene 2 in `validated-flow-prompts`: **`True`**.
- `"outside the crop"` present in any of the 3 copied scenes: **`False`**.
- Join point 1 (`Scene 1 End == Scene 2 Start`): **`True`** (exact match):
  `Uncapped tube upright at upper left. Left hand palm down, nails visible, fingers up-frame. The back of the hand is clean and completely unmarked. Right hand grips the attached cap. Loaded wand tip hovers just above the bare skin near the wrist.`
- Join point 2 (`Scene 2 End == Scene 3 Start`): **`True`** (exact match):
  `Uncapped tube upright at upper left. Left hand palm down, fingers up-frame. One narrow 2 cm stripe runs toward the knuckles on the back of the hand near the wrist. Wand held still at frame right, off the skin.`
- `Frames-to-Video` cross-scene joins (`Continue directly from Scene 1/2 end pose:`) and `"beyond the wand path"` verified unchanged in `test_6`.
- BOSS manual edits on `Start:` / dialogue verified preserved verbatim in `test_5` and `test_6`.
