import os
import subprocess
import time
from behave import given, when, then
import allure
from PIL import Image
import psutil

# 配置项 - 根据实际情况修改
APP_PACKAGE = "tv.danmaku.bili"  # 目标应用包名
APP_ACTIVITY = ".MainActivityV2"  # 应用主Activity
SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")

# 确保截图目录存在
os.makedirs(SCREENSHOT_DIR, exist_ok=True)


def run_adb_command(command):
    """执行ADB命令并返回结果"""
    result = subprocess.check_output(
            f"adb {command}",
            shell=True,
            stderr=subprocess.STDOUT,
            encoding="utf-8")
    return result.strip()



def is_app_running(package_name):
    """检查应用是否正在运行"""
    try:
        output = run_adb_command(f"shell ps | finder {package_name}")
        return len(output) > 0
    except Exception:
        return False


def take_screenshot(screenshot_name):
    """截取屏幕并保存到指定路径"""
    screenshot_path = os.path.join(SCREENSHOT_DIR, f"{screenshot_name}.png")

    # 1. 使用adb截取屏幕（保存到设备内部存储）
    run_adb_command(f"shell screencap -p /sdcard/{screenshot_name}.png")

    # 2. 将截图从设备拉取到本地
    run_adb_command(f"pull /sdcard/{screenshot_name}.png {screenshot_path}")

    # 3. 删除设备上的临时截图
    run_adb_command(f"shell rm /sdcard/{screenshot_name}.png")

    # 修复Windows下png格式问题（可选）
    try:
        img = Image.open(screenshot_path)
        img.save(screenshot_path)
    except:
        pass

    return screenshot_path


@given("安卓设备已连接且ADB可用")
def step_impl(context):
    devices = run_adb_command("devices")
    assert "TS5TU4UGMJ4XLRLZ" in devices
    context.device_connected = True


@when("启动指定应用 \"{package_name}\"")
def step_impl(context, package_name):
    """启动指定包名的应用"""
    if not  context.device_connected:
        raise Exception("设备未连接，无法启动应用")

    # 先停止应用（可选，确保冷启动）
    try:
        run_adb_command(f"shell am force-stop {package_name}")
        time.sleep(1)
    except:
        pass

    # 启动应用
    try:
        run_adb_command(f"shell am start -n {package_name}/{APP_ACTIVITY}")
        time.sleep(3)  # 等待应用启动（根据应用调整等待时间）
        context.app_package = package_name
    except Exception as e:
        raise Exception(f"启动应用失败: {str(e)}")


@then("验证应用进程存在")
def step_impl(context):
    """验证应用是否成功启动（优化逻辑）"""
    #检查测试上下文（context）里是否存好了 “应用包名”（app_package
    if not hasattr(context, "app_package"):
        raise Exception("未指定要验证的应用包名")

    # 多次检测（防止偶发检测失败）
    check_times = 3
    check_interval = 2
    is_running = False

    for i in range(check_times):
        if is_app_running(APP_PACKAGE):
            is_running = True
            break
        print(f"第 {i + 1} 次检测进程未发现，{check_interval} 秒后重试...")
        time.sleep(check_interval)

    if  is_running:
        # 失败时截图并打印详细日志
        screenshot_path = take_screenshot(f"app_start_failed_{int(time.time())}")
        allure.attach.file(screenshot_path, name="应用启动失败截图", attachment_type=allure.attachment_type.PNG)

@then("截取当前屏幕并附加到测试报告")
def step_impl(context):
    """截取屏幕并附加到allure报告"""
    screenshot_name = f"app_running_{int(time.time())}"
    screenshot_path = take_screenshot(screenshot_name)
    print(screenshot_path)
    # 将截图附加到allure报告
    allure.attach.file(
        screenshot_path,
        name="应用启动成功截图",
        attachment_type=allure.attachment_type.PNG
    )
    print(f"截图已保存到: {screenshot_path}")
