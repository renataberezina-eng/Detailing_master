# -*- coding: utf-8 -*-
"""
Клавиатуры (кнопки) для бота ВКонтакте.

Каждая функция возвращает готовую к отправке строку клавиатуры в формате,
который ожидает метод messages.send.
"""

import json

import config


def _button(label, command, payload_extra=None):
    """Создаёт обычную кнопку с текстом и payload-командой."""
    payload = {"command": command}
    if payload_extra:
        payload.update(payload_extra)

    return {
        "action": {
            "type": "text",
            "label": label,
            "payload": json.dumps(payload, ensure_ascii=False),
        }
    }


def _link_button(label, link):
    """Создаёт кнопку-ссылку (открывает указанный адрес)."""
    return {
        "action": {
            "type": "open_link",
            "label": label,
            "link": link,
        }
    }


def _render(rows, one_time=False):
    """Преобразует список рядов кнопок в JSON-строку клавиатуры."""
    return json.dumps(
        {"one_time": one_time, "buttons": rows},
        ensure_ascii=False,
    )


def main_menu():
    """Главное меню: услуги, прайс-лист, связь с менеджером."""
    rows = [
        [
            _button("Услуги", "services"),
            _button("Прайс-лист", "prices"),
        ],
        [
            _link_button("Связаться с менеджером", config.MANAGER_LINK),
        ],
    ]
    return _render(rows)


def services_menu(services):
    """Меню каталога: кнопка на каждую услугу + возврат в главное меню."""
    buttons = [
        _button(service["title"], "service", {"service_id": service["id"]})
        for service in services
    ]

    # Раскладываем кнопки по две в ряд.
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([_button("Назад", "main_menu")])
    return _render(rows)


def back_to_main():
    """Клавиатура с единственной кнопкой возврата в главное меню."""
    return _render([[_button("В главное меню", "main_menu")]])
