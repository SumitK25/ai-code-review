const API = "http://127.0.0.1:5000/api";
let detectTimer = null;
let currentLanguage = "auto";

// ===== Init =====
document.addEventListener("DOMContentLoaded", () => {
    const editor = document.getElementById("codeEditor");
    editor.addEventListener("input", () => {
        updateLineNumbers();
        updateEditorStats();
        scheduleDetect();
    });
    editor.addEventListener("scroll", syncScroll);
    editor.addEventListener("keydown", handleTab);
    updateLineNumbers();
});

// ===== Editor Functions =====
function updateLineNumbers() {
    const editor = document.getElementById("codeEditor");
    const count = editor.value.split("\n").length;
    document.getElementById("lineNumbers").textContent =
        Array.from({ length: count }, (_, i) => i + 1).join("\n");
}

function syncScroll() {
    document.getElementById("lineNumbers").scrollTop =
        document.getElementById("codeEditor").scrollTop;
}

function handleTab(e) {
    if (e.key === "Tab") {
        e.preventDefault();
        const el = e.target;
        const s = el.selectionStart;
        el.value =
            el.value.substring(0, s) + "    " + el.value.substring(el.selectionEnd);
        el.selectionStart = el.selectionEnd = s + 4;
        updateLineNumbers();
    }
}

function updateEditorStats() {
    const code = document.getElementById("codeEditor").value;
    const lines = code.split("\n").length;
    const chars = code.length;
    document.getElementById("editorStats").textContent =
        `${lines} lines · ${chars} chars`;
}

function clearCode() {
    document.getElementById("codeEditor").value = "";
    updateLineNumbers();
    updateEditorStats();
    setLangBadge("auto");
    currentLanguage = "auto";
    toast("Editor cleared", "info");
}

// ===== INSTANT Client-Side Language Detection =====
function scheduleDetect() {
    clearTimeout(detectTimer);
    detectTimer = setTimeout(detectLanguageLocal, 300); // reduced to 300ms
}

// Detects language locally — NO API CALL — instant!
function detectLanguageLocal() {
    const code = document.getElementById("codeEditor").value;
    if (!code.trim()) {
        setLangBadge("auto");
        currentLanguage = "auto";
        return;
    }

    let javaScore = 0;
    let jsScore   = 0;
    let pyScore   = 0;

    // Java patterns
    if (/public\s+class\s+\w+/.test(code))           javaScore += 5;
    if (/public\s+static\s+void\s+main/.test(code))  javaScore += 5;
    if (/System\.out\.print/.test(code))              javaScore += 4;
    if (/import\s+java\./.test(code))                 javaScore += 4;
    if (/@Override|@SuppressWarnings/.test(code))     javaScore += 3;
    if (/throws\s+\w+Exception/.test(code))           javaScore += 3;
    if (/\bint\b|\bString\b|\bboolean\b|\bvoid\b/.test(code)) javaScore += 2;
    if (/new\s+\w+\s*\(/.test(code))                  javaScore += 2;

    // JavaScript patterns
    if (/function\s+\w+\s*\(/.test(code))             jsScore += 4;
    if (/\bconst\b|\blet\b|\bvar\b/.test(code))        jsScore += 4;
    if (/console\.log/.test(code))                     jsScore += 4;
    if (/=>/.test(code))                               jsScore += 3;
    if (/===|!==/.test(code))                          jsScore += 3;
    if (/document\.|window\.|addEventListener/.test(code)) jsScore += 4;
    if (/require\(|module\.exports|export\s+default/.test(code)) jsScore += 3;
    if (/async\s+function|await\s+/.test(code))        jsScore += 2;

    // Python patterns
    if (/def\s+\w+\s*\(/.test(code))                  pyScore += 5;
    if (/import\s+\w+|from\s+\w+\s+import/.test(code)) pyScore += 3;
    if (/print\s*\(/.test(code))                       pyScore += 3;
    if (/__name__\s*==\s*['"]__main__['"]/.test(code)) pyScore += 5;
    if (/\belif\b/.test(code))                         pyScore += 5;
    if (/self\./.test(code))                           pyScore += 3;
    if (/:\s*\n/.test(code))                           pyScore += 2;
    if (/#.+/.test(code))                              pyScore += 1;

    let detected = "python";
    const max = Math.max(javaScore, jsScore, pyScore);

    if (max === 0) {
        detected = "python"; // default
    } else if (javaScore === max) {
        detected = "java";
    } else if (jsScore === max) {
        detected = "javascript";
    } else {
        detected = "python";
    }

    currentLanguage = detected;
    setLangBadge(detected);
}

function setLangBadge(lang) {
    const badge = document.getElementById("detectedLang");
    const pill  = document.getElementById("langPill");

    const icons = {
        python:     '<i class="fab fa-python"></i>',
        javascript: '<i class="fab fa-js"></i>',
        java:       '<i class="fab fa-java"></i>',
        auto:       '<i class="fas fa-magic"></i>'
    };

    const labels = {
        python:     "Python",
        javascript: "JavaScript",
        java:       "Java",
        auto:       "Auto Detect"
    };

    badge.className  = "lang-badge " + lang;
    badge.innerHTML  = `${icons[lang] || icons.auto} <span>${labels[lang] || lang}</span>`;
    pill.className   = "lang-pill " + lang;
    pill.textContent = labels[lang] || "detecting...";
}

// ===== Utilities =====
function showLoading(text) {
    document.getElementById("overlayText").textContent = text || "Analyzing...";
    document.getElementById("overlay").classList.remove("hidden");
}

function hideLoading() {
    document.getElementById("overlay").classList.add("hidden");
}

function toast(msg, type) {
    const el = document.createElement("div");
    el.className = "toast " + (type || "info");
    el.textContent = msg;
    document.getElementById("toastBox").appendChild(el);
    setTimeout(() => el.remove(), 3500);
}

function escapeHtml(str) {
    const d = document.createElement("div");
    d.textContent = String(str);
    return d.innerHTML;
}

function switchTab(name) {
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
    const btn = document.querySelector('.tab[data-tab="' + name + '"]');
    const cnt = document.getElementById("content-" + name);
    if (btn) btn.classList.add("active");
    if (cnt) cnt.classList.add("active");
}

// ===== Sample Code =====
function loadSample(lang) {
    const samples = {
        python: `def fibonacci(n):
    """Return the nth Fibonacci number."""
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


def bubble_sort(arr):
    """Sort list using bubble sort."""
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr


def is_palindrome(text):
    text = text.lower().replace(" ", "")
    return text == text[::-1]


def find_max(arr):
    if not arr:
        return None
    max_val = arr[0]
    for item in arr:
        if item > max_val:
            max_val = item
    return max_val


class Calculator:
    def add(self, a, b):
        return a + b

    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b`,

        javascript: `function fibonacci(n) {
    if (n <= 0) return 0;
    if (n === 1) return 1;
    return fibonacci(n - 1) + fibonacci(n - 2);
}

function bubbleSort(arr) {
    const n = arr.length;
    for (let i = 0; i < n; i++) {
        for (let j = 0; j < n - i - 1; j++) {
            if (arr[j] > arr[j + 1]) {
                var temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
            }
        }
    }
    return arr;
}

function isPalindrome(str) {
    str = str.toLowerCase().replace(/ /g, "");
    return str == str.split("").reverse().join("");
}

function findMax(arr) {
    if (arr.length === 0) return null;
    let max = arr[0];
    for (let i = 1; i < arr.length; i++) {
        if (arr[i] > max) max = arr[i];
    }
    console.log("Max:", max);
    return max;
}

class Calculator {
    add(a, b) { return a + b; }
    divide(a, b) {
        if (b == 0) throw new Error("Cannot divide by zero");
        return a / b;
    }
}`,

        java: `import java.util.Arrays;

public class Algorithms {

    public static int fibonacci(int n) {
        if (n <= 0) return 0;
        if (n == 1) return 1;
        return fibonacci(n - 1) + fibonacci(n - 2);
    }

    public static int[] bubbleSort(int[] arr) {
        int n = arr.length;
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n - i - 1; j++) {
                if (arr[j] > arr[j + 1]) {
                    int temp = arr[j];
                    arr[j] = arr[j + 1];
                    arr[j + 1] = temp;
                }
            }
        }
        return arr;
    }

    public static boolean isPalindrome(String text) {
        text = text.toLowerCase().replace(" ", "");
        String reversed = new StringBuilder(text).reverse().toString();
        return text.equals(reversed);
    }

    public static int findMax(int[] arr) {
        if (arr.length == 0) return -1;
        int max = arr[0];
        for (int item : arr) {
            if (item > max) max = item;
        }
        return max;
    }

    public static void main(String[] args) {
        System.out.println(fibonacci(10));
        System.out.println(Arrays.toString(bubbleSort(new int[]{5,3,1,4,2})));
    }
}`
    };

    document.getElementById("codeEditor").value = samples[lang] || samples.python;
    updateLineNumbers();
    updateEditorStats();
    // Instantly detect after loading
    detectLanguageLocal();
    toast(lang.charAt(0).toUpperCase() + lang.slice(1) + " sample loaded!", "success");
}

// ===== Review Code =====
async function reviewCode() {
    const code = document.getElementById("codeEditor").value;
    if (!code.trim()) {
        toast("Please enter some code first", "error");
        return;
    }

    // Run local detection first
    detectLanguageLocal();

    showLoading("Reviewing " + currentLanguage + " code...");

    try {
        const res = await fetch(API + "/review", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                code: code,
                language: currentLanguage
            })
        });

        const data = await res.json();
        if (data.error) throw new Error(data.error);

        renderReview(data);
        renderMetrics(data.metrics);

        // Also render complexity if available
        if (data.complexity) {
            renderComplexity(data.complexity);
        }

        switchTab("review");
        toast("Review complete!", "success");
    } catch (e) {
        toast("Error: " + e.message, "error");
    } finally {
        hideLoading();
    }
}

function renderReview(data) {
    const sa  = data.static_analysis || {};
    const ai  = data.ai_review       || {};
    const el  = document.getElementById("reviewOutput");

    document.getElementById("reviewEmpty").classList.add("hidden");
    el.classList.remove("hidden");

    const score     = ai.score || 70;
    const scoreClass = score >= 80 ? "score-high" : score >= 50 ? "score-mid" : "score-low";
    const sev        = sa.severity_counts || {};
    const lang       = data.detected_language || currentLanguage;

    const langIcons = {
        python:     '<i class="fab fa-python"></i>',
        javascript: '<i class="fab fa-js"></i>',
        java:       '<i class="fab fa-java"></i>'
    };

    let html = `
        <div class="score-card">
            <div class="score-circle ${scoreClass}">${score}</div>
            <div class="score-info">
                <h3>${escapeHtml(ai.summary || "Analysis Complete")}</h3>
                <p>
                    <span class="lang-detect-badge ${lang}">
                        ${langIcons[lang] || ""} ${lang.charAt(0).toUpperCase() + lang.slice(1)} detected
                    </span>
                </p>
                <p style="margin-top:6px;">${sa.total_issues || 0} issues found</p>
                <div class="severity-bar">
                    <span class="sev-badge sev-critical">Critical: ${sev.critical || 0}</span>
                    <span class="sev-badge sev-high">High: ${sev.high || 0}</span>
                    <span class="sev-badge sev-medium">Medium: ${sev.medium || 0}</span>
                    <span class="sev-badge sev-low">Low: ${sev.low || 0}</span>
                </div>
            </div>
        </div>`;

    // Issues
    if (sa.issues && sa.issues.length > 0) {
        html += `
            <div class="section-title">
                <i class="fas fa-exclamation-triangle"></i>
                Issues Found (${sa.total_issues})
            </div>
            <div class="issue-list">`;
        sa.issues.forEach(issue => {
            html += `
                <div class="issue-item ${issue.severity}">
                    <span class="line-badge">Line ${issue.line}</span>
                    <span class="issue-msg">${escapeHtml(issue.message)}</span>
                </div>`;
        });
        html += `</div>`;
    } else {
        html += `
            <div class="section-title">
                <i class="fas fa-check-circle" style="color:var(--green)"></i>
                No Issues Found
            </div>
            <p style="color:var(--text-2);font-size:13px;padding:8px 0;">
                Static analysis found no issues. Great job!
            </p>`;
    }

    // Improvements
    if (ai.improvements && ai.improvements.length > 0) {
        html += `
            <div class="section-title">
                <i class="fas fa-lightbulb"></i> Improvements
            </div>
            <ul class="suggestion-list">
                ${ai.improvements.map(s => `<li>💡 ${escapeHtml(s)}</li>`).join("")}
            </ul>`;
    }

    // Best Practices
    if (ai.best_practices && ai.best_practices.length > 0) {
        html += `
            <div class="section-title">
                <i class="fas fa-star"></i> Best Practices
            </div>
            <ul class="suggestion-list">
                ${ai.best_practices.map(s => `<li>⭐ ${escapeHtml(s)}</li>`).join("")}
            </ul>`;
    }

    // Security
    if (ai.security && ai.security.length > 0) {
        html += `
            <div class="section-title">
                <i class="fas fa-shield-alt"></i> Security Concerns
            </div>
            <ul class="suggestion-list">
                ${ai.security.map(s => `<li>🔒 ${escapeHtml(s)}</li>`).join("")}
            </ul>`;
    }

    el.innerHTML = html;
}

// ===== Complexity Analysis =====
async function analyzeComplexity() {
    const code = document.getElementById("codeEditor").value;
    if (!code.trim()) {
        toast("Please enter some code first", "error");
        return;
    }

    detectLanguageLocal();
    showLoading("Analyzing complexity...");

    try {
        const res = await fetch(API + "/complexity", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                code: code,
                language: currentLanguage
            })
        });

        const data = await res.json();
        if (data.error) throw new Error(data.error);

        renderComplexity(data.complexity);
        switchTab("complexity");
        toast("Complexity analysis done!", "success");
    } catch (e) {
        toast("Error: " + e.message, "error");
    } finally {
        hideLoading();
    }
}

function renderComplexity(complexity) {
    const el = document.getElementById("complexityOutput");
    document.getElementById("complexityEmpty").classList.add("hidden");
    el.classList.remove("hidden");

    const functions = complexity.functions || [];
    const rating    = complexity.overall_rating || { level: "Low", color: "green", description: "" };
    const colorMap  = { green: "var(--green)", yellow: "var(--yellow)", orange: "var(--orange)", red: "var(--red)" };
    const badgeMap  = { green: "badge-green", yellow: "badge-yellow", orange: "badge-orange", red: "badge-red" };
    const barMap    = { green: "bar-green", yellow: "bar-yellow", orange: "bar-orange", red: "bar-red" };

    let html = `
        <div class="complexity-overview">
            <div class="complexity-card">
                <div class="c-value">${functions.length}</div>
                <div class="c-label">Functions Found</div>
            </div>
            <div class="complexity-card">
                <div class="c-value">${complexity.average_complexity || 1}</div>
                <div class="c-label">Average Complexity</div>
            </div>
            <div class="complexity-card">
                <div class="c-value" style="color:${colorMap[rating.color] || "var(--cyan)"}">
                    ${rating.level}
                </div>
                <div class="c-label">Overall Rating</div>
            </div>
        </div>`;

    // Complexity scale legend
    html += `
        <div style="display:flex;gap:12px;margin-bottom:16px;flex-wrap:wrap;">
            <span style="font-size:12px;color:var(--text-2);">Complexity Scale:</span>
            <span class="complexity-badge badge-green">1-4 Low</span>
            <span class="complexity-badge badge-yellow">5-7 Medium</span>
            <span class="complexity-badge badge-orange">8-10 High</span>
            <span class="complexity-badge badge-red">11+ Very High</span>
        </div>`;

    if (functions.length === 0) {
        html += `
            <div class="empty-state">
                <i class="fas fa-search fa-2x"></i>
                <p>No functions found in the code.</p>
            </div>`;
    } else {
        html += `<div class="func-complexity-list">`;

        functions.forEach(fn => {
            const fnRating  = fn.rating || { level: "Low", color: "green" };
            const barClass  = barMap[fnRating.color] || "bar-green";
            const badgeClass = badgeMap[fnRating.color] || "badge-green";
            const barWidth  = Math.min((fn.complexity / 15) * 100, 100).toFixed(0);

            html += `
                <div class="func-card">
                    <div>
                        <div class="func-name">${escapeHtml(fn.name)}()</div>
                        <div class="func-line">
                            Line ${fn.line}
                            ${fn.lines ? ` · ${fn.lines} lines` : ""}
                            ${fn.params !== undefined ? ` · ${fn.params} params` : ""}
                        </div>
                    </div>
                    <div class="complexity-bar-wrap">
                        <div class="complexity-bar-bg">
                            <div class="complexity-bar-fill ${barClass}"
                                 style="width:${barWidth}%">
                            </div>
                        </div>
                        <div style="font-size:11px;color:var(--text-3);margin-top:3px;">
                            ${escapeHtml(fnRating.description || "")}
                        </div>
                    </div>
                    <div class="complexity-num" style="color:${colorMap[fnRating.color]}">
                        ${fn.complexity}
                    </div>
                    <div class="complexity-badge ${badgeClass}">
                        ${fnRating.level}
                    </div>
                </div>`;
        });

        html += `</div>`;
    }

    el.innerHTML = html;
}

// ===== Fix Code =====
async function fixCode() {
    const code = document.getElementById("codeEditor").value;
    if (!code.trim()) {
        toast("Please enter some code first", "error");
        return;
    }

    detectLanguageLocal();
    showLoading("Fixing code...");

    try {
        const res = await fetch(API + "/fix-code", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                code: code,
                language: currentLanguage,
                issues: []
            })
        });

        const data = await res.json();
        if (data.error) throw new Error(data.error);

        renderFixedCode(data.fixed_code);
        switchTab("fixed");
        toast("Fix suggestions ready!", "success");
    } catch (e) {
        toast("Error: " + e.message, "error");
    } finally {
        hideLoading();
    }
}

function renderFixedCode(fixedCode) {
    const el = document.getElementById("fixedOutput");
    document.getElementById("fixedEmpty").classList.add("hidden");
    el.classList.remove("hidden");

    el.innerHTML = `
        <div style="display:flex;gap:10px;margin-bottom:14px;">
            <button class="btn btn-primary btn-sm" onclick="applyFix()">
                <i class="fas fa-check"></i> Apply Fix to Editor
            </button>
            <button class="btn btn-ghost btn-sm" onclick="copyFixed()">
                <i class="fas fa-copy"></i> Copy
            </button>
        </div>
        <div class="fixed-code-block">
            <button class="copy-btn" onclick="copyFixed()">
                <i class="fas fa-copy"></i> Copy
            </button>
            <pre><code id="fixedCodeText">${escapeHtml(fixedCode || "No changes suggested.")}</code></pre>
        </div>`;
}

function applyFix() {
    const el = document.getElementById("fixedCodeText");
    if (el) {
        document.getElementById("codeEditor").value = el.textContent;
        updateLineNumbers();
        updateEditorStats();
        detectLanguageLocal();
        toast("Fixed code applied to editor!", "success");
    }
}

function copyFixed() {
    const el = document.getElementById("fixedCodeText");
    if (el) {
        navigator.clipboard.writeText(el.textContent)
            .then(() => toast("Copied to clipboard!", "success"))
            .catch(() => toast("Copy failed", "error"));
    }
}

// ===== Metrics =====
function renderMetrics(metrics) {
    if (!metrics) return;

    const el = document.getElementById("metricsOutput");
    document.getElementById("metricsEmpty").classList.add("hidden");
    el.classList.remove("hidden");

    const pct = (a, b) => b ? ((a / b) * 100).toFixed(0) : 0;

    el.innerHTML = `
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="value">${metrics.total_lines || 0}</div>
                <div class="label">Total Lines</div>
            </div>
            <div class="metric-card">
                <div class="value">${metrics.code_lines || 0}</div>
                <div class="label">Code Lines</div>
            </div>
            <div class="metric-card">
                <div class="value">${metrics.blank_lines || 0}</div>
                <div class="label">Blank Lines</div>
            </div>
            <div class="metric-card">
                <div class="value">${metrics.comment_lines || 0}</div>
                <div class="label">Comments</div>
            </div>
            <div class="metric-card">
                <div class="value">${metrics.functions || 0}</div>
                <div class="label">Functions</div>
            </div>
            <div class="metric-card">
                <div class="value">${metrics.classes || 0}</div>
                <div class="label">Classes</div>
            </div>
            <div class="metric-card">
                <div class="value">${metrics.comment_ratio || 0}%</div>
                <div class="label">Comment Ratio</div>
            </div>
        </div>

        <div style="margin-top:20px;">
            <div class="section-title">
                <i class="fas fa-chart-pie"></i> Code Composition
            </div>
            <div style="display:flex;height:24px;border-radius:6px;overflow:hidden;margin-top:8px;">
                <div style="width:${pct(metrics.code_lines, metrics.total_lines)}%;
                            background:var(--blue);" title="Code"></div>
                <div style="width:${pct(metrics.comment_lines, metrics.total_lines)}%;
                            background:var(--green);" title="Comments"></div>
                <div style="width:${pct(metrics.blank_lines, metrics.total_lines)}%;
                            background:var(--bg-3);" title="Blank"></div>
            </div>
            <div style="display:flex;gap:18px;margin-top:8px;font-size:12px;color:var(--text-2);">
                <span><span style="color:var(--blue)">●</span> Code</span>
                <span><span style="color:var(--green)">●</span> Comments</span>
                <span><span style="color:var(--text-3)">●</span> Blank</span>
            </div>
        </div>`;
}