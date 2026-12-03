from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from keyboards.inline import get_main_keyboard, get_menu_keyboard

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "🍳 Привет! Я помогу тебе заказать вкусный завтрак.\n\n"
        "Выбери блюда из меню и оформи заказ. Просто нажимай кнопки 👇",
        reply_markup=get_main_keyboard(),
    )


@router.message(Command("menu"))
async def cmd_menu(message: Message):
    await message.answer("📋 Наше меню завтраков:", reply_markup=get_menu_keyboard())


@router.message(F.text.lower() == "меню")
@router.message(F.text.lower() == "menu")
async def text_menu(message: Message):
    await message.answer("📋 Наше меню завтраков:", reply_markup=get_menu_keyboard())


@router.callback_query(F.data == "show_menu")
async def show_menu_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "📋 Наше меню завтраков:",
        reply_markup=get_menu_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel_from_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Отменено. Хочешь заказать снова?",
        reply_markup=get_main_keyboard(),
    )
    await callback.answer()
