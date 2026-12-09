import base64
import requests
from django.conf import settings
from .models import Problem

COMPILER_LANGUAGES = {
    "python": {
        "label": "Python 3",
        "id": 71,
        "template": "a, b = map(int, input().split())\nprint(a + b)\n",
    },
    "javascript": {
        "label": "JavaScript (Node.js)",
        "id": 63,
        "template": "const fs = require('fs');\nconst [a, b] = fs.readFileSync(0, 'utf8').trim().split(/\\s+/).map(Number);\nconsole.log(a + b);\n",
    },
    "cpp": {
        "label": "C++ (GCC)",
        "id": 54,
        "template": "#include <iostream>\nusing namespace std;\n\nint main() {\n    long long a, b;\n    if (cin >> a >> b) cout << (a + b) << '\\n';\n    return 0;\n}\n",
    },
}


def to_b64(value: str | None) -> str | None:
    if value is None:
        return None
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def from_b64(value: str | None) -> str:
    if not value:
        return ""
    return base64.b64decode(value).decode("utf-8", errors="replace")


def normalize_output(text: str) -> str:
    lines = [line.rstrip() for line in (text or "").replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip()


def map_judge0_verdict(status_id: int | None, compile_output: str, stderr: str) -> str:
    if compile_output:
        return "CE"
    if status_id == 3:
        return "AC"
    if status_id == 5:
        return "TLE"
    if status_id == 6:
        return "CE"
    if status_id in (7, 8, 9, 10, 11, 12):
        return "RE"
    if stderr:
        return "RE"
    return "ERR"


def get_judge0_headers() -> dict:
    headers = {"Content-Type": "application/json"}
    if getattr(settings, "JUDGE0_RAPIDAPI_KEY", ""):
        headers["X-RapidAPI-Key"] = settings.JUDGE0_RAPIDAPI_KEY
        headers["X-RapidAPI-Host"] = getattr(settings, "JUDGE0_RAPIDAPI_HOST", "judge0-ce.p.rapidapi.com")
    if getattr(settings, "JUDGE0_AUTH_TOKEN", ""):
        headers["X-Auth-Token"] = settings.JUDGE0_AUTH_TOKEN
    return headers


def evaluate_problem_on_judge0(problem: Problem, source_code: str, language_id: int) -> dict:
    test_cases = list(problem.test_cases.all())
    if not test_cases:
        return {
            "verdict": "ERR",
            "passed": 0,
            "total": 0,
            "time": "",
            "memory": None,
            "details": "Для задачи не добавлены тесты.",
        }

    headers = get_judge0_headers()
    base_url = getattr(settings, "JUDGE0_URL", "https://ce.judge0.com").rstrip("/")
    url = f"{base_url}/submissions"

    passed = 0
    max_time = 0.0
    max_memory = None

    for tc in test_cases:
        payload = {
            "language_id": language_id,
            "source_code": to_b64(source_code),
            "stdin": to_b64(tc.input_data),
            "expected_output": to_b64(tc.expected_output),
            "cpu_time_limit": problem.time_limit,
            "memory_limit": problem.memory_limit_kb,
        }
        try:
            resp = requests.post(
                url,
                params={"base64_encoded": "true", "wait": "true"},
                json=payload,
                headers=headers,
                timeout=20,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            return {
                "verdict": "ERR",
                "passed": passed,
                "total": len(test_cases),
                "time": f"{max_time:.3f}" if max_time else "",
                "memory": max_memory,
                "details": f"Ошибка Judge0 на тесте #{tc.order}: {exc}",
            }

        status_id = (data.get("status") or {}).get("id")
        stdout = from_b64(data.get("stdout"))
        stderr = from_b64(data.get("stderr"))
        compile_output = from_b64(data.get("compile_output"))

        if data.get("time"):
            try:
                max_time = max(max_time, float(data["time"]))
            except ValueError:
                pass
        if data.get("memory") is not None:
            max_memory = data["memory"] if max_memory is None else max(max_memory, data["memory"])

        verdict = map_judge0_verdict(status_id, compile_output, stderr)
        if verdict == "CE":
            return {
                "verdict": "CE",
                "passed": 0,
                "total": len(test_cases),
                "time": f"{max_time:.3f}" if max_time else "",
                "memory": max_memory,
                "details": compile_output or stderr or "Ошибка компиляции",
            }

        if verdict != "AC":
            detail = stderr or f"Ошибка выполнения на тесте #{tc.order} ({(data.get('status') or {}).get('description', '')})"
            return {
                "verdict": verdict,
                "passed": passed,
                "total": len(test_cases),
                "time": f"{max_time:.3f}" if max_time else "",
                "memory": max_memory,
                "details": detail,
            }

        if normalize_output(stdout) == normalize_output(tc.expected_output):
            passed += 1
        else:
            sample_hint = ""
            if tc.is_sample:
                sample_hint = (
                    f"\nВход:\n{tc.input_data}\n"
                    f"Ожидалось:\n{normalize_output(tc.expected_output)}\n"
                    f"Получено:\n{normalize_output(stdout)}"
                )
            return {
                "verdict": "WA",
                "passed": passed,
                "total": len(test_cases),
                "time": f"{max_time:.3f}" if max_time else "",
                "memory": max_memory,
                "details": f"Неверный ответ на тесте #{tc.order}.{sample_hint}",
            }

    return {
        "verdict": "AC",
        "passed": passed,
        "total": len(test_cases),
        "time": f"{max_time:.3f}" if max_time else "",
        "memory": max_memory,
        "details": "Все тесты пройдены!",
    }