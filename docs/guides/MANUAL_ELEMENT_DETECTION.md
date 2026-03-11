# 手动元素识别指南

## 背景

Music Flamingo 的 Demo 托管在 Hugging Face Spaces 上，使用 Gradio 框架。由于页面加载较慢且结构复杂，建议手动识别元素。

## 步骤

### 1. 打开 Demo 页面

在浏览器中访问: https://huggingface.co/spaces/nvidia/Music-Flamingo

### 2. 打开开发者工具

- Chrome/Edge: 按 `F12` 或 `Cmd+Option+I` (Mac)
- Firefox: 按 `F12` 或 `Cmd+Option+I` (Mac)

### 3. 识别关键元素

使用开发者工具的"选择元素"功能（点击左上角的箭头图标），然后点击页面上的元素。

#### 需要识别的元素：

1. **文件上传按钮/区域**
   - 通常显示为 "Upload" 或 "Choose File"
   - 在开发者工具中查看其选择器
   - 记录: `id`, `class`, 或其他唯一标识

2. **Prompt 输入框**
   - 用于输入问题或指令的文本框
   - 可能是 `<textarea>` 或 `<input>`
   - 记录其选择器

3. **提交/运行按钮**
   - 通常显示为 "Submit", "Run", "Generate" 等
   - 记录其选择器

4. **结果显示区域**
   - 显示模型输出的区域
   - 可能是 `<div>`, `<pre>`, 或其他容器
   - 记录其选择器

### 4. 记录选择器

对于每个元素，记录以下信息：

```
元素类型: [button/input/textarea/div]
选择器类型: [id/class/xpath/css]
选择器值: [具体的选择器]
```

### 5. 填写配置文件

将识别到的选择器填入 `element_config.json`:

```json
{
  "demo_url": "https://huggingface.co/spaces/nvidia/Music-Flamingo",
  "file_upload": "input[type='file']#component-xxx",
  "prompt_input": "textarea#component-yyy",
  "submit_button": "button.submit-btn",
  "result_area": "div#component-zzz",
  "loading_indicator": "div.loading",
  "notes": {
    "framework": "Gradio",
    "iframe": "可能在 iframe 中",
    "identified_date": "2026-03-11"
  }
}
```

## Gradio 常见模式

Gradio 应用通常有以下特点：

### 文件上传
```html
<input type="file" id="component-X" class="...">
<!-- 或 -->
<button class="upload-button">Upload File</button>
```

### 文本输入
```html
<textarea id="component-Y" placeholder="Enter your prompt..."></textarea>
```

### 提交按钮
```html
<button class="primary">Submit</button>
<!-- 或 -->
<button id="component-Z">Run</button>
```

### 结果显示
```html
<div class="output">
  <pre>结果内容</pre>
</div>
```

## 提示

1. **Gradio 组件 ID**: Gradio 自动生成的 ID 通常是 `component-X` 格式
2. **iframe**: 如果 Demo 在 iframe 中，需要先切换到 iframe
3. **动态加载**: 某些元素可能在交互后才出现
4. **等待时间**: 提交后可能需要等待较长时间（1-2分钟）

## 示例配置

基于典型的 Gradio 应用，配置可能类似：

```json
{
  "demo_url": "https://huggingface.co/spaces/nvidia/Music-Flamingo",
  "iframe_selector": "iframe",
  "file_upload": "input[type='file']",
  "prompt_input": "textarea",
  "submit_button": "button.primary",
  "result_area": "div.output",
  "loading_indicator": "div.loading"
}
```

## 下一步

完成元素识别后：

1. 保存 `element_config.json`
2. 运行 `step3_single_upload.py` 测试上传
3. 根据测试结果调整选择器

## 备选方案: 使用 Hugging Face API

如果浏览器自动化太复杂，考虑使用 Hugging Face Inference API：

```python
import requests

API_URL = "https://api-inference.huggingface.co/models/nvidia/music-flamingo"
headers = {"Authorization": f"Bearer {YOUR_HF_TOKEN}"}

def query(audio_file):
    with open(audio_file, "rb") as f:
        data = f.read()
    response = requests.post(API_URL, headers=headers, data=data)
    return response.json()
```

获取 HF Token: https://huggingface.co/settings/tokens
