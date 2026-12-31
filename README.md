# Molecular Modeling and Simulation: Fundamentals and Applications

> **Work in progress.** This book is being written for the spring 2027 course and is published as it develops. Expect changes, unfinished chapters, and errors. Corrections are welcome as GitHub issues.

*Working title, subject to change.*

An online book and graduate course on molecular modeling and simulation, by Edward J. Maginn, University of Notre Dame. The material covers the statistical mechanics that underlies molecular simulation, the Monte Carlo and molecular dynamics methods themselves, force fields and coarse-grained models, and how to compute thermodynamic and transport properties with quantified uncertainty.

The book is meant to be run, not just read. Equations are paired with interactive examples at four levels:

1. **Interactive plots** on the page, driven by sliders.
2. **Editable Python** that runs in your browser, with no installation.
3. **Jupyter notebooks** with complete, readable simulation codes, runnable on Google Colab or your own computer.
4. **Research codes** (LAMMPS, GROMACS, Cassandra), set up and analyzed the way they are used in research.

Levels 1 and 2 need nothing but a web browser. Levels 3 and 4 need the software environments described below. Some level 4 calculations need more computing power than a laptop provides. These are labeled "optional depending on your HPC resources."

## Reading the book

The book is published at <https://maginncourses.github.io/molecular-simulation/>.

Notre Dame students reach it through the course Canvas site.

## Running the code

Environments are managed with [pixi](https://pixi.sh), which installs exact, locked package versions so everyone gets the same setup. Supported platforms are macOS, Linux, and Windows through WSL2.

Student setup instructions, step by step for each platform, are in `setup.qmd` (the "Setting Up Your Computer" page of the book). Notre Dame CRC instructions will be added there.

In brief:

```bash
# macOS only: Apple's Command Line Tools (needed to compile Cassandra)
xcode-select --install

# install pixi (see pixi.sh for other methods), then git
curl -fsSL https://pixi.sh/install.sh | bash
pixi global install git

# clone the repository and install and check the main environment
git clone https://github.com/MaginnCourses/molecular-simulation.git
cd molecular-simulation
pixi install
pixi run check

# research codes (LAMMPS, GROMACS, Cassandra) are a separate environment;
# Cassandra is compiled from source by a pixi task
pixi install -e engines
pixi run -e engines build-cassandra
pixi run -e engines smoke
```

Three environments are provided:

- **course**: Python, NumPy, SciPy, Numba, matplotlib, Jupyter, MDAnalysis, pymbar, RDKit, OpenMM, the MoSDeF tools, and the course's own teaching package.
- **engines**: LAMMPS, GROMACS, PLUMED, and Cassandra (compiled from Ed Maginn's modernized source by `pixi run -e engines build-cassandra`).
- **amber**: AmberTools (antechamber, parmchk2, tleap, GAFF and GAFF2).

Trajectories are viewed with OVITO Basic, a free application installed separately from [ovito.org](https://www.ovito.org).

If you prefer conda, an exported `environment.yml` will be provided. Each notebook also includes a setup cell that installs what it needs on Google Colab.

## Building the book

*Commands will be finalized during the pilot.*

```bash
pixi run preview   # serve the book locally while editing
pixi run render    # build the full site and PDF
pixi run test      # run the teaching package's tests
```

The PDF build needs a LaTeX installation, which is not part of the pixi
environment. Install it once with:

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

## Reporting errors

Errors can be reported through GitHub Issues. Installation support for users outside Notre Dame is limited to the setup guides.

## License

- **Text and figures:** [Creative Commons Attribution-NonCommercial-NoDerivatives 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) (CC BY-NC-ND 4.0). You may read, share, and teach from this material unchanged, for noncommercial purposes, with credit to the author. Instructors who would like to adapt the material for their own courses are welcome to ask for permission.
- **Code**, including code cells in notebooks: [MIT License](https://opensource.org/license/mit).
- Third-party files in `data/` carry their own licenses, noted in each folder.

The full terms are in [`LICENSE`](LICENSE), with the Creative Commons legal text in [`LICENSES/`](LICENSES/).

## Citing

*A `CITATION.cff` file and a DOI for each release will be added at release.*

## Acknowledgments

Parts of this material trace back to the course "Molecular Theory for Chemical Engineers," taught by Doros Theodorou and Arup Chakraborty at Berkeley in 1991, and to statistical mechanics courses taught by David Shirley and David Chandler.
