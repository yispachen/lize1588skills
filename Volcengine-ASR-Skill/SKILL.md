---
name: Volcengine-ASR-Skill
description: Volcengine ASR Skill / 火山引擎 ASR 转译的搜索别名。当用户在 /列表 搜 Volcengine ASR Skill、火山 ASR、豆包 ASR、ASR 转译、音频转写、视频转录时，使用此技能并立即转交给主技能 `volcengine-asr`。
---

# Volcengine ASR Skill Alias

这是 `volcengine-asr` 的搜索别名，用于让 `/列表` 和自然语言触发更容易命中。

执行任何实际转录任务时，立即读取并遵循主技能：`C:\Users\dell\.codex\skills\volcengine-asr\SKILL.md`。

不要在这个别名里重新实现转录逻辑；使用主技能的 `scripts/volc_asr.py`、默认 secrets 文件和输出规则。