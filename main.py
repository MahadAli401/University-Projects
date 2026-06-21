#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║          TRUTH TABLE GENERATOR — Discrete Mathematics        ║
║          Group Project — CLI Interface                        ║
╚══════════════════════════════════════════════════════════════╝

Usage:
    python main.py                      # Interactive menu
    python main.py "A AND B"            # Direct expression
    python main.py "A AND B" --steps    # Show sub-expression columns
    python main.py "A AND B" --export csv
    python main.py --compare "A AND B" "B AND A"
    python main.py --demo               # Run all demos
"""

import sys
import os
import argparse

from truth_table import (
    generate_truth_table,
    analyze_expression,
    check_equivalence,
    get_cnf_dnf_hint,
    tokenize,
    extract_variables,
)
from display import (
    print_truth_table,
    print_analysis,
    print_cnf_dnf,
    export_csv,
    export_markdown,
    export_latex,
    export_html,
    Colors,
    colorize,
)


# ─── Banner ───────────────────────────────────────────────────────────────────

BANNER = r"""
  ╔══════════════════════════════════════════════════════════╗
  ║   ████████╗██████╗ ██╗   ██╗████████╗██╗  ██╗           ║
  ║      ██╔══╝██╔══██╗██║   ██║╚══██╔══╝██║  ██║           ║
  ║      ██║   ██████╔╝██║   ██║   ██║   ███████║           ║
  ║      ██║   ██╔══██╗██║   ██║   ██║   ██╔══██║           ║
  ║      ██║   ██║  ██║╚██████╔╝   ██║   ██║  ██║           ║
  ║      ╚═╝   ╚═╝  ╚═╝ ╚═════╝    ╚═╝   ╚═╝  ╚═╝           ║
  ║              TABLE GENERATOR  v1.0                       ║
  ║         Discrete Mathematics — Group Project             ║
  ╚══════════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
  SUPPORTED OPERATORS
  ───────────────────
  NOT    :  ~A   !A   NOT A
  AND    :  A & B   A && B   A AND B
  OR     :  A | B   A || B   A OR B
  XOR    :  A XOR B
  NAND   :  A NAND B
  NOR    :  A NOR B
  XNOR   :  A XNOR B
  IMPLIES:  A -> B   A => B   A IMPLIES B
  IFF    :  A <-> B   A <=> B   A IFF B

  EXAMPLES
  ────────
  A AND B
  (A OR B) AND NOT C
  (P -> Q) IFF (NOT P OR Q)
  (A NAND B) XOR (C NOR D)
  NOT (A AND B) IFF (NOT A OR NOT B)   ← De Morgan's Law

  CONSTANTS:  0 / FALSE / F   and   1 / TRUE / T
"""


# ─── Core UI Functions ────────────────────────────────────────────────────────

def print_banner():
    print(colorize(BANNER, Colors.CYAN))


def run_expression(expression: str, show_steps: bool = False,
                   export: str = None, bool_style: str = 'TF',
                   show_analysis: bool = True, show_canonical: bool = True):
    """Process a single expression end-to-end."""
    try:
        variables, columns, rows = generate_truth_table(expression, show_steps=show_steps)
    except ValueError as e:
        print(colorize(f"\n  ✘ Error: {e}\n", Colors.RED))
        return False

    # Print table
    print(f"\n  Expression: {colorize(expression, Colors.CYAN)}")
    print(f"  Variables : {colorize(', '.join(variables), Colors.YELLOW)}\n")
    print_truth_table(columns, rows, style=bool_style)

    if show_analysis:
        analysis = analyze_expression(expression)
        print_analysis(analysis, expression)

    if show_canonical:
        info = get_cnf_dnf_hint(expression)
        if info['minterms'] or info['maxterms']:
            print_cnf_dnf(info)

    # Export
    if export:
        export = export.lower()
        if export == 'csv':
            path = export_csv(columns, rows)
            print(colorize(f"  ✔ Exported to {path}", Colors.GREEN))
        elif export == 'markdown' or export == 'md':
            path = export_markdown(columns, rows)
            print(colorize(f"  ✔ Exported to {path}", Colors.GREEN))
        elif export == 'latex' or export == 'tex':
            path = export_latex(columns, rows)
            print(colorize(f"  ✔ Exported to {path}", Colors.GREEN))
        elif export == 'html':
            path = export_html(columns, rows, expression)
            print(colorize(f"  ✔ Exported to {path}", Colors.GREEN))
        else:
            print(colorize(f"  ✘ Unknown export format: {export}", Colors.RED))

    return True


def run_comparison(expr1: str, expr2: str):
    """Compare two expressions for logical equivalence."""
    print(f"\n  Comparing:")
    print(f"    (1) {colorize(expr1, Colors.CYAN)}")
    print(f"    (2) {colorize(expr2, Colors.CYAN)}")

    try:
        equivalent = check_equivalence(expr1, expr2)
    except ValueError as e:
        print(colorize(f"\n  ✘ Error: {e}\n", Colors.RED))
        return

    if equivalent:
        print(colorize("\n  ✔ LOGICALLY EQUIVALENT  (identical truth values for all inputs)\n",
                       Colors.GREEN))
    else:
        print(colorize("\n  ✘ NOT EQUIVALENT  (differ on at least one input)\n", Colors.RED))

    # Show both tables for comparison
    print("  Table 1:")
    _, cols1, rows1 = generate_truth_table(expr1)
    print_truth_table(cols1, rows1)
    print("\n  Table 2:")
    _, cols2, rows2 = generate_truth_table(expr2)
    print_truth_table(cols2, rows2)


# ─── Demo Mode ────────────────────────────────────────────────────────────────

DEMOS = [
    ("Basic: A AND B",               "A AND B",                      False),
    ("Implication: A -> B",           "A -> B",                       False),
    ("De Morgan's Law",               "NOT (A AND B) IFF (NOT A OR NOT B)", False),
    ("3-variable: majority vote",     "(A AND B) OR (B AND C) OR (A AND C)", False),
    ("XOR (exclusive or)",            "A XOR B",                      False),
    ("Contrapositive equivalence",    "(P -> Q) IFF (NOT Q -> NOT P)", False),
    ("Complex with steps",            "(A OR B) AND (NOT A OR C)",    True),
]

def run_demos():
    for title, expr, steps in DEMOS:
        print(colorize(f"\n{'─'*60}", Colors.DIM))
        print(colorize(f"  DEMO: {title}", Colors.MAGENTA))
        print(colorize(f"{'─'*60}", Colors.DIM))
        run_expression(expr, show_steps=steps, show_canonical=False)
        input(colorize("  ↵ Press Enter for next demo...", Colors.DIM))


# ─── Interactive Menu ─────────────────────────────────────────────────────────

def interactive_menu():
    print_banner()
    print(HELP_TEXT)

    while True:
        print(colorize("  ╔══════════ MAIN MENU ══════════╗", Colors.BLUE))
        print(colorize("  ║  1. Generate Truth Table      ║", Colors.BLUE))
        print(colorize("  ║  2. Generate with Sub-steps   ║", Colors.BLUE))
        print(colorize("  ║  3. Compare Two Expressions   ║", Colors.BLUE))
        print(colorize("  ║  4. Export Table              ║", Colors.BLUE))
        print(colorize("  ║  5. Run Demos                 ║", Colors.BLUE))
        print(colorize("  ║  6. Help / Operators          ║", Colors.BLUE))
        print(colorize("  ║  0. Exit                      ║", Colors.BLUE))
        print(colorize("  ╚════════════════════════════════╝", Colors.BLUE))

        choice = input(colorize("\n  Choice: ", Colors.YELLOW)).strip()

        if choice == '0':
            print(colorize("\n  Goodbye!\n", Colors.CYAN))
            sys.exit(0)

        elif choice == '1':
            expr = input(colorize("  Expression: ", Colors.YELLOW)).strip()
            if expr:
                run_expression(expr)

        elif choice == '2':
            expr = input(colorize("  Expression: ", Colors.YELLOW)).strip()
            if expr:
                run_expression(expr, show_steps=True)

        elif choice == '3':
            e1 = input(colorize("  Expression 1: ", Colors.YELLOW)).strip()
            e2 = input(colorize("  Expression 2: ", Colors.YELLOW)).strip()
            if e1 and e2:
                run_comparison(e1, e2)

        elif choice == '4':
            expr = input(colorize("  Expression: ", Colors.YELLOW)).strip()
            fmt  = input(colorize("  Format (csv / markdown / latex / html): ", Colors.YELLOW)).strip()
            if expr and fmt:
                run_expression(expr, export=fmt, show_analysis=False, show_canonical=False)

        elif choice == '5':
            run_demos()

        elif choice == '6':
            print(HELP_TEXT)

        else:
            print(colorize("  ✘ Invalid choice. Try again.\n", Colors.RED))

        print()


# ─── CLI Argument Parser ──────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog='truth_table',
        description='Discrete Mathematics — Truth Table Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py "A AND B"
  python main.py "A -> B" --steps
  python main.py "NOT (A AND B)" --export html
  python main.py --compare "A AND B" "B AND A"
  python main.py --demo
        """
    )
    p.add_argument('expression', nargs='?', help='Logical expression to evaluate')
    p.add_argument('--steps',   action='store_true', help='Show intermediate sub-expression columns')
    p.add_argument('--export',  choices=['csv','markdown','md','latex','tex','html'],
                   help='Export format')
    p.add_argument('--style',   choices=['TF','10','word'], default='TF',
                   help='Boolean display style (default: TF)')
    p.add_argument('--compare', nargs=2, metavar=('EXPR1','EXPR2'),
                   help='Compare two expressions for equivalence')
    p.add_argument('--demo',    action='store_true', help='Run built-in demonstration examples')
    p.add_argument('--no-color', action='store_true', help='Disable ANSI color output')
    return p


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    parser = build_parser()
    args = parser.parse_args()

    # Disable color if requested
    if args.no_color:
        # Monkey-patch Colors.supported to return False
        Colors.supported = staticmethod(lambda: False)

    if args.demo:
        print_banner()
        run_demos()
        return

    if args.compare:
        print_banner()
        run_comparison(args.compare[0], args.compare[1])
        return

    if args.expression:
        print_banner()
        run_expression(args.expression,
                       show_steps=args.steps,
                       export=args.export,
                       bool_style=args.style)
        return

    # No arguments → interactive menu
    interactive_menu()


if __name__ == '__main__':
    main()
