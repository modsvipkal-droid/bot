from aiogram import Router
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from states import Form

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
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
    await message.answer(text, parse_mode=ParseMode.HTML)
    await state.set_state(Form.waiting_for_upi_id)
