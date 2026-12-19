from aiogram.fsm.state import State, StatesGroup


class BuyState(StatesGroup):
    selecting_plan = State()
    selecting_payment = State()
    waiting_receipt = State()


class SupportState(StatesGroup):
    waiting_message = State()
