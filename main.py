
import os
import socket
import struct
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType

TOKEN = os.environ["VK_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])

SERVER_IP = "one.monser.ru"
SERVER_PORT = 7777


def get_online():
    try:
        ip = socket.gethostbyname(SERVER_IP)

        packet = (
            b"SAMP"
            + socket.inet_aton(ip)
            + struct.pack("<H", SERVER_PORT)
            + b"i"
        )

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(4)
        sock.sendto(packet, (SERVER_IP, SERVER_PORT))
        data, _ = sock.recvfrom(4096)
        sock.close()

        if len(data) < 16 or data[:4] != b"SAMP":
            return "Не удалось получить данные сервера."

        players = struct.unpack_from("<H", data, 12)[0]
        maximum = struct.unpack_from("<H", data, 14)[0]

        return (
            "🟢 MONSER SERVER\n\n"
            f"👥 Онлайн: {players}/{maximum}\n"
            f"🌐 IP: {SERVER_IP}:{SERVER_PORT}"
        )

    except Exception:
        return "🔴 Сервер недоступен или не отвечает."


vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()

longpoll = VkBotLongPoll(vk_session, GROUP_ID)

print("MONSER BOT STARTED")

for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.object.message
        peer_id = message["peer_id"]
        command = message.get("text", "").strip().lower()

        if command in ["/online", "!online", "онлайн"]:
            answer = get_online()

        elif command in ["/ip", "!ip"]:
            answer = f"IP сервера: {SERVER_IP}:{SERVER_PORT}"

        elif command in ["/help", "!help", "помощь"]:
            answer = (
                "🤖 MONSER BOT\n\n"
                "/online — онлайн игроков\n"
                "/ip — адрес сервера\n"
                "/help — помощь"
            )
        else:
            continue

        vk.messages.send(
            peer_id=peer_id,
            message=answer,
            random_id=0
        )
