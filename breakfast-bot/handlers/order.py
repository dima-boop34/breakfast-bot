from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from menu import get_menu
from database import add_order
from keyboards.inline import get_main_keyboard, get_menu_keyboard, get_quantity_keyboard, get_confirm_keyboard

router = Router()


class OrderStates(StatesGroup):
    waiting_for_quantity = State()
    waiting_for_name = State()
    waiting_for_phone = State()


# === Выбор блюда из меню ===
@router.callback_query(F.data.startswith("item_"))
async def on_item_click(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[1])
    item = next((i for i in MENU if i["id"] == item_id), None)
    if not item:
        await callback.answer("Блюдо не найдены", show_alert=True)
        return

    await state.update_data(selected_item=item)
    await state.set_state(OrderStates.waiting_for_quantity)

    builder = ReplyKeyboardBuilder()
    for i in range(1, 6):
        builder.add(KeyboardButton(text=str(i)))
    builder.row(KeyboardButton(text="❌ Отмена"))

    await callback.message.answer(
        f"🍽 <b>{item['name']}</b>\nЦена: <b>{item['price']} ₽</b>\n\n"
        f"Сколько штук? Нажми кнопку или напиши число:",
        reply_markup=builder.as_markup(resize_keyboard=True),
    )
    await callback.answer()


# === Количество (кнопка 1-5) ===
@router.message(OrderStates.waiting_for_quantity, F.text.in_({str(i) for i in range(1, 6)}))
async def on_quantity_selected(message: Message, state: FSMContext):
    quantity = int(message.text)
    await state.update_data(quantity=quantity)
    await state.set_state(OrderStates.waiting_for_name)

    await message.answer(
        "Отлично! ✅\nТеперь напиши ваше имя 👤",
        reply_markup=ReplyKeyboardBuilder().as_markup(resize_keyboard=True),
    )


# === Количество — отмена ===
@router.message(OrderStates.waiting_for_quantity, F.text.lower() == "отмена")
@router.message(OrderStates.waiting_for_quantity, F.text.lower() == "отменить")
async def cancel_quantity(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Отменено. Хочешь заказать снова?",
        reply_markup=get_main_keyboard(),
    )


# === Количество — другой текст (например "10") ===
@router.message(OrderStates.waiting_for_quantity)
async def quantity_text_fallback(message: Message, state: FSMContext):
    if message.text and message.text.strip().isdigit():
        quantity = int(message.text.strip())
        if quantity > 0 and quantity <= 99:
            await state.update_data(quantity=quantity)
            await state.set_state(OrderStates.waiting_for_name)
            await message.answer(
                "Отлично! ✅\nТеперь напиши ваше имя 👤",
                reply_markup=ReplyKeyboardBuilder().as_markup(resize_keyboard=True),
            )
            return
    await message.answer(
        "Напиши число от 1 до 5 (или другое количество до 99), либо нажми ❌ Отмена."
    )


# === Имя ===
@router.message(OrderStates.waiting_for_name)
async def on_name_received(message: Message, state: FSMContext):
    data = await state.get_data()
    item = data.get("selected_item")
    quantity = data.get("quantity")

    if not item or not quantity:
        await state.clear()
        await message.answer("Упс, сессия истекла. Начни заново /start", reply_markup=get_main_keyboard())
        return

    await state.update_data(name=message.text.strip())
    await state.set_state(OrderStates.waiting_for_phone)
    await message.answer(
        "Теперь напиши свой телефон 📱 (например: +79991234567)\n"
        "Можешь сразу отправить контакт — тоже сработает 👇",
    )


# === Телефон ===
@router.message(OrderStates.waiting_for_phone, F.contact)
async def on_contact_received(message: Message, state: FSMContext):
    contact = message.contact
    phone = contact.phone_number

    await state.update_data(phone=phone)
    await _show_summary(message, state)


@router.message(OrderStates.waiting_for_phone)
async def on_phone_received(message: Message, state: FSMContext):
    phone = message.text.strip()
    if not phone.replace("+", "").replace("-", "").replace(" ", "").isdigit():
        await message.answer("Напиши телефон в формате +7XXXXXXXXXX")
        return

    await state.update_data(phone=phone)
    await _show_summary(message, state)


async def _show_summary(message: Message, state: FSMContext):
    data = await state.get_data()
    item = data.get("selected_item")
    quantity = data.get("quantity")
    name = data.get("name")
    phone = data.get("phone")

    if not all([item, quantity, name, phone]):
        await state.clear()
        await message.answer("Упс, сессия истекла. Начни заново /start", reply_markup=get_main_keyboard())
        return

    total = item["price"] * quantity
    items_json = f"{item['id']}|{item['name']}|{quantity}|{item['price']}"
    await state.update_data(items_json=items_json, total=total)

    summary = (
        f"📝 <b>Ваш заказ:</b>\n\n"
        f"🥞 <b>{item['name']}</b>\n"
        f"Кол-во: <b>{quantity}</b> шт.\n"
        f"Цена: <b>{item['price']} ₽ × {quantity} = {total} ₽</b>\n\n"
        f"👤 Имя: <b>{name}</b>\n"
        f"📱 Телефон: <b>{phone}</b>\n\n"
        f"💰 <b>Итого: {total} ₽</b>"
    )

    await message.answer(summary, reply_markup=get_confirm_keyboard())


# === Подтверждение ===
@router.callback_query(F.data == "confirm_order")
async def on_confirm(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    try:
        order_id = add_order(
            name=data["name"],
            phone=data["phone"],
            items_json=data["items_json"],
            total=data["total"],
        )
        await state.clear()
        await callback.message.edit_text(
            f"✅ <b>Заказ #{order_id} принят!</b>\n\n"
            f"Мы скоро свяжемся с тобой по телефону {data['phone']}.\n"
            f"Приятного аппетита! 🍳\n\n"
            f"Или закажи ещё: 📋 Меню",
            reply_markup=get_main_keyboard(),
        )
    except Exception as e:
        await callback.answer(f"Ошибка при сохранении: {e}", show_alert=True)
        return
    await callback.answer()


# === Отмена ===
@router.callback_query(F.data == "cancel_order")
async def on_cancel_order(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Заказ отменён. Хочешь выбрать что-то другое?",
        reply_markup=get_menu_keyboard(),
    )
    await callback.answer()


# === Команда /orders (админ) ===
@router.message(Command("orders"))
async def cmd_orders(message: Message, state: FSMContext):
    from config import ADMIN_ID
    if message.from_user.id != ADMIN_ID:
        await message.answer("⛔ У вас нет доступа.")
        return

    from database import get_orders

    orders = get_orders()
    if not orders:
        await message.answer("📭 Заказов пока нет.")
        return

    text = "📋 <b>Последние заказы:</b>\n\n"
    for o in orders:
        text += (
            f"<b>#{o['id']}</b> | {o['created_at']}\n"
            f"   {o['customer_name']} — {o['customer_phone']}\n"
            f"   {o['items_json']} — <b>{o['total']} ₽</b>\n\n"
        )

    await message.answer(text)
