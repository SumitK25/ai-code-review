import ast
import re


class CodeAnalyzer:

    def analyze(self, code, language=None):
        # Auto-detect language if not provided
        if not language or language == "auto":
            language = self.detect_language(code)

        issues = []
        if language == "python":
            issues = self._analyze_python(code)
        elif language == "javascript":
            issues = self._analyze_javascript(code)
        elif language == "java":
            issues = self._analyze_java(code)

        return {
            "issues": issues,
            "total_issues": len(issues),
            "severity_counts": self._count_severities(issues),
            "detected_language": language
        }

    def detect_language(self, code):
        """Auto-detect programming language from code."""
        code_lower = code.lower()

        # Java indicators
        java_score = 0
        if re.search(r'public\s+class\s+\w+', code): java_score += 5
        if re.search(r'public\s+static\s+void\s+main', code): java_score += 5
        if re.search(r'System\.out\.print', code): java_score += 4
        if re.search(r'import\s+java\.', code): java_score += 4
        if re.search(r'(int|String|boolean|void|double|float|long)\s+\w+\s*[=\(]', code): java_score += 3
        if re.search(r'@Override|@SuppressWarnings', code): java_score += 3
        if re.search(r'throws\s+\w+Exception', code): java_score += 3
        if re.search(r'new\s+\w+\(', code): java_score += 2

        # JavaScript indicators
        js_score = 0
        if re.search(r'function\s+\w+\s*\(', code): js_score += 4
        if re.search(r'const\s+|let\s+|var\s+', code): js_score += 4
        if re.search(r'console\.log', code): js_score += 4
        if re.search(r'=>', code): js_score += 3
        if re.search(r'document\.|window\.|addEventListener', code): js_score += 4
        if re.search(r'require\(|module\.exports|export\s+default', code): js_score += 3
        if re.search(r'===|!==', code): js_score += 2
        if re.search(r'async\s+function|await\s+', code): js_score += 2

        # Python indicators
        py_score = 0
        if re.search(r'def\s+\w+\s*\(', code): py_score += 4
        if re.search(r'import\s+\w+|from\s+\w+\s+import', code): py_score += 3
        if re.search(r'print\s*\(', code): py_score += 3
        if re.search(r'if\s+__name__\s*==\s*["\']__main__["\']', code): py_score += 5
        if re.search(r'elif\s+', code): py_score += 4
        if re.search(r':\s*$', code, re.MULTILINE): py_score += 2
        if re.search(r'self\.', code): py_score += 3
        if re.search(r'#.*$', code, re.MULTILINE): py_score += 1

        scores = {"python": py_score, "javascript": js_score, "java": java_score}
        detected = max(scores, key=scores.get)

        # Default to python if no clear winner
        if max(scores.values()) == 0:
            return "python"

        return detected

    def get_complexity(self, code, language=None):
        """Get detailed complexity analysis."""
        if not language or language == "auto":
            language = self.detect_language(code)

        functions = []

        if language == "python":
            functions = self._get_python_complexity(code)
        elif language == "javascript":
            functions = self._get_js_complexity(code)
        elif language == "java":
            functions = self._get_java_complexity(code)

        # Overall complexity
        if functions:
            avg = sum(f["complexity"] for f in functions) / len(functions)
            max_complexity = max(f["complexity"] for f in functions)
        else:
            avg = 1
            max_complexity = 1

        return {
            "functions": functions,
            "average_complexity": round(avg, 1),
            "max_complexity": max_complexity,
            "overall_rating": self._complexity_rating(max_complexity),
            "language": language
        }

    def _get_python_complexity(self, code):
        """Calculate cyclomatic complexity for Python functions."""
        functions = []
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    complexity = 1
                    for child in ast.walk(node):
                        if isinstance(child, (ast.If, ast.While, ast.For,
                                              ast.ExceptHandler, ast.With,
                                              ast.Assert)):
                            complexity += 1
                        elif isinstance(child, ast.BoolOp):
                            complexity += len(child.values) - 1
                        elif isinstance(child, (ast.comprehension,)):
                            complexity += 1

                    # Count lines in function
                    func_lines = node.end_lineno - node.lineno + 1 if hasattr(node, 'end_lineno') else 0

                    functions.append({
                        "name": node.name,
                        "line": node.lineno,
                        "complexity": complexity,
                        "rating": self._complexity_rating(complexity),
                        "lines": func_lines,
                        "params": len(node.args.args)
                    })
        except SyntaxError:
            pass
        return functions

    def _get_js_complexity(self, code):
        """Calculate complexity for JavaScript functions."""
        functions = []
        lines = code.split('\n')

        # Find function declarations
        func_patterns = [
            r'function\s+(\w+)\s*\(',
            r'(\w+)\s*=\s*function\s*\(',
            r'(\w+)\s*=\s*\(.*\)\s*=>',
            r'(\w+)\s*:\s*function\s*\(',
            r'async\s+function\s+(\w+)\s*\(',
        ]

        for i, line in enumerate(lines, 1):
            for pattern in func_patterns:
                match = re.search(pattern, line)
                if match:
                    func_name = match.group(1)
                    # Count complexity in surrounding block
                    complexity = self._count_js_complexity(lines, i - 1)
                    functions.append({
                        "name": func_name,
                        "line": i,
                        "complexity": complexity,
                        "rating": self._complexity_rating(complexity),
                        "lines": 0,
                        "params": 0
                    })
                    break

        return functions

    def _count_js_complexity(self, lines, start_idx):
        """Count JS cyclomatic complexity."""
        complexity = 1
        brace_count = 0
        started = False

        keywords = ['if', 'else if', 'while', 'for', 'case', 'catch',
                    '&&', '||', '?', 'switch']

        for i in range(start_idx, min(start_idx + 100, len(lines))):
            line = lines[i]
            if '{' in line:
                brace_count += line.count('{')
                started = True
            if '}' in line:
                brace_count -= line.count('}')
                if started and brace_count <= 0:
                    break

            for kw in keywords:
                if kw in line:
                    complexity += line.count(kw)

        return min(complexity, 20)

    def _get_java_complexity(self, code):
        """Calculate complexity for Java methods."""
        functions = []
        lines = code.split('\n')

        method_pattern = r'(public|private|protected|static|\s)+[\w<>$$$$]+\s+(\w+)\s*\([^)]*\)\s*(?:throws\s+\w+\s*)?\{'

        for i, line in enumerate(lines, 1):
            match = re.search(method_pattern, line)
            if match:
                func_name = match.group(2)
                if func_name not in ['if', 'while', 'for', 'switch']:
                    complexity = self._count_java_complexity(lines, i - 1)
                    functions.append({
                        "name": func_name,
                        "line": i,
                        "complexity": complexity,
                        "rating": self._complexity_rating(complexity),
                        "lines": 0,
                        "params": 0
                    })

        return functions

    def _count_java_complexity(self, lines, start_idx):
        """Count Java cyclomatic complexity."""
        complexity = 1
        brace_count = 0
        started = False

        keywords = ['if', 'else if', 'while', 'for', 'case', 'catch',
                    '&&', '||', '?', 'switch', 'do']

        for i in range(start_idx, min(start_idx + 150, len(lines))):
            line = lines[i]
            if '{' in line:
                brace_count += line.count('{')
                started = True
            if '}' in line:
                brace_count -= line.count('}')
                if started and brace_count <= 0:
                    break
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', line):
                    complexity += 1

        return min(complexity, 25)

    def _complexity_rating(self, complexity):
        """Rate complexity level."""
        if complexity <= 4:
            return {"level": "Low", "color": "green", "description": "Simple and easy to test"}
        elif complexity <= 7:
            return {"level": "Medium", "color": "yellow", "description": "Moderate complexity"}
        elif complexity <= 10:
            return {"level": "High", "color": "orange", "description": "Complex, consider refactoring"}
        else:
            return {"level": "Very High", "color": "red", "description": "Very complex, refactor needed"}

    def _analyze_python(self, code):
        issues = []
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            issues.append({
                "type": "error", "severity": "critical",
                "line": e.lineno or 0,
                "message": f"Syntax Error: {e.msg}",
                "rule": "syntax-error"
            })
            return issues

        issues.extend(self._check_py_complexity(tree))
        issues.extend(self._check_naming(tree))
        issues.extend(self._check_unused_imports(tree, code))
        issues.extend(self._check_bare_except(tree))
        issues.extend(self._check_mutable_defaults(tree))
        issues.extend(self._check_missing_docstrings(tree))
        issues.extend(self._check_print_statements(tree))
        issues.extend(self._check_line_length(code))
        issues.extend(self._check_security(code))
        return issues

    def _check_py_complexity(self, tree):
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                complexity = 1
                for child in ast.walk(node):
                    if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                        complexity += 1
                    elif isinstance(child, ast.BoolOp):
                        complexity += len(child.values) - 1
                if complexity > 10:
                    issues.append({
                        "type": "warning", "severity": "high", "line": node.lineno,
                        "message": f"Function '{node.name}' has very high complexity ({complexity}). Refactor it.",
                        "rule": "high-complexity"
                    })
                elif complexity > 5:
                    issues.append({
                        "type": "info", "severity": "medium", "line": node.lineno,
                        "message": f"Function '{node.name}' has moderate complexity ({complexity}).",
                        "rule": "moderate-complexity"
                    })
        return issues

    def _check_naming(self, tree):
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not re.match(r'^[a-z_][a-z0-9_]*$', node.name) and not node.name.startswith('__'):
                    issues.append({
                        "type": "warning", "severity": "low", "line": node.lineno,
                        "message": f"Function '{node.name}' should use snake_case.",
                        "rule": "naming-convention"
                    })
            elif isinstance(node, ast.ClassDef):
                if not re.match(r'^[A-Z][a-zA-Z0-9]*$', node.name):
                    issues.append({
                        "type": "warning", "severity": "low", "line": node.lineno,
                        "message": f"Class '{node.name}' should use PascalCase.",
                        "rule": "naming-convention"
                    })
        return issues

    def _check_unused_imports(self, tree, code):
        issues = []
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name
                    imports.append((name, node.lineno))
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name
                    imports.append((name, node.lineno))
        code_lines = [l for l in code.split('\n')
                      if not l.strip().startswith('import') and not l.strip().startswith('from')]
        remaining = '\n'.join(code_lines)
        for name, lineno in imports:
            if name.split('.')[0] not in remaining:
                issues.append({
                    "type": "warning", "severity": "medium", "line": lineno,
                    "message": f"Import '{name}' appears unused.",
                    "rule": "unused-import"
                })
        return issues

    def _check_bare_except(self, tree):
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                issues.append({
                    "type": "warning", "severity": "high", "line": node.lineno,
                    "message": "Bare 'except' found. Catch specific exceptions.",
                    "rule": "bare-except"
                })
        return issues

    def _check_mutable_defaults(self, tree):
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for default in node.args.defaults + node.args.kw_defaults:
                    if default and isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        issues.append({
                            "type": "warning", "severity": "high", "line": node.lineno,
                            "message": f"Mutable default argument in '{node.name}'. Use None.",
                            "rule": "mutable-default"
                        })
        return issues

    def _check_missing_docstrings(self, tree):
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                has_doc = (node.body and isinstance(node.body[0], ast.Expr)
                           and isinstance(node.body[0].value, ast.Constant))
                if not has_doc:
                    kind = "Class" if isinstance(node, ast.ClassDef) else "Function"
                    issues.append({
                        "type": "info", "severity": "low", "line": node.lineno,
                        "message": f"{kind} '{node.name}' is missing a docstring.",
                        "rule": "missing-docstring"
                    })
        return issues

    def _check_print_statements(self, tree):
        issues = []
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and
                    isinstance(node.func, ast.Name) and
                    node.func.id == 'print'):
                issues.append({
                    "type": "info", "severity": "low", "line": node.lineno,
                    "message": "print() found. Use logging instead.",
                    "rule": "print-statement"
                })
        return issues

    def _check_line_length(self, code, limit=120):
        issues = []
        for i, line in enumerate(code.split('\n'), 1):
            if len(line) > limit:
                issues.append({
                    "type": "info", "severity": "low", "line": i,
                    "message": f"Line is {len(line)} chars (limit {limit}).",
                    "rule": "line-too-long"
                })
        return issues

    def _check_security(self, code):
        issues = []
        patterns = [
            (r'password\s*=\s*["\'][^"\']+["\']', "Hardcoded password"),
            (r'api_key\s*=\s*["\'][^"\']+["\']', "Hardcoded API key"),
            (r'eval\s*\(', "Use of eval() - security risk"),
            (r'exec\s*\(', "Use of exec() - security risk"),
        ]
        for i, line in enumerate(code.split('\n'), 1):
            for pat, msg in patterns:
                if re.search(pat, line, re.IGNORECASE):
                    issues.append({
                        "type": "error", "severity": "critical", "line": i,
                        "message": f"Security: {msg}", "rule": "security"
                    })
        return issues

    def _analyze_javascript(self, code):
        issues = []
        for i, line in enumerate(code.split('\n'), 1):
            s = line.strip()
            if re.search(r'\bvar\b', s):
                issues.append({"type": "warning", "severity": "medium", "line": i,
                               "message": "Use 'let'/'const' instead of 'var'.", "rule": "no-var"})
            if re.search(r'[^=!<>]==[^=]', s):
                issues.append({"type": "warning", "severity": "medium", "line": i,
                               "message": "Use '===' instead of '=='.", "rule": "strict-equality"})
            if 'console.log' in s:
                issues.append({"type": "info", "severity": "low", "line": i,
                               "message": "console.log found. Remove for production.", "rule": "no-console"})
            if re.search(r'\beval\s*\(', s):
                issues.append({"type": "error", "severity": "critical", "line": i,
                               "message": "Avoid eval() - security risk.", "rule": "no-eval"})
            if len(line) > 120:
                issues.append({"type": "info", "severity": "low", "line": i,
                               "message": f"Line is {len(line)} chars (limit 120).", "rule": "line-too-long"})
        return issues

    def _analyze_java(self, code):
        issues = []
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            s = line.strip()

            # Check for missing access modifiers
            if re.search(r'^\s*(class|interface|enum)\s+\w+', line) and not re.search(r'(public|private|protected)', line):
                issues.append({"type": "warning", "severity": "medium", "line": i,
                               "message": "Class/interface missing access modifier.", "rule": "missing-modifier"})

            # Empty catch blocks
            if re.search(r'catch\s*\([^)]+\)\s*\{?\s*\}?', line):
                issues.append({"type": "warning", "severity": "high", "line": i,
                               "message": "Empty or trivial catch block detected.", "rule": "empty-catch"})

            # Use of raw types
            if re.search(r'\bList\s+\w+|ArrayList\s+\w+|HashMap\s+\w+', line):
                issues.append({"type": "warning", "severity": "medium", "line": i,
                               "message": "Use generic types (e.g., List<String>) instead of raw types.", "rule": "raw-types"})

            # Print statements
            if 'System.out.print' in s:
                issues.append({"type": "info", "severity": "low", "line": i,
                               "message": "System.out.print found. Use logging framework.", "rule": "print-statement"})

            # Magic numbers
            if re.search(r'[^a-zA-Z_]\d{2,}[^a-zA-Z_]', s) and 'final' not in s:
                issues.append({"type": "info", "severity": "low", "line": i,
                               "message": "Magic number found. Use named constants.", "rule": "magic-number"})

            # Security
            if re.search(r'password\s*=\s*["\'][^"\']+["\']', line, re.IGNORECASE):
                issues.append({"type": "error", "severity": "critical", "line": i,
                               "message": "Security: Hardcoded password.", "rule": "security"})

            # Line length
            if len(line) > 120:
                issues.append({"type": "info", "severity": "low", "line": i,
                               "message": f"Line is {len(line)} chars (limit 120).", "rule": "line-too-long"})

        return issues

    def get_metrics(self, code, language=None):
        if not language or language == "auto":
            language = self.detect_language(code)

        lines = code.split('\n')
        total = len(lines)
        blank = sum(1 for l in lines if not l.strip())
        comments = 0
        functions = 0
        classes = 0

        if language == "python":
            comments = sum(1 for l in lines if l.strip().startswith('#'))
            try:
                tree = ast.parse(code)
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        functions += 1
                    elif isinstance(node, ast.ClassDef):
                        classes += 1
            except SyntaxError:
                pass
        elif language == "javascript":
            comments = sum(1 for l in lines if l.strip().startswith('//'))
            functions = len(re.findall(r'\bfunction\b', code))
            classes = len(re.findall(r'\bclass\b', code))
        elif language == "java":
            comments = sum(1 for l in lines if l.strip().startswith('//') or l.strip().startswith('*'))
            functions = len(re.findall(r'(public|private|protected).*\w+\s*\([^)]*\)\s*\{', code))
            classes = len(re.findall(r'\bclass\b', code))

        code_lines = total - blank - comments
        return {
            "total_lines": total,
            "code_lines": max(code_lines, 0),
            "blank_lines": blank,
            "comment_lines": comments,
            "functions": functions,
            "classes": classes,
            "comment_ratio": round(comments / max(code_lines, 1) * 100, 1),
            "language": language
        }

    def _count_severities(self, issues):
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for issue in issues:
            sev = issue.get("severity", "low")
            if sev in counts:
                counts[sev] += 1
        return counts