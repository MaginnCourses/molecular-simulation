"""Standard entropies of monatomic ideal gases (Table 4.1, tbl-entropies-calc-exp).

Computes the entropy of ten monatomic gases at 298.15 K and 1 bar from
the ideal-gas result (eq-s-ig in the book),

    S = R [5/2 - ln(rho Lambda^3) + ln q_int + T d(ln q_int)/dT],

first with q_int = 1 (the Sackur-Tetrode equation, eq-sackur-tetrode),
then with the electronic partition function

    q_int = sum_i g_i exp(-eps_i / k_B T),   g_i = 2J + 1,

summed over the low-lying electronic levels of each atom. It prints the
Markdown table used in the book, with the CODATA Key Values for
comparison.

Sources
-------
Electronic levels (cm^-1): A. Kramida, Yu. Ralchenko, J. Reader, and NIST
ASD Team, NIST Atomic Spectra Database, ver. 5.12 (2024),
https://physics.nist.gov/asd, doi:10.18434/T4W30F, accessed 2026-11-30.
Only levels below 20,000 cm^-1 are listed; higher levels change S by
less than 1e-20 J/(mol K) at 298 K. The noble gases, Na, Ag, and Hg have
no levels below 20,000 cm^-1 other than the ground level.

Reference entropies: J. D. Cox, D. D. Wagman, and V. A. Medvedev, CODATA
Key Values for Thermodynamics (Hemisphere, New York, 1989), standard
state 1 bar, as listed at https://codata.info/resources/databases/key1.html
(accessed 2026-11-30).

Atomic masses: IUPAC (CIAAW) standard atomic weights, in g/mol.

Run:  python3 sackur_tetrode.py
"""
from math import exp, log, pi, sqrt

# Exact SI constants (2019 definitions)
H = 6.62607015e-34        # Planck constant, J s
KB = 1.380649e-23         # Boltzmann constant, J/K
NA = 6.02214076e23        # Avogadro constant, 1/mol
R = KB * NA               # gas constant, J/(mol K)
AMU = 1.66053906660e-27   # atomic mass constant, kg
HC_OVER_K = 1.438776877   # second radiation constant hc/k_B, cm K

T = 298.15                # K
P = 1.0e5                 # Pa (1 bar, the standard-state pressure)

# name: (atomic weight in g/mol, [(J, level in cm^-1), ...],
#        ground term, CODATA S in J/(mol K))
GASES = {
    "He": (4.002602, [(0, 0.0)], "$^1S_0$", 126.153),
    "Ne": (20.1797, [(0, 0.0)], "$^1S_0$", 146.328),
    "Ar": (39.95, [(0, 0.0)], "$^1S_0$", 154.846),
    "Kr": (83.798, [(0, 0.0)], "$^1S_0$", 164.085),
    "Xe": (131.293, [(0, 0.0)], "$^1S_0$", 169.685),
    "Hg": (200.592, [(0, 0.0)], "$^1S_0$", 174.971),
    "Na": (22.98976928, [(0.5, 0.0)], "$^2S_{1/2}$", 153.718),
    "Ag": (107.8682, [(0.5, 0.0)], "$^2S_{1/2}$", 172.997),
    "Al": (26.9815384, [(0.5, 0.0), (1.5, 112.061)], "$^2P_{1/2}$", 164.554),
    "C": (12.011, [(0, 0.0), (1, 16.4167130), (2, 43.4134567),
                   (2, 10192.657)], "$^3P_0$", 158.100),
}


def translational_entropy(weight):
    """Sackur-Tetrode molar entropy, J/(mol K), with q_int = 1."""
    m = weight * AMU                          # kg per atom
    thermal_wavelength = H / sqrt(2 * pi * m * KB * T)
    number_density = P / (KB * T)             # ideal gas, atoms per m^3
    return R * (2.5 - log(number_density * thermal_wavelength**3))


def electronic_entropy(levels):
    """R [ln q + T d(ln q)/dT] for the electronic levels, J/(mol K).

    With x_i = eps_i / k_B T, T d(ln q)/dT is the Boltzmann-weighted
    average of x_i.
    """
    weights = [(2 * J + 1) * exp(-HC_OVER_K * level / T)
               for J, level in levels]
    q = sum(weights)
    mean_x = sum(w * HC_OVER_K * level / T
                 for w, (J, level) in zip(weights, levels)) / q
    return R * (log(q) + mean_x)


def main():
    print("| Gas | Ground term | $q^\\text{int} = 1$ "
          "| With electronic $q^\\text{int}$ | CODATA |")
    print("|:--|:-:|--:|--:|--:|")
    for name, (weight, levels, term, codata) in GASES.items():
        s_trans = translational_entropy(weight)
        s_total = s_trans + electronic_entropy(levels)
        print(f"| {name} | {term} | {s_trans:.2f} | {s_total:.2f} "
              f"| {codata:.2f} |")


if __name__ == "__main__":
    main()
