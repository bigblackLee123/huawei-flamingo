# 使用 Google Chrome MCP 辅助测试

## 什么是 Chrome MCP？

Chrome MCP 是一个 Model Context Protocol 服务器，可以让 AI 助手控制 Chrome 浏览器，帮助我们：
- 自动发现页面元素
- 生成准确的选择器
- 测试交互逻辑
- 调试自动化问题

## 安装 Chrome MCP

### 方式 1: 通过 Kiro Powers（推荐）

1. 在 Kiro 中打开 Powers 面板
2. 搜索 "Chrome" 或 "Browser"
3. 安装 Chrome MCP Power

### 方式 2: 手动配置

在 `.kiro/settings/mcp.json` 中添加：

```json
{
  "mcpServers": {
    "chrome": {
      "command": "npx",
      "args": ["-y", "@executeautomation/chrome-mcp"],
      "disabled": false
    }
  }
}
```

## 使用 Chrome MCP 辅助 Step 2

当 Step 2 自动识别元素失败时，可以使用 Chrome MCP：

### 1. 启动 Chrome MCP

在 Kiro 中说：
```
请使用 Chrome MCP 打开 https://musicflamingo.org/
```

### 2. 识别文件上传元素

```
请在页面中找到文件上传按钮或输入框，并告诉我它的选择器
```

### 3. 识别 Prompt 输入框

```
请找到用于输入 prompt 或问题的文本框，并告诉我它的选择器
```

### 4. 识别提交按钮

```
请找到提交或分析按钮，并告诉我它的选择器
```

### 5. 识别结果显示区域

```
请找到显示分析结果的区域，并告诉我它的选择器
```

### 6. 更新配置

将 Chrome MCP 找到的选择器更新到 `element_config.json`：

```json
{
  "file_upload": "input[type='file']",
  "prompt_input": "textarea#prompt",
  "submit_button": "button.analyze-btn",
  "result_area": "div.result-container",
  "loading_indicator": "div.loading-spinner"
}
```

## 使用 Chrome MCP 辅助 Step 3

如果上传过程出现问题：

### 1. 模拟上传流程

```
请帮我在 musicflamingo.org 上传一个音频文件并观察发生了什么
```

### 2. 检查错误

```
上传后页面有什么变化？是否有错误提示？
```

### 3. 等待结果

```
提交后页面显示了什么？结果在哪里显示？
```

## 常见问题

### Q: Chrome MCP 无法连接？

A: 检查 MCP 服务器状态：
- 在 Kiro 中查看 MCP Server 面板
- 确认 Chrome MCP 状态为 "Running"
- 尝试重启 MCP 服务器

### Q: 找不到元素？

A: 可能原因：
- 页面还在加载中
- 元素在 iframe 中
- 元素是动态生成的
- 需要先点击某个按钮才会出现

### Q: 选择器不稳定？

A: 建议：
- 使用 ID 选择器（最稳定）
- 使用 data-* 属性
- 避免使用 class（可能会变化）
- 使用 aria-label 或 role 属性

## 调试技巧

### 1. 截图对比

让 Chrome MCP 在每个步骤截图：
```
请在上传前、上传后、提交后分别截图
```

### 2. 控制台日志

检查浏览器控制台：
```
请查看浏览器控制台是否有错误信息
```

### 3. 网络请求

监控网络请求：
```
请监控上传和提交时的网络请求
```

## 示例对话

```
User: 请使用 Chrome MCP 帮我分析 musicflamingo.org 的页面结构

AI: 好的，我来帮你分析。
[使用 Chrome MCP 打开页面]
我发现页面有以下关键元素：
1. 文件上传: input[type="file"]#audio-upload
2. Prompt 输入: textarea.prompt-input
3. 提交按钮: button.submit-btn
4. 结果区域: div#analysis-result

User: 太好了！请帮我测试上传一个音频文件

AI: [使用 Chrome MCP 上传文件]
上传成功！页面显示 "Processing..." 
等待结果中...
[30秒后]
结果已显示在 div#analysis-result 中

User: 完美！请把这些选择器保存到配置文件

AI: [更新 element_config.json]
已保存！你现在可以运行 step3_single_upload.py 了
```

## 下一步

完成 Chrome MCP 辅助后：
1. 验证 `element_config.json` 中的选择器
2. 重新运行 `step2_element_detection.py` 验证
3. 继续运行 `step3_single_upload.py`
