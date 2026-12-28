import os
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType

TOKEN = os.environ["VK_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)

SERVER_IP = "one.monser.ru"
SERVER_PORT = 7777
from samp_query import SampQuery

def get_online():
    try:
        server = SampQuery(SERVER_IP, SERVER_PORT)
        info = server.get_info()
        return f"🟢 MONSER ONLINE\nИгроков: {info.players}/{info.max_players}"
    except Exception:
        return "🔴 Не удалось получить онлайн сервера."

for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.object.message
        text = message.get("text", "").lower()
        peer_id = message["peer_id"]

        if text == "/online":
    answer = get_online()
        elif text == "/ip":
            answer = f"IP сервера: {SERVER_IP}:{SERVER_PORT}"
        elif text == "/help":
            answer = "/online — онлайн\n/ip — адрес сервера\n/help — помощь"
        else:
            answer = "Напиши /help, чтобы увидеть команды."

        vk.messages.send(
            peer_id=peer_id,
            message=answer,
            random_id=0
        )
