Feature: 安卓应用打开功能测试
  测试指定安卓应用能否正常启动

  Scenario: 启动目标应用并验证
    Given 安卓设备已连接且ADB可用
    When 启动指定应用 "tv.danmaku.bili"
    Then 验证应用进程存在
    And 截取当前屏幕并附加到测试报告