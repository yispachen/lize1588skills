# 火山引擎 ASR 技能

这个技能用于本地音频/视频、网页视频、直接媒体 URL 的火山引擎/豆包录音文件 ASR 转译。

## 迁移约束

技能可能被迁移到其他 IDE、机器或技能目录，所以文档和示例只使用相对技能目录引用：

- 脚本：`scripts/volc_asr.py`
- 默认凭据：`C:\Users\dell\.codex\secrets\volcengine-asr.env`
- 不在技能文件里写死任何本机固定安装路径。

## 凭据

推荐把凭据放在 `C:\Users\dell\.codex\secrets\volcengine-asr.env`，或通过 `VOLCENGINE_ASR_ENV_FILE` 指定。不要把密钥文件放进 skill 包，不要在对话或日志中回显密钥。

```powershell
VOLCENGINE_ASR_APP_KEY=...
VOLCENGINE_ASR_ACCESS_KEY=...
VOLCENGINE_ASR_RESOURCE_ID=volc.bigasr.auc
VOLCENGINE_TOS_ACCESS_KEY_ID=...
VOLCENGINE_TOS_SECRET_ACCESS_KEY=...
VOLCENGINE_TOS_ENDPOINT=...
VOLCENGINE_TOS_REGION=...
VOLCENGINE_TOS_BUCKET=...
VOLCENGINE_TOS_RETENTION_DAYS=7
```

## 运行

在技能目录中运行脚本。项目内调用时，不传 `--output-dir` 会默认输出到当前工作目录下的 `<输入文件名>ASR转译`。

```powershell
python .\scripts\volc_asr.py transcribe `
  --input "<用户提供的媒体文件路径>" `
  --env-file "C:\Users\dell\.codex\secrets\volcengine-asr.env" `
  --model-version 400
```

直接媒体 URL 和网页视频 URL 也使用 `--input`。

## 校准输出

脚本会始终生成 `raw_transcript.md`、`calibrated_transcript.md` 和 `calibration_report.md`。默认 `--calibration auto` 会先做轻校准；当专业术语、命令误听、长音频、用户热词/上下文等触发条件满足时，额外生成 `deep_calibrated_transcript.md`。

公开资料校验由调用技能的代理执行，优先使用 `$anysearch`，失败时说明原因后再 fallback 默认搜索。