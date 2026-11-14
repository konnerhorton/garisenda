# garisenda

Ground movements from underground excavations and their effect on utilities and buildings: greenfield closed-form and empirical methods, made traceable. Every result records its inputs, its method, its source and the limits it was checked against, comes with a figure, and says when it falls outside a method's range, which is where a numerical model is needed.

The name is the Garisenda, the leaning tower in Bologna whose lean comes from settlement of its foundations.

> **Status:** pre-alpha. The transverse trough at the surface and below it, several tunnels by superposition, the movement along a utility with its critical distances, the figures and sweeps work, and so do the checks of continuous and jointed pipes (`gs.check_continuous_pipe`, `gs.check_jointed_pipe`) and of a building's wall for damage (`gs.check_building`), with their figures. Real alignments and footprints come next. The trough's sources aren't verified yet, so results are for trying the library, not for design. The plan is in [SPEC.md](SPEC.md).

**Docs:** [konnerhorton.github.io/garisenda](https://konnerhorton.github.io/garisenda/), with a [getting-started walkthrough](https://konnerhorton.github.io/garisenda/getting-started/).

## Install

```bash
pip install garisenda      # or: uv add garisenda
```

The release on PyPI can be behind the docs, which follow the latest version on GitHub; the [install page](https://konnerhorton.github.io/garisenda/install/) says how to install that.

## License

MIT. See [LICENSE](LICENSE).
