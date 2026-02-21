#FSM
from aiogram.fsm.state import State, StatesGroup #для FSM

class Form(StatesGroup): #далі заводимо поля які буде заповнювати користувач
    name = State()
    age = State()
    email = State()
