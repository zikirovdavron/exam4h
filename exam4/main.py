import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup
from sqlalchemy import select,update
from config import BOT_TOKEN
from db import Base, User, engine, async_session,Feedback
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class Mystates(StatesGroup):
    title=State()
    description=State()
    choose_id=State()




kb=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text='add feedback')],
                                 [KeyboardButton(text='See my feedbacks')],
                                 [KeyboardButton(text='See all feedbacks')],
                                 [KeyboardButton(text='Answer to feedback')]
                                 ],resize_keyboard=True)



async def make_admin():
    async with async_session() as session:
        stmt = update(User).where(User.id ==5171879090).values(is_admin=True)
        await session.execute(stmt)
        await session.commit()
asyncio.run(make_admin())

# async def make_notadmin():
#     async with async_session() as session:
#         stmt = update(User).where(User.id == 7101642329).values(is_admin=False)
#         await session.execute(stmt)
#         await session.commit()
# asyncio.run(make_notadmin())



@dp.message(F.text=='/start')
async def get(message:Message):
    user_id=message.from_user.id
    async with async_session() as session:
        result=await session.execute(select(User).where(User.id==user_id))
        user_exist=result.scalar_one_or_none()
        if not user_exist:
            new_user=User(id=user_id,username=message.from_user.username)
            session.add(new_user)
            await session.commit()
            await message.answer(f'Hello new user Choose options:',reply_markup=kb)
        else:
             await message.answer('Welcome again',reply_markup=kb)

@dp.message(F.text=='add feedback')
async def got(message:Message,state:FSMContext):
    await message.answer('Enter title of feedback')
    await state.set_state(Mystates.title)

@dp.message(Mystates.title)
async def get_title(message:Message,state:FSMContext):
    await state.update_data(title=message.text)
    await message.answer('Enter description for feedback')
    await state.set_state(Mystates.description)

@dp.message(Mystates.description)
async def get_description(message:Message,state:FSMContext):
    description=message.text
    data=await state.get_data()
    title=data.get('title')
    user_id = message.from_user.id
    async with async_session() as session:
        new_Feedback=Feedback(
            title=title,
            description=description,
            user_id=user_id
        )
        session.add(new_Feedback)
        await session.commit()
    await message.answer(f"Feedback added succesfully.")
    await state.clear()  




@dp.message(F.text=='See my feedbacks')
async def seet(message:Message):
    user_id = message.from_user.id
    async with async_session() as session:
        show=await session.execute(select(Feedback).where(Feedback.user_id == user_id))
        feeds=show.scalars().all()
        if not feeds:
            await message.answer('You dont have any Feedback')
            return
        feed_text = '\n\n'.join(
    f'\nTitle: {feed.title}\nDescription:{feed.description}'
    for feed  in feeds
)  
        await message.answer(feed_text)


@dp.message(F.text=='See all feedbacks')
async def seet(message:Message):
    async with async_session() as session:
        show=await session.execute(select(Feedback).where(User.is_admin==True))
        feeds=show.scalars().all()
        feed_text = '\n\n'.join(
    f'\nTitle: {feed.title}\nDescription:{feed.description}'
    for feed  in feeds
)  
        await message.answer(feed_text)
   

@dp.message(F.text=='Answer to feedback')
async def answer(message:Message,state:FSMContext):
    async with async_session() as session:
        show=await session.execute(select(Feedback).where(User.is_admin==True))
        feeds=show.scalars().all()
        feed_text = '\n\n'.join(
    f'ID OF FEEDBACK:::{feed.id}\nTitle: {feed.title}\nDescription:{feed.description}'
    for feed  in feeds
)  
        await message.answer(feed_text)
        await message.answer('Choose id for answer')
        await state.set_state(Mystates.choose_id)


@dp.message(Mystates.choose_id)
async def get_answer(message:Message,state:FSMContext):
    await state.update_data(int(idm=message.text))
    async with async_session() as session:


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
