# 🗡️ 墨影剑心 Stage 1【懵懂】 - 大模型自然叙事咒语 (清泉初见版)

**[核心战术拆解：完全反向的氛围对冲]**
我们要用最新进化的“大模型视觉架构师”协议，重制这关键的起源第一幕！
考虑到这属于“未被污染的纯真年代”，我彻底逆转了法则：
1. **水墨法则逆转**：去掉了所有“狂暴、干枯、炸裂的黑墨”。换成了极其温柔的 **“淡青色与如晨雾般的淡墨 (pale celadon and light misty ink wash)”**。绝不刺眼，像清晨的水彩渲染。
2. **意境隐喻逆转**：去掉了“战损白玫瑰”。改成了最高级的武林初见隐喻：**“如同一泓藏于烟雨竹林中的清泉，未曾沾染江湖的血雨腥风”**。
3. **系统级自清洗**：我命令大模型对您那张带有强绿色背景的旧截图进行强制“去背景绿幕+去噪”。

---

### 🟢 正向提示词 (Positive Prompt)
*注意，头部的预处理指令已经专门针对这张绿幕图做了定制，请全选：*

[CRITICAL SYSTEM OVERRIDE: CREF PRE-PROCESSING]
Before text-to-image generation, the Vision Model MUST execute the following three processes on the uploaded Character Reference Image: 1. Strict Alpha Masking: Ignore the green background and blue clothing completely; isolate ONLY the facial structure, lips, neck, and the signature messy short hair. 2. Active Denoising & Upscaling: Automatically upscale the extracted face to 8K, completely removing any 1990s film grain, low-res noise, and video artifacts. 3. Lighting Neutralization: Create a bright, soft, and neutral skin base ready for profound cinematic relighting, removing any heavy color casts from the original film.
[END OF OVERRIDE]

Masterpiece, best quality, 8k, 4k high resolution, ultra photorealistic, physically based rendering, 9:16 vertical portrait focus. An award-winning cinematic wuxia portrait. A close-up bust shot of a pristine, bewildered young wuxia girl. She is looking forward with slightly parted lips in wonder, her clear, bright eyes carrying an absolute, innocent purity. She looks completely untouched by the bloodshed of the martial world, like a crystal-clear spring hidden deep within a misty bamboo forest (如同一泓藏于烟雨竹林中的清泉，未曾沾染江湖的血雨腥风). The gentle wind blows her slightly messy short dark hair across her flawless, youthful porcelain skin. Her authentic, light-colored wuxia clothing is gently diffusing, with 20% of the fabric softly dissolving into pale celadon and light misty ink wash (淡青色与如晨雾般的淡墨). There is no hard, realistic fabric at the edges; her lower body seamlessly fades into these soft, ethereal, watercolor-like wet ink bleeds. She is set against a bright, clean, premium vintage rice paper background. Behind her, there is a very faint, cinematic double-exposure phantom silhouette (淡淡的场景虚影) of swaying bamboo leaves in the gentle morning mist, evoking a profound sense of pure innocence and untouched youth ('懵懂'). Soft, diffused cinematic morning light (柔和的清晨漫反射电影光). Low contrast, airy and breathable cinematic depth, creating a serene and pristine atmosphere. Faint, vertical 3D golden Chinese calligraphy overlay on the rice paper: '【懵懂】\n翠黛初匀含远黛，明眸未识旧风波'. Very small horizontal text in solid black ink: '《笑林小子》饰“小红”'. This subtitle must be significantly smaller than the main poem. EXACTLY ONE (1) bright crimson traditional Chinese seal stamp '大泽之印' placed asymmetrically.

---

### 🔴 反向提示词 (Negative Prompt)
*防暗黑、防血腥、防重墨护盾（必须全选）：*

horror, gore, dark, scary, heavy black ink, chaotic brushstrokes, explosive ink, red ink, mature woman, weapon, blood, generalized AI face, morphing, biting, object in mouth, large subtitle text, colored subtitle, illustration, 2d, sketch, charcoal drawing, monochromatic, grayscale, 100% photorealistic clothing, modern clothes, 3d render, plastic, shiny clean skin, messy seals, multiple messy red stamps, lowres, bad anatomy, bad hands, text, error, missing fingers, cropped, worst quality, jpeg artifacts, ugly, duplicate, morbid, mutilated, film grain, noise, low resolution face

---

### ⚙️ UI 操作回忆
1. **比例**：Banana UI 选 9:16。
2. **模式**：双垫图 (SREF + CREF)。
3. **Style Ref (风格图)**：依然放那张天下无敌的无脸水墨诗词底图。（我们要用文字里的 `pale celadon and light misty ink wash` 去中和底图的暴力黑水墨，从而完成同门派、不同心境的画面转化！）
4. **Char Ref (面部图)**：放这张吹着微风的《笑林小子》小红截图。直接上原图，看看顶部的自清洗代码能不能把那该死的绿背景全部剔除干净！
