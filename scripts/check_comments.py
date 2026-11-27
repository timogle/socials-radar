from pathlib import Path
from tokenize import COMMENT, tokenize


root = Path(__file__).resolve().parents[1]
violations = []
for directory in ("adapters", "tests", "scripts"):
    for path in sorted((root / directory).rglob("*.py")):
        with path.open("rb") as source:
            for token in tokenize(source.readline):
                if token.type == COMMENT:
                    violations.append(
                        f"{path.relative_to(root)}:{token.start[0]}: remove the comment"
                    )

for violation in violations:
    print(violation)
raise SystemExit(bool(violations))
