"""Every bundled Python file parses, including templates no test imports."""
import ast

from conftest import SKILLS


def test_all_python_files_parse():
    files = sorted(SKILLS.rglob("*.py"))
    assert files
    broken = []
    for path in files:
        try:
            ast.parse(path.read_bytes(), filename=str(path))
        except SyntaxError as error:
            broken.append(f"{path.relative_to(SKILLS)}:{error.lineno}")
    assert not broken, broken
