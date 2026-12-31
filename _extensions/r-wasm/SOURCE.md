# quarto-live (third-party Quarto extension)

- Source: https://github.com/r-wasm/quarto-live, release v0.2.0
- Installed 2026-12-18 with `quarto add r-wasm/quarto-live@v0.2.0`
- License: MIT, copied from the v0.2.0 tag into `LICENSE.md` here
- Bundles Pyodide 0.28.1 and webR 0.6.0, loaded from CDNs at run time
- Why and how it is used: DECISIONS.md, decision 3j

Do not edit the files in `live/` by hand. To upgrade, rerun `quarto add`
with a newer tag, update this note and decision 3j, and recheck every
chapter that uses live cells.
