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

        if len(data) < 13 or data[:4] != b"SAMP":
            return "Не удалось получить данные сервера."

        players = struct.unpack_from("<H", data, 9)[0]
        max_players = struct.unpack_from("<H", data, 11)[0]

        return (
            "🟢 MONSER ONLINE\n"
            f"Игроков: {players}/{max_players}"
        )

    except Exception:
        return "🔴 Сервер временно не отвечает."

def get_stats():
    return (
        "⭐ MONSER ONLINE BOT ⭐\n\n"
        "🤖 Информация о боте\n\n"
        "Бот создан для сервера MONSER.\n\n"
        "📌 Доступные команды:\n"
        "/online — онлайн сервера\n"
        "/ip — IP-адрес сервера\n"
        "/help — список команд\n"
        "/stats — описание бота\n\n"
        "🌐 Сервер: one.monser.ru:7777\n\n"
        "👨‍💻 Создатель бота:\n"
        "VK: https://vk.ru/vk_somowne\n"
        "NickName Monser: Gosha_Kochetnikov\n\n"
        "🏢 Сообщество MONSER BOT:\n"
        "https://vk.ru/monseronline"
    )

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

        elif text == "/stats":
            answer = get_stats()

        elif text == "/help":
            answer = (
                "⭐ MONSER ONLINE BOT ⭐\n\n"
                "📌 Доступные команды:\n"
                "/online — онлайн сервера\n"
                "/ip — адрес сервера\n"
                "/stats — описание бота\n"
                "/help — помощь"
            )

        else:
            continue

        vk.messages.send(
            peer_id=peer_id,
            message=answer,
            random_id=0
        )
