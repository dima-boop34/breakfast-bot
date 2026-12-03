from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMIN_ID
from database import add_menu_item, get_menu_items, delete_menu_item, reset_menu_to_default, get_orders, update_menu_item_price
from keyboards.admin import (
    get_menu_admin_keyboard,
    get_confirm_delete_keyboard,
    get_admin_main_keyboard,
)
from keyboards.inline import get_main_keyboard

router = Router()


class AdminMenuStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_price = State()
    waiting_for_edit_price = State()


def _is_admin(callback: CallbackQuery | Message) -> bool:
    uid = callback.from_user.id if isinstance(callback, CallbackQuery) else callback.from_user.id
    return uid == ADMIN_ID


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not _is_admin(message):
        await message.answer("⛔ Нет доступа.")
        return
    await message.answer("🔧 <b>Админ-панель</b>", reply_markup=get_admin_main_keyboard())


@router.callback_query(F.data == "admin_menu")
async def admin_menu(callback: CallbackQuery):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    await callback.message.edit_text(
        "🔧 <b>Управление меню</b>\nДобавляй, удаляй, сбрасывай.",
        reply_markup=get_menu_admin_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_orders")
async def admin_orders(callback: CallbackQuery):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    orders = get_orders()
    if not orders:
        await callback.message.edit_text("📭 Заказов пока нет.", reply_markup=get_admin_main_keyboard())
        await callback.answer()
        return
    text = "📋 <b>Последние заказы:</b>\n\n"
    for o in orders[:10]:
        text += f"<b>#{o['id']}</b> | {o['created_at']}\n   {o['customer_name']} — {o['customer_phone']}\n   {o['items_json']} — <b>{o['total']} ₽</b>\n\n"
    await callback.message.edit_text(text, reply_markup=get_admin_main_keyboard())
    await callback.answer()


# === Добавить блюдо ===
@router.callback_query(F.data == "admin_add")
async def admin_add_start(callback: CallbackQuery, state: FSMContext):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    await state.set_state(AdminMenuStates.waiting_for_name)
    await callback.message.edit_text(
        "➕ <b>Добавить блюдо</b>\n\nНапиши название блюда:",
        reply_markup=get_admin_main_keyboard(),
    )
    await callback.answer()


@router.message(AdminMenuStates.waiting_for_name)
async def admin_add_name(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.update_data(item_name=message.text.strip())
    await state.set_state(AdminMenuStates.waiting_for_price)
    await message.answer("Теперь напиши цену (число, например: 250):")


@router.message(AdminMenuStates.waiting_for_price)
async def admin_add_price(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    text = message.text.strip().replace(" ", "").replace(",", ".")
    try:
        price = float(text)
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Напиши число больше 0, например: 250")
        return

    data = await state.get_data()
    name = data["item_name"]
    item_id = add_menu_item(name, price)
    await state.clear()
    await message.answer(
        f"✅ <b>{name}</b> добавлено ({price} ₽, ID: {item_id})",
        reply_markup=get_admin_main_keyboard(),
    )


# === Удалить блюдо ===
@router.callback_query(F.data.startswith("admin_del_"))
async def admin_del_confirm(callback: CallbackQuery):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    item_id = int(callback.data.split("_")[-1])
    items = get_menu_items()
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        await callback.answer("Блюдо не найдено", show_alert=True)
        return
    await callback.message.edit_text(
        f"❓ Удалить <b>{item['name']}</b> ({item['price']} ₽)?",
        reply_markup=get_confirm_delete_keyboard(item_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_do_del_"))
async def admin_del_do(callback: CallbackQuery):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    item_id = int(callback.data.split("_")[-1])
    delete_menu_item(item_id)
    await callback.message.edit_text(
        "✅ Блюдо удалено.",
        reply_markup=get_menu_admin_keyboard(),
    )
    await callback.answer()


# === Сброс меню ===
@router.callback_query(F.data == "admin_reset")
async def admin_reset(callback: CallbackQuery):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    reset_menu_to_default()
    await callback.message.edit_text(
        "🔄 Меню сброшено к начальному набору.",
        reply_markup=get_menu_admin_keyboard(),
    )
    await callback.answer()


# === Редактировать цену ===
@router.callback_query(F.data.startswith("admin_edit_"))
async def admin_edit_price(callback: CallbackQuery, state: FSMContext):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    item_id = int(callback.data.split("_")[-1])
    items = get_menu_items()
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        await callback.answer("Блюдо не найдено", show_alert=True)
        return
    await state.update_data(edit_item_id=item_id)
    await state.set_state(AdminMenuStates.waiting_for_edit_price)
    await callback.message.edit_text(
        f"✏️ Новая цена для <b>{item['name']}</b>\nТекущая: {item['price']} ₽\n\nНапиши новую цену (число):",
        reply_markup=get_admin_main_keyboard(),
    )
    await callback.answer()


@router.message(AdminMenuStates.waiting_for_edit_price)
async def admin_edit_price_done(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    text = message.text.strip().replace(" ", "").replace(",", ".")
    try:
        price = float(text)
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Напиши число больше 0, например: 250")
        return

    data = await state.get_data()
    item_id = data["edit_item_id"]
    update_menu_item_price(item_id, price)
    await state.clear()
    await message.answer(
        f"✅ Цена обновлена: {price} ₽",
        reply_markup=get_admin_main_keyboard(),
    )


# === Оплата (заглушка) ===
@router.callback_query(F.data == "admin_payment")
async def admin_payment(callback: CallbackQuery):
    if not _is_admin(callback):
        await callback.answer("⛔", show_alert=True)
        return
    await callback.message.edit_text(
        "💳 <b>Оплата</b>\n\n"
        "Заглушка для интеграции оплаты.\n"
        "Здесь будет QR-код или ссылка на оплату.",
        reply_markup=get_admin_main_keyboard(),
    )
    await callback.answer()

