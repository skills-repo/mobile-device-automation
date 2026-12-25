#!/usr/bin/env python3
"""evidence_bundle_gate.py — 设备自动化证据包确定性门禁。

校验任务类别所需证据、退出码、设备与时间戳标识、断言结果、授权与凭据脱敏。

用法:
    python3 evidence_bundle_gate.py --input assets/evidence-bundle.example.json --strict --json
    python3 evidence_bundle_gate.py --selfcheck --json
"""
import argparse
import json
import re
import sys

REQUIRED = ("task_id", "category", "exit_code", "device", "timestamps", "artifacts", "authorization")
CATEGORY_REQUIRED = {
    "ui_flow": {"screenshot": 2, "assertion": 1},
    "visual_regression": {"screenshot": 2, "diff": 1},
    "crash_performance": {"logcat": 1, "performance": 1},
    "network": {"har": 1, "logcat": 1},
    "autonomous_task": {"screenshot": 1, "assertion": 1, "recording": 1},
}
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{20,}"),
    re.compile(r"LIM_API_KEY\s*=\s*\S+"),
    re.compile(r"MIDSCENE_MODEL_API_KEY\s*=\s*\S+"),
]


def find_secrets(obj, path="$"):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits.extend(find_secrets(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(find_secrets(v, f"{path}[{i}]"))
    elif isinstance(obj, str):
        for p in SECRET_PATTERNS:
            if p.search(obj):
                hits.append(path)
                break
    return hits


def validate(data):
    errors = []
    warnings = []
    if not isinstance(data, dict):
        return [{"code": "invalid_root", "message": "顶层必须是 JSON 对象"}], []

    for key in REQUIRED:
        if key not in data or data[key] in (None, "", {}, []):
            errors.append({"code": "missing_field", "field": key, "message": f"缺少必填字段 {key}"})
    if errors:
        return errors, warnings

    category = data["category"]
    if category not in CATEGORY_REQUIRED:
        errors.append({"code": "invalid_category", "message": f"未知类别: {category}"})
        return errors, warnings

    exit_code = data["exit_code"]
    if not isinstance(exit_code, int) or isinstance(exit_code, bool) or exit_code != 0:
        errors.append({"code": "nonzero_exit_code", "message": "只有退出码 0 的任务可归档为通过证据"})

    device = data["device"]
    if not str(device.get("device_id") or "").strip() or not str(device.get("platform") or "").strip():
        errors.append({"code": "missing_device_identity", "message": "缺少 device_id 或 platform"})

    ts = data["timestamps"]
    started = str(ts.get("started_at") or "")
    finished = str(ts.get("finished_at") or "")
    if not started or not finished:
        errors.append({"code": "missing_timestamp", "message": "缺少 started_at 或 finished_at"})
    elif finished < started:
        errors.append({"code": "missing_timestamp", "message": "finished_at 早于 started_at"})

    artifacts = data["artifacts"]
    if not isinstance(artifacts, list):
        artifacts = []
        errors.append({"code": "missing_required_artifact", "message": "artifacts 必须为数组"})
    counts = {}
    for a in artifacts:
        if not isinstance(a, dict):
            continue
        t = a.get("type")
        counts[t] = counts.get(t, 0) + 1
        if not str(a.get("path") or "").strip():
            errors.append({"code": "missing_artifact_path", "message": f"证据 {t} 缺少 path"})
        if t == "assertion" and a.get("passed") is not True:
            errors.append({"code": "failed_assertion", "message": "存在未通过的断言"})
    for t, need in CATEGORY_REQUIRED[category].items():
        if counts.get(t, 0) < need:
            errors.append({"code": "missing_required_artifact", "field": t, "message": f"{category} 至少需要 {need} 条 {t}"})

    if category == "ui_flow":
        stages = {a.get("stage") for a in artifacts if isinstance(a, dict) and a.get("type") == "screenshot"}
        if not {"start", "end"}.issubset(stages):
            errors.append({"code": "missing_evidence_stage", "message": "ui_flow 截图必须包含 start 与 end 阶段"})

    auth = data["authorization"]
    if auth.get("owner_confirmed") is not True:
        errors.append({"code": "owner_not_confirmed", "message": "设备归属与授权未确认"})
    if auth.get("scope") != "own-test-device":
        errors.append({"code": "scope_not_own", "message": "证据只能来自自有测试设备与自有测试环境"})
    if auth.get("redacted") is not True:
        errors.append({"code": "unredacted_sensitive_evidence", "message": "截图/HAR 未做敏感信息脱敏确认"})

    for p in find_secrets(data):
        errors.append({"code": "secret_like_value", "message": f"疑似凭据泄露: {p}"})
    return errors, warnings


def base_sample():
    return {
        "task_id": "smoke-login-001",
        "category": "ui_flow",
        "exit_code": 0,
        "device": {"platform": "android", "kind": "emulator", "device_id": "emu-5554"},
        "timestamps": {"started_at": "2026-12-25T10:00:00Z", "finished_at": "2026-12-25T10:02:00Z"},
        "artifacts": [
            {"type": "screenshot", "path": "evidence/01-start.png", "stage": "start"},
            {"type": "assertion", "path": "evidence/assertions.json", "passed": True},
            {"type": "screenshot", "path": "evidence/02-end.png", "stage": "end"},
        ],
        "authorization": {"owner_confirmed": True, "scope": "own-test-device", "redacted": True},
    }


def mutate(fn):
    d = base_sample()
    fn(d)
    return d


def selfcheck():
    checks = []
    errs, _ = validate(base_sample())
    checks.append(("good", len(errs) == 0, errs))
    cases = [
        ("invalid_category", lambda d: d.update(category="unknown")),
        ("nonzero_exit_code", lambda d: d.update(exit_code=1)),
        ("missing_device_identity", lambda d: d["device"].update(device_id="")),
        ("missing_timestamp", lambda d: d["timestamps"].update(finished_at="2026-12-24T10:00:00Z")),
        ("missing_required_artifact", lambda d: d.update(artifacts=d["artifacts"][:1])),
        ("missing_artifact_path", lambda d: d["artifacts"][0].update(path="")),
        ("failed_assertion", lambda d: d["artifacts"][1].update(passed=False)),
        ("missing_evidence_stage", lambda d: d["artifacts"][2].update(stage="middle")),
        ("owner_not_confirmed", lambda d: d["authorization"].update(owner_confirmed=False)),
        ("scope_not_own", lambda d: d["authorization"].update(scope="production")),
        ("unredacted_sensitive_evidence", lambda d: d["authorization"].update(redacted=False)),
        ("secret_like_value", lambda d: d["artifacts"].append({"type": "logcat", "path": "AIzaSyD1234567890abcdefghij"})),
    ]
    for code, fn in cases:
        e, _ = validate(mutate(fn))
        checks.append((code, any(x["code"] == code for x in e), e))
    ok = all(c[1] for c in checks)
    return {"selfcheck": "PASS" if ok else "FAIL", "cases": [{"expected": c[0], "hit": c[1]} for c in checks]}, 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="移动设备自动化证据包门禁")
    ap.add_argument("--input", help="证据包 JSON 路径")
    ap.add_argument("--strict", action="store_true", help="存在 error 时退出 1")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--selfcheck", action="store_true", help="运行内置好/坏样本自检")
    args = ap.parse_args()
    if args.selfcheck:
        out, rc = selfcheck()
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return rc
    if not args.input:
        ap.error("需要 --input 或 --selfcheck")
    try:
        with open(args.input, encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        out = {"error": 1, "errors": [{"code": "unreadable_input", "message": str(e)}]}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 1
    errors, warnings = validate(data)
    out = {"error": len(errors), "warning": len(warnings), "errors": errors, "warnings": warnings}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 1 if args.strict and errors else 0


if __name__ == "__main__":
    sys.exit(main())
