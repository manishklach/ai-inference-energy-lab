# v0.4.0 · Memory Intelligence

[Published release](https://github.com/manishklach/ai-inference-energy-lab/releases/tag/v0.4.0) · The new CPU example asks whether saving recomputation helps when other requests need the same capacity. All cache results use synthetic costs. No hardware evidence accompanies this example.

## Try it

From a clean checkout of the v0.4.0 tag with Python 3.10 or newer in a fresh virtual environment, use new output directories.

~~~sh
python -m pip install .
python -I -m energybench.memory --sweep --export memory-run
python -I tools/demo.py trial
python -I tools/audit_traffic.py trial
python -m unittest discover -s tests -v
~~~

- Open `memory-run/index.html` offline. Select peers, slots, pause and deadline. Inspect `result.json`, `comparison.svg` and `capacity.svg` for the initial selection.
- At three slots the default case favors rebuilding (6.50 versus 7.33 simulated J per qualified task). At four it favors retention (5.50 versus 6.50). [Reconstruct the arithmetic and inspect the full grid](playbook/agents.md#cache-lab).
- The separate traffic demo checks its pinned fixture, including rejection of a modified copy. Its three qualified answers and 180 simulated J are independent of the cache model.

## What changed

The [README](../README.md#memory-intelligence) adds both figures. The [architecture](platform-architecture.md#six-layers-from-a-request-to-a-decision) maps the evidence path and the [roadmap](product-roadmap.md#memory-intelligence-milestones) sets out gates for profiling and advisory use. Tests cover all 540 settings, frozen figures, inclusive deadlines, invalid inputs, non-overlap and zero qualification.

## Compatibility and limits

The new module adds no runtime dependencies. Existing benchmark commands, evidence schemas and thresholds are unchanged. The cache explorer requires JavaScript for interactive changes. The JSON and figures work separately. Slots abstract away batching, physical cache size, bandwidth, thermal behavior and scheduler overhead. No GPU policy, calibration or optimization benefit is established.

To roll back, install the previous v0.3.2 release in a fresh environment. Keep exported files for inspection. Older traffic tools do not consume the new memory format.
