"""
Test Suite — Truth Table Generator
Discrete Mathematics Project
====================================
Run with:  python tests.py
"""

import sys
import traceback
from truth_table import (
    tokenize, extract_variables, to_rpn,
    evaluate_rpn, generate_truth_table,
    analyze_expression, check_equivalence,
    get_cnf_dnf_hint,
)


# ─── Tiny Test Framework ──────────────────────────────────────────────────────

passed = 0
failed = 0

def test(name: str, condition: bool, detail: str = ''):
    global passed, failed
    if condition:
        passed += 1
        print(f"  ✔  {name}")
    else:
        failed += 1
        print(f"  ✘  FAIL: {name}")
        if detail:
            print(f"     → {detail}")

def section(title: str):
    print(f"\n  {'─'*50}")
    print(f"  {title}")
    print(f"  {'─'*50}")


# ─── Tests ────────────────────────────────────────────────────────────────────

def test_tokenizer():
    section("Tokenizer & Variable Extraction")

    toks = tokenize("A AND B")
    test("AND tokenizes", toks == ['A', 'AND', 'B'], str(toks))

    toks = tokenize("~A | B")
    test("~ and | tokenize", 'NOT' in toks and 'OR' in toks, str(toks))

    toks = tokenize("A -> B")
    test("-> tokenizes to IMPLIES", 'IMPLIES' in toks, str(toks))

    toks = tokenize("P <-> Q")
    test("<-> tokenizes to IFF", 'IFF' in toks, str(toks))

    toks = tokenize("A NAND B XOR C NOR D XNOR E")
    test("NAND/XOR/NOR/XNOR tokenize", all(op in toks for op in ['NAND','XOR','NOR','XNOR']))

    toks = tokenize("NOT (A AND B)")
    vars_ = extract_variables(toks)
    test("variables extracted correctly", vars_ == ['A', 'B'], str(vars_))


def test_evaluation():
    section("Expression Evaluation")

    cases = [
        ("A AND B",  {'A': True,  'B': True},  True),
        ("A AND B",  {'A': True,  'B': False}, False),
        ("A OR B",   {'A': False, 'B': False}, False),
        ("A OR B",   {'A': False, 'B': True},  True),
        ("NOT A",    {'A': True},              False),
        ("NOT A",    {'A': False},             True),
        ("A XOR B",  {'A': True,  'B': True},  False),
        ("A XOR B",  {'A': True,  'B': False}, True),
        ("A NAND B", {'A': True,  'B': True},  False),
        ("A NAND B", {'A': False, 'B': False}, True),
        ("A NOR B",  {'A': False, 'B': False}, True),
        ("A NOR B",  {'A': True,  'B': False}, False),
        ("A XNOR B", {'A': True,  'B': True},  True),
        ("A XNOR B", {'A': True,  'B': False}, False),
        ("A -> B",   {'A': True,  'B': False}, False),
        ("A -> B",   {'A': False, 'B': False}, True),   # vacuously true
        ("A <-> B",  {'A': True,  'B': True},  True),
        ("A <-> B",  {'A': True,  'B': False}, False),
    ]

    for expr, assignment, expected in cases:
        toks = tokenize(expr)
        rpn = to_rpn(toks)
        result = evaluate_rpn(rpn, assignment)
        test(f"{expr} with {assignment} → {expected}", result == expected,
             f"got {result}")


def test_operator_precedence():
    section("Operator Precedence & Associativity")

    # NOT binds tighter than AND: NOT A AND B = (NOT A) AND B
    _, _, rows = generate_truth_table("NOT A AND B")
    # A=T,B=T → NOT T AND T = F AND T = F
    test("NOT A AND B: T,T → F", rows[3][-1] == False)
    # A=F,B=T → NOT F AND T = T AND T = T
    test("NOT A AND B: F,T → T", rows[1][-1] == True)

    # AND before OR: A OR B AND C = A OR (B AND C)
    _, _, rows = generate_truth_table("A OR B AND C")
    # A=F, B=T, C=F → F OR (T AND F) = F OR F = F
    # rows order: A=F,B=F,C=F | A=F,B=F,C=T | A=F,B=T,C=F | ...
    assignment = {'A': False, 'B': True, 'C': False}
    toks = tokenize("A OR B AND C")
    rpn  = to_rpn(toks)
    res  = evaluate_rpn(rpn, assignment)
    test("A OR B AND C respects precedence (F,T,F → F)", res == False)


def test_tautologies():
    section("Tautologies, Contradictions, Contingencies")

    cases = [
        ("A OR NOT A",           True,  False, False),   # tautology
        ("A AND NOT A",          False, True,  False),   # contradiction
        ("A AND B",              False, False, True),    # contingency
        ("(A -> B) IFF (NOT A OR B)", True, False, False),  # tautology
        # De Morgan's
        ("NOT (A AND B) IFF (NOT A OR NOT B)", True, False, False),
        ("NOT (A OR B) IFF (NOT A AND NOT B)", True, False, False),
    ]

    for expr, exp_taut, exp_contra, exp_conting in cases:
        analysis = analyze_expression(expr)
        test(f"{expr} — tautology={exp_taut}",
             analysis['tautology'] == exp_taut)
        test(f"{expr} — contradiction={exp_contra}",
             analysis['contradiction'] == exp_contra)
        test(f"{expr} — contingency={exp_conting}",
             analysis['contingency'] == exp_conting)


def test_equivalence():
    section("Logical Equivalence Checking")

    equivalent_pairs = [
        ("A AND B",          "B AND A"),                      # commutativity
        ("A OR B",           "B OR A"),
        ("A -> B",           "NOT A OR B"),                   # implication
        ("NOT (A AND B)",    "NOT A OR NOT B"),               # De Morgan
        ("NOT (A OR B)",     "NOT A AND NOT B"),
        ("A IFF B",          "(A -> B) AND (B -> A)"),        # biconditional
    ]

    for e1, e2 in equivalent_pairs:
        eq = check_equivalence(e1, e2)
        test(f"'{e1}' ≡ '{e2}'", eq)

    non_equiv_pairs = [
        ("A AND B", "A OR B"),
        ("A -> B",  "B -> A"),
    ]
    for e1, e2 in non_equiv_pairs:
        eq = check_equivalence(e1, e2)
        test(f"'{e1}' ≢ '{e2}'", not eq)


def test_cnf_dnf():
    section("Minterm / Maxterm (CNF/DNF)")

    info = get_cnf_dnf_hint("A AND B")
    test("A AND B — minterm {3}", info['minterms'] == [3], str(info['minterms']))
    test("A AND B — maxterms {0,1,2}", info['maxterms'] == [0,1,2])

    info = get_cnf_dnf_hint("A OR B")
    test("A OR B — minterms {1,2,3}", info['minterms'] == [1,2,3])
    test("A OR B — maxterm {0}", info['maxterms'] == [0])


def test_table_size():
    section("Table Row Counts")

    for n, expr in [(1,"A"), (2,"A AND B"), (3,"A AND B AND C"), (4,"A AND B AND C AND D")]:
        _, _, rows = generate_truth_table(expr)
        test(f"{n} variable(s) → {2**n} rows", len(rows) == 2**n)


def test_edge_cases():
    section("Edge Cases & Constants")

    # Constants
    toks = tokenize("1 AND A")
    rpn  = to_rpn(toks)
    res  = evaluate_rpn(rpn, {'A': True})
    test("1 AND True → True", res == True)

    res  = evaluate_rpn(rpn, {'A': False})
    test("1 AND False → False", res == False)

    # Deeply nested
    try:
        _, _, rows = generate_truth_table("((A AND B) OR (NOT C)) AND (D IFF E)")
        test("5-variable nested expression — 32 rows", len(rows) == 32)
    except Exception as e:
        test("5-variable nested expression", False, str(e))

    # Error handling
    try:
        generate_truth_table("A AND AND B")
        test("Malformed expression raises ValueError", False, "no error raised")
    except (ValueError, IndexError):
        test("Malformed expression raises error", True)


# ─── Runner ───────────────────────────────────────────────────────────────────

def main():
    print("\n" + "═"*54)
    print("  TRUTH TABLE GENERATOR — TEST SUITE")
    print("═"*54)

    try:
        test_tokenizer()
        test_evaluation()
        test_operator_precedence()
        test_tautologies()
        test_equivalence()
        test_cnf_dnf()
        test_table_size()
        test_edge_cases()
    except Exception:
        traceback.print_exc()

    print(f"\n  {'═'*50}")
    total = passed + failed
    print(f"  Results: {passed}/{total} passed", end="")
    if failed:
        print(f"  ({failed} FAILED)")
    else:
        print("  — ALL TESTS PASSED ✔")
    print(f"  {'═'*50}\n")

    sys.exit(0 if failed == 0 else 1)


if __name__ == '__main__':
    main()
