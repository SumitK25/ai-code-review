from flask import Flask, request, jsonify
from flask_cors import CORS
from code_analyzer import CodeAnalyzer
from test_runner import TestRunner
from ai_reviewer import AIReviewer
import traceback

app = Flask(__name__)
CORS(app)

code_analyzer = CodeAnalyzer()
test_runner = TestRunner()
ai_reviewer = AIReviewer()


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "message": "AI Code Review API is running"})


@app.route("/api/detect-language", methods=["POST"])
def detect_language():
    """Auto detect language from code."""
    try:
        data = request.get_json()
        code = data.get("code", "")
        if not code.strip():
            return jsonify({"error": "No code provided"}), 400
        language = code_analyzer.detect_language(code)
        return jsonify({"success": True, "language": language})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/review", methods=["POST"])
def review_code():
    try:
        data = request.get_json()
        code = data.get("code", "")
        language = data.get("language", "auto")

        if not code.strip():
            return jsonify({"error": "No code provided"}), 400

        # Auto detect if needed
        if not language or language == "auto":
            language = code_analyzer.detect_language(code)

        static_results = code_analyzer.analyze(code, language)
        ai_results = ai_reviewer.review(code, language)
        metrics = code_analyzer.get_metrics(code, language)
        complexity = code_analyzer.get_complexity(code, language)

        return jsonify({
            "success": True,
            "detected_language": language,
            "static_analysis": static_results,
            "ai_review": ai_results,
            "metrics": metrics,
            "complexity": complexity
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/complexity", methods=["POST"])
def get_complexity():
    """Get complexity analysis only."""
    try:
        data = request.get_json()
        code = data.get("code", "")
        language = data.get("language", "auto")

        if not code.strip():
            return jsonify({"error": "No code provided"}), 400

        if not language or language == "auto":
            language = code_analyzer.detect_language(code)

        complexity = code_analyzer.get_complexity(code, language)
        return jsonify({"success": True, "complexity": complexity, "language": language})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/run-tests", methods=["POST"])
def run_tests():
    try:
        data = request.get_json()
        code = data.get("code", "")
        test_cases = data.get("test_cases", [])
        language = data.get("language", "auto")
        function_name = data.get("function_name", "")

        if not code.strip():
            return jsonify({"error": "No code provided"}), 400
        if not test_cases:
            return jsonify({"error": "No test cases provided"}), 400

        if language == "auto":
            language = code_analyzer.detect_language(code)

        results = test_runner.run(code, test_cases, language, function_name)
        return jsonify({"success": True, "results": results})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/generate-tests", methods=["POST"])
def generate_tests():
    try:
        data = request.get_json()
        code = data.get("code", "")
        language = data.get("language", "auto")

        if not code.strip():
            return jsonify({"error": "No code provided"}), 400

        if language == "auto":
            language = code_analyzer.detect_language(code)

        tests = ai_reviewer.generate_tests(code, language)
        return jsonify({"success": True, "generated_tests": tests})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/fix-code", methods=["POST"])
def fix_code():
    try:
        data = request.get_json()
        code = data.get("code", "")
        language = data.get("language", "auto")
        issues = data.get("issues", [])

        if not code.strip():
            return jsonify({"error": "No code provided"}), 400

        if language == "auto":
            language = code_analyzer.detect_language(code)

        fixed = ai_reviewer.fix_code(code, language, issues)
        return jsonify({"success": True, "fixed_code": fixed})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 50)
    print("  AI Code Review API Server")
    print("  Running on http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)