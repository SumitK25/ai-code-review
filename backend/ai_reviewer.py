import ast
import re
import os
from dotenv import load_dotenv

load_dotenv()


class AIReviewer:

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.use_ai = False  # Set to True if you have OpenAI key

    def review(self, code, language="python"):
        return self._heuristic_review(code, language)

    def generate_tests(self, code, language="python"):
        return self._heuristic_generate_tests(code, language)

    def fix_code(self, code, language="python", issues=None):
        return self._heuristic_fix(code, language)

    def _heuristic_review(self, code, language):
        score = 100
        improvements = []
        best_practices = []
        security = []

        lines = code.split('\n')
        total = len(lines)

        if language == "python":
            try:
                tree = ast.parse(code)
            except SyntaxError:
                return {"score": 10, "summary": "Code has syntax errors.",
                        "improvements": ["Fix syntax errors"], "best_practices": [], "security": []}

            funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]

            if not funcs and total > 20:
                score -= 15
                improvements.append("Break code into functions for better organization.")

            no_docs = sum(1 for f in funcs if not (f.body and isinstance(f.body[0], ast.Expr)
                          and isinstance(f.body[0].value, ast.Constant)))
            if no_docs:
                score -= min(no_docs * 3, 15)
                improvements.append(f"{no_docs} function(s) missing docstrings.")

            no_hints = sum(1 for f in funcs if not f.returns)
            if no_hints:
                score -= min(no_hints * 2, 10)
                best_practices.append("Add type hints to functions.")

            if not any(isinstance(n, ast.Try) for n in ast.walk(tree)) and total > 30:
                score -= 5
                best_practices.append("Add error handling (try/except).")

            for i, line in enumerate(lines, 1):
                if 'eval(' in line:
                    security.append(f"Line {i}: eval() is a security risk.")
                    score -= 10
                if re.search(r'password\s*=\s*["\']', line, re.IGNORECASE):
                    security.append(f"Line {i}: Hardcoded password.")
                    score -= 15

        score = max(0, min(100, score))

        if score >= 90:
            summary = "Excellent code quality!"
        elif score >= 75:
            summary = "Good code, some improvements possible."
        elif score >= 50:
            summary = "Fair code. Several improvements needed."
        else:
            summary = "Code needs significant improvement."

        return {"score": score, "summary": summary, "improvements": improvements,
                "best_practices": best_practices, "security": security}

    def _heuristic_generate_tests(self, code, language):
        test_cases = []
        if language != "python":
            return {"test_cases": test_cases}

        try:
            tree = ast.parse(code)
        except SyntaxError:
            return {"test_cases": []}

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
                fname = node.name
                params = [a.arg for a in node.args.args if a.arg != 'self']
                n = len(params)

                if n == 0:
                    test_cases.append({"name": f"Test {fname} basic", "input": "()",
                                       "expected_output": "", "type": "return_value",
                                       "description": f"Call {fname}()"})
                elif n == 1:
                    for val, desc in [(1, "normal"), (0, "zero"), (-1, "negative")]:
                        test_cases.append({"name": f"Test {fname} {desc}", "input": str(val),
                                           "expected_output": "", "type": "return_value",
                                           "description": f"{fname}({val})"})
                else:
                    test_cases.append({"name": f"Test {fname} basic",
                                       "input": str(tuple([1]*n)), "expected_output": "",
                                       "type": "return_value", "description": f"Test with default values"})

        return {"test_cases": test_cases}

    def _heuristic_fix(self, code, language):
        if language == "python":
            # Basic formatting fixes
            lines = code.split('\n')
            fixed = []
            for line in lines:
                line = line.rstrip()
                fixed.append(line)
            return '\n'.join(fixed)
        return code