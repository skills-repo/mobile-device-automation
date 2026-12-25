#!/usr/bin/env python3
"""device_task_gate.py — 移动设备自动化任务清单确定性门禁。

校验目标形态与工具路线一致性、同步闭环纪律、步数/重试预算、授权边界与凭据泄露。

用法:
    python3 device_task_gate.py --input assets/device-task-manifest.example.json --strict --json
    python3 device_task_gate.py --selfcheck --json
"""
import argparse
import json
import re
import sys

ALLOWED_KINDS = {"simulator", "emulator", "device", "cloud"}
ALLOWED_ROUTES = {"device-layer", "vision-driven", "target-provisioning", "cloud-farm"}
ALLOWED_SETTLE = {"settle_or_wait_stable", "wait_stable_only"}
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{20,}"),
    re.compile(r"LIM_API_KEY\s*=\s*\S+"),
    re.compile(r"MIDSCENE_MODEL_API_KEY\s*=\s*\S+"),
]

REQUIRED = ("task_id", "target", "tool_route", "execution", "authorization", "evidence")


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
        if key not in data or data[key] in (None, "", {}):
            errors.append({"code": "missing_field", "field": key, "message": f"缺少必填字段 {key}"})
    if errors:
        return errors, warnings

    target = data["target"]
    execution = data["execution"]
    auth = data["authorization"]
    evidence = data["evidence"]
    route = data["tool_route"]

    kind = target.get("kind")
    host = target.get("host")
    if kind not in ALLOWED_KINDS:
        errors.append({"code": "invalid_target_kind", "message": f"非法 kind: {kind}"})
    if host not in {"local", "cloud"}:
        errors.append({"code": "invalid_host", "message": f"非法 host: {host}"})
    if route not in ALLOWED_ROUTES:
        errors.append({"code": "invalid_tool_route", "message": f"非法 tool_route: {route}"})
    if host == "cloud" and route != "cloud-farm":
        errors.append({"code": "kind_route_mismatch", "message": "云端设备必须走 cloud-farm 路线"})
    if host == "local" and route == "cloud-farm":
        errors.append({"code": "kind_route_mismatch", "message": "本地设备不能走 cloud-farm 路线"})
    if kind == "device" and host == "local" and route == "target-provisioning" and not target.get("usb_trust_verified"):
        warnings.append({"code": "device_without_tunnel", "message": "物理真机未记录 USB/CoreDevice 信任核验"})

    if execution.get("sync_only") is not True or execution.get("one_command_at_a_time") is not True:
        errors.append({"code": "background_execution", "message": "必须同步、单条执行，禁止后台或串联"})
    if execution.get("settle_policy") not in ALLOWED_SETTLE:
        errors.append({"code": "missing_settle_policy", "message": "缺少合规的 settle/wait 策略"})
    steps = execution.get("max_steps")
    retries = execution.get("max_retries_per_error")
    if not isinstance(steps, int) or isinstance(steps, bool) or not (1 <= steps <= 20):
        errors.append({"code": "budget_exceeded", "field": "max_steps", "message": "max_steps 需为 1..20"})
    if not isinstance(retries, int) or isinstance(retries, bool) or not (0 <= retries <= 2):
        errors.append({"code": "budget_exceeded", "field": "max_retries_per_error", "message": "max_retries_per_error 需为 0..2"})

    if not str(auth.get("stop_boundary") or "").strip():
        errors.append({"code": "missing_stop_boundary", "message": "必须写明停止边界"})
    if auth.get("owner_confirmed") is not True:
        errors.append({"code": "owner_not_confirmed", "message": "设备归属与授权未确认"})
    if auth.get("credentials_in_chat") is True:
        errors.append({"code": "credentials_in_chat", "message": "禁止在对话中传递密码/验证码/支付信息"})
    if auth.get("anti_detection") is True:
        errors.append({"code": "anti_detection", "message": "禁止反检测或风控对抗"})

    if evidence.get("screenshots") is not True or evidence.get("readonly_assertions") is not True:
        errors.append({"code": "insufficient_evidence", "message": "必须包含截图与只读断言要求"})
    if route == "vision-driven" and not execution.get("visual_model_configured"):
        warnings.append({"code": "vision_without_visual_model", "message": "视觉驱动路线未记录视觉定位模型配置"})

    for p in find_secrets(data):
        errors.append({"code": "secret_like_value", "message": f"疑似凭据泄露: {p}"})
    return errors, warnings


def base_sample():
    return {
        "task_id": "smoke-login-001",
        "target": {"platform": "android", "kind": "emulator", "runtime_kind": "phone", "host": "local"},
        "tool_route": "device-layer",
        "execution": {
            "sync_only": True,
            "one_command_at_a_time": True,
            "settle_policy": "settle_or_wait_stable",
            "max_steps": 12,
            "max_retries_per_error": 2,
        },
        "authorization": {"owner_confirmed": True, "stop_boundary": "确认支付前停止", "credentials_in_chat": False, "anti_detection": False},
        "evidence": {"screenshots": True, "readonly_assertions": True},
    }


def mutate(fn):
    d = base_sample()
    fn(d)
    return d


def selfcheck():
    checks = []
    errs, warns = validate(base_sample())
    checks.append(("good", len(errs) == 0 and len(warns) == 0, errs))
    cases = [
        ("invalid_target_kind", lambda d: d["target"].update(kind="tablet")),
        ("invalid_host", lambda d: d["target"].update(host="remote")),
        ("invalid_tool_route", lambda d: d.update(tool_route="magic")),
        ("kind_route_mismatch", lambda d: d.update(tool_route="cloud-farm")),
        ("background_execution", lambda d: d["execution"].update(one_command_at_a_time=False)),
        ("missing_settle_policy", lambda d: d["execution"].update(settle_policy="sleep")),
        ("budget_exceeded", lambda d: d["execution"].update(max_steps=99)),
        ("missing_stop_boundary", lambda d: d["authorization"].update(stop_boundary="")),
        ("owner_not_confirmed", lambda d: d["authorization"].update(owner_confirmed=False)),
        ("credentials_in_chat", lambda d: d["authorization"].update(credentials_in_chat=True)),
        ("anti_detection", lambda d: d["authorization"].update(anti_detection=True)),
        ("insufficient_evidence", lambda d: d["evidence"].update(screenshots=False)),
        ("secret_like_value", lambda d: d["authorization"].update(note="key=sk-abcdefghijklmnopqrst")),
    ]
    for code, fn in cases:
        e, _ = validate(mutate(fn))
        checks.append((code, any(x["code"] == code for x in e), e))
    _, w1 = validate(mutate(lambda d: d.update(tool_route="vision-driven")))
    checks.append(("warn:vision_without_visual_model", any(x["code"] == "vision_without_visual_model" for x in w1), []))
    ok = all(c[1] for c in checks)
    return {"selfcheck": "PASS" if ok else "FAIL", "cases": [{"expected": c[0], "hit": c[1]} for c in checks]}, 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="移动设备自动化任务清单门禁")
    ap.add_argument("--input", help="任务清单 JSON 路径")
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
        out = {"error": 1, "errors": [{"code": "unreadable_input", "message": str(e)}], "warnings": []}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 1
    errors, warnings = validate(data)
    out = {"error": len(errors), "warning": len(warnings), "errors": errors, "warnings": warnings}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 1 if args.strict and errors else 0


if __name__ == "__main__":
    sys.exit(main())
