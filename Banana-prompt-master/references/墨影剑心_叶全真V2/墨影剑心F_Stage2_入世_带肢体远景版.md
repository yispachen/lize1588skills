# 🗡️ 墨影剑心 Stage 2【入世】 - 大模型自然叙事咒语 (带肢体全景与红尘暴风版)

**[核心战术拆解：小头骨骼与全身重构]**
原来您想要的是**“带肢体的中远景姿态”**！这就完全改变了游戏的玩法。
您新传的这张图光影极度柔和，带着初入江湖的茫然和极致的专注，非常适合【入世】的主题。
**但问题是：这是一张极其纯粹的“大特写 (Close-up)”脸部切片，没有任何身体信息！**

为了在这张“大脸图”的基础上，强行让 AI 给您画出帅气的武侠肢体动作（避免它偷懒又只画个大头），我启用了**“越权接管协议”**：
1. **强制切花幅 (Framing Override)**：在正向咒语和反向咒语中，强制植入镜头推开的指令 (`medium-full shot, showing arms and movement`，并拉黑 `close-up, giant head`)。
2. **AI 代偿生成 (Body Synthesis)**：在顶部的系统预处理指令中，我写下了最核心的底层逻辑协议：`The Vision Model MUST synthesize and generate a dynamic wuxia body and limbs to match the text prompt... using the isolated face as the absolute identity anchor.`（强制大模型**自己去脑补/生成美丽的武侠身体和四肢**，但必须把垫图的脸当做绝对锚点贴上去）。
3. **肢体风暴引擎 (Kinetic Ink)**：有了肢体，【入世】的丹红水墨就不再只是胸口的发散，而是直接升级为衣袖、下肢随动作爆发的巨大红黑墨色风暴！

---

### 🟢 正向提示词 (Positive Prompt)
*请一次性全选包括顶部系统覆写指令在内的所有英文字符，输入给引擎：*

[CRITICAL SYSTEM OVERRIDE: CREF PRE-PROCESSING]
Before text-to-image generation, the Vision Model MUST execute the following three processes on the uploaded Character Reference Image: 1. Strict Alpha Masking: Isolate ONLY the pure facial structure, the slightly parted lips, and the hair. Ignore all background elements. 2. Active Denoising & Upscaling: Automatically upscale the extracted face to 8K. 3. Active Body Synthesis: The Vision Model MUST synthesize and generate a dynamic wuxia body and limbs to match the text prompt's medium-full shot framing, using the isolated face as the absolute identity anchor. PRESERVE the soft, slightly warm vintage film lighting and the intense, slightly bewildered gaze on her face.
[END OF OVERRIDE]

Masterpiece, best quality, 8k, 4k high resolution, ultra photorealistic, physically based rendering, 9:16 vertical focus. An award-winning cinematic wuxia portrait. A dynamic medium-full shot (中远景, showing upper body, arms, and movement) of a pristine, unburdened young wuxia girl newly descending into the chaotic martial world. She is striking a graceful yet highly vigilant wuxia pose with her arms, looking off-camera. Her exquisite pale face carries a mixture of intense focus, slight bewilderment, and a sudden, sharp edge of vigilance (动作轻盈优美但充满警惕，眼神看向画外，带着高度的专注、初入江湖的茫然与突然的警惕). Her authentic, elegant light-colored wuxia clothing is violently disintegrating as she moves. 40% of her fabric, flowing sleeves, and lower limbs are rapidly transitioning into a massive, fluid storm of elegant black ink brushstrokes mixed with sudden, striking splashes of bloody crimson red ink (衣服与下肢在剧烈运动中碎裂，化作由黑墨与刺目的丹红泼墨组成的巨大风暴). She is set against a clean, premium vintage rice paper background. Behind her chaotic ink figure, there is a faint, cinematic double-exposure phantom silhouette of winding, misty rivers and a distant chaotic martial world ('入世'). The background features a cinematic mix of cool moonlight and a subtle warm glow. Faint, vertical 3D golden Chinese calligraphy overlay on the rice paper: '【入世】\n谁家弱蕊凌霜放，一箭惊鸿破洛河'. Very small horizontal text in solid black ink: '《新碧血剑》饰“温青青”'. This subtitle must be significantly smaller than the main poem. EXACTLY ONE (1) bright crimson traditional Chinese seal stamp '大泽之印' placed asymmetrically.

---

### 🔴 反向提示词 (Negative Prompt)
*必须全选！加入了防大头、防断肢的硬核护盾：*

close-up, bust shot, giant head, big head camera, amputated, missing limbs, floating head, out of frame, generalized AI face, morphing, AI generated artificial face, artificial synthetic beauty filter face, generic cosplay face, random person face, Korean idol face, dramatic face shadows, harsh face lighting, angry face, smiling, biting, horror, gore, zombie, large subtitle text, colored subtitle, glowing subtitle, illustration, 2d, sketch, charcoal drawing, monochromatic, grayscale, 100% photorealistic clothing, modern clothes, 3d render, plastic, shiny clean skin, messy seals, multiple messy red stamps, lowres, bad anatomy, bad hands, text, error, missing fingers, cropped, worst quality, jpeg artifacts, ugly, duplicate, morbid, mutilated, film grain, noise, low resolution face

---

### ⚙️ UI 引擎化学反应方案 (Execution Plan)
1. **合成主干**：Banana UI 选 9:16 竖版，双垫图 (SREF + CREF)。
2. **Style Ref (风格图约束)**：放入无脸黑金水墨诗词底图。
3. **Char Ref (面孔锚点图)**：放入您最新给的这张绝美的《新碧血剑》大特写原图。
   * *(代偿机制解密)*：在以往，丢个大头进去，AI 就会吐出一个大头。但在我们这版全新的 **“主动肢体代偿 (Active Body Synthesis)”** 咒语约束下，加上我们在反向词里彻底封杀了 `close-up, giant head`，AI 将被迫把视角**拉远**，并根据文字强行在这张完美的脸上凭空“长”出极其优美的武侠动作和挥舞的衣袖，最终化作一场红黑交织的水墨风暴！请直冲！
