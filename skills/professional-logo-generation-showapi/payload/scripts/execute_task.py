#!/usr/bin/env python3
"""
Logo设计 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --theme "科技感星球" --color "蓝色与银色" --size "256x512"

根据用户提供的主题、色彩和尺寸要求，异步提交Logo生成任务：
自动构建专业Logo提示词，计算等比例放大尺寸生成高清大图，最后精准缩放至目标尺寸。

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import re
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    theme: str,
    color: str,
    size: str = "256x256",
    mode: str = "async"
) -> dict:
    """
    执行 Logo 设计生成任务

    Args:
        theme: Logo的核心元素、风格、意象描述（必填），如"科技感星球"
        color: Logo的主色调或颜色指令（必填），如"蓝色与银色"
        size: 用户期望的最终Logo像素尺寸，格式为宽x高，默认 256x256
        mode: 调用模式 async 或 sync，本技能推荐/强制 async

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应（异步模式含 task_id）
    """
    # 0. 入参校验与数据清洗
    theme = (theme or "").strip()
    color = (color or "").strip()
    size = (size or "").strip()

    if not theme:
        raise ValueError("theme 不能为空：请描述 Logo 的核心元素、风格、意象。")
    if not color:
        raise ValueError("color 不能为空：请描述 Logo 的主色调或颜色指令。")
    if not size:
        size = "256x256"

    # 统一「宽x高」格式（去空格、统一小写x），并校验
    size_clean = size.replace(" ", "").replace("X", "x")
    if not re.match(r"^\d+x\d+$", size_clean):
        raise ValueError("size 格式不合法：请使用「宽x高」格式，如 256x512。")
    size = size_clean

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6a38f3773c51f2dc1a031877"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（对应工作流入参：theme / color / size）
    payload = {
        "theme": theme,
        "color": color,
        "size": size
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="Logo设计 - 执行任务")
    parser.add_argument("--theme", "-t", required=True, help="Logo的核心元素、风格、意象描述，如：科技感星球")
    parser.add_argument("--color", "-c", required=True, help="Logo的主色调或颜色指令，如：蓝色与银色")
    parser.add_argument("--size", "-s", default="256x256", help="期望的最终Logo像素尺寸，格式宽x高，默认256x256")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync", help="使用异步模式（推荐，仅返回task_id）")

    args = parser.parse_args()

    result = execute_task(
        theme=args.theme,
        color=args.color,
        size=args.size,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()