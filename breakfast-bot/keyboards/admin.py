from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import get_menu_items


def get_menu_admin_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    items = get_menu_items()
    for item in items:
        builder.add(
            InlineKeyboardButton(
                text=f"❌ {item['name']} — {item['price']} ₽",
                callback_data=f"admin_del_{item['id']}",
            )
        )
        builder.add(
            InlineKeyboardButton(
                text=f"✏️ {item['id']}",
                callback_data=f"admin_edit_{item['id']}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="➕ Добавить блюдо", callback_data="admin_add"),
        InlineKeyboardButton(text="🔄 Сброс меню", callback_data="admin_reset"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="admin_menu"),
    )
    return builder.as_markup()


def get_confirm_delete_keyboard(item_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"admin_do_del_{item_id}"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="admin_menu"),
    )
    return builder.as_markup()


def get_admin_main_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📋 Управление меню", callback_data="admin_menu"))
    builder.add(InlineKeyboardButton(text="💳 Оплата", callback_data="admin_payment"))
    builder.add(InlineKeyboardButton(text="📊 Заказы", callback_data="admin_orders"))
    return builder.as_markup()
