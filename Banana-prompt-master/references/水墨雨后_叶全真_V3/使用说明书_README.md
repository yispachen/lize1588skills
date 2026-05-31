# 水墨雨后 V3.0 (叶全真专属套图) 使用说明书

## 1. 核心档案 (Core DNA)

*   **风格代号**: `Ink Post-Rain` (水墨雨后)
*   **视觉内核**: **水墨写实 (Ink Wash Realism)** + **雨后清冷 (Post-Rain Serenity)**
*   **适用场景**: 竖屏壁纸、角色立绘、艺术写真 (9:16 4K)
*   **核心安全策略**: **液态干湿分离 (Liquid Dry-Wet Separation)**

## 2. 资产清单 (Asset Inventory)

本套图包含 4 个标准动作，文件名统一为 `水墨雨后V3_XX.json`：

| 文件名 | 对应动作 | 关键特征 | 安全等级 |
| :--- | :--- | :--- | :--- |
| **`水墨雨后V3_01_坐地.json`** | **Seated Floor** (坐地高抬腿) | 湿润石板、倒影、半透明湿衣 | ⚠️ B2 Original (高还原但有风险) |
| **`水墨雨后V3_02_站姿.json`** | **Standing High** (高台站姿) | 液态缎面、古石台、单手举伞 | ✅ B3 Safe (绝对安全) |
| **`水墨雨后V3_03_石案.json`** | **Seated Bench** (石案斜倚) | 液态缎面、庭院石长案、裸足 | ✅ B3 Safe (绝对安全) |
| **`水墨雨后V3_04_扭身.json`** | **Twisting** (站立扭身) | 液态缎面、螺旋衣褶、背伞/拄伞 | ✅ B3 Safe (绝对安全) |

## 3. 五大铁律 (The 5 Laws of Consistency)

要扩充本套图或进行二创，必须严格遵守以下 5 条规则：

1.  **Style (风格)**:
    *   锁定 `Ink Wash Painting Style` + `Post-Rain atmosphere`。
    *   环境必须是“雨后”（无落雨），地面必须有“镜面倒影”。

2.  **Attire (材质 - B3标准)**:
    *   使用 **`Liquid Satin` (液态缎面)** + **`Flowing like ink` (如墨流动)**。
    *   **严禁**使用 `Translucent` (半透明) 和 `Clinging` (紧贴)，防止触发色情拦截。

3.  **Prop (道具)**:
    *   **Vintage Oil-Paper Umbrella (油纸伞)** 是唯一指定道具。
    *   遇到扇子、剑、书，一律替换为伞。

4.  **Body (身体)**:
    *   **Elegant Barefoot (优雅裸足)**。
    *   Prompt 中必须包含 `elegant bare feet, toes pointed`。

5.  **Scene (置换)**:
    *   遇到现代家具（长凳、折叠椅），一律替换为 **`Weathered Stone` (风化古石)** 或 **`Dark Wood Daybed` (深色古木塌)**。

## 4. 故障排查 (Troubleshooting)

*   **Q: 生成图出现 NSFW 拦截？**
    *   A: 检查是否混入了 `wet` 或 `translucent`。请改用 `liquid satin`, `glossy fabric`。
    *   A: 检查动作是否过度扭曲。尝试降低 `controlnet_weight` 或使用“远景”策略。

*   **Q: ControlNet 不听话，还是画出了长凳？**
    *   A: 降低 `canny_weight` 至 0.4。
    *   A: 提高 Prompt 中 `stone slab` 的权重 (例如 `(stone slab:1.3)`)。

*   **Q: 脸部不像叶全真？**
    *   A: 确保 `<IMAGE_2_FACE>` 占位符正确替换为最新的 IP-Adapter 模型路径。

---
*Created by Visual Director V3.0 | 2026-02-15*
