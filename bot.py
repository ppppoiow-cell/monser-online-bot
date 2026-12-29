import os
import json
import time
import socket
import struct
import vk_api

from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType

TOKEN = os.environ["VK_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])

SERVER_IP = "185.71.66.13"
SERVER_PORT = 7777

ADMIN_IDS = [739100655]
CHAT_ID = 2000001382
MAX_BAN_SECONDS = 7 * 24 * 60 * 60
BAN_FILE = "bans.json"

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)

def load_bans():
    try:
        with open(BAN_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_bans():
    with open(BAN_FILE, "w", encoding="utf-8") as file:
        json.dump(bans, file, ensure_ascii=False, indent=4)

bans = load_bans()

def is_admin(user_id):
    return user_id in ADMIN_IDS

def get_online():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(5)

            packet = (
                b"SAMP"
                + socket.inet_aton(SERVER_IP)
                + struct.pack("<H", SERVER_PORT)
                + b"i"
            )

            sock.sendto(packet, (SERVER_IP, SERVER_PORT))
            data, address = sock.recvfrom(4096)

            if len(data) < 16:
                return "🔴 Некорректный ответ сервера."

            if data[:4] != b"SAMP" or data[10:11] != b"i":
                return "🔴 Сервер вернул неизвестный ответ."

            players = struct.unpack_from("<H", data, 12)[0]
            maximum = struct.unpack_from("<H", data, 14)[0]

            return (
                "🟢 MONSER ONLINE\n"
                f"👥 Игроков: {players}/{maximum}"
            )

    except socket.timeout:
        return "🔴 Сервер не ответил за 5 секунд."

    except Exception as e:
        return f"🔴 Ошибка получения онлайна: {e}"
def get_stats():
    return (
        "⭐ MONSER ONLINE BOT ⭐\n\n"
        "🤖 Информация о боте\n"
        "Бот создан для сервера MONSER.\n\n"
        "📌 Команды:\n"
        "/online — онлайн сервера\n"
        "/ip — IP сервера\n"
        "/stats — описание бота\n"
        "/rules — правила проекта\n"
        "/help — помощь\n\n"
        "🌐 Сервер: one.monser.ru:7777\n\n"
        "👨‍💻 Создатель:\n"
        "VK: https://vk.ru/vk_somowne\n"
        "NickName Monser: Gosha_Kochetnikov\n\n"
        "🏢 Сообщество MONSER BOT:\n"
        "https://vk.ru/monseronline"
    )

def get_rules():
    return (
        "⭐ MONSER — ПРАВИЛА ПРОЕКТА\n\n"
        "📌 1. Игровой процесс\n"
        "Запрещены читы, скрипты, использование багов,\n"
        "убийства на спавне и нечестная прокачка.\n\n"
        "📌 2. Игровой никнейм\n"
        "Запрещены оскорбительные и некорректные ники.\n\n"
        "📌 3. Игровой чат\n"
        "Запрещены оскорбления, угрозы, флуд и реклама.\n\n"
        "📌 4. Администрация\n"
        "Сообщайте о нарушениях через /report.\n\n"
        "📌 5. Репорт\n"
        "Запрещены оскорбления, флуд и оффтоп.\n\n"
        "Полные правила:\n"
        "https://forum.monser.ru/threads/pravila-proekta.161207/"
    )

def parse_duration(value):
    units = {
        "m": 60,
        "h": 3600,
        "d": 86400
    }

    unit = value[-1]
    if unit not in units or not value[:-1].isdigit():
        return None

    seconds = int(value[:-1]) * units[unit]

    if seconds <= 0 or seconds > MAX_BAN_SECONDS:
        return None

    return seconds

def remove_member(user_id):
    vk.messages.removeChatUser(
        chat_id=CHAT_ID - 2000000000,
        member_id=user_id
    )

def send(peer_id, message):
    vk.messages.send(
        peer_id=peer_id,
        message=message,
        random_id=0
    )

print("MONSER ONLINE BOT STARTED")

for event in longpoll.listen():

    if event.type != VkBotEventType.MESSAGE_NEW:
        continue

    message = event.object.message
    peer_id = message["peer_id"]
    text = message.get("text", "").strip()
    parts = text.split()

    user_id = message["from_id"]

    if peer_id != CHAT_ID:
        if text.lower() in [
            "/online", "/ip", "/stats", "/rules", "/help"
        ]:
            pass
        else:
            continue

    now = int(time.time())

    # Проверка действующего ограничения
    if peer_id == CHAT_ID and str(user_id) in bans:
        ban = bans[str(user_id)]
        if ban["until"] > now:
            try:
                remove_member(user_id)
            except Exception:
                pass
            continue
        else:
            del bans[str(user_id)]
            save_bans()

    command = text.lower()

    if command == "/online":
        answer = get_online()

    elif command == "/ip":
        answer = f"IP сервера: {SERVER_IP}:{SERVER_PORT}"

    elif command == "/stats":
        answer = get_stats()

    elif command == "/rules":
        answer = get_rules()

    elif command == "/help":
        answer = (
            "⭐ MONSER ONLINE BOT\n\n"
            "/online — онлайн\n"
            "/ip — IP сервера\n"
            "/stats — описание бота\n"
            "/rules — правила\n"
            "/help — помощь\n\n"
            "Команды администрации:\n"
            "/ban ID 10m причина\n"
            "/unban ID\n"
            "/banlist"
        )

    elif command.startswith("/ban "):
        if peer_id != CHAT_ID or not is_admin(user_id):
            continue

        if len(parts) < 3 or not parts[1].isdigit():
            send(peer_id, "Формат: /ban ID 10m причина")
            continue

        target_id = int(parts[1])
        duration = parse_duration(parts[2])

        if duration is None:
            send(peer_id, "Максимальный срок бана — 7 дней.")
            continue

        if target_id in ADMIN_IDS:
            send(peer_id, "Нельзя ограничить администратора бота.")
            continue

        reason = " ".join(parts[3:]) or "Не указана"
        bans[str(target_id)] = {
            "until": now + duration,
            "reason": reason,
            "admin": user_id
        }

        save_bans()

        try:
            remove_member(target_id)
        except Exception:
            pass

        send(
            peer_id,
            f"🔨 Пользователь {target_id} ограничен.\n"
            f"Причина: {reason}\n"
            f"Срок: {parts[2]}"
        )

    elif command.startswith("/unban "):
        if peer_id != CHAT_ID or not is_admin(user_id):
            continue

        if len(parts) < 2 or not parts[1].isdigit():
            send(peer_id, "Формат: /unban ID")
            continue

        target_id = parts[1]

        if target_id in bans:
            del bans[target_id]
            save_bans()
            send(peer_id, f"✅ Ограничение для {target_id} снято.")
        else:
            send(peer_id, "Пользователь не найден в списке.")

    elif command == "/banlist":
        if peer_id != CHAT_ID or not is_admin(user_id):
            continue

        active = []

        for target, ban in list(bans.items()):
            if ban["until"] <= now:
                del bans[target]
            else:
                remaining = ban["until"] - now
                active.append(
                    f"ID: {target} — осталось {remaining // 60} мин."
                )

        save_bans()

        send(
            peer_id,
            "📋 СПИСОК БАНОВ\n\n" + (
                "\n".join(active) if active else "Активных банов нет."
            )
        )

    else:
        continue

    send(peer_id, answer)
