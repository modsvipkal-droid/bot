from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_qr_actions_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=" Generate New QR",
        callback_data="generate_new",
        style="success",
        icon_custom_emoji_id="5447434637880098257",
    )
    builder.button(
        text=" Change Amount",
        callback_data="change_amount",
        style="success",
        icon_custom_emoji_id="5445033158456145975",
    )
    builder.button(
        text=" Change UPI ID",
        callback_data="change_upi_id",
        style="success",
        icon_custom_emoji_id="5445137435967126342",
    )
    builder.adjust(1)
    return builder.as_markup()
