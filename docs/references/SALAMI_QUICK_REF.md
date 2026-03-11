# SALAMI 标注快速参考

## 标注层次

| 层次 | 含义 | 示例 | 说明 |
|------|------|------|------|
| **大写字母** | 大段落（宏观结构） | A, B, C, D | 相同字母 = 相似内容 |
| **小写字母** | 小段落（微观结构） | a, b, c, a' | 撇号表示变体 |
| **功能标签** | 音乐功能（语义） | Intro, Verse, Chorus | 段落的实际作用 |

## 常见功能标签

| 标签 | 中文 | 说明 |
|------|------|------|
| `Intro` | 前奏 | 歌曲开始部分 |
| `Verse` | 主歌 | 叙述性段落，通常有多段 |
| `Chorus` | 副歌 | 重复的高潮部分 |
| `Bridge` | 桥段 | 连接不同段落，通常只出现一次 |
| `Solo` | 独奏 | 器乐独奏段落 |
| `Outro` | 尾奏 | 歌曲结束部分 |
| `Interlude` | 间奏 | 段落之间的过渡 |
| `Pre-Chorus` | 预副歌 | 副歌前的铺垫 |
| `Fade-out` | 淡出 | 音量逐渐减小 |

## 标注示例解读

### 示例 1：简单流行歌曲
```
0.0         Silence
0.5         A, a, Intro
15.0        B, b, Verse
45.0        C, c, Chorus
75.0        B, b, Verse
105.0       C, c, Chorus
135.0       D, d, Outro
```

**解读**：
- **结构**: A-B-C-B-C-D（Intro-Verse-Chorus-Verse-Chorus-Outro）
- **重复**: Verse 和 Chorus 各出现 2 次
- **大写字母**: B 和 C 重复，说明音乐内容相似

### 示例 2：带桥段的歌曲
```
0.0         Silence
1.0         A, a, Intro
20.0        B, b, Verse
50.0        C, c, Chorus
80.0        B, b', Verse
110.0       C, c, Chorus
140.0       D, d, Bridge
170.0       C, c, Chorus
200.0       E, e, Outro
```

**解读**：
- **结构**: Intro-Verse-Chorus-Verse-Chorus-Bridge-Chorus-Outro
- **变体**: 第二个 Verse 标记为 b'，说明有细微变化
- **桥段**: Bridge 只出现一次，连接重复段落

## 文件结构

每个 SALAMI ID 有以下文件：

```
annotations/{id}/
├── textfile1.txt              # 原始标注（标注者1）
├── textfile2.txt              # 原始标注（标注者2，如果有）
└── parsed/
    ├── textfile1_uppercase.txt    # 大写字母层
    ├── textfile1_lowercase.txt    # 小写字母层
    └── textfile1_functions.txt    # 功能标签层
```

## 测试问题设计

基于标注内容，可以问：

### ✅ 容易回答的问题
- "Does this song have a chorus?" → 检查是否有 Chorus 标签
- "How many verses?" → 统计 Verse 数量
- "What comes first, verse or chorus?" → 查看顺序

### ⚠️ 中等难度的问题
- "What is the structure?" → 需要理解整体模式
- "Which sections repeat?" → 需要识别重复
- "Describe the song structure" → 需要综合描述

### ❌ 困难的问题
- "At what time does the chorus start?" → 需要精确时间定位
- "How does the second verse differ from the first?" → 需要细节比较
- "What instruments are in the intro?" → 标注中可能没有

## 数据集统计

- **总歌曲数**: 1359 首
- **标注者**: 1-2 人/首
- **音乐风格**: 流行、摇滚、古典、爵士等
- **时间精度**: 毫秒级

## 使用建议

1. **从简单开始**: 先测试基本的段落识别
2. **选择典型歌曲**: ID 4, 10, 100 等有清晰结构的歌曲
3. **逐步增加难度**: 基础识别 → 顺序 → 重复 → 时间定位
4. **对比多个标注者**: 有些歌曲有 2 个标注，可以看一致性

## 快速查看标注

```bash
# 查看功能标签
cat datasets/salami/annotations/4/parsed/textfile1_functions.txt

# 查看大写字母
cat datasets/salami/annotations/4/parsed/textfile1_uppercase.txt

# 查看原始标注
cat datasets/salami/annotations/4/textfile1.txt
```

## 常见结构模式

| 模式 | 描述 | 示例 |
|------|------|------|
| **A-B-A** | 三段式 | Intro-Verse-Outro |
| **A-B-C-B-C** | 主副歌交替 | Intro-Verse-Chorus-Verse-Chorus |
| **A-B-C-B-C-D-C** | 带桥段 | Intro-V-C-V-C-Bridge-C |
| **A-B-B-C-C** | 重复强调 | Intro-Verse-Verse-Chorus-Chorus |

## 评估标准

### 完全正确 ✅
- 识别出所有主要段落
- 顺序完全正确
- 数量准确

### 部分正确 ⚠️
- 识别出大部分段落
- 顺序基本正确
- 数量接近

### 错误 ❌
- 遗漏主要段落
- 顺序混乱
- 数量差异大

## 示例测试用例

### 用例 1: SALAMI ID 4
```python
{
  "ground_truth": {
    "section_order": ["Intro", "Verse", "Chorus", "Verse", "Chorus", "Bridge", "Chorus", "Outro"],
    "has_chorus": true,
    "verse_count": 2
  }
}
```

### 用例 2: SALAMI ID 10
```python
{
  "ground_truth": {
    "section_order": ["Intro", "Verse", "Interlude", "Verse", "Bridge", "Verse", "Outro"],
    "has_chorus": false,
    "verse_count": 3
  }
}
```
