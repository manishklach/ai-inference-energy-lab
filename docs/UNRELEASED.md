# Unreleased · CPU demonstration and evidence review

The [quickstart](../README.md#run-the-cpu-benchmark) now creates the pinned synthetic burst in a fresh folder, verifies its manifest and runs the standalone arithmetic audit. Both checks must reject a deliberately edited temporary copy. The original output remains available for transfer. Existing CLI commands, fixture hashes, grades and package version are unchanged.

Review the [historical evidence boundaries](research-progress.md), [platform paths](platform-architecture.md) and [scientific prerequisites](product-roadmap.md). The new walkthrough publishes no hardware captures or calibrated results. A CPU-only user needs Python 3.10+ and the installed package. Hardware paths still have separate dependencies.

For maintainers, run the [contributor checks](../CONTRIBUTING.md) and the README on a clean clone. To roll back, revert the presentation changes in reverse order. The original CLI fixture remains usable without the walkthrough.