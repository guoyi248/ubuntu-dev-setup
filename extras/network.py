"""Opt-in, small GET probes for the app manifest. No installation or privilege changes."""

import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from urllib.parse import urlsplit

from extras import apps, menu


def probe(app):
    request = urllib.request.Request(app.url, headers={"Range": "bytes=0-0"})
    try:
        with urllib.request.build_opener(apps.SecureRedirect).open(
            request, timeout=15
        ) as response:
            if response.status not in (200, 206):
                return f"HTTP {response.status}"
            if not response.read(1):
                return "响应为空"
            if "text/html" in response.headers.get("Content-Type", "").lower():
                return "返回网页，可能需要浏览器下载"
            if response.status == 206:
                match = re.fullmatch(
                    r"bytes 0-\d+/(\d+)", response.headers.get("Content-Range", "")
                )
                if not match:
                    return "分段响应异常"
                length = match[1]
            else:
                length = response.headers.get("Content-Length")
            if length and int(length) != app.size:
                return "大小与清单不符，可能已换版"
    except urllib.error.HTTPError as exc:
        return f"HTTP {exc.code}"
    except (OSError, HTTPException, ValueError) as exc:
        return f"连接或响应异常（{type(exc).__name__}）"
    return None


def check():
    print("仅探测厂商下载入口，沿用当前网络和代理，不安装软件。", flush=True)
    entries = [(i, apps.APPS[k]) for i, k in enumerate(menu.KEYS, 1) if k in apps.APPS]
    errors = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = pool.map(probe, (app for _, app in entries))
        for (number, app), problem in zip(entries, results):
            errors += int(problem is not None)
            print(
                f"[{number:02d}] {app.label} · {urlsplit(app.url).hostname} · "
                f"{problem or '可连接'}",
                flush=True,
            )
    print(f"{len(entries)} 项中有 {errors} 项异常。未验证完整文件、依赖或安装结果。")
    print("不覆盖 APT、Snap、Docker 镜像、npm 和编辑器插件。")
    if errors:
        print(
            "可以跳过异常项，或把对应版本的原始安装包放到 go.pyz 旁的 packages 目录。"
        )
    return int(bool(errors))
