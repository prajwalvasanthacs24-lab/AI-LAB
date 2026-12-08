"""
Week 9 AI Lab - First Order Logic: Knowledge Base + Proof by Resolution

Knowledge Base (premises):
 a. John likes all kind of food.
 b. Apple and vegetables are food.
 c. Anything anyone eats and not killed is food.
 d. Anil eats peanuts and still alive.
 e. Harry eats everything that Anil eats.
 f. Anyone who is alive implies not killed.
 g. Anyone who is not killed implies alive.
Query:
 h. John likes peanuts.

Convention: variables are lowercase single words (x, y, z ...),
constants start with an uppercase letter (John, Anil, Peanuts ...).
"""

import itertools

# ---------------------------------------------------------------------------
# Representation
#   Literal  : (negated: bool, predicate: str, args: tuple)
#   Clause   : frozenset of literals (disjunction)
# ---------------------------------------------------------------------------

def is_variable(t):
    return isinstance(t, str) and t[0].islower()


def lit(text):
    """Parse a literal like '~eats(Anil, x)' into (neg, pred, args)."""
    text = text.strip()
    neg = text.startswith("~")
    if neg:
        text = text[1:].strip()
    pred, rest = text.split("(", 1)
    args = tuple(a.strip() for a in rest.rstrip(")").split(","))
    return (neg, pred.strip(), args)


def clause(*literals):
    return frozenset(lit(l) for l in literals)


def lit_str(l):
    neg, pred, args = l
    return ("¬" if neg else "") + f"{pred}({', '.join(args)})"


def clause_str(c):
    return " ∨ ".join(sorted(lit_str(l) for l in c)) if c else "□ (empty clause)"


# ---------------------------------------------------------------------------
# Unification
# ---------------------------------------------------------------------------

def substitute(term, theta):
    while is_variable(term) and term in theta:
        term = theta[term]
    return term


def occurs(var, term, theta):
    term = substitute(term, theta)
    return var == term


def unify_var(var, x, theta):
    if var in theta:
        return unify(theta[var], x, theta)
    if is_variable(x) and x in theta:
        return unify(var, theta[x], theta)
    if occurs(var, x, theta):
        return None
    new = dict(theta)
    new[var] = x
    return new


def unify(x, y, theta):
    if theta is None:
        return None
    if x == y:
        return theta
    if is_variable(x):
        return unify_var(x, y, theta)
    if is_variable(y):
        return unify_var(y, x, theta)
    return None  # two different constants


def unify_args(args1, args2):
    if len(args1) != len(args2):
        return None
    theta = {}
    for a, b in zip(args1, args2):
        theta = unify(a, b, theta)
        if theta is None:
            return None
    return theta


def apply_subst(c, theta):
    return frozenset(
        (neg, pred, tuple(substitute(a, theta) for a in args))
        for neg, pred, args in c
    )


# ---------------------------------------------------------------------------
# Standardize apart: rename variables in a clause so two clauses never share
# ---------------------------------------------------------------------------
_counter = itertools.count(1)


def standardize(c):
    mapping = {}
    for _, _, args in c:
        for a in args:
            if is_variable(a) and a not in mapping:
                mapping[a] = f"{a}{next(_counter)}"
    return apply_subst(c, mapping)


# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------

def resolve(ci, cj):
    """Return list of (resolvent, substitution) for clauses ci and cj."""
    results = []
    cj = standardize(cj)
    for li in ci:
        for lj in cj:
            if li[0] != lj[0] and li[1] == lj[1]:  # complementary predicates
                theta = unify_args(li[2], lj[2])
                if theta is not None:
                    r = apply_subst((ci - {li}) | (cj - {lj}), theta)
                    shown = {k: substitute(v, theta) for k, v in theta.items()}
                    results.append((r, shown))
    return results


def is_tautology(c):
    return any((not n, p, a) in c for n, p, a in c)


def resolution(kb, negated_query, max_rounds=20):
    clauses = list(kb) + [negated_query]
    origin = {c: ("given", None, None, None) for c in clauses}

    for _ in range(max_rounds):
        new = []
        # Set-of-support: at least one parent must come from the negated goal
        # or from a clause derived from it (keeps the proof short and focused).
        support = [c for c in clauses if origin[c][0] != "given"
                   or c == negated_query]
        for ci in support:
            for cj in clauses:
                if ci == cj:
                    continue
                for r, theta in resolve(ci, cj):
                    if is_tautology(r) or r in origin:
                        continue
                    origin[r] = ("derived", ci, cj, theta)
                    if not r:
                        return True, r, origin
                    new.append(r)
        if not new:
            return False, None, origin
        clauses.extend(new)
    return False, None, origin


def print_proof(c, origin, depth=0):
    """Print the derivation chain (proof tree) ending in clause c."""
    kind, p1, p2, theta = origin[c]
    if kind == "given":
        return
    print_proof(p1, origin, depth)
    subs = ", ".join(f"{k.rstrip('0123456789')}/{v}"
                     for k, v in theta.items() if not is_variable(v))
    print(f"  {clause_str(p1):45s}")
    print(f"  + {clause_str(p2):43s} θ = {{{subs}}}")
    print(f"  ⟹ {clause_str(c)}\n")


# ---------------------------------------------------------------------------
# Knowledge base (FOL) and its CNF clauses
# ---------------------------------------------------------------------------

FOL_KB = [
    "a. ∀x food(x) ⇒ likes(John, x)",
    "b. food(Apple) ∧ food(Vegetables)",
    "c. ∀x∀y eats(x, y) ∧ ¬killed(x) ⇒ food(y)",
    "d. eats(Anil, Peanuts) ∧ alive(Anil)",
    "e. ∀x eats(Anil, x) ⇒ eats(Harry, x)",
    "f. ∀x alive(x) ⇒ ¬killed(x)",
    "g. ∀x ¬killed(x) ⇒ alive(x)",
]
QUERY = "h. likes(John, Peanuts)"

# After: eliminate ⇒, move ¬ inward, standardize, drop ∀, split ∧
KB_CNF = [
    clause("~food(x)", "likes(John, x)"),                 # a
    clause("food(Apple)"),                                 # b1
    clause("food(Vegetables)"),                            # b2
    clause("~eats(y, z)", "killed(y)", "food(z)"),         # c
    clause("eats(Anil, Peanuts)"),                         # d1
    clause("alive(Anil)"),                                 # d2
    clause("~eats(Anil, w)", "eats(Harry, w)"),            # e
    clause("~alive(g)", "~killed(g)"),                     # f
    clause("killed(k)", "alive(k)"),                       # g
]
NEGATED_QUERY = clause("~likes(John, Peanuts)")


if __name__ == "__main__":
    print("=" * 70)
    print("KNOWLEDGE BASE (First Order Logic)")
    print("=" * 70)
    for s in FOL_KB:
        print(" ", s)
    print("Query:", QUERY)

    print("\n" + "=" * 70)
    print("CLAUSAL FORM (CNF) + NEGATED QUERY")
    print("=" * 70)
    for i, c in enumerate(KB_CNF + [NEGATED_QUERY], 1):
        print(f"  {i:2d}. {clause_str(c)}")

    print("\n" + "=" * 70)
    print("RESOLUTION PROOF")
    print("=" * 70)
    proved, empty, origin = resolution(KB_CNF, NEGATED_QUERY)
    if proved:
        print_proof(empty, origin)
        print("Empty clause derived → contradiction.")
        print("Hence, KB ⊨ likes(John, Peanuts):  John likes peanuts. ✔")
    else:
        print("Could not derive the empty clause: query NOT proved.")