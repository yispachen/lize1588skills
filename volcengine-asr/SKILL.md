---
name: volcengine-asr
description: Volcengine ASR Skill / 火山引擎 ASR 转译：当用户需要把本地音频/视频、网页视频链接、直链媒体、会议录音、访谈、通话、播客、课程或中英混讲话音转成文字时，必须使用此技能。尤其适用于豆包 ASR、本地文件转译、说话人区分、时间戳、热词校准、术语修正、中文夹英文识别、视频转录、音频转写、整理字幕或输出结构化转录稿。
---

# 火山引擎 ASR 转译技能

用这个技能把本地文件、直接媒体 URL、网页视频链接转成带时间戳和说话人标签的转录稿。脚本是主路径，输出 raw、轻校准、按条件触发的深度校准、输出健康检查和校准报告；模型只做保守校准，不凭空补内容。

## 先声明假设

执行前用一句话说明：输入来源、凭据来源、输出目录、是否需要联网/云上传。不要回显 `.env` 里的密钥。

本地文件上传到 Volcengine TOS/ASR 属于把用户文件内容发往第三方服务。若当前环境审批提示需要用户明确批准，先说明风险并等待用户批准；获批后只上传当前请求所需的那个文件。

## 云服务调用边界

先区分两件事：联网检索公开资料不等于允许上传用户媒体；ASR 云转录会把音频/视频内容发往 Volcengine TOS/ASR，是更高风险动作。

默认不调用云服务：

- 用户只是问“总结转录结果”“解释已有字幕/文本”“分析已经生成的 `segments.json` / `raw_transcript.md`”。
- 本地已有可用转录稿、字幕、会议纪要、ASR 输出或 task id 可复用。
- 用户只允许联网检索公开资料，但没有明确允许上传本地媒体。
- 视频/音频明显包含敏感、私密、客户、合同、医疗、身份、账号、内部会议等内容，而用户没有明确批准外传。
- 当前审批系统拒绝第三方上传；此时必须停止云转录，不能用脚本、浏览器、临时 URL 或其他办法绕过。
- 只需要做术语校准、公开命令查询、背景资料核验；这种情况用搜索，不上传媒体。

可以调用云服务：

- 用户明确要求“转录/转写/生成字幕/把这个音视频变文字”，并且输入是本地媒体或直链媒体。
- 用户明确批准把当前这个媒体文件上传到 Volcengine TOS/ASR。
- 输入是用户提供的公开可访问媒体 URL，且任务目标就是转录；仍要说明会由 Volcengine 拉取/处理该 URL。
- 已经有 task id，只是继续查询结果；这种情况用 `reuse-task`，不重复上传媒体。

必须先问一次：

- 本地文件转录需要云 ASR，但用户只说“可以联网检索”或“允许上网了解”。这只覆盖公开资料搜索，不覆盖文件外传。
- 用户给的是聊天记录、会议录音、客户现场视频、内部系统录屏、合同/诊疗/身份相关媒体。
- 不确定媒体是否敏感，但转录必须上传第三方。

问法要短：

> 这一步需要把该音视频上传到 Volcengine TOS/ASR 做云转录，文件内容会离开本机。是否明确批准只上传这个文件用于转录？

获批后限制：

- 只上传当前任务所需的一个媒体文件。
- 不上传无关目录、批量文件或聊天记录上下文。
- 输出中说明 task id、输出目录、TOS 临时 URL 有效期；不要回显密钥。
- 如果中途失败但拿到 task id，优先 `reuse-task`，不要重复上传。

## 硬约束

- 所有转录时间都是媒体经过时间，不是北京时间或系统时间。
- 不要编造没听清的内容；不确定就保留 ASR 原文或标 `[unclear]`。
- 校准时保留每段 `speaker`、`start_time`、`end_time`，不要跨说话人合并。
- `raw_transcript.md` 永远保留 ASR 原始可读稿，不做校准改写。
- `calibrated_transcript.md` 默认做轻校准：术语大小写、空格、标点、明显错别字、可逆乱码修复。
- `deep_calibrated_transcript.md` 只在触发条件满足或用户明确要求时生成；高风险不确定内容用 `[unclear: 原 ASR 文本]`。
- 本地文件必须由脚本上传到 Volcengine TOS 并生成预签名 URL，不要让用户手工转 URL。
- 优先运行 `scripts/volc_asr.py`，不要临时重写提交/查询脚本。
- 当前火山 ASR 接口要求 `X-Api-Request-Id`：提交时必须带，查询时用同一个 request id/task id。脚本已固化此行为。
- 只有状态码 `20000000` 或明确成功状态才代表完成。`20000001` / processing 即使带空 `result` 也仍然是处理中，绝不能写空稿当完成。
- Windows/PowerShell 控制台可能显示乱码，不代表文件乱码；最终以 UTF-8 写出的 Markdown/JSON 为准。若文件内容含 `锟`、`�`、`鍏/鐨/鏄` 等乱码标记，检查 `calibration_report.md` 的 Output Health。

## 输出目录规则

- 如果是在某个项目中调用：输出到项目根目录，目录名为 `转译提供的文件名 + ASR转译`，例如 `meeting.mp4` -> `meetingASR转译`。脚本在不传 `--output-dir` 时默认使用当前工作目录作为项目根目录。
- 如果是在普通会话中调用且没有明确项目根目录：先问用户保存目录，再运行脚本。
- 如果用户显式指定输出目录：以用户指定为准。
- 技能内部引用一律使用相对路径，例如 `scripts/volc_asr.py`；凭据默认放在 Codex 外部 secrets 文件，避免 skill 包携带密钥导致加载器跳过。

## 凭据

从环境变量、`VOLCENGINE_ASR_ENV_FILE` 指向的文件，或默认 secrets 文件读取；不要把 `.env` 放进 skill 包内。默认 secrets 文件是 `C:\Users\dell\.codex\secrets\volcengine-asr.env`。

- `VOLCENGINE_ASR_APP_KEY`
- `VOLCENGINE_ASR_ACCESS_KEY`
- `VOLCENGINE_ASR_RESOURCE_ID`，默认 `volc.bigasr.auc`
- `VOLCENGINE_TOS_ACCESS_KEY_ID`
- `VOLCENGINE_TOS_SECRET_ACCESS_KEY`
- `VOLCENGINE_TOS_ENDPOINT`
- `VOLCENGINE_TOS_REGION`
- `VOLCENGINE_TOS_BUCKET`

可选：

- `VOLCENGINE_ASR_UID`，默认 `codex-local`
- `VOLCENGINE_ASR_MODEL_VERSION`，默认建议 `400`
- `VOLCENGINE_TOS_RETENTION_DAYS`，默认 `7`
- `VOLCENGINE_ASR_TOOLS_DIR`，依赖缓存目录。未设置时脚本优先用技能目录 `.tools/python`，不可写时自动退到系统临时目录。

## 标准流程

1. 判断输入类型：本地文件、直接媒体 URL、网页视频 URL。
2. 判断是否已有热词/上下文/行业背景：用户已提供、文件名/对话/内容可推断时直接使用；缺少且会显著影响结果时才问一次。
3. 如用户提供 `.env` 路径，用 `--env-file`；否则使用 `VOLCENGINE_ASR_ENV_FILE`、默认 secrets 文件或当前环境变量。
4. 运行 `scripts/volc_asr.py transcribe`。
5. 等待完成后检查输出文件，尤其是 `segments.json`、`raw_response.json` 和 `calibration_report.md`。
6. 如果脚本/会话中断但已有 task id，优先用 `scripts/volc_asr.py reuse-task --task-id <id>` 继续查询，不要重复上传媒体。
7. 根据 `segments.json` 做分级校准，只改可解释错误，不移动时间戳和说话人边界。
8. 若需要公开资料校验，优先调用 `$anysearch`；没有该技能、额度耗尽、服务失败或网络不可用时，说明原因后再 fallback 默认搜索。
9. 汇报输出目录、段数、说话人数、校准等级、输出健康警告、明显不确定片段。

## 脚本用法

在技能目录运行脚本，示例只使用相对技能目录引用：

```powershell
python .\scripts\volc_asr.py transcribe `
  --input "<用户提供的媒体文件路径>" `
  --env-file "C:\Users\dell\.codex\secrets\volcengine-asr.env" `
  --hotwords "NAT,ARP,MAC,display nat session number" `
  --context "网络故障排查，包含路由器、防火墙、NAT 会话、交换机端口定位" `
  --model-version 400
```

复用已有任务，避免重复上传：

```powershell
python .\scripts\volc_asr.py reuse-task `
  --task-id "<X-Api-Request-Id 或 task id>" `
  --source "<原始文件名或URL，可选>" `
  --output-dir "<输出目录，可选>"
```

校准策略可选：

```powershell
python .\scripts\volc_asr.py transcribe `
  --input "<用户提供的媒体文件路径>" `
  --calibration auto
```

`--calibration` 可选值：

- `auto`：默认，生成 raw、轻校准；满足条件时额外生成深度校准。
- `raw`：只保留原始文本，不做轻校准或深度校准。
- `light`：生成轻校准，不强制深度校准。
- `deep`：强制生成深度校准和报告。

脚本会输出：

- `raw_response.json`：ASR 原始响应。
- `segments.json`：结构化分段，含时间戳、说话人、原始片段。
- `job_metadata.json`：输入、TOS 对象、任务 id、完成时间。
- `raw_transcript.md`：原始可读转录稿，永久不校准改写。
- `calibrated_transcript.md`：默认轻校准稿。
- `deep_calibrated_transcript.md`：深度校准稿，仅在触发条件满足或 `--calibration deep` 时生成。
- `calibration_report.md`：校准决策、修正项、不确定项、输出健康警告、资料来源策略。

## 输出健康检查

如果出现以下情况，不要直接把结果当成成功稿：

- `segments.json` 为空。
- `raw_response.json` 的 `_status` 是 `20000001` / processing。
- `calibrated_transcript.md` 或 `calibration_report.md` 出现 Output Health 警告。
- 文本中大量出现 `锟`、`�`、`鍏`、`鐨`、`鏄` 等乱码标记。

处理规则：

1. 若 `_status` 是处理中，继续 `reuse-task` 查询。
2. 若最终成功但无分段，报告“媒体可能静音、编码不支持或无可识别语音”，不要编稿。
3. 若有乱码，先看轻校准是否自动修复；不能修复时保留原始文件，并在报告中明确“不可靠”。
4. 若脚本失败在依赖安装或 import，设置 `VOLCENGINE_ASR_TOOLS_DIR` 到可写目录或让脚本自动退到临时目录后重试。

## 校准分级规则

- `Level 0: Raw only`：用户只要原始转录、内容简单、ASR 质量高；输出 raw 和 segments。
- `Level 1: Light calibration`：默认档；修标点、空格、英文大小写、常见术语、明显错别字、可逆乱码。
- `Level 2: Deep calibration`：满足任意 2 条就建议执行，或用户明确要求时执行；输出 `deep_calibrated_transcript.md` 和 `calibration_report.md`。

深度校准触发条件：

- 专业术语、命令、IP、代码、产品名较多。
- ASR 出现明显音近误听、英文命令误识别、专有名词错误。
- 用户要用于复盘、教程、文档、会议纪要或对外发布。
- 原文超过 10 分钟，或段落超过 80 段。
- 用户已提供热词、上下文或行业背景。
- 输出健康检查发现乱码或空段风险。

## 公开资料校验规则

联网查询只服务于校准，不替代音频原文：

- 优先使用 `$anysearch` 技能。
- 普通术语/命令用 `search`；多个独立术语用 `batch_search`；读取具体网页用 `extract`；垂直领域查询先 `list_domains`。
- 不搜索密钥、内部 IP 全量、客户名称、私有系统细节。
- 搜索结果只能确认公开术语、命令格式、产品名、缩写含义。
- 不能因为网页上有某句话，就把它写进转录稿；必须同时有 ASR 原文和上下文支撑。
- 联网辅助修正要在 `calibration_report.md` 标注依据来源：用户上下文、ASR 上下文、公开资料或模型知识。

## 已固化的经验教训

- 提交接口可能返回空 JSON，但响应头 `X-Api-Status-Code: 20000000` 和 `X-Api-Request-Id` 才是关键。
- 查询任务时，`X-Api-Task-Id` 和 `X-Api-Request-Id` 都带上最稳；脚本用同一个 id。
- `20000001` 是处理中，不是完成；即使 payload 有空 `result` 也不能落稿。
- 旧逻辑曾把 speaker `"1"` 加一变成 `Speaker 2`，现在不再加一。
- TOS 只是临时中转。预签名 URL 有有效期，严格清理要在 bucket 生命周期策略里配置，不要在技能里批量删除对象。
- 如果一次提交已经拿到 task id，后续失败优先 `reuse-task`，不要重复上传同一媒体。

## 失败处理

- 网络被沙箱拦截：用提升权限重跑同一条脚本命令，并说明只连接 TOS/ASR 接口。
- 第三方上传被审批拒绝：停止云转录，说明需要用户明确批准文件外传；不要绕过审批。
- 认证失败：让用户检查 ASR app key/access key/resource id。
- TOS 失败：检查 TOS key、secret、endpoint、region、bucket、写权限。
- `audio.url` 不可访问：本地文件重新走 TOS；直链要求用户提供可被火山服务器拉取的 URL。
- `yt-dlp` 失败：报告平台错误；不要绕过私有/受保护视频。
- 没有 `utterances`：保留全文并说明没有可用分段时间戳。
- 说话人分离差：保留 ASR 标签，并说明 diarization 不确定。
