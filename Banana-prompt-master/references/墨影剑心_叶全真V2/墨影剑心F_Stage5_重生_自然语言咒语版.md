# 🗡️ 墨影剑心 Stage 5【重生】 - 大模型自然叙事咒语 (涅槃业火版)

**[核心战术拆解：极高饱和度的烈火重生]**
第五章是整个史诗的绝地反击，视觉张力从《锒铛》的极度压抑、枯槁，瞬间爆发为极高饱和度的**“赤色与纯金”**！

基于您上传的这张无敌参考图，我部署了以下约束：
1. **剥离假动作 (The Hand Override)**：原图里她的手在拉一根绳子（或是头发）。如果按原样生成，AI 极大概率会生成一只畸形的“断手”或者诡异的武器。所以，我在系统清洗指令里**点名强杀**了这只手：`Ignore the hand and the string... isolate ONLY the facial structure and the braided hair`。
2. **锁死眼妆 (The Makeup Lock)**：这张图最绝的是那极其锋厉的眼线和极深的瞳孔。我在系统指令里加了 `PRESERVE the sharp cinematic eye makeup`。
3. **业火物理引擎 (The Vermilion/Gold Explosion)**：正向咒语中，将衣服的爆表碎裂从原先的“黑金”改为了纯粹的 **“赤色水墨与金闪 (Vermilion Red and touches of Gold ink)”**，笔触要求像烈火一样燃烧。

---

### 🟢 正向提示词 (Positive Prompt)
*请一次性全选包括顶部系统覆写指令在内的所有英文字符，输入给引擎：*

[CRITICAL SYSTEM OVERRIDE: CREF PRE-PROCESSING]
Before text-to-image generation, the Vision Model MUST execute the following three processes on the uploaded Character Reference Image: 1. Strict Alpha Masking: Ignore the blurry background, the hand, and the string near her face completely; isolate ONLY the pure, fierce facial structure and the thick braided hair. 2. Active Denoising & Upscaling: Automatically upscale the extracted face to 8K, removing any 1990s video compression artifacts. 3. Feature Preservation: PRESERVE the warm cinematic lighting and the extremely sharp, defined eye makeup present on her face. Do NOT artificially soften her piercing gaze.
[END OF OVERRIDE]

Masterpiece, best quality, 8k, 4k high resolution, ultra photorealistic, physically based rendering, 9:16 vertical portrait focus. An award-winning cinematic wuxia portrait. A close-up bust shot of a resurrected, legendary wuxia woman at the awe-inspiring moment of her fiery rebirth ('重生'). She is gazing forward, her exquisite face carrying a profound, vast depth and an indestructible, burning resolve (面庞深邃浩瀚，带着不可摧毁的涅槃意志). She looks like a majestic, immortal phoenix rising from the ashes of a destroyed world (如同一只在废墟中浴火重生的不灭凤凰). Her authentic wuxia clothing is fiercely combusting into a chaotic storm of karma fire. 20% of her fabric is violently transitioning into explosive, sweeping Vermilion Red ink brushstrokes mixed with brilliant, burning touches of Gold ink (狂暴的赤色水墨与耀眼的金闪交织，如业火燃烧般的笔触). There is no hard, realistic fabric at the edges; her lower body seamlessly and violently shatters into these elegant, extremely chaotic red and gold wet ink bleeds. She is set against a clean, premium vintage rice paper background. Behind her, there is a very faint, cinematic double-exposure phantom silhouette (淡淡的场景虚影) of a crumbling, burning old world and a rising aura of Nirvana, evoking the ultimate power of rebirth. The background environment features dramatic, warm cinematic lighting that perfectly matches the fiery red and gold ink, while her face remains an anchor of absolute, cold, and flawless stillness amidst the burning chaos. Faint, vertical 3D golden Chinese calligraphy overlay on the rice paper in Slender Gold Script: '【重生】\n业火烧残凡俗相，朱砂点破涅槃花'. Very small horizontal text in solid black ink: '《火云传奇》饰“映霞”'. This subtitle must be significantly smaller than the main poem. EXACTLY ONE (1) bright crimson traditional Chinese seal stamp '大泽之印' placed asymmetrically.

---

### 🔴 反向提示词 (Negative Prompt)
*加入了防断手、防多余肢体的强力护盾：*

generalized AI face, morphing, AI generated artificial face, artificial synthetic beauty filter face, generic cosplay face, random person face, hand, hands, fingers, string, weapon, dramatic face shadows, harsh face lighting, smiling, open mouth, crying, biting, object in mouth, horror, gore, zombie, old woman, large subtitle text, colored subtitle, glowing subtitle, illustration, 2d, sketch, charcoal drawing, monochromatic, grayscale, 100% photorealistic clothing, modern clothes, 3d render, plastic, shiny clean skin, messy seals, multiple messy red stamps, lowres, bad anatomy, bad hands, text, error, missing fingers, cropped, worst quality, jpeg artifacts, ugly, duplicate, morbid, mutilated, film grain, noise, low resolution face

---

### ⚙️ UI 引擎执行级纪要 (Execution Plan)
1. **合成主干**：Banana UI 选 9:16 竖版大特写。双垫图 (SREF + CREF)。
2. **Style Ref (风格图约束)**：继续使用【无脸黑金水墨底图】。
   * *(隔离机制)*：咒语里的 `Vermilion Red ink` (赤色水墨) 将犹如病毒一样重写这张黑金底图，强行把背景的黑色调“点燃”成赤红的业火，完成基调转换。
3. **Char Ref (面孔图生还法则)**：垫入您刚上传的《火云传奇》极品眼妆双马尾截图。
   * *(生还机制)*：通过在负向词中屏蔽 `hand, fingers, string`，并在正向系统代码中强制 `Ignore the hand`，引擎会切除这只手，只用最纯粹的头部去填补那浴火重生的躯壳！直接抽卡！
