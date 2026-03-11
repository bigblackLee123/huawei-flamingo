#!/usr/bin/env python3
"""
Prompt 模板 - 为不同测试任务生成 prompt
支持模板变量替换和自定义 prompt
"""

from typing import Dict, Any, Callable
from string import Template


class PromptTemplate:
    """Prompt 模板基类"""
    
    def __init__(self, template: str, variables: Dict[str, str] = None):
        """
        Args:
            template: 模板字符串，支持 ${variable} 占位符
            variables: 变量说明（用于文档）
        """
        self.template = Template(template)
        self.variables = variables or {}
    
    def generate(self, **kwargs) -> str:
        """生成 prompt"""
        return self.template.safe_substitute(**kwargs)


# ============ SALAMI 音乐结构分析 ============

SALAMI_STRUCTURE_BASIC = PromptTemplate(
    template="""Analyze the structure of this music piece. 
List each section (Intro, Verse, Chorus, Bridge, Solo, Outro, Interlude, etc.) 
with its approximate start time in seconds. 
Use this format:
0s - Intro
15s - Verse
45s - Chorus
...
Also note which sections repeat.""",
    variables={}
)

SALAMI_STRUCTURE_DETAILED = PromptTemplate(
    template="""Analyze the musical structure of this piece in detail.

For each section, provide:
1. Section type (Intro, Verse, Chorus, Bridge, Solo, Outro, etc.)
2. Start time in seconds
3. Brief description of musical characteristics

Expected sections based on typical song structure:
${expected_sections}

Format:
0s - Intro: [description]
15s - Verse 1: [description]
...""",
    variables={"expected_sections": "提示可能出现的段落"}
)

SALAMI_SECTION_COUNT = PromptTemplate(
    template="""How many distinct sections does this music have?
List each section type and count how many times it appears.

For example:
- Intro: 1 time
- Verse: 3 times
- Chorus: 3 times
- Bridge: 1 time
- Outro: 1 time""",
    variables={}
)


# ============ Ballroom BPM 和拍号 ============

BALLROOM_BPM_BASIC = PromptTemplate(
    template="""Analyze the tempo and rhythm of this music. 
Please provide:
1. The BPM (beats per minute) - give a specific number
2. The time signature (e.g., 3/4 for waltz, 4/4 for most other music)
3. Whether the rhythm is steady or variable

Format your answer like:
BPM: 120
Time signature: 4/4
Rhythm: steady""",
    variables={}
)

BALLROOM_BPM_DETAILED = PromptTemplate(
    template="""Analyze the rhythmic characteristics of this dance music:

1. BPM (beats per minute): Provide a specific number
2. Time signature: Is it 3/4 (waltz) or 4/4 (other dances)?
3. Dance style: What type of dance is this suitable for?
4. Rhythm pattern: Describe the rhythmic feel
5. Tempo stability: Is the tempo constant or does it vary?

This is a ${style} piece, which typically has ${expected_bpm} BPM.""",
    variables={
        "style": "舞曲风格",
        "expected_bpm": "预期 BPM 范围"
    }
)

BALLROOM_TEMPO_ONLY = PromptTemplate(
    template="""What is the tempo (BPM) of this music? 
Give me a single number representing beats per minute.

BPM: """,
    variables={}
)


# ============ GTZAN 流派分类 ============

GTZAN_GENRE_BASIC = PromptTemplate(
    template="""What genre is this music?
Choose from: blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock

Genre: """,
    variables={}
)

GTZAN_GENRE_DETAILED = PromptTemplate(
    template="""Analyze the genre of this music piece.

1. Primary genre: Choose from blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock
2. Confidence: How confident are you? (high/medium/low)
3. Key characteristics: What musical features led to this classification?
4. Secondary influences: Are there elements of other genres?

Format:
Genre: [genre]
Confidence: [level]
Characteristics: [description]
Secondary: [other genres if any]""",
    variables={}
)

GTZAN_GENRE_COMPARISON = PromptTemplate(
    template="""Listen to this music and identify its genre.

Consider these aspects:
- Instrumentation
- Rhythm and tempo
- Melody and harmony
- Production style
- Vocal style (if present)

The genre is one of: blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock

Your answer (just the genre name): """,
    variables={}
)


# ============ 通用模板 ============

CUSTOM_TEMPLATE = PromptTemplate(
    template="${prompt}",
    variables={"prompt": "自定义 prompt 内容"}
)


# 注册所有模板
TEMPLATES = {
    # SALAMI
    "salami_structure_basic": SALAMI_STRUCTURE_BASIC,
    "salami_structure_detailed": SALAMI_STRUCTURE_DETAILED,
    "salami_section_count": SALAMI_SECTION_COUNT,
    
    # Ballroom
    "ballroom_bpm_basic": BALLROOM_BPM_BASIC,
    "ballroom_bpm_detailed": BALLROOM_BPM_DETAILED,
    "ballroom_tempo_only": BALLROOM_TEMPO_ONLY,
    
    # GTZAN
    "gtzan_genre_basic": GTZAN_GENRE_BASIC,
    "gtzan_genre_detailed": GTZAN_GENRE_DETAILED,
    "gtzan_genre_comparison": GTZAN_GENRE_COMPARISON,
    
    # 自定义
    "custom": CUSTOM_TEMPLATE,
}


def get_template(template_name: str) -> PromptTemplate:
    """获取 prompt 模板"""
    if template_name not in TEMPLATES:
        raise ValueError(f"未知模板: {template_name}，支持: {list(TEMPLATES.keys())}")
    return TEMPLATES[template_name]


def generate_prompt(template_name: str, ground_truth: Dict[str, Any] = None, **kwargs) -> str:
    """
    生成 prompt
    
    Args:
        template_name: 模板名称
        ground_truth: ground truth 数据（可用于生成提示）
        **kwargs: 额外的模板变量
    """
    template = get_template(template_name)
    
    # 根据 ground truth 自动填充一些变量
    if ground_truth:
        if "section_sequence" in ground_truth:
            # SALAMI: 提示可能的段落
            unique_sections = set(ground_truth["section_sequence"])
            kwargs.setdefault("expected_sections", ", ".join(unique_sections))
        
        if "bpm" in ground_truth:
            # Ballroom: 提示 BPM 范围
            bpm = ground_truth["bpm"]
            kwargs.setdefault("expected_bpm", f"{bpm-10} to {bpm+10}")
    
    return template.generate(**kwargs)


def list_templates() -> Dict[str, Dict[str, Any]]:
    """列出所有可用模板"""
    result = {}
    for name, template in TEMPLATES.items():
        result[name] = {
            "template": template.template.template,
            "variables": template.variables
        }
    return result
