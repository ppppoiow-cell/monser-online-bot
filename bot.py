import os
import vk_api
import socket
import struct

from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType

TOKEN = os.environ["VK_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])

SERVER_IP = "one.monser.ru"
SERVER_PORT = 7777

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)

def get_online():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(3)

        packet = b"SAMP"
        packet += socket.inet_aton(SERVER_IP)
        packet += struct.pack("<H", SERVER_PORT)
        packet += b"i"

        sock.sendto(packet, (SERVER_IP, SERVER_PORT))
        data, address = sock.recvfrom(4096)
        sock.close()

        if len(data) < 11 or data[:4] != b"SAMP":
            return "Не удалось получить данные сервера."

        players = struct.unpack_from("<H", data, 9)[0]
        max_players = struct.unpack_from("<H", data, 11)[0]

        return (
            "🟢 MONSER ONLINE\n"
            f"Игроков: {players}/{max_players}"
        )

    except Exception:
        return "🔴 Сервер временно не отвечает на запрос."

print("MONSER VK BOT STARTED")

for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.object.message
        text = message.get("text", "").lower().strip()
        peer_id = message["peer_id"]

        if text == "/online":
            answer = get_online()

        elif text == "/ip":
            answer = f"IP сервера: {SERVER_IP}:{SERVER_PORT}"

        elif text == "/help":
            answer = (
                "⭐ MONSER ONLINE BOT\n\n"
                "/online — проверить онлайн\n"
                "/ip — адрес сервера\n"
                "/help — помощь"
            )

        else:
            answer = "Напиши /help, чтобы увидеть команды."

        vk.messages.send(
            peer_id=peer_id,
            message=answer,
            random_id=0
        )
  
