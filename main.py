from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
from astrbot.api.message_components import At, Plain
from requests import get
import asyncio
@register("helloworld", "YourName", "一个简单的 Hello World 插件", "1.0.0")
class MyPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)

    async def initialize(self):
        """可选择实现异步的插件初始化方法，当实例化该插件类之后会自动调用该方法。"""

    # 注册指令的装饰器。指令名为 helloworld。注册成功后，发送 `/helloworld` 就会触发这个指令，并回复 `你好, {user_name}!`
    @filter.command("helloworld")
    async def helloworld(self, event: AstrMessageEvent):
        """这是一个 hello world 指令""" # 这是 handler 的描述，将会被解析方便用户了解插件内容。建议填写。
        user_name = event.get_sender_name()
        message_str = event.message_str # 用户发的纯文本消息字符串
        message_chain = event.get_messages() # 用户所发的消息的消息链 # from astrbot.api.message_components import *
        logger.info(message_chain)
        yield event.plain_result(f"Hello, {user_name}, 你发了 {message_str}!") # 发送一条纯文本消息

    async def terminate(self):
        """可选择实现异步的插件销毁方法，当插件被卸载/停用时会调用。"""


    def fetch_text(self,level:str):
        rsp = get(f"https://caonima.de/api.php?level={level}")
        rsp.encoding = "utf-8"
        return rsp.text
      

    @filter.command("大骂")
    async def insult_max(self,event:AstrMessageEvent):
        """大骂一个人"""
        target_qq = [comp.qq for comp in event.message_obj.message
                     if isinstance(comp,At)] 
    
        chain = []
        text = await asyncio.to_thread(self.fetch_text, "max")
        for obj in target_qq:
            chain.append(At(qq = obj))
            chain.append(Plain(" "))

        chain.append(Plain(text))
        reply_msg = event.chain_result(chain)
        
        yield reply_msg


    @filter.command("小骂")
    async def insult_min(self,event:AstrMessageEvent):
        """小骂一个人"""
        target_qq = [comp.qq for comp in event.message_obj.message 
                     if isinstance(comp,At)]

        chain = []
        text = await asyncio.to_thread(self.fetch_text, "min")
        for obj in target_qq:
            chain.append(At(qq = obj))
            chain.append(Plain(" "))

        chain.append(Plain(text))
        reply_msg = event.chain_result(chain)
        
        yield reply_msg
        
