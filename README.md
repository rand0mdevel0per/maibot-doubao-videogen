# 豆包视频生成插件 🎬

使用豆包 Seedance 模型生成视频的 MaiBot 插件喵！

## 功能特点

- 🎥 支持文生视频（Text-to-Video）
- 🔊 支持生成带音频的视频（需要 1.5-pro 模型）
- 🎛️ 支持命令行参数（时长、比例、水印、音频等）
- ⚙️ 可配置模型 ID、视频比例、时长等参数
- 🔄 异步生成，不阻塞聊天
- 📊 实时轮询任务状态
- 🎨 支持多种视频比例（16:9、9:16、1:1、adaptive）
- 🌐 支持中英文参数名

## 安装

### 1. 安装依赖

```bash
pip install 'volcengine-python-sdk[ark]'
```

或者使用 uv（推荐）：

```bash
uv pip install 'volcengine-python-sdk[ark]'
```

### 2. 获取 API Key

1. 访问 [火山方舟控制台](https://console.volcengine.com/ark/region:ark+cn-beijing/apikey)
2. 创建或获取你的 API Key
3. 将 API Key 填入配置文件

### 3. 配置插件

插件首次运行时会自动生成 `config.toml` 配置文件，位于：
```
plugins/doubao_videogen_plugin/config.toml
```

**必须配置项**：
```toml
[api]
# 填入你的豆包 API Key
key = "your-api-key-here"
```

**可选配置项**：
```toml
[video]
# 视频生成模型 ID（可选模型见下方）
model_id = "doubao-seedance-1-5-pro-251215"

# 视频比例（16:9, 9:16, 1:1, adaptive）
ratio = "16:9"

# 视频时长（秒）
duration = 5

# 是否添加水印
watermark = false

# 是否生成音频（仅支持 1.5-pro 模型）
generate_audio = false

# 轮询间隔（秒）
poll_interval = 10
```

## 使用方法

### 基础用法

在 MaiBot 聊天中发送命令：

```
/视频生成 戴着帽子的老爷爷面带微笑往前走
```

```
/视频生成 写实风格，晴朗的蓝天之下，一大片白色的雏菊花田，镜头逐渐拉近，最终定格在一朵雏菊花的特写上，花瓣上有几颗晶莹的露珠
```

### 带参数的高级用法

你可以在命令中直接指定视频参数（命令参数会覆盖配置文件中的默认值）：

```
# 指定时长为10秒
/视频生成 一只猫在草地上奔跑 --时长 10

# 指定视频比例为竖屏
/视频生成 一个女孩在跳舞 --比例 9:16

# 生成带音频的视频（仅支持 1.5-pro 模型）
/视频生成 女孩抱着狐狸，女孩睁开眼，温柔地看向镜头，可以听到风声 --音频 true

# 同时指定多个参数
/视频生成 海浪拍打礁石 --时长 8 --比例 16:9 --音频 true

# 使用英文参数名（效果相同）
/视频生成 日落时分的海滩 --duration 10 --ratio 16:9 --audio true
```

### 命令格式

```
/视频生成 <需求描述> [--时长 <秒数>] [--比例 <比例>] [--音频 <true/false>] [--水印 <true/false>] [--模型 <模型ID>]
```

**参数说明**：
- `需求描述`：详细描述你想要生成的视频内容（必填）
- `--时长` / `--duration` / `-d`：视频时长（秒），默认5秒
- `--比例` / `--ratio` / `-r`：视频比例，可选 16:9, 9:16, 1:1, adaptive
- `--音频` / `--audio` / `-a`：是否生成音频，可选 true/false（仅支持 1.5-pro 模型）
- `--水印` / `--watermark` / `-w`：是否添加水印，可选 true/false
- `--模型` / `--model` / `-m`：指定模型ID

**示例**：
```
/视频生成 一只鸟在天空飞翔 --时长 10 --比例 16:9
/视频生成 城市夜景延时摄影 --duration 15 --ratio 16:9
/视频生成 雨后的森林 -d 8 -r 9:16 -a true
/视频生成 女孩在海边唱歌，可以听到海浪声 --音频 true --比例 adaptive
```

## 可用模型

| 模型 ID | 说明 | 推荐场景 |
|---------|------|----------|
| `doubao-seedance-1-5-pro-251215` | Pro 版本 | 高质量视频生成 |
| `doubao-seedance-1-0-pro-250528` | Pro 版本 | 高质量视频生成 |
| `doubao-seedance-1-0-lite-t2v-250428` | Lite 文生视频 | 快速生成 |
| `doubao-seedance-1-0-lite-i2v-250428` | Lite 图生视频 | 基于图片生成 |

更多模型请参考 [豆包视频生成文档](https://www.volcengine.com/docs/82379/1366799)

## 工作流程

1. 用户发送 `/视频生成 <需求>` 命令
2. 插件立即回复"已开始生成视频喵！"
3. 异步调用豆包 API 创建视频生成任务
4. 后台轮询任务状态（默认每 10 秒查询一次）
5. 生成成功后发送视频链接
6. 如果失败，返回错误信息

## 示例

### 示例 1：生成风景视频

```
/视频生成 阳光明媚的海滩，海浪轻轻拍打着沙滩，远处有几只海鸥飞过
```

### 示例 2：生成人物视频

```
/视频生成 一个年轻女孩在公园里跑步，镜头跟随她的步伐，背景是绿树和蓝天
```

### 示例 3：生成抽象视频

```
/视频生成 五彩斑斓的烟雾在黑色背景中流动，形成美丽的图案
```

### 示例 4：生成带音频的视频

```
/视频生成 女孩抱着狐狸，女孩睁开眼，温柔地看向镜头，狐狸友善地抱着，镜头缓缓拉出，女孩的头发被风吹动，可以听到风声 --音频 true
```

**注意**：生成音频功能仅支持 `doubao-seedance-1-5-pro-251215` 模型喵！

## 配置文件说明

配置文件会在插件首次加载时自动生成。完整的配置文件示例：

```toml
# doubao_videogen_plugin - 自动生成的配置文件

# 插件基本信息
[plugin]
# 插件名称
name = "doubao_videogen_plugin"
# 插件版本
version = "1.0.0"
# 是否启用插件
enabled = true

# API 配置
[api]
# 豆包 API Key（从 https://console.volcengine.com/ark/region:ark+cn-beijing/apikey 获取）
key = ""
# 豆包 API Base URL
base_url = "https://ark.cn-beijing.volces.com/api/v3"

# 视频生成配置
[video]
# 视频生成模型 ID（可选：doubao-seedance-1-5-pro-251215 等）
model_id = "doubao-seedance-1-5-pro-251215"
# 视频比例（可选：16:9, 9:16, 1:1, adaptive）
ratio = "16:9"
# 视频时长（秒）
duration = 5
# 是否添加水印
watermark = false
# 是否生成音频（仅支持 1.5-pro 模型）
generate_audio = false
# 轮询间隔（秒）
poll_interval = 10
```

## 故障排除

### 问题：提示 "未配置豆包 API Key"

**解决方法**：
1. 检查 `plugins/doubao_videogen_plugin/config.toml` 文件是否存在
2. 确认 `[api]` 部分的 `key` 字段已填入有效的 API Key
3. 重启 MaiBot

### 问题：视频生成失败

**可能原因**：
1. API Key 无效或已过期
2. 账户余额不足
3. 提示词不符合内容审核要求
4. 网络连接问题

**解决方法**：
1. 检查 API Key 是否正确
2. 查看火山方舟控制台的账户余额
3. 修改提示词，避免敏感内容
4. 检查网络连接

### 问题：轮询超时

**解决方法**：
- 视频生成需要一定时间，默认每 10 秒轮询一次
- 可以在配置文件中调整 `poll_interval` 参数
- 通常生成时间在 30-60 秒左右

## 技术细节

- **SDK**: `volcengine-python-sdk[ark]`
- **API 版本**: v3
- **异步框架**: asyncio
- **轮询机制**: 定时查询任务状态

## 参考文档

- [豆包视频生成文档](https://www.volcengine.com/docs/82379/1366799)
- [创建视频生成任务 API](https://www.volcengine.com/docs/82379/1520757)
- [查询视频生成任务 API](https://www.volcengine.com/docs/82379/1521309)
- [MaiBot 插件开发文档](https://docs.mai-mai.org/develop/plugin_develop/quick-start.html)

## 许可证

MIT License

## 作者

rand0mdevel0per & ClaudeAI

---

**提示词技巧**：

1. 描述要具体，包含场景、人物、动作、镜头运动等细节
2. 使用形容词丰富画面感（如：阳光明媚、五彩斑斓）
3. 可以指定镜头运动（如：镜头拉近、镜头跟随）
4. 建议提示词长度在 50-200 字之间

祝你生成出精彩的视频喵！🎬✨
