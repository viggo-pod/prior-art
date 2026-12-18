#!/usr/bin/env python3
"""
vet_repo.py
===========
用于 prior-art 技能的候选方案客观元数据体检脚本（仅依赖 Python 标准库）。
支持批量查验 GitHub 仓库、PyPI 包与 npm 包的维护活性、归档状态、License 与依赖体量。

用法示例:
  python3 vet_repo.py gh:pallets/click pypi:click npm:zod
  python3 vet_repo.py https://github.com/astral-sh/ruff --json
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple


USER_AGENT = "prior-art-vet/1.0"
DEFAULT_TIMEOUT = 10


def _http_get_json(url: str, timeout: int = DEFAULT_TIMEOUT) -> Tuple[Optional[Any], Optional[str]]:
    """发送 HTTP GET 请求并解析 JSON，失败时返回错误信息。"""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw), None
    except urllib.error.HTTPError as exc:
        return None, f"HTTP {exc.code}: {exc.reason}"
    except urllib.error.URLError as exc:
        return None, f"URL error: {exc.reason}"
    except Exception as exc:
        return None, str(exc)


def _days_since(iso_ts: Optional[str]) -> Optional[int]:
    """计算 RFC3339 时间戳距今的天数。"""
    if not iso_ts:
        return None
    try:
        normalized = iso_ts.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = datetime.now(timezone.utc) - dt.astimezone(timezone.utc)
        return max(0, delta.days)
    except Exception:
        return None


def _parse_github_repo(target: str) -> Optional[str]:
    """从 gh:owner/repo 或 GitHub URL 中提取 owner/repo。"""
    if target.startswith("gh:"):
        slug = target[3:].strip().strip("/")
        if "/" in slug:
            parts = slug.split("/")
            return f"{parts[0]}/{parts[1]}"
        return None

    m = re.match(r"^https?://github\.com/([^/]+)/([^/#?]+?)(?:\.git)?(?:[/?#].*)?$", target.strip())
    if m:
        return f"{m.group(1)}/{m.group(2)}"
    return None


def _gh_api_json(endpoint: str, timeout: int = DEFAULT_TIMEOUT) -> Tuple[Optional[Any], Optional[str]]:
    """优先使用已认证的 gh CLI 调用 GitHub API，失败时回退到公开 HTTPS API。"""
    if shutil.which("gh"):
        try:
            proc = subprocess.run(
                ["gh", "api", endpoint],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return json.loads(proc.stdout), None
        except Exception:
            pass

    return _http_get_json(f"https://api.github.com/{endpoint.lstrip('/')}", timeout=timeout)


def vet_github(slug: str, timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
    """检查 GitHub 仓库活性、归档状态、License 与 Star 数。"""
    data, err = _gh_api_json(f"repos/{slug}", timeout=timeout)
    if err or not isinstance(data, dict):
        return {"target": f"gh:{slug}", "type": "github", "error": err or "invalid response"}

    pushed_at = data.get("pushed_at")
    days_ago = _days_since(pushed_at)
    license_info = data.get("license") or {}
    archived = bool(data.get("archived", False))

    flags: List[str] = []
    if archived:
        flags.append("ARCHIVED")
    if days_ago is not None and days_ago > 540:
        flags.append(f"STALE_{days_ago}D")
    if not license_info.get("spdx_id") or license_info.get("spdx_id") == "NOASSERTION":
        flags.append("LICENSE_UNCLEAR")

    return {
        "target": f"gh:{slug}",
        "type": "github",
        "name": data.get("full_name"),
        "description": data.get("description"),
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "open_issues": data.get("open_issues_count"),
        "archived": archived,
        "license": license_info.get("spdx_id") or "NONE",
        "language": data.get("language"),
        "pushed_at": pushed_at,
        "days_since_push": days_ago,
        "homepage": data.get("homepage") or data.get("html_url"),
        "flags": flags,
    }


def vet_pypi(pkg: str, timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
    """检查 PyPI 包的最新版本、发布时间、License 与声明依赖数。"""
    safe_pkg = urllib.parse.quote(pkg.strip())
    data, err = _http_get_json(f"https://pypi.org/pypi/{safe_pkg}/json", timeout=timeout)
    if err or not isinstance(data, dict):
        return {"target": f"pypi:{pkg}", "type": "pypi", "error": err or "invalid response"}

    info = data.get("info") or {}
    version = info.get("version")
    releases = data.get("releases") or {}
    latest_files = releases.get(version) or []
    upload_time = latest_files[0].get("upload_time_iso_8601") if latest_files else None
    days_ago = _days_since(upload_time)
    requires_dist = info.get("requires_dist") or []
    yanked = bool(info.get("yanked", False))

    # 兼容 PEP 639 (license_expression) 与传统 license / classifiers 字段
    license_val = info.get("license_expression") or info.get("license")
    if not license_val:
        for clf in info.get("classifiers") or []:
            if clf.startswith("License :: "):
                license_val = clf.split("::")[-1].strip()
                break

    flags: List[str] = []
    if yanked:
        flags.append("YANKED")
    if days_ago is not None and days_ago > 540:
        flags.append(f"STALE_{days_ago}D")
    if len(requires_dist) > 15:
        flags.append(f"HEAVY_DEPS_{len(requires_dist)}")

    return {
        "target": f"pypi:{pkg}",
        "type": "pypi",
        "name": info.get("name"),
        "version": version,
        "summary": info.get("summary"),
        "license": license_val or "UNKNOWN",
        "requires_python": info.get("requires_python"),
        "declared_deps_count": len(requires_dist),
        "upload_time": upload_time,
        "days_since_release": days_ago,
        "yanked": yanked,
        "flags": flags,
    }


def vet_npm(pkg: str, timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
    """检查 npm 包的最新版本、发布时间、废弃标记、License 与直接依赖数。"""
    encoded = urllib.parse.quote(pkg.strip(), safe="@/")
    data, err = _http_get_json(f"https://registry.npmjs.org/{encoded}", timeout=timeout)
    if err or not isinstance(data, dict):
        return {"target": f"npm:{pkg}", "type": "npm", "error": err or "invalid response"}

    dist_tags = data.get("dist-tags") or {}
    latest = dist_tags.get("latest")
    versions = data.get("versions") or {}
    latest_meta = versions.get(latest) or {}
    time_map = data.get("time") or {}
    release_time = time_map.get(latest)
    days_ago = _days_since(release_time)
    deps = latest_meta.get("dependencies") or {}
    deprecated = latest_meta.get("deprecated")

    flags: List[str] = []
    if deprecated:
        flags.append("DEPRECATED")
    if days_ago is not None and days_ago > 540:
        flags.append(f"STALE_{days_ago}D")
    if len(deps) > 15:
        flags.append(f"HEAVY_DEPS_{len(deps)}")

    return {
        "target": f"npm:{pkg}",
        "type": "npm",
        "name": data.get("name"),
        "version": latest,
        "description": data.get("description"),
        "license": latest_meta.get("license") or data.get("license") or "UNKNOWN",
        "direct_deps_count": len(deps),
        "deprecated": deprecated,
        "release_time": release_time,
        "days_since_release": days_ago,
        "flags": flags,
    }


def parse_target(raw: str, timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
    """根据前缀或 URL 路由到对应体检器。"""
    s = raw.strip()
    gh_slug = _parse_github_repo(s)
    if gh_slug:
        return vet_github(gh_slug, timeout=timeout)
    if s.startswith("pypi:"):
        return vet_pypi(s[5:], timeout=timeout)
    if s.startswith("npm:"):
        return vet_npm(s[4:], timeout=timeout)
    return {
        "target": raw,
        "type": "unknown",
        "error": "Unsupported target format. Use gh:owner/repo, https://github.com/owner/repo, pypi:pkg, or npm:pkg.",
    }


def format_markdown(results: List[Dict[str, Any]]) -> str:
    """将检查结果格式化为紧凑的 Markdown 摘要表。"""
    lines = [
        "| Target | Version / Stars | Updated (Days Ago) | License | Deps / Issues | Risk Flags |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in results:
        if "error" in r:
            lines.append(f"| `{r['target']}` | ERROR | - | - | - | `{r['error']}` |")
            continue

        rtype = r.get("type")
        if rtype == "github":
            metric = f"★ {r.get('stars')}"
            days = r.get("days_since_push")
            extra = f"issues: {r.get('open_issues')}"
        elif rtype == "pypi":
            metric = f"v{r.get('version')}"
            days = r.get("days_since_release")
            extra = f"deps: {r.get('declared_deps_count')}"
        else:
            metric = f"v{r.get('version')}"
            days = r.get("days_since_release")
            extra = f"deps: {r.get('direct_deps_count')}"

        flags = ", ".join(r.get("flags") or []) or "OK"
        days_str = f"{days}d" if days is not None else "-"
        lines.append(
            f"| `{r['target']}` | {metric} | {days_str} | {r.get('license')} | {extra} | {flags} |"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Vet GitHub repos, PyPI packages, and npm packages for prior-art evaluation."
    )
    parser.add_argument(
        "targets",
        nargs="+",
        help="Targets in gh:owner/repo, GitHub URL, pypi:name, or npm:name format.",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of Markdown table.")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="HTTP timeout in seconds.")
    args = parser.parse_args()

    results = [parse_target(t, timeout=args.timeout) for t in args.targets]
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
