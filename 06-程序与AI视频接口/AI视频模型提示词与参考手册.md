# 蓝毛线女孩（G）+ 粉猫（C）AI 视频模型提示词与参考手册（v1.0）

- **配套基准**：`../00-基准源图/00-双人原始母图-1254.png`、`G-正面基准-白底.png`、`C-正面基准-白底.png`
- **适用平台**：Google Flow（Veo 3.1 / Imagen / Whisk）、Seedance / Jimeng、Kling、Runway、Wan 等支持首帧/多参考图/首尾帧的视频与图像模型。

---

## 1. 铁律：先锁静态首帧，再做小幅运动

1. **永远从已审核母版资产起手**：不要只靠纯文本让视频模型“自由发挥”画出两位角色；优先输入由 `00-基准源图/` 或 `03-双人同框与互动/` 合成好的目标景别静态首帧（`1920×1080` 或 `1080×1920`）。
2. **绝不直接塞入多视图拼图当首帧**：多视图总览拼图只用于人工审稿；直接输入视频模型会导致画面凭空分裂出多个角色。
3. **同框严格锁 60% 比例与左右站位**：蓝毛线女孩（G）在左、粉猫（C）在右，脚底与前爪同水平线，粉猫含尾总高为女孩总高的 `60%`，**禁止水平镜像翻转**。
4. **动作幅度克制**：单镜头 3–6 秒，固定机位为主；先让一方动、另一方慢半拍回应，避免两人同时剧烈位移导致脸型或毛线结构坍塌。

---

## 2. 不同模型输入能力的参考图准备策略

| 模型输入能力 | 参考图组装方式 | 高频翻车点与防呆措施 |
|---|---|---|
| **仅支持首帧（I2V）** | 直接喂已拼好 60% 同框构图的静态首帧；提示词只写“谁先动、动什么部位、谁保持静止” | 切忌写镜头推拉摇移；先锁 `locked-off static camera` |
| **支持多角色参考槽（Subject Ref）** | 槽 1 放 `G-正面基准-白底.png`（或对应角度），槽 2 放 `C-正面基准-白底.png`，槽 3 放同框布局参考图 | 显式绑定颜色与位置（`blue yarn girl on the left`, `fluffy pink cat on the right`），防蓝粉窜色 |
| **支持首尾帧（First + Last Frame）** | 首帧与末帧从同一背景/机位导出（例如中性站姿 → 对视歪头），保持光照与脚底坐标像素级一致 | 抽查中间峰值帧，防止过渡途中凭空长出第二条尾巴或换脸 |
| **支持动作/灰模参考（Motion/Depth Ref）** | 用 `05-3D母版/` 输出的灰模动作序列提供节奏，用 `00-基准源图/` 提供正式外观 | 位移幅度过大时拆成两个 3–4 秒镜头 |

---

## 3. 角色不可变特征锚定词块（中英双语可直接复用）

### 3.1 蓝毛线女孩（G）固定词块
- **中文锚定**：
  > 蓝毛线女孩（无头发、无刘海）：头部为饱满立体的钴蓝色粗纺羊毛线交叉缠绕球体（`#0150E6`），头顶画面右上方翘起一小截微卷蓝色毛线头；细腻哑光暖桃瓷肌（`#F6C4AE`，淡腮红 `#EAA38D`），半垂眼睑清冷蓝眸（`#6994C9`）配利落黑上眼线、精致小鼻与微抿倒 V 小嘴；身着同色钴蓝交叉缠绕裹身毛线短裙，纤细哑光双臂双腿，脚穿钴蓝细针织短靴。
- **English Anchor**：
  > Stylized 3D designer-toy girl (no hair, no bangs): oversized voluminous cobalt-blue chunky spun-wool yarn ball head (`#0150E6`) with one tiny curled blue loose yarn strand sticking up on the upper-right of the head (character's upper-left); soft matte warm-peach ceramic skin (`#F6C4AE`, subtle `#EAA38D` blush), half-lidded cool slate-blue eyes (`#6994C9`) with crisp dark upper lash line, tiny nose and restrained small closed downward-curved mouth; matching cobalt-blue cross-wrapped yarn mini-dress, slender matte arms and legs, cobalt-blue knitted ankle boots.

### 3.2 粉猫（C，男生 / 男声）固定词块
- **中文锚定**：
  > 粉猫（坐姿含尾高为女孩的 60%）：圆滚滚头身一体的高饱和桃粉色蓬松长绒毛团子（`#FC4DA2`，浅粉毛尖 `#FD98CF`，深玫影 `#CF1E63`），正面眼下带柔和月牙形浅粉白嘴套绒毛（`#FCE0EB`，背面无白色）；一对粉色小尖耳，压平上眼睑的半眯纯白双眼与细长黑色竖瞳，默认无嘴冷面神态，一对短圆粉色前爪并排贴地；一条粗壮蓬松的粉色问号（`?`）大尾巴自双耳正中后方升起，先略向右上扬弧再向左弯垂（尾尖始终在尾根左侧向下）。
- **English Anchor**：
  > Fluffy round seated pink cat (total height including tail is 60% of the girl's height): plump spherical hot-pink long-furred body (`#FC4DA2`, `#FD98CF` fluffy tips, `#CF1E63` deep fur shade) with a soft pale-pink crescent muzzle fur patch (`#FCE0EB`, front only, never on back), pointed pink ears, deadpan half-lidded pure white eyes with narrow vertical black pupils, mouthless expression by default, two short round pink front paws planted flat; one thick fluffy pink question-mark (`?`) tail rooted center-back behind the ears, curving up slightly right then arching left with its tip hanging down to the left of the tail root.

### 3.3 通用负面排除词（Negative Prompt / Exclusions）
- **中文**：`额外角色、第二条尾巴、猫尾尖翻向右侧、女孩长出头发或刘海、帽檐、张大嘴露牙、夸张卡通大眼高光、明显猫嘴或红唇、实体项圈或铃铛、红衣黑猫窜色、塑料反光、水平镜像翻转、镜头推拉晃动、文字、水印`
- **English**：`extra characters, second tail, cat tail curling to the right, hair or bangs on girl, hat brim, wide open laughing mouth, oversized anime sparkling eyes, prominent cat mouth or lips, collar or bell, color bleed between blue and pink, glossy plastic PVC skin, horizontal mirror flip, camera zoom or shake, text, watermark`

---

## 4. 三条标准复测镜头模板（4 秒，30 fps）

### 模板 A：蓝毛线女孩单测（4s）
> 固定机位，中性柔光影棚背景。画面中央的蓝毛线女孩保持参考图的站姿、无发蓝毛线头球、画面右上翘起小蓝线头、半垂蓝眸与微抿小嘴。0–1 秒静止；1–2 秒双眼先移向画面右下方，头部顺时针轻歪约 4 度，右上小蓝线头滞后 2 帧微晃；2.3–2.6 秒自然慢眨一次眼；3–4 秒头部平稳回正，视线仍柔和望向右下方。脚底短靴全程锁地不漂移，毛线织纹与哑光肤质完全稳定。

### 模板 B：粉猫单测（4s）
> 固定机位，中性柔光影棚背景。画面中央坐着的蓬松粉猫沿用参考图的半眯纯白双眼、窄黑瞳与无嘴冷面神态，前爪牢牢贴地。0.4–0.6 秒双瞳平稳移向画面左侧，左耳尖轻转约 6 度；0.6–1.4 秒背后居中的粉色问号尾自中段带动尾尖向左侧轻摆再停住，尾尖始终保持在尾根左侧向下；3–4 秒尾尖柔和回弹复位，慢眨一次眼。嘴部保持隐蔽无嘴，长毛根根分明不闪烁。

### 模板 C：双人对视标准验收镜头（4s，对应 `09-双IP对视动作示例.json`）
> 按首帧严格保持蓝毛线女孩在左、粉猫在右，脚爪共线，粉猫含尾总高为女孩 60%，固定镜头不推拉。0–0.4 秒两位安静站坐；0.4–1.0 秒粉猫先将黑色窄瞳望向左侧的女孩，左垂粉色问号尾尖向左轻晃半拍后停稳；1.1–1.8 秒蓝毛线女孩顺着回应，蓝眸望向右下方粉猫并顺时针轻歪头 4 度，右上蓝线头轻微跟随；2.3–2.6 秒女孩慢眨一次眼；3.0–3.8 秒女孩头部与粉猫尾尖同步柔和回正，末帧双方仍保持平静对视。全程脚底锁地，严禁出现张嘴、多尾或蓝粉窜色。

---

## 5. 失败降级排查顺序与生成日志字段

当 AI 视频模型结果出现外观漂移、尾尖翻转或手部畸变时，按以下顺序降级：
1. 删除一切镜头运动词，强制 `locked-off static camera`。
2. 缩小动作幅度（去掉抬手/转身，仅保留眼神 + 眨眼 + 尾尖微摆）。
3. 拆开单人分别生成，再在 Remotion / HyperFrames 中按 `60%` 比例同框合成。
4. 涉及精准指点、握持取景框或跨镜连续动作，直接切回 `05-3D母版/`（Blender）离线渲染透明 PNG 序列。

**每次试片建议登记字段**：`date`、`platform_model`、`ref_version (v1.0)`、`shot_id`、`prompt`、`seed`、`duration_s`、`tries`、`usable_s`、`cost`、`fail_reason`。
