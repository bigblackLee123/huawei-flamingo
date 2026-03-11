# SALAMI 标注格式说明

## 标注层次结构

SALAMI 数据集使用三层标注系统来描述音乐结构：

### 1. 大写字母（Uppercase Letters）
表示**大段落结构**（宏观结构）
- `A`, `B`, `C`, `D` 等
- 相同字母 = 相似的音乐内容
- 例如：`A-B-A` 表示三段式结构，首尾相似

### 2. 小写字母（Lowercase Letters）
表示**小段落结构**（微观结构）
- `a`, `b`, `c`, `d` 等
- 在大段落内部的细分
- 带撇号（`a'`, `b'`）表示变体
- 例如：`A` 段可能包含 `a-a'-b`

### 3. 功能标签（Function Labels）
表示**音乐功能**（语义标签）
- `Intro` - 前奏
- `Verse` - 主歌
- `Chorus` - 副歌
- `Bridge` - 桥段
- `Solo` - 独奏
- `Outro` - 尾奏
- `Interlude` - 间奏
- `Pre-Chorus` - 预副歌
- `Fade-out` - 淡出
- `Silence` - 静音
- `End` - 结束

### 4. 附加信息
- `(voice)` - 人声
- `(guitar)` - 吉他
- `(instrumental)` - 器乐

## 标注文件示例

### 原始标注文件（textfile1.txt）
```
0.000000000	Silence
0.223492063	A, a, Intro
13.529160997	a'
26.809024943	b
53.162222222	B, c, Verse, (voice
66.339727891	c
79.588526077	d, voice)
92.820453514	C, b', Interlude
119.207777777	B, c, Verse, (voice
```

格式：`时间戳 [TAB] 大写字母, 小写字母, 功能标签, (附加信息)`

### 解析后的文件

#### textfile1_uppercase.txt（大段落）
```
0.0	Silence
0.223492063	A
53.162222222	B
92.820453514	C
119.207777777	B
```

#### textfile1_lowercase.txt（小段落）
```
0.0	Silence
0.223492063	a
13.529160997	a'
26.809024943	b
53.162222222	c
```

#### textfile1_functions.txt（功能）
```
0.0	Silence
0.223492063	Intro
53.162222222	Verse
92.820453514	Interlude
119.207777777	Verse
```

## 用于 Music Flamingo 测试的问题类型

基于 SALAMI 标注，我们可以设计以下测试问题：

### 1. 结构识别问题
```
"What is the overall structure of this song? Describe it using letters like A-B-A or A-B-C."
```

### 2. 功能段落识别
```
"Identify the main sections of this song. Does it have an intro, verse, chorus, bridge, or outro?"
```

### 3. 段落顺序问题
```
"What is the order of sections in this song? For example: Intro → Verse → Chorus → Verse → Chorus → Outro"
```

### 4. 重复结构问题
```
"Does this song have repeating sections? Which sections repeat?"
```

### 5. 时间定位问题
```
"At what time does the chorus first appear in this song?"
```

### 6. 段落计数问题
```
"How many verses does this song have?"
```

### 7. 结构复杂度问题
```
"Is this song structure simple (like A-B-A) or complex (like A-B-C-D-B-C)?"
```

## 测试策略建议

### 阶段 1：基础功能识别
- 测试模型能否识别基本段落（Intro, Verse, Chorus, Outro）
- 使用简单的是/否问题
- 例如："Does this song have a chorus?"

### 阶段 2：段落顺序
- 测试模型能否理解段落顺序
- 例如："What comes after the first verse?"

### 阶段 3：结构模式
- 测试模型能否识别整体结构模式
- 例如："What is the structure: A-B-A or A-B-C?"

### 阶段 4：时间定位（高级）
- 测试模型能否定位段落时间
- 例如："When does the bridge start?"

## 数据集统计

- 总标注数：1359 首歌曲
- 每首歌有 1-2 个标注者
- 包含多种音乐风格
- 时间戳精确到毫秒

## 参考资料

- SALAMI 官网：https://ddmal.music.mcgill.ca/research/SALAMI/
- GitHub：https://github.com/DDMAL/SALAMI
- 论文：Smith et al. 2011, ISMIR
