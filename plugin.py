"""
豆包视频生成插件
使用豆包 Seedance 模型生成视频
"""
import asyncio
import os
import time
from typing import List, Tuple, Type, Optional
from volcenginesdkarkruntime import Ark

from src.plugin_system import (
    BasePlugin,
    register_plugin,
    BaseCommand,
    ComponentInfo,
    ConfigField,
    PythonDependency,
    ConfigSection,
)


class VideoGenerationCommand(BaseCommand):
    """视频生成 Command - 响应 /视频生成 命令"""

    command_name = "video_generation"
    command_description = "使用豆包大模型生成视频"

    # 匹配 /视频生成 后面跟任意内容
    command_pattern = r"^/视频生成\s+(.+)$"

    def _parse_command_args(self, text: str) -> Tuple[str, dict]:
        """解析命令参数

        支持格式:
        - /视频生成 需求描述 --时长 10
        - /视频生成 需求描述 --duration 10
        - /视频生成 需求描述 --比例 9:16 --时长 10

        Returns:
            (prompt, params) - 提示词和参数字典
        """
        import re

        # 参数模式：--参数名 值
        param_pattern = r'--(\S+)\s+(\S+)'

        # 提取所有参数
        params = {}
        matches = list(re.finditer(param_pattern, text))

        # 从文本中移除参数部分，剩下的就是提示词
        prompt = text
        for match in reversed(matches):  # 从后往前删除，避免索引问题
            param_name = match.group(1)
            param_value = match.group(2)

            # 支持中英文参数名
            if param_name in ['时长', 'duration', 'd']:
                try:
                    params['duration'] = int(param_value)
                except ValueError:
                    pass
            elif param_name in ['比例', 'ratio', 'r']:
                params['ratio'] = param_value
            elif param_name in ['水印', 'watermark', 'w']:
                params['watermark'] = param_value.lower() in ['true', 'yes', '是', '1']
            elif param_name in ['模型', 'model', 'm']:
                params['model_id'] = param_value
            elif param_name in ['音频', 'audio', 'a']:
                params['generate_audio'] = param_value.lower() in ['true', 'yes', '是', '1']

            # 从提示词中移除这个参数
            prompt = prompt[:match.start()] + prompt[match.end():]

        prompt = prompt.strip()
        return prompt, params

    async def execute(self) -> Tuple[bool, Optional[str], bool]:
        """执行视频生成任务"""
        # 获取用户输入的需求描述
        import re
        match = re.match(self.command_pattern, self.message_text)
        if not match:
            await self.send_text("❌ 请提供视频生成需求 \n用法: /视频生成 <需求描述> [--时长 5] [--比例 16:9]")
            return True, "参数错误", True

        user_input = match.group(1).strip()

        # 解析命令参数
        prompt, cmd_params = self._parse_command_args(user_input)

        if not prompt:
            await self.send_text("❌ 请提供视频生成需求 \n用法: /视频生成 <需求描述> [--时长 5] [--比例 16:9]")
            return True, "参数错误", True

        # 获取配置（命令行参数优先）
        api_key = self.get_config("api.key", "")
        base_url = self.get_config("api.base_url", "https://ark.cn-beijing.volces.com/api/v3")
        model_id = cmd_params.get('model_id') or self.get_config("video.model_id", "doubao-seedance-1-5-pro-251215")
        ratio = cmd_params.get('ratio') or self.get_config("video.ratio", "16:9")
        duration = cmd_params.get('duration') or self.get_config("video.duration", 5)
        watermark = cmd_params.get('watermark', self.get_config("video.watermark", False))
        generate_audio = cmd_params.get('generate_audio', self.get_config("video.generate_audio", False))
        poll_interval = self.get_config("video.poll_interval", 10)

        # 检查 API Key
        if not api_key:
            await self.send_text("❌ 未配置豆包 API Key \n请在配置文件中设置 api.key")
            return True, "API Key 未配置", True

        # 构建参数信息
        params_info = f"时长: {duration}秒 | 比例: {ratio}"
        if generate_audio:
            params_info += " | 🔊 生成音频"
        if watermark:
            params_info += " | 水印: 是"

        # 发送开始生成的消息
        await self.send_text(f"🎬 已开始生成视频 \n需求: {prompt}\n参数: {params_info}\n\n请稍等，视频生成中...")

        # 异步生成视频
        asyncio.create_task(self._generate_video_async(
            api_key=api_key,
            base_url=base_url,
            model_id=model_id,
            prompt=prompt,
            ratio=ratio,
            duration=duration,
            watermark=watermark,
            generate_audio=generate_audio,
            poll_interval=poll_interval
        ))

        return True, f"开始生成视频: {prompt}", True

    async def _generate_video_async(
        self,
        api_key: str,
        base_url: str,
        model_id: str,
        prompt: str,
        ratio: str,
        duration: int,
        watermark: bool,
        generate_audio: bool,
        poll_interval: int
    ):
        """异步生成视频并发送结果"""
        try:
            # 初始化 Ark 客户端
            client = Ark(
                base_url=base_url,
                api_key=api_key,
            )

            # 创建视频生成任务
            create_result = client.content_generation.tasks.create(
                model=model_id,
                content=[
                    {
                        "type": "text",
                        "text": prompt
                    }
                ],
                ratio=ratio,
                duration=duration,
                watermark=watermark,
                generate_audio=generate_audio,
            )

            task_id = create_result.id
            await self.send_text(f"✅ 任务已创建 \n任务ID: {task_id}\n正在轮询生成状态...")

            # 轮询任务状态
            while True:
                # 使用 asyncio.sleep 而不是 time.sleep
                await asyncio.sleep(poll_interval)

                # 在异步上下文中查询任务状态
                get_result = await asyncio.to_thread(
                    client.content_generation.tasks.get,
                    task_id=task_id
                )

                status = get_result.status

                if status == "succeeded":
                    # 生成成功
                    video_url = None
                    if hasattr(get_result, 'output') and get_result.output:
                        if isinstance(get_result.output, list) and len(get_result.output) > 0:
                            video_url = get_result.output[0].get('url')
                        elif hasattr(get_result.output, 'url'):
                            video_url = get_result.output.url

                    success_msg = f"🎉 视频生成成功 \n\n任务ID: {task_id}"
                    if video_url:
                        success_msg += f"\n视频链接: {video_url}"

                    await self.send_text(success_msg)

                    break

                elif status == "failed":
                    # 生成失败
                    error_msg = f"❌ 视频生成失败 \n任务ID: {task_id}"
                    if hasattr(get_result, 'error') and get_result.error:
                        error_msg += f"\n错误信息: {get_result.error}"

                    await self.send_text(error_msg)
                    break

                else:
                    # 继续等待
                    continue

        except Exception as e:
            # 发送错误消息
            await self.send_text(f"❌ 视频生成过程中出错 \n错误: {str(e)}")


@register_plugin
class DoubaoVideoGenPlugin(BasePlugin):
    """豆包视频生成插件"""

    # 插件基本信息
    plugin_name: str = "doubao_videogen_plugin"
    enable_plugin: bool = True
    dependencies: List[str] = []

    # 保留旧的依赖声明格式（等待系统重构）
    python_dependencies: List[str] = ["volcengine-python-sdk[ark]"]

    # 新的依赖声明格式
    python_dependency_list: List[PythonDependency] = [
        PythonDependency(
            package_name="volcenginesdkarkruntime",
            version=">=1.0.0",
            optional=False,
            description="火山引擎豆包 Ark 运行时 SDK，用于视频生成 API 调用",
            install_name="volcengine-python-sdk[ark]"
        ),
    ]

    config_file_name: str = "config.toml"

    # 配置 Schema
    config_schema: dict = {
        "plugin": {
            "name": ConfigField(
                type=str,
                default="doubao_videogen_plugin",
                description="插件名称",
                label="插件名称",
                disabled=True,
                order=1
            ),
            "version": ConfigField(
                type=str,
                default="1.0.0",
                description="插件版本",
                label="版本号",
                disabled=True,
                order=2
            ),
            "enabled": ConfigField(
                type=bool,
                default=True,
                description="是否启用插件",
                label="启用插件",
                hint="关闭后插件将不会响应任何命令",
                order=3
            ),
        },
        "api": {
            "key": ConfigField(
                type=str,
                default="",
                description="豆包 API Key",
                label="API 密钥",
                input_type="password",
                placeholder="请输入您的豆包 API Key",
                hint="从火山方舟控制台获取: https://console.volcengine.com/ark/region:ark+cn-beijing/apikey",
                required=True,
                icon="key",
                order=1
            ),
            "base_url": ConfigField(
                type=str,
                default="https://ark.cn-beijing.volces.com/api/v3",
                description="豆包 API Base URL",
                label="API 地址",
                placeholder="https://ark.cn-beijing.volces.com/api/v3",
                hint="通常无需修改",
                icon="cloud",
                order=2
            ),
        },
        "video": {
            "model_id": ConfigField(
                type=str,
                default="doubao-seedance-1-5-pro-251215",
                description="视频生成模型 ID",
                label="模型选择",
                choices=[
                    "doubao-seedance-1-5-pro-251215",
                    "doubao-seedance-1-0-pro-250528",
                    "doubao-seedance-1-0-lite-t2v-250428",
                    "doubao-seedance-1-0-lite-i2v-250428"
                ],
                hint="1.5-pro 支持音频生成，lite 版本速度更快",
                icon="cpu",
                order=1
            ),
            "ratio": ConfigField(
                type=str,
                default="16:9",
                description="视频比例",
                label="视频比例",
                choices=["16:9", "9:16", "1:1", "adaptive"],
                hint="adaptive 为自适应比例",
                icon="aspect-ratio",
                order=2
            ),
            "duration": ConfigField(
                type=int,
                default=5,
                description="视频时长（秒）",
                label="视频时长",
                min=5,
                max=10,
                hint="支持 5-10 秒",
                icon="clock",
                order=3
            ),
            "watermark": ConfigField(
                type=bool,
                default=False,
                description="是否添加水印",
                label="添加水印",
                hint="为生成的视频添加水印",
                order=4
            ),
            "generate_audio": ConfigField(
                type=bool,
                default=False,
                description="是否生成音频（仅支持 1.5-pro 模型）",
                label="生成音频",
                hint="仅 doubao-seedance-1-5-pro-251215 模型支持",
                icon="volume-2",
                order=5
            ),
            "poll_interval": ConfigField(
                type=int,
                default=10,
                description="轮询间隔（秒）",
                label="轮询间隔",
                min=5,
                max=60,
                hint="查询任务状态的间隔时间",
                icon="refresh-cw",
                order=6
            ),
        },
    }

    # Section 元数据
    config_section_descriptions = {
        "plugin": ConfigSection(
            title="插件基本信息",
            description="插件的基本配置信息",
            icon="info",
            order=1
        ),
        "api": ConfigSection(
            title="API 配置",
            description="豆包视频生成 API 的连接参数",
            icon="cloud",
            order=2
        ),
        "video": ConfigSection(
            title="视频生成设置",
            description="视频生成的默认参数（可在命令中覆盖）",
            icon="video",
            order=3
        ),
    }

    def get_plugin_components(self) -> List[Tuple[ComponentInfo, Type]]:
        """返回插件组件列表"""
        return [
            (VideoGenerationCommand.get_command_info(), VideoGenerationCommand),
        ]
