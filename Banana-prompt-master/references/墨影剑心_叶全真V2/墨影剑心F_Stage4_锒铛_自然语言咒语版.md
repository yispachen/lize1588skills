# 🗡️ 墨影剑心 Stage 4【锒铛】 - 大模型自然叙事咒语 (自清洗圣洁囚徒版)

**[核心战术升级：AI自清洗协议 (Auto-Preprocessing)]**
您提的“去背景、去噪点、防光影冲突”，是工业级修图师才会考虑的绝对盲区，极其专业！
既然您希望直接让 Banana (Gemini 底层) 自行处理这几个步骤，我在大段咒语的最开头，强行注入了 **[CRITICAL SYSTEM OVERRIDE: CREF PRE-PROCESSING]（系统级覆盖：参考图预处理指令）**。
这是专门写给“视觉大模型 (Vision Model)”看的底层指令，强迫它在融合之前，先对您上传的人脸进行三道清洗工序：抠除非面部元素、高清化抹除 90 年代噪点、中和原图死亡高光。

---

### 🟢 正向提示词 (Positive Prompt)
*请一次性全选下方这段包含预处理指令的英文，作为一个整体直接丢进 Banana 的文本框中：*

[CRITICAL SYSTEM OVERRIDE: CREF PRE-PROCESSING]
Before text-to-image generation, the Vision Model MUST execute the following three processes on the uploaded Character Reference Image: 1. Strict Alpha Masking: Ignore all background elements, colors, and clothing; isolate ONLY the facial structure, lips, and neck. 2. Active Denoising & Upscaling: Automatically upscale the extracted face to 8K, completely removing 1990s film grain, macro-blocks, and low-res noise. 3. Lighting Neutralization: Diminish the hard directional bright rim-light baked into the original reference, creating a neutral skin base ready for profound dramatic relighting.
[END OF OVERRIDE]

Masterpiece, best quality, 8k, 4k high resolution, ultra photorealistic, physically based rendering, 9:16 vertical portrait focus. An award-winning cinematic wuxia portrait. A close-up bust shot of a fierce yet utterly fragile swordswoman. She is looking slightly upwards with slightly parted lips, carrying a dazed, melancholic vulnerability in her dark eyes. Her pale, flawless face looks like a delicate white rose blooming in the shadows (如同一朵在暗影中绽放的娇贵白玫瑰). Strong, ethereal directional lighting strikes her face, creating a striking contrast against the darkness, highlighting her beautiful tragedy. Her high-collared authentic wuxia clothing is physically disintegrating, with 20% of the fabric violently transitioning into dry, scratchy abstract black ink brushstrokes (干枯的飞白) mixed with faint touches of dark rust-colored mist. There is no fully realistic fabric at the edges; her lower body seamlessly dissolves into these expressive, dry scratchy ink splashes. She is set against a grungy, darkened vintage rice paper background. Behind her, perfectly aligning with the blue vertical bars in the reference, there is a faint, cinematic double-exposure phantom silhouette (淡淡的场景虚影) of heavy, cold iron prison cell bars, evoking a deeply oppressive sense of imprisonment ('锒铛'). High contrast, featuring a striking, eerie cinematic mix of deep magenta and cool cyan lighting casting bleak, elegant shadows across her face and the ink body. Faint, vertical 3D golden Chinese calligraphy overlay on the rice paper: '【锒铛】\n重枷难锁玲珑骨，深囚半掩旧琵琶'. Very small horizontal text in solid black ink: '《现代豪侠传》饰“阿兰”'. This subtitle must be significantly smaller than the main poem. EXACTLY ONE (1) bright crimson traditional Chinese seal stamp '大泽之印' placed asymmetrically.

---

### 🔴 反向提示词 (Negative Prompt)
*由于我们要求 AI 去噪点，反向词的画质限制依然必须拉满：*

horror, gore, horror movie, blood, heavy bruises, scars, zombie, grotesque, dirt on face, generalized AI face, morphing, biting, object in mouth, large subtitle text, colored subtitle, glowing subtitle, illustration, 2d, sketch, charcoal drawing, monochromatic, grayscale, 100% photorealistic clothing, modern clothes, 3d render, plastic, shiny clean skin, smiling, happy, healthy glossy skin, messy seals, multiple messy red stamps, lowres, bad anatomy, bad hands, text, error, missing fingers, cropped, worst quality, low quality, jpeg artifacts, ugly, duplicate, morbid, mutilated, film grain, noise, low resolution face

---

### ⚙️ UI 操作回忆
1. **比例**：Banana UI 选 9:16。
2. **模式**：双垫图 (SREF + CREF)。
3. **Style Ref (风格图)**：无脸黑金水墨诗词底图。
4. **Char Ref (面部图)**：微启红唇大头图。哪怕您没抠图、没去噪，直接传原图，看看这版咒语开头的“三大预处理强制指令”能不能压住 AI 的视网膜！
