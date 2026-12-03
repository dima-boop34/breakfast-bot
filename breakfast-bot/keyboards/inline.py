from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from menu import get_menu


def get_main_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📋 Меню", callback_data="show_menu"))
    return builder.as_markup()


def get_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in get_menu():
        builder.add(
            InlineKeyboardButton(
                text=f"{item['name']} — {item['price']} ₽",
                callback_data=f"item_{item['id']}",
            )
        )
    return builder.as_markup()


def get_quantity_keyboard(item_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for i in range(1, 6):
        builder.add(
            InlineKeyboardButton(
                text=str(i),
                callback_data=f"qty_{item_id}_{i}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel"),
    )
    return builder.as_markup()


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_order"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_order"),
    )
    return builder.as_markup()
