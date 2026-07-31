import asyncio
import httpx

from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star
from astrbot.api import AstrBotConfig, logger
from astrbot.api.message_components import At, Plain


class MyPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig = None):
        super().__init__(context)
        self.config = config if config else {}

    async def fetch_text(self, level: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                rsp = await client.get(f"https://caonima.de/api.php?level={level}")
                rsp.encoding = "utf-8"
                return rsp.text
        except Exception as e:
            logger.error(f"Failed to fetch insult text: {e}")
            return "出错了，没办法骂人。"

    @filter.command("大骂")
    async def insult_max(self, event: AstrMessageEvent):
        """大骂一个人"""
        async for ret in self.generate_msgs(event, "max"):
            yield ret

    @filter.command("小骂")
    async def insult_min(self, event: AstrMessageEvent):
        """小骂一个人"""
        async for ret in self.generate_msgs(event, "min"):
            yield ret

    async def generate_msgs(self, event: AstrMessageEvent, level: str):
        parts = event.get_message_str().split()
        count = 1
        for p in parts:
            if p.isdigit():
                count = int(p)
                break
        count = min(count, 5)

        whitelist = [str(q) for q in self.config.get("whitelist", [])]
        target_qq = [
            comp.qq
            for comp in event.message_obj.message[1:]
            if isinstance(comp, At) and str(comp.qq) not in whitelist
        ]

        for _ in range(count):
            chain = []
            for obj in target_qq:
                chain.append(At(qq=obj))
                chain.append(Plain(" "))
            text = await self.fetch_text(level)
            chain.append(Plain(text))
            yield event.chain_result(chain)
            await asyncio.sleep(0.5)
