[README.md](https://github.com/user-attachments/files/29174890/README.md)
# Truth Table Generator
**Discrete Mathematics — Group Project**

A full-featured Python tool that generates truth tables for any propositional logic expression. Supports all standard logical operators, exports to multiple formats, and includes logical analysis.

---

## Features

| Feature | Description |
|---|---|
| All operators | AND, OR, NOT, XOR, NAND, NOR, XNOR, IMPLIES, IFF |
| Sub-step columns | Break down complex expressions step by step |
| Logical analysis | Tautology / Contradiction / Contingency detection |
| Equivalence check | Compare two expressions for logical equivalence |
| CNF / DNF hints | Minterm and maxterm indices |
| Export formats | CSV, Markdown, LaTeX, HTML |
| Interactive menu | Friendly CLI interface |
| Color output | ANSI-colored terminal display |

---

## Project Structure

```
truth_table_project/
├── truth_table.py   # Core logic: parser, evaluator, analyzer
├── display.py       # Formatting: terminal tables + exporters
├── main.py          # CLI interface + interactive menu
├── tests.py         # Unit tests (~50 test cases)
└── README.md        # This file
```

### Module Responsibilities (Group Task Division)

| Module | Responsibility | Who |
|---|---|---|
| `truth_table.py` | Tokenizer, Shunting-Yard, RPN Evaluator, Analyzer | Members 1 & 2 |
| `display.py` | Terminal formatting, color, export (CSV/MD/LaTeX/HTML) | Member 3 |
| `main.py` + `tests.py` | CLI, interactive menu, test suite | Member 4 |

---

## How to Run

### Interactive Mode (recommended)
```bash
python main.py
```

### Direct expression
```bash
python main.py "A AND B"
python main.py "(P OR Q) AND NOT R" --steps
python main.py "A -> B" --style 10
```

### Compare two expressions
```bash
python main.py --compare "NOT (A AND B)" "NOT A OR NOT B"
```

### Export
```bash
python main.py "A AND B OR C" --export html
python main.py "A XOR B" --export csv
python main.py "A -> B" --export latex
```

### Run demos
```bash
python main.py --demo
```

### Run tests
```bash
python tests.py
```

---

## Supported Operators

| Operator | Symbols | Example |
|---|---|---|
| NOT | `~`, `!`, `NOT` | `NOT A`, `~A` |
| AND | `&`, `&&`, `AND` | `A AND B` |
| OR | `\|`, `\|\|`, `OR` | `A OR B` |
| XOR | `XOR` | `A XOR B` |
| NAND | `NAND` | `A NAND B` |
| NOR | `NOR` | `A NOR B` |
| XNOR | `XNOR` | `A XNOR B` |
| IMPLIES | `->`, `=>`, `IMPLIES` | `A -> B` |
| IFF (biconditional) | `<->`, `<=>`, `IFF` | `A <-> B` |

**Constants:** `0`, `F`, `FALSE` and `1`, `T`, `TRUE`

**Precedence** (high to low): `NOT > AND > NAND > XOR/XNOR > OR/NOR > IMPLIES > IFF`

---

## Example Output

```
Expression: NOT (A AND B) IFF (NOT A OR NOT B)
Variables : A, B

┌───────┬───────┬───────────────────────────────────────────┐
│   A   │   B   │  NOT (A AND B) IFF (NOT A OR NOT B)       │
├───────┼───────┼───────────────────────────────────────────┤
│   F   │   F   │  T                                         │
│   F   │   T   │  T                                         │
│   T   │   F   │  T                                         │
│   T   │   T   │  T                                         │
└───────┴───────┴───────────────────────────────────────────┘

  ✔ TAUTOLOGY     (always True)
  ✔ SATISFIABLE   (∃ True row)
```

---

## Technical Design

### Parsing Pipeline

```
Input string
    │
    ▼
Tokenizer         ← normalize aliases (&&→AND, ~→NOT, <->→IFF …)
    │
    ▼
Variable Extractor ← identify variable names vs keywords
    │
    ▼
Shunting-Yard      ← infix → Reverse Polish Notation (RPN)
    │
    ▼
RPN Evaluator      ← stack-based evaluation per row
    │
    ▼
Truth Table        ← 2ⁿ rows for n variables
```

### Algorithms Used
- **Shunting-Yard Algorithm** (Dijkstra) for infix→RPN conversion
- **Operator Precedence Parsing** for correct evaluation order
- **Itertools product** for combinatorial row generation

---

## Logical Laws Verified by Tests

- De Morgan's Laws: `¬(A∧B) ≡ ¬A∨¬B` and `¬(A∨B) ≡ ¬A∧¬B`
- Implication equivalence: `A→B ≡ ¬A∨B`
- Biconditional: `A↔B ≡ (A→B)∧(B→A)`
- Tautologies: `A∨¬A` (law of excluded middle)
- Contradictions: `A∧¬A`
- Contrapositive: `(P→Q) ≡ (¬Q→¬P)`
