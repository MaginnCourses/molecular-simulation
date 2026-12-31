`ci.yml` runs on every push: the `molsim` package tests (`pixi run test`)
and an HTML-only book render (`pixi run render-html`, no PDF/LaTeX - see
DECISIONS.md, decision 2f).

Not set up yet, deferred until there's real chapter and engine content to
check (see DECISIONS.md, decision 3i): the weekly from-scratch rebuild
(decision 3a), the macOS run (decision 3f), and the `engines` smoke tests
(decision 3d) - `pixi.toml`'s `engines` smoke task is still a placeholder.
