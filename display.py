"""
Display Module — Truth Table Generator
Discrete Mathematics Project
=====================================
Handles: terminal table formatting, colored output, export to CSV / LaTeX / Markdown
"""

import csv
import io
import os
import sys
from typing import List, Dict


# ─── ANSI Color Codes ─────────────────────────────────────────────────────────

class Colors:
    RESET   = '\033[0m'
    BOLD    = '\033[1m'
    RED     = '\033[91m'
    GREEN   = '\033[92m'
    YELLOW  = '\033[93m'
    BLUE    = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN    = '\033[96m'
    WHITE   = '\033[97m'
    DIM     = '\033[2m'

    @staticmethod
    def supported() -> bool:
        """Check if the terminal supports ANSI colors."""
        return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()


def colorize(text: str, color: str, use_color: bool = True) -> str:
    if use_color and Colors.supported():
        return f"{color}{text}{Colors.RESET}"
    return text


# ─── Bool Formatting ──────────────────────────────────────────────────────────

def fmt_bool(value: bool, style: str = 'TF', use_color: bool = True) -> str:
    """
    Format a boolean value.
    Styles: 'TF' → T/F | '10' → 1/0 | 'word' → True/False
    """
    styles = {
        'TF':   ('T', 'F'),
        '10':   ('1', '0'),
        'word': ('True', 'False'),
    }
    t_str, f_str = styles.get(style, ('T', 'F'))
    if value:
        return colorize(t_str, Colors.GREEN, use_color)
    else:
        return colorize(f_str, Colors.RED, use_color)


# ─── Terminal Table ───────────────────────────────────────────────────────────

def print_truth_table(columns: List[str], rows: List[List],
                      style: str = 'TF', use_color: bool = True,
                      highlight_result: bool = True) -> None:
    """Print a formatted truth table to stdout."""

    # Compute column widths
    col_widths = [max(len(col), 5) for col in columns]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(fmt_bool(val, style, False)))

    # ── Header ──
    separator = '┼'.join('─' * (w + 2) for w in col_widths)
    separator = f"├{'┼'.join('─' * (w + 2) for w in col_widths)}┤"
    top_bar   = f"┌{'┬'.join('─' * (w + 2) for w in col_widths)}┐"
    bot_bar   = f"└{'┴'.join('─' * (w + 2) for w in col_widths)}┘"

    print(top_bar)

    header_cells = []
    for i, col in enumerate(columns):
        label = colorize(col.center(col_widths[i]), Colors.BOLD + Colors.CYAN, use_color)
        header_cells.append(f" {label} ")
    print('│' + '│'.join(header_cells) + '│')

    print(separator)

    # ── Rows ──
    for row in rows:
        cells = []
        for i, val in enumerate(row):
            fval = fmt_bool(val, style, use_color)
            # Plain length for padding
            plain_len = len(fmt_bool(val, style, False))
            padding = col_widths[i] - plain_len
            left_pad  = padding // 2
            right_pad = padding - left_pad
            cells.append(' ' + ' ' * left_pad + fval + ' ' * right_pad + ' ')

        # Highlight last column (result) row if True
        row_str = '│' + '│'.join(cells) + '│'
        if highlight_result and row[-1] and use_color and Colors.supported():
            print(colorize('▶ ', Colors.YELLOW, use_color) + row_str[2:])
        else:
            print(row_str)

    print(bot_bar)


def print_analysis(analysis: Dict, expression: str, use_color: bool = True) -> None:
    """Print expression analysis results."""
    print()
    title = colorize("  Logical Analysis  ", Colors.BOLD + Colors.MAGENTA, use_color)
    print(f"  {'─' * 30}")
    print(f"  Expression : {colorize(expression, Colors.CYAN, use_color)}")
    print(f"  Total rows : {analysis['total_rows']}")
    print(f"  True  rows : {colorize(str(analysis['true_count']),  Colors.GREEN, use_color)}")
    print(f"  False rows : {colorize(str(analysis['false_count']), Colors.RED,   use_color)}")
    print(f"  {'─' * 30}")

    props = []
    if analysis['tautology']:
        props.append(colorize('✔ TAUTOLOGY     (always True)',  Colors.GREEN,   use_color))
    if analysis['contradiction']:
        props.append(colorize('✘ CONTRADICTION (always False)', Colors.RED,     use_color))
    if analysis['contingency']:
        props.append(colorize('◈ CONTINGENCY   (mixed)',        Colors.YELLOW,  use_color))
    if analysis['satisfiable']:
        props.append(colorize('✔ SATISFIABLE   (∃ True row)',   Colors.GREEN,   use_color))
    else:
        props.append(colorize('✘ UNSATISFIABLE',                Colors.RED,     use_color))

    for p in props:
        print(f"  {p}")
    print(f"  {'─' * 30}")
    print()


def print_cnf_dnf(info: Dict, use_color: bool = True) -> None:
    """Print minterm / maxterm summary."""
    vars_ = ', '.join(info['variables'])
    print(f"\n  Variables : {vars_}")
    print(f"  Minterms  (DNF / Sum of Products) : Σm({', '.join(map(str, info['minterms']))})")
    print(f"  Maxterms  (CNF / Product of Sums) : ΠM({', '.join(map(str, info['maxterms']))})\n")


# ─── Exporters ────────────────────────────────────────────────────────────────

def export_csv(columns: List[str], rows: List[List], filepath: str = 'truth_table.csv') -> str:
    """Export truth table to CSV. Returns file path."""
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([int(v) for v in row])
    return filepath


def export_markdown(columns: List[str], rows: List[List], filepath: str = 'truth_table.md') -> str:
    """Export truth table to Markdown. Returns file path."""
    lines = []
    header = '| ' + ' | '.join(columns) + ' |'
    sep    = '|' + '|'.join([':---:'] * len(columns)) + '|'
    lines.append(header)
    lines.append(sep)
    for row in rows:
        vals = ['T' if v else 'F' for v in row]
        lines.append('| ' + ' | '.join(vals) + ' |')

    content = '\n'.join(lines)
    with open(filepath, 'w') as f:
        f.write(f"# Truth Table\n\n{content}\n")
    return filepath


def export_latex(columns: List[str], rows: List[List], filepath: str = 'truth_table.tex') -> str:
    """Export truth table to LaTeX tabular format. Returns file path."""
    col_fmt = '|' + 'c|' * len(columns)
    lines = [
        r'\begin{table}[h]',
        r'\centering',
        r'\begin{tabular}{' + col_fmt + '}',
        r'\hline',
        ' & '.join([f'\\textbf{{{c}}}' for c in columns]) + r' \\',
        r'\hline',
    ]
    for row in rows:
        vals = ['1' if v else '0' for v in row]
        lines.append(' & '.join(vals) + r' \\')
        lines.append(r'\hline')

    lines += [
        r'\end{tabular}',
        r'\caption{Truth Table}',
        r'\end{table}',
    ]

    content = '\n'.join(lines)
    with open(filepath, 'w') as f:
        f.write(content)
    return filepath


def export_html(columns: List[str], rows: List[List], expression: str,
                filepath: str = 'truth_table.html') -> str:
    """Export a styled HTML truth table. Returns file path."""
    header_html = ''.join(f'<th>{c}</th>' for c in columns)
    rows_html = ''
    for row in rows:
        result = row[-1]
        row_class = 'true-row' if result else 'false-row'
        cells = ''.join(
            f'<td class="{"true-val" if v else "false-val"}">{"T" if v else "F"}</td>'
            for v in row
        )
        rows_html += f'<tr class="{row_class}">{cells}</tr>\n'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Truth Table: {expression}</title>
<style>
  body {{ font-family: 'Segoe UI', sans-serif; background: #0f1117; color: #e2e8f0; padding: 2rem; }}
  h1 {{ color: #7dd3fc; font-size: 1.4rem; margin-bottom: 0.5rem; }}
  p.expr {{ color: #94a3b8; font-size: 0.95rem; margin-bottom: 1.5rem; }}
  table {{ border-collapse: collapse; width: 100%; max-width: 800px; }}
  th {{ background: #1e2a3a; color: #7dd3fc; padding: 10px 16px; border: 1px solid #334155; }}
  td {{ text-align: center; padding: 8px 16px; border: 1px solid #1e293b; font-weight: 600; }}
  .true-val  {{ color: #4ade80; }}
  .false-val {{ color: #f87171; }}
  .true-row  {{ background: #0d2218; }}
  .false-row {{ background: #1a0f0f; }}
  tr:hover {{ background: #1e293b !important; }}
</style>
</head>
<body>
<h1>Truth Table Generator</h1>
<p class="expr">Expression: <strong style="color:#f9a8d4">{expression}</strong></p>
<table>
  <thead><tr>{header_html}</tr></thead>
  <tbody>{rows_html}</tbody>
</table>
</body>
</html>"""

    with open(filepath, 'w') as f:
        f.write(html)
    return filepath
