# 📜 金粉影舞·叶全真 (Golden Shadow Dance) - Style D Asset Library

> **Version**: V1.0 (Final Archive)
> **Date**: 2026-02-16
> **Subject**: Ye Quanzhen (叶全真)

---

## 🎨 核心美学 (Aesthetic Kernel)

本套图实际上是对 **"神性与人性"** 的双重探讨，通过 **"光影雨雾"** 的极致运用，塑造了一个 **"金粉暴雨中的孤独神像"**。

### 1. 视觉 DNA (Visual DNA)
-   **Atmosphere (氛围)**: `Heavy Golden Rain Curtain` (金粉暴雨) + `Wet Lens` (湿镜头)。每一张图都仿佛透过一层水雾拍摄，带来强烈的临场感。
-   **Lighting (光影)**: `Strong Backlight` (强逆光) + `Tyndall Effect` (丁达尔效应)。光是金色的，影是深邃的。
-   **Attire (服饰)**: **Deep Cinnabar Red Velvet (朱砂红丝绒)**。这种材质吸光且有厚度，配合**Bare Feet (赤足)**，既有神性的庄重，又有人性的脆弱。
-   **Shadow Logic (影子哲学)**:
    -   **D1-D5 (物理影)**: 影子遵循物理定律，或是 **Wall Projection** (墙上投射)，或是 **Floor Extension** (地面延伸)。
    -   **D6 (无影神像)**: 终章特例。为了强调**"神性肖像"**的纯粹，移除了投影，改为 **Infinite Golden Mist** (无限金雾)。

### 2. 技术栈 (Tech Stack)
-   **Model**: SDXL / SD 1.5 (Realism checkpoints recommended)
-   **ControlNet**:
    -   **Pose (骨架)**: 用于锁定动作幅度 (OpenPose)。
    -   **Depth (深度)**: (可选) 用于增强前后景深分离。
-   **IP-Adapter**:
    -   **Face ID**: 必须严格使用 **Ye Quanzhen Std Ref (Img1+Img2)**。权重建议 **0.85 - 0.90**。
    -   **Input Logic**: 多数场景需使用 **Mapping** (Face=Reference, Pose=ControlNet) 防止特征污染。

---

## 📂 资产清单 (Asset Inventory)

| ID | Title (Code) | Key Feature | Mood |
| :--- | :--- | :--- | :--- |
| **01** | **Water Sleeves** (水袖) | `High Angle`, `Looking Up` | **渴望 (Longing)** - 仰望金雨。 |
| **02** | **Shadow Framing** (顾影) | `Hand Framing Face`, `Wall Shadow` | **自怜 (Narcissism)** - 与影共舞。 |
| **03** | **Open Arms** (展翅) | `Flight Pose`, `Wing Shadow` | **释放 (Release)** - 欲飞未飞。 |
| **04** | **Elegant Turn** (回旋) | `Dynamic Motion`, `Profile Shadow` | **流转 (Flow)** - 刹那芳华。 |
| **05** | **Golden Mist Turn** (侧身) | `Ref-Based Turn`, `Sharp Shadow` | **回眸 (Review)** - 惊鸿一瞥。 |
| **06** | **Golden Idol** (神像) | `Extended Legs`, `No Shadow`, `Frontal` | **神性 (Divinity)** - 最终审判。 |

---

## ⚠️ 关键注意事项 (Critical Notes)

1.  **D6 特殊性**: D6 是唯一的**无影 (No Shadow)** 版本。如果您希望 D6 也有影子，请回退使用 v7 版本文件（但在归档中默认提供 v8 最终版）。
2.  **Input Map**: 由于部分工具（如 Banana）不支持多路输入，建议使用 **Composite Strategy** (将脸 P 到骨架图上单次上传) + **Prompt Guidance**。
3.  **Red Velvet**: 红色丝绒材质在高强度降噪下容易变成塑料质感。请保持 **`Denoising Strength` < 0.55** 以保留织物纹理。

---

**(C) 2026 Visual Director Agent. Archived for User.**
