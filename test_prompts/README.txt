LTX-2.5 — REDESIGNED NICHE EXPERIMENTS
========================================

This bundle contains 15 independent JSON configurations. Each config has its own
reference_assets list and five coherent scene jobs. They are designed as model
capability tests, not as finished YouTube scripts.

IMPORTANT SEMANTICS
-------------------
- chain_from_previous=true means the job is conditioned on the final 0.5 seconds
  of the immediately preceding job. It is used only where the next scene can
  naturally continue from that exact visual state.
- chain_from_previous=false means a deliberate fresh shot/cut. Do not expect
  visual or motion continuity from the preceding job.
- reference_asset_ids are attached only to scenes in which those recurring
  identities/objects/locations should appear. Assets preserve identity; they do
  not create temporal continuity by themselves.
- Each JSON file is self-contained. Do not merge assets across experiments.

WHAT EACH EXPERIMENT TESTS
--------------------------
01 Technology presenter: presenter consistency, screen interaction, abstract UI.
02 Business presenter: presenter consistency, simple chart animation, cutaways.
03 Psychology presenter: restrained presenter acting, gaze direction, simple motion.
04 Ancient civilization: environment continuity, crowd activity, period atmosphere.
05 Wildlife: animal identity, realistic gait and subtle animal interaction.
06 Science: cloud evolution, rain, lightning and a scientific cutaway.
07 Future city: complex architecture, vehicle motion, pedestrians and continuity.
08 Fictional adventure: character consistency, indoor/outdoor transitions, props.
09 Animated story: stylized character acting, prop interaction, gentle emotion.
10 Architecture: spatial continuity, camera traversal, stable geometry/materials.
11 Product advertising: exact product form, reflections, turntable-like motion.
12 Educational visualization: transparent cutaway, layered flow and macro detail.
13 Business documentary: multi-location process storytelling and material detail.
14 AI visualization: abstract particles, clustering, network animation.
15 Environmental documentary: hands-on action, habitat detail and plausible time jump.

RECOMMENDED TEST METHOD
-----------------------
1. Run each config at the same preview resolution and duration first.
2. Compare failures by category: identity drift, anatomy/physics, camera instability,
   temporal discontinuity, geometry morphing, unwanted text, and prompt adherence.
3. For chained scenes, inspect the last 0.5 seconds of scene N and first seconds of
   scene N+1. Judge whether the transition actually continues naturally.
4. For unchained scenes, judge whether the fresh composition reads as an intentional
   editorial cut rather than a broken continuation.
5. Do not judge a niche from one bad seed. Re-run promising/ambiguous tests with
   a second seed before deciding.
6. Keep the narration/script and editing workflow separate from this visual test:
   these configs test generation capability, not full channel viability.

The prompts intentionally avoid requiring readable on-screen text. LTX-style video
generation is generally a poor place to test precise typography; add titles, labels,
captions and charts in post-production if needed.
