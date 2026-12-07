# -*- coding: utf-8 -*-
"""
ВКонтакте-бот: каталог услуг детейлинг-мастера.

Работает через Long Poll API, поэтому собственный сервер не требуется.
Запуск: python bot.py
"""

import json
from pathlib import Path

from vk_api import VkApi
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.utils import get_random_id

import config
import keyboards

# Путь к файлу с услугами и ценами.
SERVICES_FILE = Path(__file__).parent / "services.json"

# Тексты сообщений бота.
TEXT_HELLO = (
    "Здравствуйте! Это детейлинг-студия.\n"
    "Выберите нужный раздел с помощью кнопок ниже."
)
TEXT_SERVICES = "Наш каталог услуг. Нажмите на услугу, чтобы узнать подробнее."
TEXT_MANAGER = (
    "Связаться с менеджером можно по ссылке ниже:\n"
    f"{config.MANAGER_LINK}"
)


def load_services():
    """Загружает список услуг из JSON-файла."""
    with open(SERVICES_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)
    return data["services"]


def find_service(services, service_id):
    """Возвращает услугу по её идентификатору или None."""
    for service in services:
        if service["id"] == service_id:
            return service
    return None


def build_price_list(services):
    """Формирует текст прайс-листа из списка услуг."""
    lines = ["Прайс-лист услуг:\n"]
    for service in services:
        lines.append(f"• {service['title']} — {service['price']}")
    lines.append("\nТочная стоимость зависит от автомобиля и объёма работ.")
    return "\n".join(lines)


def parse_payload(raw_payload):
    """Преобразует payload из сообщения в словарь."""
    if not raw_payload:
        return {}
    if isinstance(raw_payload, dict):
        return raw_payload
    try:
        return json.loads(raw_payload)
    except (ValueError, TypeError):
        return {}


def send_message(vk, user_id, text, keyboard=None):
    """Отправляет сообщение пользователю с необязательной клавиатурой."""
    vk.messages.send(
        user_id=user_id,
        message=text,
        keyboard=keyboard,
        random_id=get_random_id(),
    )


def handle_message(vk, services, user_id, text, payload):
    """Обрабатывает входящее сообщение и определяет ответ бота."""
    command = payload.get("command")

    # Если payload нет (например, пользователь написал текст вручную),
    # определяем команду по тексту кнопки.
    if not command:
        normalized = text.strip().lower()
        if normalized in ("услуги", "каталог"):
            command = "services"
        elif normalized in ("прайс-лист", "прайс", "цены"):
            command = "prices"
        elif normalized in ("связаться с менеджером", "менеджер"):
            command = "manager"
        elif normalized in ("назад", "в главное меню", "меню", "start", "начать"):
            command = "main_menu"
        else:
            command = "main_menu"

    if command == "services":
        send_message(
            vk, user_id, TEXT_SERVICES, keyboards.services_menu(services)
        )

    elif command == "service":
        service = find_service(services, payload.get("service_id"))
        if service is None:
            send_message(vk, user_id, "Услуга не найдена.", keyboards.back_to_main())
            return
        text = (
            f"{service['title']}\n\n"
            f"{service['description']}\n\n"
            f"Цена: {service['price']}"
        )
        send_message(vk, user_id, text, keyboards.back_to_main())

    elif command == "prices":
        send_message(
            vk, user_id, build_price_list(services), keyboards.back_to_main()
        )

    elif command == "manager":
        send_message(vk, user_id, TEXT_MANAGER, keyboards.back_to_main())

    else:  # main_menu и все неизвестные команды
        send_message(vk, user_id, TEXT_HELLO, keyboards.main_menu())


def main():
    """Точка входа: запускает бота и слушает сообщения."""
    services = load_services()

    vk_session = VkApi(token=config.TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, config.GROUP_ID)

    print("Бот запущен. Ожидание сообщений...")

    for event in longpoll.listen():
        if event.type != VkBotEventType.MESSAGE_NEW:
            continue

        message = event.obj.message
        user_id = message["from_id"]
        text = message.get("text", "")
        payload = parse_payload(message.get("payload"))

        try:
            handle_message(vk, services, user_id, text, payload)
        except Exception as error:
            # Ошибку одного сообщения не роняем весь бот.
            print(f"Ошибка при обработке сообщения: {error}")


if __name__ == "__main__":
    main()
