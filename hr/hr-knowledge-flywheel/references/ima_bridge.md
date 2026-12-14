---
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: '0b8a5d89-62a2-43af-bc6e-0f54735d9584'
  PropagateID: '0b8a5d89-62a2-43af-bc6e-0f54735d9584'
  ReservedCode1: 'd687be09-95b5-495d-bf1a-d235f9f4c853'
  ReservedCode2: 'd687be09-95b5-495d-bf1a-d235f9f4c853'
---

# IMA 知识库访问说明（已实证 · 2026-08-10 修正）

## 目标库（飞轮单一权威数据源）

- **知识库名称**：人力资源资料宝库（用户创建的 IMA 知识库，即「HR成长修炼读书清单」所属库）
- **知识库 ID（OpenAPI 用，恒定）**：`a_hhAiFOEUSY0EECOsFqDNGVyl-YNUco5QFoGVlGPEA=`
- **公开分享链接**：`https://ima.qq.com/wiki/?shareId=682704e1c2c6dd394ab8a5509882cad068517404db373bb1960dabb751accb7a`
- **「HR成长修炼读书清单」映射**：即该库内的「读书笔记」文件夹（`folder_7468842162851202`），含 90+ 本精读/速读笔记，是飞轮选书的权威书单来源。

## ⚠️ 重要实证结论（推翻旧版"公开库限制"判断）

旧版本文档曾判断「该库为公开库（shareId 形式），OpenAPI 无法枚举/读取/写入内部文件」。**该判断是错误的**，根因是：调用时使用了**失效的环境变量 `IMA_OPENAPI_APIKEY`（旧值 `i7fiyHEW...`）**，它覆盖了 `~/.config/ima/api_key` 文件凭证，导致 `200002 skill auth failed` 与 `220004`，被误读为"平台限制"。

2026-08-10 实测（显式传入文件凭证 `clientId/apiKey` 覆盖环境变量后），**OpenAPI 对该库完全可读可写**：

| 操作 | 结果 |
|------|------|
| `search_knowledge_base`（关键词"人力资源资料宝库"） | 成功返回 kb_id（见上） |
| `search_knowledge`（文件夹名） | 成功返回三个目标文件夹的 `media_id` |
| `get_knowledge_list`（指定 folder_id） | 成功枚举文件夹内 90+ 笔记/卡片 |
| `check_repeated_names` | 成功（华为训战 PPT 判定 `is_repeated=false`） |
| `create_media` → COS 上传 → `add_knowledge` | 成功，华为训战_一书一课.pptx 已落「一书一课」文件夹 |

**结论**：该库 OpenAPI 读写均正常，飞轮可直接以 IMA 为权威数据源并自动推回三类产物，无需"网页提取/手动上传"降级路径。

## 凭证铁律（极高优先级）

`ima_api.cjs` 的 `loadCredentials` 优先级：`options.apiKey` > 环境变量 > 文件凭证。
失效的 `IMA_OPENAPI_APIKEY` 环境变量会**覆盖**文件凭证导致 `200002`。**所有飞轮内 IMA 调用必须显式传入文件凭证**：

```js
const clientId = fs.readFileSync(path.join(os.homedir(), '.config/ima/client_id'), 'utf8').trim();
const apiKey  = fs.readFileSync(path.join(os.homedir(), '.config/ima/api_key'),  'utf8').trim();
await imaApi(apiPath, body, { clientId, apiKey }); // 显式覆盖，绕过失效环境变量
```

> 绝不要用 `node -e` 把 JSON body / 中文路径 / emoji 交给 PowerShell 直接拼——PowerShell 5.1 会把请求 Body 静默转 GBBK 致乱码。务必用 Node 脚本（原生 UTF-8）封装调用，body 与路径从文件读取。

## 飞轮三类产物 → IMA 文件夹映射（恒定 ID）

| 飞轮产物 | IMA 文件夹 | folder_id | 本地权威目录 |
|----------|-----------|-----------|--------------|
| 深度读书笔记 MD（media_type=7） | 读书笔记 | `folder_7468842162851202` | `E:\我的文件\TeleClaw\读书笔记\` |
| 一书一课 PPT（media_type=4） | 一书一课 | `folder_7492429208908663` | `E:\我的文件\TeleClaw\一书一课\` |
| wiki 图谱卡片（media_type=7） | 🗺️HR知识地图 | `folder_7484089577779325` | `E:\我的文件\TeleClaw\llm-wiki\wiki\` |

- 本地目录与 IMA 文件夹互为镜像；飞轮每轮产出**同时落本地 + 上传 IMA 对应文件夹**（GATE 流程见 ima-skill）。
- 图谱「总报告」已存在于 `🗺️HR知识地图`（`HR知识地图总报告.md`），飞轮可增量更新该报告或新增概念卡。

## 上传文件命名规范（铁律 · 2026-08-17 实测固化）

上传标题/文件名必须与文件夹内既有文件保持同一格式（已逐文件夹核实）：

| 目标文件夹 | 标题/文件名格式 | 实现方式 |
|-----------|----------------|----------|
| 读书笔记 | 正文首行 `# 深度读书笔记：<书名>`（import_doc 取为笔记标题，不带 .md） | import_doc → add_knowledge |
| 一书一课 | 文件名 `<书名>_一书一课.pptx`（title 含扩展名） | create_media → COS → add_knowledge |
| 🗺️HR知识地图 概念卡 | 正文首行 `# 概念卡：<概念名>` | import_doc → add_knowledge |
| 🗺️HR知识地图 来源卡 | 正文首行 `# 来源卡：<书名>` | import_doc → add_knowledge |

**标题提取规则**：剥离 AIGC frontmatter 后，取正文首个 `# ` 一级标题；**禁止**取 YAML `title:` 字段（曾产生 `title: 杨三角` 脏标题）。
**防重复**：同文件同批只传一次；补传前用 `search_knowledge` 或 `.temp/round*_upload_results.json` 查重；成功判据 `add_knowledge code==0`；IMA 无删除接口，重复项仅能网页端手动删，防重优先。

## get_knowledge_list 调用参数（2026-08-28 实测固化）

- 参数必须用 `knowledge_base_id`（非 `kb_id`）+ `limit`（≤50）+ `offset`（非 `page`/`page_size`）。
- 返回体是 **JSON 字符串**，需 `JSON.parse` 后再取 `data.knowledge_list`。
- ⚠️ **offset 分页实测失效**（R28 实测翻页返回重复数据，去重后仅 49 个标题，实际 90+ 本）。
  书单枚举不完全可靠，**选书必须以本地镜像 `E:\我的文件\TeleClaw\读书笔记\` 目录为准**，IMA 枚举仅作交叉验证。

## 读取 IMA 笔记正文（2026-08-28 实测链路）

1. `get_media_info`（media_id）→ 取 `data.notebook_ext_info.notebook_id`
2. `openapi/note/v1/get_doc_content`（note_id + `target_content_format=0` 纯文本）→ 正文

## 上传脚本模式（R28/R29 实测固化）

- **MD 类**（读书笔记/概念卡/来源卡）：`import_doc`（建笔记）→ `add_knowledge`（关联到目标文件夹）。
  范例：`.temp/r29_upload_note_cards.cjs`（R29 上传 11 项全部成功）。
- **PPT 类**：`check_repeated_names`（查重）→ `create_media` → COS PUT → `add_knowledge`。
  范例：`.temp/r29_upload_ppt.cjs`。
- 每轮上传结果落盘 `.temp/round{轮次}_upload_results.json`（note_id/media_id/时间），供下轮查重。

## 上传安全门（复用 ima-skill 规则）

GATE1 预检 → GATE3 重名 → create_media → COS 上传（失败即停）→ add_knowledge（title 必须等于 file_name 含扩展名）。
COS 上传务必用**一体化 Node 脚本**在内存内完成 create_media→PUT→add_knowledge，避免跨文件转写临时凭证导致 `InvalidAccessKeyId`。