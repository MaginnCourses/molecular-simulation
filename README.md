# Molecular Modeling and Simulation: Fundamentals and Applications

*Working title, subject to change. Draft repository, private until release.*

An online book and graduate course on molecular modeling and simulation, by Edward J. Maginn, University of Notre Dame. The material covers the statistical mechanics that underlies molecular simulation, the Monte Carlo and molecular dynamics methods themselves, force fields and coarse-grained models, and how to compute thermodynamic and transport properties with quantified uncertainty.

The book is meant to be run, not just read. Equations are paired with interactive examples at four levels:

1. **Interactive plots** on the page, driven by sliders.
2. **Editable Python** that runs in your browser, with no installation.
3. **Jupyter notebooks** with complete, readable simulation codes, runnable on Google Colab or your own computer.
4. **Research codes** (LAMMPS, GROMACS, Cassandra), set up and analyzed the way they are used in research.

Levels 1 and 2 need nothing but a web browser. Levels 3 and 4 need the software environments described below. Some level 4 calculations need more computing power than a laptop provides. These are labeled "optional depending on your HPC resources."

## Reading the book

The book is published at: *URL to be added at release.*

Notre Dame students reach it through the course Canvas site.

## Running the code

Environments are managed with [pixi](https://pixi.sh), which installs exact, locked package versions so everyone gets the same setup. Supported platforms are macOS, Linux, and Windows through WSL2.

*Full setup guides, including WSL2 and Notre Dame CRC instructions, will be added before release.*

In brief:

```bash
# install pixi (see pixi.sh for other methods)
curl -fsSL https://pixi.sh/install.sh | bash

# clone the repository and install the main environment
git clone <repository URL>
cd <repository>
pixi install

# research codes (LAMMPS, GROMACS, Cassandra, AmberTools) are a separate environment
pixi install -e engines
```

Two environments are provided:

- **course**: Python, NumPy, SciPy, Numba, matplotlib, Jupyter, MDAnalysis, pymbar, RDKit, OpenMM, the MoSDeF tools, and the course's own teaching package.
- **engines**: LAMMPS, GROMACS, Cassandra, and AmberTools.

If you prefer conda, an exported `environment.yml` will be provided. Each notebook also includes a setup cell that installs what it needs on Google Colab.

## Building the book

*Commands will be finalized during the pilot.*

```bash
pixi run preview   # serve the book locally while editing
pixi run render    # build the full site and PDF
pixi run test      # run the teaching package's tests
```

The PDF build needs a LaTeX installation, which is not part of the pixi
environment (see `DECISIONS.md`, decision 2f). Install it once with:

```bash
quarto install tinytex
```

## Repository layout

| Path | Contents |
|---|---|
| `chapters/` | One folder per chapter: the chapter text, its figures (with the source used to make each one), and its notebooks |
| `src/` | The course teaching package: small, readable implementations of simulation methods |
| `tests/` | Tests for the teaching package, including checks against NIST reference data |
| `engines/` | Input files and scripts for the research codes |
| `data/` | Third-party data and force-field files, each with its source and license |
| `_macros.tex` | Shared math notation, also shown on the Notation page |
| `references.bib` | Bibliography |

## For the author and contributors

- `STATUS.md` records where the project stands and what comes next.
- `DECISIONS.md` records design decisions and the reasons for them.
- `COURSE_PLAN.md` is the topic-level syllabus.
- `FIGURES.md` tracks every figure's origin and conversion status.
- `HOW_THIS_WORKS.md` is a plain-English orientation guide - how the conversion pipeline, the four interactivity layers, and delivery to students all fit together. A good place to start after time away from the project.
- `CLAUDE.md` holds the conventions for AI-assisted work in this repository. It's also a concise summary of the project's conventions for human contributors.
- `CONTRIBUTING.md` explains how to report errors and contribute. *(To be written.)*

Errors can be reported through GitHub Issues. Installation support for users outside Notre Dame is limited to the setup guides.

## License

- **Text and figures:** [Creative Commons Attribution-NonCommercial-NoDerivatives 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) (CC BY-NC-ND 4.0). You may read, share, and teach from this material unchanged, for noncommercial purposes, with credit to the author. Instructors who would like to adapt the material for their own courses are welcome to ask for permission.
- **Code**, including code cells in notebooks: [MIT License](https://opensource.org/license/mit).
- Third-party files in `data/` carry their own licenses, noted in each folder.

## Citing

*A `CITATION.cff` file and a DOI for each release will be added at release.*

## Acknowledgments

Parts of this material trace back to the course "Molecular Theory for Chemical Engineers," taught by Doros Theodorou and Arup Chakraborty at Berkeley in 1991, and to statistical mechanics courses taught by David Shirley and David Chandler.
