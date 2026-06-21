"""
Truth Table Generator - Core Logic Module
Discrete Mathematics Project
==========================================
Supports: AND, OR, NOT, XOR, NAND, NOR, XNOR, IMPLIES (->), BICONDITIONAL (<->)
"""

import re
import itertools
from typing import List, Dict, Tuple


# ─── Tokenizer & Parser ──────────────────────────────────────────────────────

OPERATORS = {
    'NOT': ('~', '!', 'NOT'),
    'AND': ('&', '&&', 'AND', '^'),
    'OR':  ('|', '||', 'OR'),
    'XOR': ('XOR', 'xor', '+'),
    'NAND':('NAND', 'nand'),
    'NOR': ('NOR', 'nor'),
    'XNOR':('XNOR', 'xnor'),
    'IMPLIES': ('->', '=>', 'IMPLIES'),
    'IFF':  ('<->', '<=>', 'IFF', 'BICONDITIONAL'),
}

# Operator precedence (higher = tighter binding)
PRECEDENCE = {
    'NOT':    6,
    'AND':    5,
    'NAND':   4,
    'XOR':    3,
    'XNOR':   3,
    'OR':     2,
    'NOR':    2,
    'IMPLIES':1,
    'IFF':    0,
}


def normalize_expression(expr: str) -> str:
    """Replace all operator aliases with canonical tokens."""
    # Step 1: symbol replacements (non-word chars) — safe to do first
    symbol_replacements = [
        ('<->', ' IFF '),
        ('<=>', ' IFF '),
        ('->', ' IMPLIES '),
        ('=>',  ' IMPLIES '),
        ('&&',  ' AND '),
        ('||',  ' OR '),
        ('!',   ' NOT '),
        ('~',   ' NOT '),
        ('&',   ' AND '),
        ('|',   ' OR '),
    ]
    for old, new in symbol_replacements:
        expr = expr.replace(old, new)

    # Step 2: word-based replacements using regex word boundaries
    # Order matters: longer tokens before shorter ones (NAND before AND, NOR before OR, etc.)
    word_replacements = [
        ('BICONDITIONAL', 'IFF'),
        ('IMPLIES',  'IMPLIES'),
        ('XNOR',     'XNOR'),
        ('NAND',     'NAND'),
        ('XOR',      'XOR'),
        ('NOR',      'NOR'),
        ('NOT',      'NOT'),
        ('AND',      'AND'),
        ('OR',       'OR'),
        ('IFF',      'IFF'),
        ('xnor',     'XNOR'),
        ('nand',     'NAND'),
        ('xor',      'XOR'),
        ('nor',      'NOR'),
        ('not',      'NOT'),
        ('and',      'AND'),
        ('or',       'OR'),
        ('iff',      'IFF'),
    ]
    for old, new in word_replacements:
        expr = re.sub(rf'\b{old}\b', f' {new} ', expr)

    return expr


def tokenize(expr: str) -> List[str]:
    """Convert expression string to list of tokens."""
    expr = normalize_expression(expr)
    # Split on spaces/parens but keep parens as tokens
    tokens = re.findall(r'[A-Za-z_][A-Za-z_0-9]*|[()01]', expr)
    return tokens


def extract_variables(tokens: List[str]) -> List[str]:
    """Return sorted unique variable names (single uppercase letters or identifiers)."""
    keywords = set(PRECEDENCE.keys()) | {'0', '1', 'T', 'F', 'TRUE', 'FALSE'}
    vars_ = []
    seen = set()
    for tok in tokens:
        if tok not in keywords and re.match(r'^[A-Za-z_][A-Za-z_0-9]*$', tok):
            if tok not in seen:
                seen.add(tok)
                vars_.append(tok)
    return sorted(vars_)


# ─── Shunting-Yard → RPN ─────────────────────────────────────────────────────

def to_rpn(tokens: List[str]) -> List[str]:
    """Convert infix token list to Reverse Polish Notation (Shunting-Yard)."""
    output = []
    op_stack = []

    for tok in tokens:
        if tok in PRECEDENCE:
            while (op_stack and op_stack[-1] != '(' and
                   op_stack[-1] in PRECEDENCE and
                   PRECEDENCE[op_stack[-1]] >= PRECEDENCE[tok] and
                   tok != 'NOT'):          # NOT is right-associative
                output.append(op_stack.pop())
            op_stack.append(tok)
        elif tok == '(':
            op_stack.append(tok)
        elif tok == ')':
            while op_stack and op_stack[-1] != '(':
                output.append(op_stack.pop())
            if not op_stack:
                raise ValueError("Mismatched parentheses: extra ')'")
            op_stack.pop()  # discard '('
        else:
            # Operand (variable or constant)
            output.append(tok)

    while op_stack:
        top = op_stack.pop()
        if top == '(':
            raise ValueError("Mismatched parentheses: unclosed '('")
        output.append(top)

    return output


# ─── RPN Evaluator ───────────────────────────────────────────────────────────

def evaluate_rpn(rpn: List[str], assignment: Dict[str, bool]) -> bool:
    """Evaluate an RPN expression given variable truth values."""
    stack = []

    for tok in rpn:
        if tok == 'NOT':
            a = stack.pop()
            stack.append(not a)
        elif tok == 'AND':
            b, a = stack.pop(), stack.pop()
            stack.append(a and b)
        elif tok == 'OR':
            b, a = stack.pop(), stack.pop()
            stack.append(a or b)
        elif tok == 'XOR':
            b, a = stack.pop(), stack.pop()
            stack.append(a ^ b)
        elif tok == 'NAND':
            b, a = stack.pop(), stack.pop()
            stack.append(not (a and b))
        elif tok == 'NOR':
            b, a = stack.pop(), stack.pop()
            stack.append(not (a or b))
        elif tok == 'XNOR':
            b, a = stack.pop(), stack.pop()
            stack.append(not (a ^ b))
        elif tok == 'IMPLIES':
            b, a = stack.pop(), stack.pop()
            stack.append((not a) or b)
        elif tok == 'IFF':
            b, a = stack.pop(), stack.pop()
            stack.append(a == b)
        elif tok in ('1', 'T', 'TRUE'):
            stack.append(True)
        elif tok in ('0', 'F', 'FALSE'):
            stack.append(False)
        else:
            if tok not in assignment:
                raise ValueError(f"Unknown variable: '{tok}'")
            stack.append(assignment[tok])

    if len(stack) != 1:
        raise ValueError("Invalid expression: leftover values on stack")
    return stack[0]


# ─── Sub-expression Breakdown ─────────────────────────────────────────────────

def get_subexpressions(tokens: List[str]) -> List[str]:
    """
    Generate meaningful intermediate sub-expressions for step-by-step columns.
    Returns a list of sub-expression strings in evaluation order.
    """
    # We'll use a recursive approach to find all parenthesized groups
    # and binary operations, then deduplicate preserving order
    subs = []
    keywords = set(PRECEDENCE.keys())

    def reconstruct(toks):
        return ' '.join(toks)

    # Walk through and identify binary operations
    # Simple heuristic: find groups enclosed in parens
    depth = 0
    group_start = None
    for i, tok in enumerate(tokens):
        if tok == '(':
            if depth == 0:
                group_start = i
            depth += 1
        elif tok == ')':
            depth -= 1
            if depth == 0 and group_start is not None:
                inner = tokens[group_start+1:i]
                sub = reconstruct(inner)
                if sub not in subs and any(t in keywords for t in inner):
                    subs.append(sub)

    return subs


# ─── Main Table Generator ─────────────────────────────────────────────────────

def generate_truth_table(expression: str, show_steps: bool = False
                          ) -> Tuple[List[str], List[str], List[List]]:
    """
    Generate a truth table for the given logical expression.

    Returns:
        variables  : list of variable names
        columns    : list of column headers (variables + [sub-exprs if steps] + expression)
        rows       : list of rows; each row is a list of bool values
    """
    tokens = tokenize(expression)
    variables = extract_variables(tokens)

    if not variables:
        raise ValueError("No variables found in expression. Use letters like A, B, P, Q.")

    rpn = to_rpn(tokens)

    # Determine extra columns
    extra_cols = []
    extra_rpns = []
    if show_steps:
        subs = get_subexpressions(tokens)
        for sub in subs:
            sub_tokens = tokenize(sub)
            try:
                sub_rpn = to_rpn(sub_tokens)
                extra_cols.append(sub)
                extra_rpns.append(sub_rpn)
            except Exception:
                pass

    columns = variables + extra_cols + [expression]
    rows = []

    for combo in itertools.product([False, True], repeat=len(variables)):
        assignment = dict(zip(variables, combo))
        row = list(combo)

        for sub_rpn in extra_rpns:
            row.append(evaluate_rpn(sub_rpn, assignment))

        result = evaluate_rpn(rpn, assignment)
        row.append(result)
        rows.append(row)

    return variables, columns, rows


# ─── Logical Properties Analyzer ─────────────────────────────────────────────

def analyze_expression(expression: str) -> Dict:
    """
    Analyze logical properties of an expression.

    Returns dict with:
        tautology     : True if always True
        contradiction : True if always False
        contingency   : True if neither
        satisfiable   : True if at least one True
    """
    _, columns, rows = generate_truth_table(expression)
    results = [row[-1] for row in rows]

    tautology     = all(results)
    contradiction = not any(results)
    contingency   = not tautology and not contradiction
    satisfiable   = any(results)

    return {
        'tautology':     tautology,
        'contradiction': contradiction,
        'contingency':   contingency,
        'satisfiable':   satisfiable,
        'true_count':    results.count(True),
        'false_count':   results.count(False),
        'total_rows':    len(results),
    }


def check_equivalence(expr1: str, expr2: str) -> bool:
    """Check if two expressions are logically equivalent."""
    tokens1 = tokenize(expr1)
    tokens2 = tokenize(expr2)
    vars1 = extract_variables(tokens1)
    vars2 = extract_variables(tokens2)
    all_vars = sorted(set(vars1) | set(vars2))

    rpn1 = to_rpn(tokens1)
    rpn2 = to_rpn(tokens2)

    for combo in itertools.product([False, True], repeat=len(all_vars)):
        assignment = dict(zip(all_vars, combo))
        if evaluate_rpn(rpn1, assignment) != evaluate_rpn(rpn2, assignment):
            return False
    return True


def get_cnf_dnf_hint(expression: str) -> Dict:
    """
    Return the minterms (DNF) and maxterms (CNF) indices.
    """
    _, columns, rows = generate_truth_table(expression)
    variables = columns[:-1]  # strip last (expression)
    # filter to just var cols
    var_count = len(extract_variables(tokenize(expression)))
    var_names = columns[:var_count]

    minterms = []
    maxterms = []
    for i, row in enumerate(rows):
        if row[-1]:
            minterms.append(i)
        else:
            maxterms.append(i)

    return {
        'variables': var_names,
        'minterms':  minterms,
        'maxterms':  maxterms,
    }
