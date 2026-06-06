"""
GEE Developer Skill — Local Environment Checker

借鉴自 sadassimov/geemu-skill/scripts/check_local_environment.py
适配: 添加 quick_init helper + Accept 简化的 JSON 输出

Usage:
    python scripts/check_local_environment.py --project ee-your-project
    python scripts/check_local_environment.py --project ee-your-project --json
"""

from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import json
import os
import sys
from pathlib import Path
from typing import Any


def import_status(module_name: str, package_name: str | None = None) -> dict[str, Any]:
    status: dict[str, Any] = {"installed": False, "version": None, "error": None}
    try:
        module = importlib.import_module(module_name)
        status["installed"] = True
        status["version"] = getattr(module, "__version__", None)
        if status["version"] is None and package_name:
            try:
                status["version"] = importlib.metadata.version(package_name)
            except importlib.metadata.PackageNotFoundError:
                status["version"] = None
    except Exception as exc:
        status["error"] = f"{type(exc).__name__}: {exc}"
    return status


def earthengine_credentials() -> dict[str, Any]:
    candidates = [
        Path.home() / ".config" / "earthengine" / "credentials",
    ]
    existing = [str(p) for p in candidates if p.exists()]
    return {
        "found": bool(existing),
        "paths": existing,
        "checked": [str(p) for p in candidates],
    }


def cloud_project(cli_project: str | None) -> dict[str, Any]:
    if cli_project and cli_project != "PROJECT_ID":
        return {"configured": True, "value": cli_project, "source": "--project"}
    for name in ["EE_PROJECT", "GOOGLE_CLOUD_PROJECT", "EE_PROJECT_ID"]:
        value = os.environ.get(name)
        if value and value != "PROJECT_ID":
            return {"configured": True, "value": value, "source": name}
    return {
        "configured": False,
        "value": None,
        "source": None,
        "hint": "Provide --project PROJECT_ID or set EE_PROJECT env var.",
    }


def network_proxy() -> dict[str, Any]:
    """检查代理环境变量（受限网络是中国 GEE 用户的最大障碍）"""
    proxies = {}
    for key in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY"]:
        if os.environ.get(key):
            proxies[key] = os.environ[key]
    return {
        "configured": bool(proxies),
        "proxies": proxies,
        "hint": "If in restricted network, set HTTPS_PROXY=http://your-proxy:port" if not proxies else None,
    }


def geemap_helpers() -> dict[str, Any]:
    try:
        geemap = importlib.import_module("geemap")
    except Exception as exc:
        return {"available": False, "error": f"{type(exc).__name__}: {exc}", "helpers": {}}
    helpers = {
        "shp_to_ee": hasattr(geemap, "shp_to_ee"),
        "geojson_to_ee": hasattr(geemap, "geojson_to_ee"),
        "gdf_to_ee": hasattr(geemap, "gdf_to_ee"),
    }
    return {"available": all(helpers.values()), "error": None, "helpers": helpers}


def ee_init_test(project: str | None) -> dict[str, Any]:
    """尝试 ee.Initialize() — 不通过则报告错误"""
    result = {"attempted": True, "initialized": False, "error": None}
    try:
        ee = importlib.import_module("ee")
        ee.Initialize(project=project)
        # 真实在线检查
        result["asset_roots_count"] = len(ee.data.getAssetRoots())
        result["initialized"] = True
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def full_check(project: str | None) -> dict[str, Any]:
    """完整环境检查"""
    return {
        "ee": import_status("ee", "earthengine-api"),
        "geemap": import_status("geemap", "geemap"),
        "credentials": earthengine_credentials(),
        "project": cloud_project(project),
        "network_proxy": network_proxy(),
        "geemap_helpers": geemap_helpers(),
        "ee_initialize": ee_init_test(project) if project and project != "PROJECT_ID" else {"attempted": False, "reason": "no project"},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check GEE Python development environment")
    parser.add_argument("--project", default=None, help="GEE Cloud Project ID")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    result = full_check(args.project)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    # 人类可读输出
    print("=" * 60)
    print("GEE Python Environment Check")
    print("=" * 60)

    # ee
    ee = result["ee"]
    print(f"\n[{'✅' if ee['installed'] else '❌'}] earthengine-api: {ee['version'] or 'NOT INSTALLED'}")
    if ee["error"]:
        print(f"   Error: {ee['error']}")

    # geemap
    gm = result["geemap"]
    print(f"[{'✅' if gm['installed'] else '❌'}] geemap: {gm['version'] or 'NOT INSTALLED'}")
    if gm["error"]:
        print(f"   Error: {gm['error']}")
    elif result["geemap_helpers"]["available"]:
        print(f"   Helpers: shp_to_ee, geojson_to_ee, gdf_to_ee ✅")

    # credentials
    creds = result["credentials"]
    print(f"\n[{'✅' if creds['found'] else '❌'}] EE Credentials: {creds['paths'] or 'NOT FOUND'}")

    # project
    proj = result["project"]
    print(f"[{'✅' if proj['configured'] else '❌'}] Cloud Project: {proj['value'] or 'NOT CONFIGURED'}")
    if proj["hint"]:
        print(f"   Hint: {proj['hint']}")

    # proxy
    proxy = result["network_proxy"]
    print(f"[{'✅' if proxy['configured'] else '⚠️ '}] Network Proxy: {'configured' if proxy['configured'] else 'not set'}")
    if proxy["hint"]:
        print(f"   Hint: {proxy['hint']}")

    # init
    init = result["ee_initialize"]
    if init["attempted"]:
        if init["initialized"]:
            print(f"\n[✅] ee.Initialize() OK (asset roots: {init['asset_roots_count']})")
        else:
            print(f"\n[❌] ee.Initialize() FAILED")
            print(f"   Error: {init['error']}")
            print(f"\n   诊断顺序:")
            print(f"   1. 网络受限？→ 设置 HTTPS_PROXY")
            print(f"   2. 缺凭证？→ earthengine authenticate")
            print(f"   3. 其他 → 查 https://code.earthengine.google.com")
    else:
        print(f"\n[⏸️ ] ee.Initialize() 未测试: {init.get('reason', 'unknown')}")

    print()
    return 0 if result["ee"]["installed"] else 1


if __name__ == "__main__":
    sys.exit(main())
