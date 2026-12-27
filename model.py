# GA-8 Q4 - The Formaliser's Gauntlet : solver model
# instance: FG-022BBF7629
#
# Neuro-symbolic formalisation of the reconciled Meridian Logistics night-shift
# brief (instance FG-022BBF7629). Solver: Google OR-Tools CP-SAT (CpModel).
# Reconciliation applied (Section G/H govern over the stale data export):
#   * J7 is cleared for M2 (Section B + Section G waiver of Section F) -> cost 1.
#   * Section E ("use >=4 lines") is a DISTRACTOR, not encoded.
#   * Section E2: line M1 runs EXACTLY 3 jobs (equality).
#
# Run:  pip install ortools && python model.py
from ortools.sat.python import cp_model

INSTANCE = "FG-022BBF7629"
LINES = ["M1", "M2", "M3", "M4", "M5", "M6"]            # M1=tier1 (highest) .. M6=tier6
IDX = {m: i for i, m in enumerate(LINES)}
JOBS = ["J1", "J2", "J3", "J4", "J5", "J6", "J7", "J8", "J9",
        "J10", "J11", "J12", "J13", "J14", "J15", "J16", "J17", "J18"]

COST = {
    "J1": {"M1": 12, "M2": 1, "M3": 12, "M4": 2, "M5": 12, "M6": 12},
    "J2": {"M1": 11, "M2": 13, "M3": 8, "M4": 12, "M5": 7, "M6": 3},
    "J3": {"M1": 3, "M2": 7, "M3": 12, "M4": 12, "M5": 9, "M6": 9},
    "J4": {"M1": 9, "M2": 10, "M3": 8, "M4": 13, "M5": 1, "M6": 13},
    "J5": {"M1": 13, "M2": 1, "M3": 11, "M4": 13, "M5": 8, "M6": 8},
    "J6": {"M1": 11, "M2": 10, "M3": 2, "M4": 7, "M5": 13, "M6": 8},
    "J7": {"M1": 11, "M2": 1, "M3": 7, "M4": 11, "M5": 12, "M6": 8},
    "J8": {"M1": 10, "M2": 10, "M3": 7, "M4": 2, "M5": 13, "M6": 7},
    "J9": {"M1": 1, "M2": 13, "M3": 8, "M4": 11, "M5": 13, "M6": 12},
    "J10": {"M1": 7, "M2": 11, "M3": 1, "M4": 12, "M5": 12, "M6": 12},
    "J11": {"M1": 12, "M2": 7, "M3": 12, "M4": 11, "M5": 1, "M6": 10},
    "J12": {"M1": 7, "M2": 1, "M3": 12, "M4": 12, "M5": 10, "M6": 9},
    "J13": {"M1": 13, "M2": 11, "M3": 2, "M4": 10, "M5": 11, "M6": 12},
    "J14": {"M1": 7, "M2": 1, "M3": 12, "M4": 13, "M5": 11, "M6": 10},
    "J15": {"M1": 11, "M2": 13, "M3": 8, "M4": 13, "M5": 8, "M6": 2},
    "J16": {"M1": 13, "M2": 7, "M3": 12, "M4": 3, "M5": 9, "M6": 13},
    "J17": {"M1": 1, "M2": 7, "M3": 13, "M4": 11, "M5": 8, "M6": 9},
    "J18": {"M1": 11, "M2": 7, "M3": 11, "M4": 13, "M5": 9, "M6": 3},
}
# Section B clearances, reconciled (J7 includes M2 per Section G):
ELIGIBLE = {
    "J1": ["M2", "M3", "M4"], "J2": ["M5", "M6"], "J3": ["M1", "M3", "M6"],
    "J4": ["M3", "M5", "M6"], "J5": ["M1", "M2", "M4"], "J6": ["M1", "M3"],
    "J7": ["M2", "M5", "M6"], "J8": ["M4", "M6"], "J9": ["M1", "M2", "M3"],
    "J10": ["M1", "M3", "M5"], "J11": ["M3", "M5"], "J12": ["M1", "M2", "M6"],
    "J13": ["M1", "M2", "M3", "M5"], "J14": ["M2", "M4"], "J15": ["M1", "M3", "M5", "M6"],
    "J16": ["M1", "M2", "M3", "M4"], "J17": ["M1", "M2"], "J18": ["M1", "M3", "M5", "M6"],
}
SEPARATIONS = [("J7", "J9"), ("J14", "J3"), ("J6", "J7"), ("J18", "J6"), ("J11", "J2")]
PRECEDENCE = [("J14", "J8"), ("J3", "J8"), ("J3", "J10"), ("J9", "J4")]  # left tier < right tier
CAP = 4
M1_EXACT = 3
TARGET = 31


def solve():
    m = cp_model.CpModel()
    a = {(j, L): m.NewBoolVar(f"{j}_{L}") for j in JOBS for L in LINES}
    for j in JOBS:
        for L in LINES:
            if L not in ELIGIBLE[j]:
                m.Add(a[(j, L)] == 0)              # Section B eligibility
        m.Add(sum(a[(j, L)] for L in LINES) == 1)  # exactly one line
    for L in LINES:
        m.Add(sum(a[(j, L)] for j in JOBS) <= CAP)         # Section A
    m.Add(sum(a[(j, "M1")] for j in JOBS) == M1_EXACT)     # Section E2 (equality)
    tier = {}
    for j in JOBS:
        tier[j] = m.NewIntVar(0, len(LINES) - 1, f"tier_{j}")
        m.Add(tier[j] == sum(IDX[L] * a[(j, L)] for L in LINES))
    for x, z in SEPARATIONS:                               # Section C
        for L in LINES:
            m.Add(a[(x, L)] + a[(z, L)] <= 1)
    for hi, lo in PRECEDENCE:                              # Section D (strictly higher priority)
        m.Add(tier[hi] < tier[lo])
    m.Minimize(sum(COST[j][L] * a[(j, L)] for j in JOBS for L in LINES))

    s = cp_model.CpSolver()
    st = s.Solve(m)
    assert st in (cp_model.OPTIMAL, cp_model.FEASIBLE), s.StatusName(st)
    assignment = {j: next(L for L in LINES if s.Value(a[(j, L)])) for j in JOBS}
    objective = int(s.ObjectiveValue())
    print("instance:", INSTANCE)
    print("objective:", objective, "(target <=", TARGET, ")")
    print("assignment:", assignment)
    return assignment, objective


if __name__ == "__main__":
    solve()
