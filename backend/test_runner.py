import subprocess
import sys
import json
import tempfile
import os
import time
import ast
import re


class TestRunner:

    def run(self, code, test_cases, language="python", function_name=""):
        results = {
            "test_results": [],
            "summary": {"total": len(test_cases), "passed": 0, "failed": 0, "errors": 0},
            "execution_time": 0
        }

        start = time.time()

        if language == "python":
            results["test_results"] = self._run_python_tests(code, test_cases, function_name)
        else:
            results["test_results"] = [{"test_name": "Unsupported", "status": "error",
                                         "message": f"Language '{language}' not yet supported."}]

        results["execution_time"] = round(time.time() - start, 3)

        for r in results["test_results"]:
            if r["status"] == "passed":
                results["summary"]["passed"] += 1
            elif r["status"] == "failed":
                results["summary"]["failed"] += 1
            else:
                results["summary"]["errors"] += 1

        return results

    def _run_python_tests(self, code, test_cases, function_name):
        results = []
        if not function_name:
            function_name = self._detect_function(code)

        for i, tc in enumerate(test_cases):
            name = tc.get("name", f"Test Case {i+1}")
            inp = tc.get("input", "")
            expected = tc.get("expected_output", "")
            ttype = tc.get("type", "return_value")

            if ttype == "stdout":
                results.append(self._run_stdout_test(code, inp, expected, name))
            else:
                results.append(self._run_return_test(code, function_name, inp, expected, name))

        return results

    def _run_return_test(self, code, func, inp, expected, name):
        result = {"test_name": name, "input": inp, "expected": expected,
                  "actual": None, "status": "error", "message": "", "execution_time": 0}

        script = f'''
import json, sys, time

{code}

try:
    start = time.time()
    args = {inp}
    if isinstance(args, tuple):
        res = {func}(*args)
    elif isinstance(args, list):
        res = {func}(*args)
    else:
        res = {func}(args)
    elapsed = time.time() - start
    print("__RESULT__" + json.dumps({{"value": repr(res), "raw": str(res), "time": elapsed}}, default=str))
except Exception as e:
    print("__RESULT__" + json.dumps({{"error": f"{{type(e).__name__}}: {{e}}"}}, default=str))
'''
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(script)
                path = f.name

            proc = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=10)
            os.unlink(path)

            if "__RESULT__" in proc.stdout:
                data = json.loads(proc.stdout.split("__RESULT__")[1].strip())
                if "error" in data:
                    result["status"] = "error"
                    result["message"] = data["error"]
                else:
                    result["actual"] = data["raw"]
                    result["execution_time"] = round(data["time"] * 1000, 2)
                    if data["raw"].strip() == str(expected).strip():
                        result["status"] = "passed"
                        result["message"] = "✓ Test passed!"
                    else:
                        result["status"] = "failed"
                        result["message"] = f"Expected {expected}, got {data['raw']}"
            else:
                result["message"] = proc.stderr.strip() or "No output"

        except subprocess.TimeoutExpired:
            result["message"] = "Timeout (10s limit)"
        except Exception as e:
            result["message"] = str(e)
        return result

    def _run_stdout_test(self, code, inp, expected, name):
        result = {"test_name": name, "input": inp, "expected": expected,
                  "actual": None, "status": "error", "message": "", "execution_time": 0}

        script = code
        if inp:
            script = f"import sys\nfrom io import StringIO\nsys.stdin = StringIO({repr(str(inp))})\n{code}"

        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(script)
                path = f.name

            start = time.time()
            proc = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=10)
            elapsed = time.time() - start
            os.unlink(path)

            actual = proc.stdout.strip()
            result["actual"] = actual
            result["execution_time"] = round(elapsed * 1000, 2)

            if actual == str(expected).strip():
                result["status"] = "passed"
                result["message"] = "✓ Test passed!"
            else:
                result["status"] = "failed"
                result["message"] = f"Expected '{expected}', got '{actual}'"
        except subprocess.TimeoutExpired:
            result["message"] = "Timeout (10s limit)"
        except Exception as e:
            result["message"] = str(e)
        return result

    def _detect_function(self, code):
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
                    return node.name
        except SyntaxError:
            pass
        match = re.search(r'def\s+(\w+)\s*\(', code)
        return match.group(1) if match else "main"