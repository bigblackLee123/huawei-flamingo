# 先验测试 (Pilot Tests)

## 目标

在运行完整自动化流程之前，分步测试每个组件，确保：
1. 浏览器自动化能正常访问 musicflamingo.org
2. 文件上传功能正常
3. 结果提取准确
4. 数据处理流程无误

## 测试步骤

### Step 1: 浏览器访问测试
测试能否正常访问 Music Flamingo 网站

```bash
python step1_browser_access.py
```

**预期结果**: 
- 成功打开网站
- 截图保存到 `screenshots/step1_homepage.png`
- 打印页面标题

### Step 2: 页面元素识别
识别上传按钮、输入框等关键元素

```bash
python step2_element_detection.py
```

**预期结果**:
- 找到文件上传元素
- 找到 prompt 输入框
- 找到提交按钮
- 找到结果显示区域

### Step 3: 单个音频上传测试
上传一个测试音频文件

```bash
python step3_single_upload.py
```

**预期结果**:
- 成功上传音频
- 等待处理完成
- 获取识别结果
- 保存结果到 `results/step3_result.json`

### Step 4: 结果解析测试
测试从响应中提取流派信息

```bash
python step4_result_parsing.py
```

**预期结果**:
- 正确解析流派
- 处理各种响应格式
- 错误处理

### Step 5: 批量处理测试
测试处理多个音频文件

```bash
python step5_batch_processing.py
```

**预期结果**:
- 处理 5 个音频文件
- 计算准确率
- 生成报告

### Step 6: 完整流程测试
运行完整的自动化流程

```bash
python step6_full_pipeline.py
```

**预期结果**:
- 加载数据集
- 批量上传和识别
- 计算准确率
- 生成完整报告

## 使用 Google Chrome MCP

我们将使用 Google Chrome MCP 来辅助浏览器自动化测试。

### 配置 MCP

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

### MCP 辅助测试

MCP 可以帮助我们：
1. 自动发现页面元素
2. 生成选择器
3. 测试交互逻辑
4. 调试问题

## 测试数据

使用 GTZAN 数据集中的样本：
- `datasets/gtzan/train/` 中选择 5 个不同流派的音频
- 确保覆盖所有流派

## 故障排除

### 浏览器无法启动
```bash
# 安装 Playwright 浏览器
playwright install chromium
```

### 元素找不到
- 使用浏览器开发者工具检查元素
- 更新选择器
- 增加等待时间

### 上传失败
- 检查文件路径
- 检查文件大小限制
- 检查网络连接

## 测试记录

| 步骤 | 状态 | 时间 | 备注 |
|------|------|------|------|
| Step 1 | ⏳ | - | 待测试 |
| Step 2 | ⏳ | - | 待测试 |
| Step 3 | ⏳ | - | 待测试 |
| Step 4 | ⏳ | - | 待测试 |
| Step 5 | ⏳ | - | 待测试 |
| Step 6 | ⏳ | - | 待测试 |

## 相关文档

- [Chrome MCP 使用指南](../../docs/guides/CHROME_MCP_GUIDE.md)
- [手动元素检测指南](../../docs/guides/MANUAL_ELEMENT_DETECTION.md)
- [SALAMI 测试指南](../../docs/guides/SALAMI_TEST_GUIDE.md)
- [SALAMI 标注说明](../../docs/references/SALAMI_ANNOTATION_GUIDE.md)
- [文档索引](../../docs/INDEX.md)
