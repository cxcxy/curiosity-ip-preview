# Remotion 与 HyperFrames 双 IP 调用规范（v1.0）

本规范定义「守住你的好奇心」蓝毛线女孩（G）+ 粉猫（C）在 **Remotion**（React + TypeScript）与 **HyperFrames**（HTML/GSAP 可 seek 合成）中的统一资产加载、坐标系、分层阴影、比例锁定与确定性渲染契约。

---

## 1. 标准画布、地面线与 60% 比例换算公式

所有视频工程统一以 **左上角 `(0, 0)` 为原点、x 向右为正、y 向下为正**，角色一律按 **脚底中心点 `foot = [fx, fy]`** 锚定（严禁按图片左上角或外框中心硬贴！）。

| 画布规格 | 推荐角色目标高度 `G.height` | 粉猫含尾总高 `C.restHeight`（60%） | 粉猫耳顶高度 `C.earHeight` | 推荐脚底地面线 `fy` | 字幕安全线 |
|---|---:|---:|---:|---:|---:|
| **横屏 1920×1080（30 fps）** | `600 px` | `360 px` | `248 px` | `y = 795`（中景） | `y ≤ 816` 为主动作区 |
| **竖屏 1080×1920（30 fps）** | `680 px` | `408 px` | `281 px` | `y = 1480`（下 3/4） | `y ≤ 1540` 防抖音底部遮挡 |

### 1.1 由 `00-基准源图`（`1254×1254`）换算渲染尺寸的精确公式
在 `G-正面基准-RGBA.png` 与 `C-正面基准-RGBA.png` 中：
- 画布边长 `S = 1254 px`，水平中心 `cx = 627`，脚底/爪底锁线 `y_ground = 1139`。
- 女孩实测像素高度 `H_G_src = 982 px`（`y = 158..1139`）；粉猫含尾实测像素高度 `H_C_src = 593 px`（`y = 547..1139`）。
- 给定目标女孩高度 `H_G_target`（如 `600 px`）：
  ```ts
  // 女孩与粉猫共用同一像素缩放系数即可天然保持 60.4% 原生比例！
  const scaleG = H_G_target / 982;          // 600 / 982 = 0.6110
  const scaleC = (H_G_target * 0.60) / 593; // 360 / 593 = 0.6071（精确锁定 60.0%）

  // 将 1254x1254 PNG 的脚底锚点 (627, 1139) 精准落到舞台脚底 (fx, fy)：
  // transformOrigin = "627px 1139px" (即 50.0% 90.829%)
  // left = fx - 627 * scale, top = fy - 1139 * scale
  // width = 1254 * scale,    height = 1254 * scale
  ```
- **核心优势**：同一套 `1254×1254` RGBA 图与 `*-正面接触阴影.png` 拥有**完全一致的画布与锚点 `(627, 1139)`**，两者叠加只需用相同的 `left / top / width / height`，绝不会出现阴影错位或脚底漂浮！

---

## 2. 分层合成顺序（Z-Order 规范）

无论在 Remotion 还是 HyperFrames，单个角色在舞台上必须保持以下 **4 层标准结构**：

1. **背景层（Background）**：`#FFFFFF` / `#FAF7F2` / `#101525` 或业务照片/卡片画布。
2. **独立接触阴影层（Contact Shadow）**：`G-正面接触阴影.png` / `C-正面接触阴影.png`；根据背景明暗微调透明度：
   - 浅色背景（`#FFFFFF` / `#FAF7F2`）：`opacity: 0.90–1.00`
   - 中灰背景（`#808080`）：`opacity: 0.70–0.85`
   - 深色背景（`#101525`）：`opacity: 0.35–0.55`（并可加极克制背部环境光晕衬轮廓）
3. **角色前景透明层（Character RGBA）**：`*-RGBA.png` 或 `05-3D母版/renders/` 输出的透明 PNG 序列。
4. **前景交互层（Foreground UI / Crop Frame）**：字幕条、取景框线条或局部遮挡手掌层。

---

## 3. Remotion 组件调用范式

```tsx
import React from 'react';
import { Img, staticFile, useCurrentFrame, interpolate } from 'remotion';

type ActorKey = 'girl' | 'cat';

const SRC_H: Record<ActorKey, number> = { girl: 982, cat: 593 };

export const DualIpActor: React.FC<{
  actor: ActorKey;
  src: string;
  shadowSrc: string;
  foot: [number, number];
  targetHeight: number;
  headRollDeg?: number;
  shadowOpacity?: number;
}> = ({ actor, src, shadowSrc, foot, targetHeight, headRollDeg = 0, shadowOpacity = 0.95 }) => {
  const scale = targetHeight / SRC_H[actor];
  const size = 1254 * scale;
  const left = foot[0] - 627 * scale;
  const top = foot[1] - 1139 * scale;

  return (
    <div style={{ position: 'absolute', left, top, width: size, height: size, pointerEvents: 'none' }}>
      {/* 1. 独立接触阴影：脚底锁死，不随头部微倾旋转 */}
      <Img
        src={staticFile(shadowSrc)}
        style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: shadowOpacity }}
      />
      {/* 2. 角色前景层：严禁 scaleX(-1) 水平翻转！ */}
      <Img
        src={staticFile(src)}
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          transformOrigin: '50% 90.829%',
          transform: `rotate(${headRollDeg}deg)`,
        }}
      />
    </div>
  );
};
```

> **Remotion 确定性红线**：
> - 严禁使用 `Math.random()` 或 CSS `transition` / `requestAnimationFrame`；一切插值必须由 `useCurrentFrame()` 与 `09-双IP对视动作示例.json` 的关键帧表驱动（区间内采用 `smoothstep: s*s*(3 - 2*s)`）。
> - 严禁对 `<DualIpActor>` 设置 `transform: scaleX(-1)` 水平翻转。

---

## 4. HyperFrames（HTML + GSAP）调用范式

在 HyperFrames 合成工程中，角色以绝对定位图层接入时间轴，确保任意 `seek(t)` 帧结果 100% 确定：

```html
<!-- 舞台尺寸 1920x1080，脚底锁在 y=795，女孩高 600px，粉猫含尾高 360px -->
<div class="actor actor-girl" style="position:absolute; left:217px; top:99px; width:766.2px; height:766.2px;">
  <img class="shadow" src="./assets/G-正面接触阴影.png" style="position:absolute; inset:0; width:100%; height:100%;" />
  <img class="body"   src="./assets/G-正面基准-RGBA.png" style="position:absolute; inset:0; width:100%; height:100%; transform-origin:50% 90.829%;" />
</div>

<div class="actor actor-cat" style="position:absolute; left:819px; top:103px; width:761.3px; height:761.3px;">
  <img class="shadow" src="./assets/C-正面接触阴影.png" style="position:absolute; inset:0; width:100%; height:100%;" />
  <img class="body"   src="./assets/C-正面基准-RGBA.png" style="position:absolute; inset:0; width:100%; height:100%; transform-origin:50% 90.829%;" />
</div>
```

- **GSAP 时间轴约束**：
  - 仅操作可 GPU 合成的 `transform`（`x`, `y`, `rotation`）与 `opacity`，不修改 `width/height` 触发布局抖动。
  - 若需 2D 分帧表情/口型/眨眼切换，使用帧精确 `set(el, { attr: { src: framePath } }, timeSec)` 或预加载叠层切换 `opacity: 0 | 1`（防止切图闪白）。
  - 严禁使用 `scaleX: -1` 翻转角色；左右换位通过 `x` 平移实现。

---

## 5. 动作 JSON 驱动协议（对应 `09-双IP对视动作示例.json`）

1. **初始化**：读取 `assetVersion`（`v1.0-blue-pink`）并恢复中性姿态，以 `foot` 与 `height` / `restHeight` 锁定根节点缩放。
2. **每帧更新顺序**：先躯干与头部（`headRoll` / `bodyLean`）→ 再视线（`gazeX`, `gazeY`）→ 再眼睑（`blink`）与口型（`viseme`）→ 最后随动部件（女孩线头 `strayTipLag`、粉猫尾尖 `tailTipX` 与耳尖 `earTurnL`）。
3. **单轨独占**：同一帧内禁止两个动作同时写同一个关节；眨眼轨只覆盖眼睑。
4. **硬约束断言**：`feet_locked`（脚底位移 `≤ 0 px`）、`tail_tip_left_of_root`（正视尾尖恒在尾根左侧）、`no_horizontal_flip`（禁止镜像）、`ratio_60_percent`（粉猫静止含尾高恒为女孩 60%）。
