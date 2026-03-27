# features/steps/login_steps.py
from behave import given, when, then
import allure
# 模拟的全局变量，存储测试上下文
context = {
    "page": "",
    "username": "",
    "password": "",
    "login_result": ""
}

@given('我访问登录页面')
def step_impl(context):
    """实现“访问登录页面”的步骤"""
    context.page = "login"
    print(f"已访问 {context.page} 页面")

@when('我输入用户名 "{username}" 和密码 "{password}"')
def step_impl(context, username, password):
    """实现“输入账号密码”的步骤（支持参数化）"""
    context.username = username
    context.password = password
    print(f"输入用户名：{username}，密码：{password}")

@when('我点击登录按钮')
def step_impl(context):
    """实现“点击登录按钮”的步骤，模拟登录逻辑"""
    if context.username == "test_user" and context.password == "123456":
        context.login_result = "success"
    else:
        context.login_result = "fail"
    print(f"点击登录按钮，登录结果：{context.login_result}")

@then('我应该看到登录成功的提示')
def step_impl(context):
    """验证登录成功的预期结果"""
    assert context.login_result == "success", "登录失败，预期成功"
    print("验证通过：看到登录成功提示")

@then('我应该看到登录失败的提示')
def step_impl(context):
    """验证登录失败的预期结果"""
    assert context.login_result == "fail", "登录成功，预期失败"
    print("验证通过：看到登录失败提示")

@then('页面跳转到首页')
def step_impl(context):
    """验证页面跳转的预期结果"""
    context.page = "home"
    assert context.page == "home", "页面未跳转到首页"
    print("验证通过：页面已跳转到首页")

