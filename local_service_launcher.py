# -*- coding: utf-8 -*-
"""本地服务启动器：复用 PyCharm 运行配置里的环境变量启动 Engine / Worker / Beat。

仅本地使用，不进入版本库。
用法：python local_service_launcher.py engine|worker|beat
"""
import os
import shlex
import subprocess
import sys
import xml.etree.ElementTree as ET

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUN_CONFIG_DIR = os.path.join(BASE_DIR, ".idea", "runConfigurations")

CONFIG_FILES = {
    "interface": "1__Interface__8000_.xml",
    "engine": "2__Engine__8001_.xml",
    "worker": "3__Celery_Worker.xml",
    "beat": "4__Celery_Beat.xml",
}


def _parse_config(filename):
    tree = ET.parse(os.path.join(RUN_CONFIG_DIR, filename))
    root = tree.getroot()
    envs = {}
    options = {}
    for env in root.iter("env"):
        envs[env.attrib["name"]] = env.attrib.get("value", "")
    for option in root.iter("option"):
        options[option.attrib.get("name")] = option.attrib.get("value", "")
    return envs, options


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in CONFIG_FILES:
        print("usage: python local_service_launcher.py [interface|engine|worker|beat]")
        return 2
    mode = sys.argv[1]
    interface_envs, _ = _parse_config(CONFIG_FILES["interface"])
    target_envs, options = _parse_config(CONFIG_FILES[mode])

    env = os.environ.copy()
    env.update(interface_envs)
    env.update(target_envs)

    python_exe = options.get("SDK_HOME") or r"D:\program\env\bkflow_env_py311\Scripts\python.exe"
    script = options.get("SCRIPT_NAME", "manage.py").replace("$PROJECT_DIR$", BASE_DIR)
    params = options.get("PARAMETERS", "")
    args = [python_exe, script] + shlex.split(params.replace("$PROJECT_DIR$", BASE_DIR))
    if not os.path.exists(script):
        script = os.path.join(BASE_DIR, script)
        args = [python_exe, script] + shlex.split(params.replace("$PROJECT_DIR$", BASE_DIR))
    print(f"[local_service_launcher] mode={mode} python={python_exe} args={args}", flush=True)
    return subprocess.call(args, env=env, cwd=BASE_DIR)


if __name__ == "__main__":
    sys.exit(main())
