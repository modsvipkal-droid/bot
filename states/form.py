from aiogram.fsm.state import State, StatesGroup


class Form(StatesGroup):
    waiting_for_upi_id = State()
    waiting_for_amount = State()
