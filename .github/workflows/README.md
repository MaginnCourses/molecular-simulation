# Workflows

- `ci.yml` runs on every push: the `molsim` package tests
  (`pixi run test`) and an HTML-only book render (`pixi run render-html`).
- `engines.yml` builds Cassandra and runs the engine smoke tests
  (`pixi run -e engines smoke`) on Linux, an Apple Silicon Mac, and an
  Intel Mac, when the engine setup changes or when started by hand.
- `publish.yml` renders the HTML book and publishes it to GitHub Pages
  whenever `main` changes.
