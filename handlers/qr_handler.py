import logging

from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from keyboards import get_qr_actions_keyboard
from states import Form
from utils import generate_upi_qr, validate_amount, validate_upi_id

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text, StateFilter(Form.waiting_for_upi_id))
async def process_upi_id(message: Message, state: FSMContext) -> None:
    upi_id = message.text.strip()
    if not upi_id:
        await message.answer(
            '<tg-emoji emoji-id="5042112436648281096">❌</tg-emoji> UPI ID cannot be empty. Please enter a valid UPI ID.',
            parse_mode=ParseMode.HTML,
        )
        return
    if not validate_upi_id(upi_id):
        text = (
            '<tg-emoji emoji-id="5042112436648281096">❌</tg-emoji> Invalid UPI ID <tg-emoji emoji-id="6052991826518873591">📌</tg-emoji>\n\n'
            '<tg-emoji emoji-id="6052991826518873591">📌</tg-emoji> Please enter a valid UPI ID. <tg-emoji emoji-id="6339201691140758295">🛍</tg-emoji>\n'
            '<tg-emoji emoji-id="6053062818033309122">❗️</tg-emoji> Example: example@upi <tg-emoji emoji-id="6053030717447739471">🆒</tg-emoji>'
        )
        await message.answer(text, parse_mode=ParseMode.HTML)
        return

    await state.update_data(upi_id=upi_id)
    await state.set_state(Form.waiting_for_amount)
    text = (
        f'<tg-emoji emoji-id="6269530591385882451">✅</tg-emoji> UPI ID saved: <code>{upi_id}</code>\n\n'
        '<tg-emoji emoji-id="5156877291397055163">👑</tg-emoji> Now, please enter the amount (₹): <tg-emoji emoji-id="4999015678238262018">✨</tg-emoji>\n'
        '<tg-emoji emoji-id="5235570365094188078">💬</tg-emoji> Example: 500 or 199.50 <tg-emoji emoji-id="5417924076503062111">💰</tg-emoji>'
    )
    await message.answer(text, parse_mode=ParseMode.HTML)


@router.message(F.text, StateFilter(Form.waiting_for_amount))
async def process_amount(message: Message, state: FSMContext) -> None:
    amount_text = message.text.strip()
    if not amount_text:
        await message.answer(
            '<tg-emoji emoji-id="6052867933892254014">⚠️</tg-emoji> Amount cannot be empty. Please enter a valid amount.',
            parse_mode=ParseMode.HTML,
        )
        return

    result = validate_amount(amount_text)
    if result is False:
        text = (
            '<tg-emoji emoji-id="6052867933892254014">⚠️</tg-emoji> <b>Invalid Amount</b> <tg-emoji emoji-id="6053315100117309042">⚠️</tg-emoji>\n\n'
            '<tg-emoji emoji-id="6052991826518873591">📌</tg-emoji> Please enter a valid numeric amount greater than 0. <tg-emoji emoji-id="6053062818033309122">❗️</tg-emoji>\n'
            '<tg-emoji emoji-id="6053142399482339205">🔔</tg-emoji> Examples: <code>100</code>, <code>499.99</code> <tg-emoji emoji-id="6053104294532487625">💵</tg-emoji>'
        )
        await message.answer(text, parse_mode=ParseMode.HTML)
        return

    amount: float = result  # type: ignore[assignment]
    data = await state.get_data()
    upi_id: str | None = data.get("upi_id")
    if not upi_id:
        await message.answer(
            '<tg-emoji emoji-id="5042112436648281096">❌</tg-emoji> Session expired. Please start over with /start.',
            parse_mode=ParseMode.HTML,
        )
        await state.clear()
        return

    await state.update_data(amount=amount)

    try:
        qr_bytes = generate_upi_qr(upi_id, amount)
    except Exception as e:
        logger.error("QR generation failed: %s", e, exc_info=True)
        await message.answer(
            '<tg-emoji emoji-id="5042112436648281096">❌</tg-emoji> Failed to generate QR code. Please try again.',
            parse_mode=ParseMode.HTML,
        )
        await state.set_state(Form.waiting_for_upi_id)
        await message.answer(
            '<tg-emoji emoji-id="6053023136830462029">🥇</tg-emoji> Please enter your UPI ID again:',
            parse_mode=ParseMode.HTML,
        )
        return

    caption = (
        f'<tg-emoji emoji-id="5039643534827717738">🗣️</tg-emoji> UPI QR Generated Successfully <tg-emoji emoji-id="5039753786638205957">▶️</tg-emoji>\n'
        f'<tg-emoji emoji-id="5258362837411045098">👤</tg-emoji> UPI ID:\n<code>{upi_id}</code>\n\n'
        f'<tg-emoji emoji-id="6064465217469814886">💰</tg-emoji> Amount:\n₹{amount:.2f}\n\n'
        f'<tg-emoji emoji-id="5041852827350074289">🆕</tg-emoji> Scan this QR using any UPI app. <tg-emoji emoji-id="5039895103947146186">📍</tg-emoji>\n'
        f'<tg-emoji emoji-id="5042102141611672423">🔝</tg-emoji> Developer @kal_mods <tg-emoji emoji-id="5039727497143387500">👑</tg-emoji>'
    )

    photo = BufferedInputFile(file=qr_bytes, filename="upi_qr.png")
    await message.answer_photo(
        photo=photo,
        caption=caption,
        parse_mode=ParseMode.HTML,
        reply_markup=get_qr_actions_keyboard(),
    )

    await state.clear()
    await state.update_data(upi_id=upi_id, amount=amount)


@router.callback_query(F.data == "generate_new")
async def generate_new(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    text = (
        '<tg-emoji emoji-id="4963072209334567688">👋</tg-emoji> Welcome! <tg-emoji emoji-id="6053074925546118479">💭</tg-emoji>\n\n'
        '<tg-emoji emoji-id="6053400522721859262">🗑</tg-emoji> Please send: <tg-emoji emoji-id="6338899694810307622">🗣️</tg-emoji>\n'
        '• <tg-emoji emoji-id="6053023136830462029">🥇</tg-emoji> Your UPI ID \n'
        '• <tg-emoji emoji-id="6053065150200552071">🥈</tg-emoji> Payment Amount \n\n'
        '<tg-emoji emoji-id="5253742260054409879">✉️</tg-emoji> Once received, I\'ll generate and send your custom amount Payment QR Code instantly. <tg-emoji emoji-id="6053229479944264545">✨</tg-emoji>\n\n'
        '<tg-emoji emoji-id="4990540870244632171">✅</tg-emoji> Thank you! <tg-emoji emoji-id="6053142399482339205">🔔</tg-emoji>\n'
        '<tg-emoji emoji-id="6338946058982267602">👑</tg-emoji> Dev @kal_mods <tg-emoji emoji-id="6052871610384260126">🔝</tg-emoji>'
    )
    await callback.message.answer(text, parse_mode=ParseMode.HTML)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await state.set_state(Form.waiting_for_upi_id)


@router.callback_query(F.data == "change_amount")
async def change_amount(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    if "upi_id" not in data:
        await callback.message.answer(
            '<tg-emoji emoji-id="5042112436648281096">❌</tg-emoji> Session expired. Please start over with /start.',
            parse_mode=ParseMode.HTML,
        )
        await state.clear()
        return

    await state.set_state(Form.waiting_for_amount)
    text = (
        f'<tg-emoji emoji-id="5258362837411045098">👤</tg-emoji> Current UPI ID: <code>{data["upi_id"]}</code>\n\n'
        '<tg-emoji emoji-id="5156877291397055163">👑</tg-emoji> Please enter the new <b>amount (₹)</b>: <tg-emoji emoji-id="4999015678238262018">✨</tg-emoji>\n'
        '<tg-emoji emoji-id="5235570365094188078">💬</tg-emoji> Example: 500 or 199.50 <tg-emoji emoji-id="5417924076503062111">💰</tg-emoji>'
    )
    await callback.message.answer(text, parse_mode=ParseMode.HTML)
    try:
        await callback.message.delete()
    except Exception:
        pass


@router.callback_query(F.data == "change_upi_id")
async def change_upi_id(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(Form.waiting_for_upi_id)
    text = (
        '<tg-emoji emoji-id="6053023136830462029">🥇</tg-emoji> Please enter your new <b>UPI ID</b>:\n'
        '<tg-emoji emoji-id="6053062818033309122">❗️</tg-emoji> Example: example@upi <tg-emoji emoji-id="6053030717447739471">🆒</tg-emoji>'
    )
    await callback.message.answer(text, parse_mode=ParseMode.HTML)
    try:
        await callback.message.delete()
    except Exception:
        pass
