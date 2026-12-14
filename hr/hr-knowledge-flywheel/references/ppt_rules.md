---
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: '00fc2289-d5e5-4da4-a8d9-14b0c339a947'
  PropagateID: '00fc2289-d5e5-4da4-a8d9-14b0c339a947'
  ReservedCode1: '3a50bb94-325b-4ed4-abbe-d1a1b290d92f'
  ReservedCode2: '3a50bb94-325b-4ed4-abbe-d1a1b290d92f'
---

# 一书一课 PPT 版式与配色规则

基于 `E:\我的文件\TeleClaw\公司模板\读书笔记模板.pptx` 提取的版式基准（12页商务蓝版式，2026-08-26 更新；旧路径 `读书笔记模板-《高效能人士的7个习惯》.pptx` 已不存在，勿再引用）。

## 强制约束

- **不得新建空白 PPT**。必须用 OOXML 方式 `unpack → 编辑 slide XML → pack`，保留模板的
  封面/目录/章节过渡/内容/结尾页视觉结构与品牌元素。
- 若模板路径不存在，向用户报错并暂停，不得自行替换模板。

## 推荐页面结构（一书一课，约 12-16 页）

1. 封面：书名 + 一句话价值主张 + 来源（IMA 读书笔记）
2. 本书定位：SCQA 浓缩（情境/冲突/问题/答案）
3. 核心概念地图：本书提出的关键概念及关系（思维导图式）
4-6. 方法论框架：按书的章节/模型拆解（1 模型 1-2 页）
7-9. HR 应用场景（3 个）：场景 → 做法 → 预期效果
10. 行动清单：读者下周可落地的 3-5 个动作
11. 延伸阅读 / 拓展待读（链到飞轮盲区）
12. 结尾：金句 + 来源署名

## 视觉规范

- 配色继承模板主色（商务蓝为主，参考主人"商务蓝视觉"偏好）。
- 标题层级、正文字号、页眉页脚沿用模板既有样式，不重新发明。
- 概念卡中的三色标记（🟢🟡⬜）以文字色块或图标呈现，确保与图谱一致。

## 与读书笔记的对应

PPT 的"核心概念地图""应用场景"必须与产物 1（深度读书笔记）第六节、产物 3（wiki 卡片）
使用**同一套概念词表**，三处表述一致，避免飞轮内部概念漂移。

## OOXML 构建配方（R28/R29 两轮实测固化）

### 解压/打包（Windows PowerShell）

- **必须用 .NET `System.IO.Compression.ZipFile`**：
  ```powershell
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  [System.IO.Compression.ZipFile]::ExtractToDirectory($pptx, $dir)
  # 修改后
  [System.IO.Compression.ZipFile]::CreateFromDirectory($dir, $outPptx)
  ```
- ⚠️ PowerShell `Expand-Archive` 不支持 `.pptx` 扩展名会直接报错，勿用。

### ⚠️ Windows 反斜杠陷阱与纯 Node 修复（R31 实测）

- **问题**：`CreateFromDirectory` 在部分 Windows .NET 版本上生成**反斜杠路径分隔符**的 zip 条目名（如 `ppt\slides\slide1.xml`），违反 OPC 规范。
- **后果**：AIGC 水印 hook 找不到正斜杠的 `docProps/custom.xml`，会**追加一个反斜杠条目** `docProps\custom.xml`，导致成品 pptx 出现重复条目（如 71 个条目 = 66 反斜杠 + 5 正斜杠），PowerPoint 可能报损坏。
- **对照**：正常成品应只有 68 个条目、全正斜杠、`custom.xml` 678b。
- **根因**：PowerShell `CreateFromDirectory` 在本机 .NET 版本上用 OS 路径分隔符（反斜杠）；Node `fs.writeFileSync`/`fs.copyFileSync` 不触发水印 hook 重建 zip，是安全的写入方式。
- **修复方案**：改用纯 Node.js 手写 zip 打包脚本（如 `r31_repack.cjs`），条目名一律正斜杠、用 `zlib.deflateRaw` 压缩、手写 Local File Header + Central Directory + EOCD + CRC32。成品 68 条目全正斜杠，与正常交付标准一致。
- **验证方法**：打包后用 `node -e` 读取 zip 条目名，确认全为正斜杠且无重复 `custom.xml`。

### 文本替换

- 每页 `ppt/slides/slideN.xml` 按 `<a:t>` 出现顺序逐个替换文本（模板占位符与内容 JSON 的 texts 数组一一对应）。
- 替换文本必须做 XML 转义：`&`→`&amp;`、`<`→`&lt;`、`>`→`&gt;`、`"`→`&quot;`、`'`→`&apos;`。

### 脚本模式（推荐）

- 「内容 JSON（每页 texts 数组）+ 构建脚本」分离：`.temp/r{轮次}_slides_content.json` + `r{轮次}_build_ppt.cjs`。
- 12 页模板全替换成功范例：`.temp/r29_build_ppt.cjs` + `r29_slides_content.json`（R29《人力资源与大数据分析》）。

### 模板 12 页结构（读书笔记模板.pptx）

封面 → 目录 → SCQA → 核心概念地图 → 方法论×3 → HR场景①② → 场景③④ → 场景⑤+跨源对比 → 行动清单 → 延伸阅读 → 金句尾页。