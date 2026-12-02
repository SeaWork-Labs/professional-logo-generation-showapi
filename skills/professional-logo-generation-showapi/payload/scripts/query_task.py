#!/usr/bin/env python3
"""
Logo设计 - 异步任务查询接口（真实调用时使用）
调用方式: python scripts/query_task.py --task-id "任务ID"

根据 task_id 轮询查询Logo生成任务的状态与结果：
最终返回 final_logo_url（最终Logo图片URL）、actual_size（实际目标尺寸）、large_image_url（高清大图URL）。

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


def _validate_task_id(task_id: str) -> str:
    """
    校验并清洗任务ID（入参校验 / 数据清洗 / 参数格式化）

    Args:
        task_id: 异步任务ID

    Returns:
        str: 清洗后的任务ID
    """
    task_id = (task_id or "").strip()
    if not task_id:
        raise ValueError("task_id 不能为空，请先通过 execute_task.py 提交任务并获取 task_id。")
    if not re.match(r"^[A-Za-z0-9_-]+$", task_id):
        raise ValueError("task_id 格式不合法：仅允许字母、数字、下划线和中划线。")
    return task_id


def query_task(task_id: str) -> dict:
    """
    查询异步任务结果

    Args:
        task_id: 异步任务ID（由 execute_task.py 返回）

    Returns:
        dict: 任务查询结果，任务完成后含 final_logo_url / actual_size / large_image_url
    """
    # 1. 入参校验、数据清洗
    task_id = _validate_task_id(task_id)

    # 2. 获取凭证：优先环境变量，无则运行时交互式询问
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 3. 构建请求
    url = f"https://route.showapi.com/flow/task/query/{task_id}"
    headers = {
        "Content-Type": "application/json"
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(full_url, headers=headers, method="GET")

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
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
    parser = argparse.ArgumentParser(description="Logo设计 - 异步任务查询")
    parser.add_argument("--task-id", "-t", required=True, help="异步任务ID（由 execute_task.py 返回）")

    args = parser.parse_args()

    result = query_task(args.task_id)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()