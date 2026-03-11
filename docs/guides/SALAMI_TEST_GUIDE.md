# SALAMI 数据集测试指南

## 概述

SALAMI (Structural Analysis of Large Amounts of Music Information) 数据集包含 1359 首歌曲的结构标注，是测试 Music Flamingo 音乐结构理解能力的理想数据集。

## 标注内容

SALAMI 标注包含三个层次：

1. **大写字母**（宏观结构）：A, B, C, D...
2. **小写字母**（微观结构）：a, b, c, d...
3. **功能标签**（语义标签）：Intro, Verse, Chorus, Bridge, Outro...

详细说明请查看 [SALAMI_ANNOTATION_GUIDE.md](./SALAMI_ANNOTATION_GUIDE.md)

## 测试问题类型

我们设计了 5 种测试问题：

### 1. 基础结构识别 (basic_structure)
```
"What is the overall structure of this song? 
Describe it using section labels like Intro, Verse, Chorus, Bridge, Outro. 
List them in order."
```

### 2. 段落检测 (has_chorus)
```
"Does this song have a chorus section? 
Answer yes or no, and if yes, describe what makes it sound like a chorus."
```

### 3. 段落顺序 (section_order)
```
"What is the order of the main sections in this song? 
For example: Intro → Verse → Chorus → Verse → Chorus → Bridge → Chorus → Outro"
```

### 4. 重复分析 (repeating_sections)
```
"Which sections repeat in this song? 
For example, does the verse repeat? Does the chorus repeat?"
```

### 5. 段落计数 (verse_count)
```
"How many verse sections does this song have?"
```

## 使用方法

### 前提条件

1. 已完成 Step 1 和 Step 2（浏览器访问和元素识别）
2. 有 `element_config.json` 配置文件
3. 有对应的音频文件

### 运行测试

```bash
cd data_collect/tests/pilot
python step3_salami_test.py
```

### 修改测试参数

编辑 `step3_salami_test.py` 中的参数：

```python
# 修改 SALAMI ID
salami_id = 10  # 改为你想测试的 ID

# 修改问题类型
question_key = "has_chorus"  # 可选: basic_structure, has_chorus, section_order, repeating_sections, verse_count

# 修改音频路径
audio_path = "path/to/your/audio.mp3"
```

## 测试流程

```
1. 加载 SALAMI 标注数据
   ↓
2. 分析标注（提取段落顺序、统计等）
   ↓
3. 启动浏览器，访问 Music Flamingo
   ↓
4. 上传音频文件
   ↓
5. 输入测试问题
   ↓
6. 等待模型响应
   ↓
7. 保存结果（包含真实标注和模型响应）
```

## 结果文件

测试结果保存在 `results/salami_test_{id}_{question_type}.json`

结构：
```json
{
  "salami_id": 4,
  "audio_path": "/path/to/audio.mp3",
  "question_type": "basic_structure",
  "question": "What is the overall structure...",
  "ground_truth": {
    "section_order": ["Intro", "Verse", "Chorus", "Verse", "Chorus", "Outro"],
    "section_counts": {"Intro": 1, "Verse": 2, "Chorus": 2, "Outro": 1},
    "has_chorus": true,
    "has_bridge": false,
    "verse_count": 2,
    "total_sections": 6
  },
  "model_response": "The song structure is...",
  "wait_time": 45,
  "success": true
}
```

## 评估方法

### 自动评估（部分）

对于某些问题类型，可以自动评估：

- **verse_count**: 比较数字是否匹配
- **has_chorus**: 检查是否包含 "yes" 或 "no"
- **section_order**: 检查是否提到了正确的段落

### 人工评估

对于复杂的结构描述，需要人工评估：

1. 模型是否识别出主要段落？
2. 段落顺序是否正确？
3. 描述是否合理？

## 批量测试

创建批量测试脚本：

```python
# batch_salami_test.py
import asyncio
from step3_salami_test import test_salami_audio

async def batch_test():
    # 测试多个 SALAMI ID
    test_ids = [4, 10, 100, 200, 300]
    
    for salami_id in test_ids:
        audio_path = f"datasets/salami_audio/{salami_id}.mp3"
        
        # 测试所有问题类型
        for question_key in ["basic_structure", "has_chorus", "verse_count"]:
            result = await test_salami_audio(salami_id, audio_path, question_key)
            print(f"完成: SALAMI {salami_id} - {question_key}")

asyncio.run(batch_test())
```

## 数据准备

### 获取 SALAMI 音频

SALAMI 标注数据已包含在项目中，但音频文件需要单独获取：

1. **从 YouTube 下载**（推荐）
   ```bash
   cd datasets/matching-salami
   python match_audio.py
   ```

2. **使用已有音频**
   - 如果你有对应的音频文件，放到 `datasets/salami_audio/` 目录
   - 文件命名：`{salami_id}.mp3`

3. **使用测试音频**
   - 脚本会自动使用 GTZAN 数据集作为测试
   - 注意：测试音频没有 SALAMI 标注

## 常见问题

### Q: 找不到音频文件怎么办？
A: 脚本会自动使用 GTZAN 数据集的音频进行测试，但这些音频没有 SALAMI 标注。

### Q: 如何选择测试的 SALAMI ID？
A: 建议从简单的结构开始：
- ID 4, 10: 典型的流行歌曲结构
- ID 100-200: 多样化的结构
- 查看 `datasets/salami/metadata/metadata.csv` 了解每首歌的信息

### Q: 模型响应如何评估？
A: 
1. 对于数值问题（如 verse_count），直接比较数字
2. 对于结构描述，检查关键词（Intro, Verse, Chorus 等）
3. 对于复杂描述，需要人工评估合理性

### Q: 测试时间太长怎么办？
A: 
- 每个测试大约需要 1-3 分钟
- 可以减少 `max_wait` 参数
- 批量测试时建议使用异步并发

## 下一步

完成 SALAMI 测试后：

1. 分析结果，评估模型在不同问题类型上的表现
2. 调整问题措辞，优化 prompt
3. 扩展到更多 SALAMI ID
4. 与其他数据集（如 GTZAN）结合测试

## 参考资料

- [SALAMI 官网](https://ddmal.music.mcgill.ca/research/SALAMI/)
- [SALAMI GitHub](https://github.com/DDMAL/SALAMI)
- [标注指南](./SALAMI_ANNOTATION_GUIDE.md)
- [Matching SALAMI](https://github.com/jblsmith/matching-salami)
