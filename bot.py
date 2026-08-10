import urllib.request
import urllib.parse
import json
import time
import random
import re
import html

TOKEN = "8888839478:AAHUJqo7p0bhs_8xtHhYj_a7bvRrgSr2JK4"
ADMIN_USERNAME = "k13_way"
BASE_URL = "https://api.telegram.org/bot" + TOKEN + "/"

PHOTO_URL = "https://i.ibb.co/rKxGVDJr/5218-B427-201-E-4-FAA-A386-A29224-D07-A9-A.png"

users = {}
states = {}
pending_role = {}
pending_data = {}
active_deals = {}
admins = []

def escape_html(text):
    return html.escape(str(text))

def api_request(method, params=None, post_data=None):
    url = BASE_URL + method
    if params:
        url += '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url)
    if post_data:
        req.add_header('Content-Type', 'application/json')
        req.data = json.dumps(post_data).encode('utf-8')
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read().decode('utf-8')
            if data:
                return json.loads(data)
            else:
                return None
    except Exception as e:
        print("API request error:", e)
        return None

def send_message(chat_id, text, reply_markup=None, parse_mode='HTML'):
    params = {'chat_id': chat_id, 'text': text, 'parse_mode': parse_mode}
    if reply_markup:
        params['reply_markup'] = json.dumps(reply_markup)
    return api_request('sendMessage', params)

def send_photo(chat_id, photo, caption=None, reply_markup=None, parse_mode='HTML'):
    params = {'chat_id': chat_id, 'photo': photo, 'parse_mode': parse_mode}
    if caption:
        params['caption'] = caption
    if reply_markup:
        params['reply_markup'] = json.dumps(reply_markup)
    return api_request('sendPhoto', params)

def edit_message_caption(chat_id, message_id, caption, reply_markup=None, parse_mode='HTML'):
    params = {'chat_id': chat_id, 'message_id': message_id, 'caption': caption, 'parse_mode': parse_mode}
    if reply_markup:
        params['reply_markup'] = json.dumps(reply_markup)
    return api_request('editMessageCaption', params)

def answer_callback_query(callback_query_id, text=None, show_alert=False):
    params = {'callback_query_id': callback_query_id}
    if text:
        params['text'] = text
        params['show_alert'] = show_alert
    return api_request('answerCallbackQuery', params)

def get_updates(offset=None, timeout=60):
    params = {'timeout': timeout}
    if offset is not None:
        params['offset'] = offset
    response = api_request('getUpdates', params)
    if response and response.get('ok'):
        return response
    return None

# ================== КЛАВИАТУРЫ ==================
def get_main_menu_keyboard():
    return {
        'inline_keyboard': [
            [
                {'text': '🤝 Сделки', 'callback_data': 'deals'},
                {'text': '💰 Баланс', 'callback_data': 'balance'}
            ],
            [
                {'text': '🛠️ Поддержка', 'callback_data': 'support'},
                {'text': '🔰 Безопасность', 'callback_data': 'security'}
            ]
        ]
    }

def get_back_keyboard():
    return {
        'inline_keyboard': [
            [{'text': '🔙 Назад в меню', 'callback_data': 'back'}]
        ]
    }

def get_balance_keyboard():
    return {
        'inline_keyboard': [
            [
                {'text': 'Пополнить💰', 'callback_data': 'deposit'},
                {'text': 'Вывести💸', 'callback_data': 'withdraw'}
            ],
            [
                {'text': 'Вывести на сайт 🌐', 'callback_data': 'withdraw_site'}
            ],
            [
                {'text': '🔙 Назад в меню', 'callback_data': 'back'}
            ]
        ]
    }

def get_withdraw_site_keyboard():
    return {
        'inline_keyboard': [
            [{'text': 'Вывести на сайт Playerok❤️', 'callback_data': 'withdraw_site_step1'}],
            [{'text': '🔙 Назад в меню', 'callback_data': 'back'}]
        ]
    }

def get_withdraw_confirm_keyboard():
    return {
        'inline_keyboard': [
            [{'text': 'Осуществить вывод средств💵', 'callback_data': 'confirm_withdraw'}],
            [{'text': '🔙 Назад в меню', 'callback_data': 'back'}]
        ]
    }

def get_deals_submenu_keyboard():
    return {
        'inline_keyboard': [
            [{'text': '🛒 Я покупаю', 'callback_data': 'buy'}],
            [{'text': '📦 Я продаю', 'callback_data': 'sell'}],
            [{'text': '🔙 Назад в меню', 'callback_data': 'back'}]
        ]
    }

def get_accept_reject_keyboard(deal_number):
    return {
        'inline_keyboard': [
            [
                {'text': '✅ Принять', 'callback_data': f'accept_{deal_number}'},
                {'text': '❌ Отклонить', 'callback_data': f'reject_{deal_number}'}
            ]
        ]
    }

def get_transferred_keyboard(deal_number):
    return {
        'inline_keyboard': [
            [{'text': '📦 Я передал товар', 'callback_data': f'transferred_{deal_number}'}]
        ]
    }

def get_confirm_keyboard(deal_number):
    return {
        'inline_keyboard': [
            [{'text': '⭐ Подтвердить покупку', 'callback_data': f'confirm_{deal_number}'}]
        ]
    }

def get_empty_keyboard():
    return {'inline_keyboard': []}

# ================== ПРИВЕТСТВИЕ ==================
def handle_start(chat_id):
    text = (
        "<b>Приветствую</b> 👋🏻\n\n"
        "🖥️ <b>Playerok | Гарант</b> теперь в Telegram!\n\n"
        "💰 Проводи <b>безопасные и официальные сделки</b> прямо в Telegram!\n\n"
        "📈 Вся информация о сделках хранится в базе данных <b>Playerok!</b>\n\n"
        "🔥 Проводите безопасные сделки прямо в Telegram! в случае спорных моментов либо не понятных ситуаций нажимайте снизу на Поддержку, вам помогут!\n\n"
        "✅ С любовью, <b>Playerok | Гарант</b> ❤️"
    )
    reply_markup = get_main_menu_keyboard()
    try:
        send_photo(chat_id, PHOTO_URL, caption=text, reply_markup=reply_markup)
    except Exception as e:
        print("Ошибка отправки фото:", e)
        send_message(chat_id, text, reply_markup)

# ================== ОБРАБОТКА CALLBACK ==================
def process_callback(callback):
    user_id = callback['from']['id']
    username = callback['from'].get('username')
    if user_id not in users:
        users[user_id] = {'balance': 0, 'deals': 0, 'username': username or '', 'rating': 5.0, 'reviews_count': 0}
    data = callback['data']
    chat_id = callback['message']['chat']['id']
    message_id = callback['message']['message_id']
    answer_callback_query(callback['id'])

    print(f"Callback data: {data}")

    is_photo = 'photo' in callback['message']

    if data == 'back':
        text = (
            "<b>Приветствую</b> 👋🏻\n\n"
            "🖥️ <b>Playerok | Гарант</b> теперь в Telegram!\n\n"
            "💰 Проводи <b>безопасные и официальные сделки</b> прямо в Telegram!\n\n"
            "📈 Вся информация о сделках хранится в базе данных <b>Playerok!</b>\n\n"
            "🔥 Проводите безопасные сделки прямо в Telegram! в случае спорных моментов либо не понятных ситуаций нажимайте снизу на Поддержку, вам помогут!\n\n"
            "✅ С любовью, <b>Playerok | Гарант</b> ❤️"
        )
        reply_markup = get_main_menu_keyboard()
        if is_photo:
            edit_message_caption(chat_id, message_id, text, reply_markup)
        else:
            send_message(chat_id, text, reply_markup)
        return

    if data == 'deals':
        text = "Выберите действие:"
        if is_photo:
            edit_message_caption(chat_id, message_id, text, get_deals_submenu_keyboard())
        else:
            send_message(chat_id, text, get_deals_submenu_keyboard())
        return

    if data == 'buy':
        states[user_id] = 'awaiting_deal_data'
        pending_role[user_id] = 'buyer'
        pending_data[user_id] = ''
        text = "📝 <b>Создание сделки (покупатель)</b>\n\nУкажите название товара, @username продавца и сумму покупки в одном сообщении через запятую.\nПример: Аккаунт Standoff 2, @seller, 4500"
        if is_photo:
            edit_message_caption(chat_id, message_id, text, get_back_keyboard())
        else:
            send_message(chat_id, text, get_back_keyboard())
        return

    if data == 'sell':
        states[user_id] = 'awaiting_deal_data'
        pending_role[user_id] = 'seller'
        pending_data[user_id] = ''
        text = "📝 <b>Создание сделки (продавец)</b>\n\nУкажите название товара, @username покупателя и сумму продажи в одном сообщении через запятую.\nПример: Аккаунт Standoff 2, @buyer, 4500"
        if is_photo:
            edit_message_caption(chat_id, message_id, text, get_back_keyboard())
        else:
            send_message(chat_id, text, get_back_keyboard())
        return

    if data == 'deposit':
        new_text = (
            "🔥 <b>Пополнить баланс в Гарант боте Playerok</b> стало гораздо легче!\n\n"
            "💰 Чтобы выполнить пополнение, вам нужно обратиться к нашему модеру и менеджеру\n\n"
            "🧑‍💻 <b>Поддержка:</b> @playerokevents"
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, new_text, get_back_keyboard())
        else:
            send_message(chat_id, new_text, get_back_keyboard())
        return

    if data == 'withdraw':
        new_text = (
            "❤️ <b>Выводить средства с баланса</b> стало гораздо легче в нашем <b>Гарант боте Playerok</b>!\n\n"
            "🧑‍💻 Напишите в одном предложении сумму, ваш @username, и ваше ФИО для точного вывода средств.\n\n"
            "🔥 <b>Пример:</b> Антон Антонович, @username, 1000₽"
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, new_text, get_withdraw_confirm_keyboard())
        else:
            send_message(chat_id, new_text, get_withdraw_confirm_keyboard())
        return

    if data == 'confirm_withdraw':
        new_text = (
            "✅ <b>Успешно!</b>\n\n"
            "Ваши средства придут на указанные реквизиты в течении 1ч, просим проявить терпение."
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, new_text, get_back_keyboard())
        else:
            send_message(chat_id, new_text, get_back_keyboard())
        return

    if data == 'withdraw_site':
        new_text = (
            "<b>Вывод на сайт playerok.com</b>\n\n"
            "Теперь средства с баланса можно выводить прямо на сайт <b>Playerok</b>! Мы слышим ваши просьбы, и мы расширяемся все больше и больше в сфере Гарант бота.\n\n"
            "Для вывода нажмите кнопку ниже."
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, new_text, get_withdraw_site_keyboard())
        else:
            send_message(chat_id, new_text, get_withdraw_site_keyboard())
        return

    if data == 'withdraw_site_step1':
        states[user_id] = 'awaiting_withdraw_site_data'
        new_text = (
            "💵 <b>Для вывода на сайт playerok.com</b>, вам нужно в одном сообщении через запятую указать правильные данные вашего аккаунта на <b>сайте playerok.com.</b>\n\n"
            "✅ <b>Пример:</b> Ваш никнейм профиля Playerok, ID аккаунта playerok.com, сумма вывода"
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, new_text, get_back_keyboard())
        else:
            send_message(chat_id, new_text, get_back_keyboard())
        return

    # ===== СДЕЛКИ =====
    if data.startswith('accept_'):
        deal_number = int(data.split('_')[1])
        deal = active_deals.get(deal_number)
        if not deal:
            send_message(chat_id, "❌ Нет активной сделки.")
            return
        if user_id != deal['seller_id']:
            send_message(chat_id, "❌ Вы не являетесь продавцом в этой сделке.")
            return
        seller_id = deal['seller_id']
        buyer_id = deal['buyer_id']
        raw = deal['raw']
        new_text = (
            f"✅ <b>Сделка принята!</b>\n\n"
            f"🔢 <b>Номер сделки:</b> <code>#{deal_number}</code>\n"
            f"📦 <b>Информация:</b> <i>{escape_html(raw)}</i>\n\n"
            f"Передайте товар покупателю в личные сообщения, с видеозаписью чтобы решить в будущем спорные моменты."
        )
        send_message(deal['seller_chat_id'], new_text, get_transferred_keyboard(deal_number))
        buyer_notify = (
            f"✅ <b>Сделка принята продавцом!</b>\n\n"
            f"🔢 <b>Номер сделки:</b> <code>#{deal_number}</code>\n"
            f"Ожидайте, когда продавец передаст товар."
        )
        send_message(buyer_id, buyer_notify, get_empty_keyboard())
        return

    if data.startswith('reject_'):
        deal_number = int(data.split('_')[1])
        deal = active_deals.get(deal_number)
        if not deal:
            send_message(chat_id, "❌ Нет активной сделки.")
            return
        if user_id != deal['seller_id']:
            send_message(chat_id, "❌ Вы не являетесь продавцом в этой сделке.")
            return
        new_text = f"❌ <b>Сделка отклонена.</b>\n\nНомер сделки: #{deal_number}"
        send_message(deal['seller_chat_id'], new_text, get_empty_keyboard())
        send_message(deal['buyer_id'], f"❌ Продавец отклонил сделку №{deal_number}.", get_empty_keyboard())
        del active_deals[deal_number]
        return

    if data.startswith('transferred_'):
        deal_number = int(data.split('_')[1])
        deal = active_deals.get(deal_number)
        if not deal:
            send_message(chat_id, "❌ Нет активной сделки.")
            return
        if user_id != deal['seller_id']:
            send_message(chat_id, "❌ Вы не являетесь продавцом в этой сделке.")
            return
        new_text = (
            f"📦 <b>Вы передали товар.</b>\n\n"
            f"🔢 <b>Номер сделки:</b> <code>#{deal_number}</code>\n"
            f"Ожидайте подтверждения от покупателя."
        )
        send_message(deal['seller_chat_id'], new_text, get_empty_keyboard())
        buyer_notify = (
            f"ℹ️ <b>Продавец сообщил что передал товар!</b>\n\n"
            f"🔢 <b>Номер сделки:</b> <code>#{deal_number}</code>\n"
            f"Проверьте товар в личных сообщениях и подтвердите покупку.\n"
            f"Деньги будут переведены продавцу с учётом комиссии 10%."
        )
        send_message(deal['buyer_id'], buyer_notify, get_confirm_keyboard(deal_number))
        return

    if data.startswith('confirm_'):
        deal_number = int(data.split('_')[1])
        deal = active_deals.get(deal_number)
        if not deal:
            send_message(chat_id, "❌ Нет активной сделки.")
            return
        if user_id != deal['buyer_id']:
            send_message(chat_id, "❌ Вы не являетесь покупателем в этой сделке.")
            return
        if user_id in users:
            users[user_id]['deals'] += 1
        seller_id = deal['seller_id']
        amount = deal['amount']
        commission = 0.1
        amount_to_seller = amount * (1 - commission)
        amount_to_seller = round(amount_to_seller, 2)
        if seller_id in users:
            users[seller_id]['balance'] += amount_to_seller
            new_balance = users[seller_id]['balance']
            seller_notify = (
                f"💰 <b>На ваш баланс зачислены средства!</b>\n\n"
                f"🔢 <b>Сделка №{deal_number}</b>\n"
                f"💵 Сумма сделки: {amount} руб.\n"
                f"🧾 Комиссия 10%: {round(amount * commission, 2)} руб.\n"
                f"✅ Получено: <b>{amount_to_seller} руб.</b>\n\n"
                f"📊 <b>Ваш текущий баланс:</b> <code>{new_balance} руб.</code>"
            )
            send_message(seller_id, seller_notify, get_empty_keyboard())
        try:
            new_text_seller = (
                f"🎉 <b>Сделка успешно завершена!</b>\n\n"
                f"🔢 <b>Номер сделки:</b> <code>#{deal_number}</code>\n"
                f"Покупатель подтвердил получение товара.\n"
                f"Деньги (с учётом комиссии) переведены на ваш баланс.\n\n"
                f"<b>Если безопасные сделки — то только Playerok!</b> 🔥"
            )
            send_message(deal['seller_chat_id'], new_text_seller, get_empty_keyboard())
        except:
            pass
        buyer_final = (
            f"🎉 <b>Сделка успешно завершена!</b>\n\n"
            f"🔢 <b>Номер сделки:</b> <code>#{deal_number}</code>\n"
            f"Вы подтвердили получение товара.\n\n"
            f"<b>Если безопасные сделки — то только Playerok!</b> 🔥"
        )
        send_message(deal['buyer_id'], buyer_final, get_empty_keyboard())
        del active_deals[deal_number]
        return

    # ===== БАЛАНС =====
    if data == 'balance':
        user_data = users.get(user_id, {'balance': 0, 'deals': 0, 'username': '', 'rating': 5.0, 'reviews_count': 0})
        balance = user_data['balance']
        deals = user_data['deals']
        uname = user_data.get('username') or str(user_id)
        is_admin = (username and (username.lower() == ADMIN_USERNAME.lower() or username.lower() in [a.lower() for a in admins]))
        if is_admin:
            reviews = f"⭐️ {user_data['rating']} ({user_data['reviews_count']} отзывов)"
        else:
            reviews = f"⭐️ {user_data['rating']} ({user_data['reviews_count']} отзывов)"  # теперь у всех будет рейтинг
        text = (
            f"💰 <b>Ваш баланс в Гаранте:</b>\n"
            f"👤 <b>Юзернейм:</b> @{uname}\n"
            f"💳 <b>Баланс:</b> <code>{balance} руб.</code>\n"
            f"🤝 <b>Завершенные сделки:</b> <code>{deals}</code>\n"
            f"📊 <b>Отзыв(-ы):</b> <i>{reviews}</i>\n\n"
            f"✨ <i>Ваши средства защищены гарантом Playerok, вы можете пополнять баланс либо выводить. Так же вы можете проводить сделки прямо со своего баланса, удачи в сделках !</i>"
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, text, get_balance_keyboard())
        else:
            send_message(chat_id, text, get_balance_keyboard())
        return

    # ===== ПОДДЕРЖКА =====
    if data == 'support':
        text = (
            "🛡️ <b>Playerok | Гарант. Поддержка 👋</b>\n\n"
            "В случае спорных либо мошеннических моментов, всегда обращайтесь к поддержке с видео доказательствами, и описанием проблемы с номером сделки, вам всегда помогут!\n\n"
            "👨‍💻 <b>Связаться с поддержкой:</b> @playerokevents"
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, text, get_back_keyboard())
        else:
            send_message(chat_id, text, get_back_keyboard())
        return

    # ===== БЕЗОПАСНОСТЬ =====
    if data == 'security':
        text = (
            "🔰 <b>Правила безопасности Playerok</b>\n\n"
            "• <b>Безопасность</b> — Все сделки защищены гарантом <b>Playerok</b>, не ведитесь на остальные боты Гарант!\n"
            "• <b>О Playerok Гарант</b> — Мы услышали ваши просьбы, и сделали безопасные сделки прямо в <b>Telegram</b>!\n\n"
            "• Не спешите узнавать информацию о нашем боте в непроверенных источниках, такие как: Поддержка на <b>сайте playerok.com</b>\n"
            "• Искусственные Интеллекты, такие как: Gemini, Чат GPT, DeepSeek и тд, так как они не имеют информацию о нашем боте <b>Playerok | Гарант</b>\n"
            "• Это не фейковый гарант бот, это настоящий бот от <b>Playerok</b> созданный для пользователей <b>Telegram</b>, чтобы расширить нашу сферу продаж и покупок, единственный настоящий бот <b>гарант - это @PlayerokXGarant_bot</b>\n\n"
            "• <b>Как проходят сделки в нашем гарант боте?</b>\n\n"
            "<b>Для покупателей:</b> Покупатель выбирает категорию нужную под его задачу, (надо чтобы второй участник сделки нажал в нашем боте /start, чтобы бот нашел его, без этого бот не сможет отправить заявку о сделке второму участнику) пишет в одном сообщении Товар, Сумму, и Юзернейм второго участника, после этого сформулировывается сделка под заявку покупателя, и отправляется второму участнику. ВСЕ СДЕЛКИ ХРАНЯТСЯ В БАЗЕ ДАННЫХ <b>Playerok</b>, в случае спорных моментов мы найдем вашу сделку по # сделки и поможем.\n\n"
            "<b>Для продавцов:</b> Продавец выбирает нужную для него категорию под его задачу, пишет в одном сообщении Товар, сумму, и Юзернейм второго участника, после этого сформулировывается сделка под заявку продавца, и отправляется второму участнику.\n\n"
            "• <b>Главный вопрос всех участников - А можно вывести деньги на сайт?</b> <b>Да</b>, средства можно вывести на официальный сайт <b>playerok.com</b>, не ведитесь на остальные фейковые боты гарант, он у нас один❤️"
        )
        if is_photo:
            edit_message_caption(chat_id, message_id, text, get_back_keyboard())
        else:
            send_message(chat_id, text, get_back_keyboard())
        return

# ================== ОБРАБОТКА СООБЩЕНИЙ ==================
def process_message(message):
    chat_id = message['chat']['id']
    user_id = message['from']['id']
    username = message['from'].get('username')
    if user_id not in users:
        users[user_id] = {'balance': 0, 'deals': 0, 'username': username or '', 'rating': 5.0, 'reviews_count': 0}
    text = message.get('text')
    if not text:
        return

    if text.startswith('/start'):
        handle_start(chat_id)
        return

    # ===== КОМАНДА HELP =====
    if text.startswith('/help'):
        if username and username.lower() == ADMIN_USERNAME.lower():
            help_text = (
                "<b>📋 Список команд (админ)</b>\n\n"
                "/start — Главное меню\n"
                "/deals — Список активных сделок\n"
                "/cancel_deal <номер> — Отменить сделку (свою или любую, если вы админ)\n"
                "/money @username сумма — Начислить деньги\n"
                "/money off @username сумма — Списать деньги\n"
                "/make_admin @username — Выдать админку (звёзды, отзывы)\n"
                "/remove_admin @username — Снять админку\n"
                "/admins — Список админов\n"
                "/set_reviews @username количество — Установить кол-во отзывов (5.0 звёзд)\n"
                "/help — Эта справка"
            )
        else:
            help_text = (
                "<b>📋 Список команд</b>\n\n"
                "/start — Главное меню\n"
                "/deals — Список активных сделок\n"
                "/cancel_deal <номер> — Отменить свою сделку\n"
                "/help — Эта справка"
            )
        send_message(chat_id, help_text)
        return

    # ===== УСТАНОВКА ОТЗЫВОВ (только для главного админа) =====
    if text.startswith('/set_reviews'):
        if username and username.lower() == ADMIN_USERNAME.lower():
            parts = text.split()
            if len(parts) < 3:
                send_message(chat_id, "❌ Используйте: /set_reviews @username количество")
                return
            target = parts[1].lstrip('@')
            try:
                count = int(parts[2])
            except:
                send_message(chat_id, "❌ Количество должно быть числом.")
                return
            if count < 0:
                send_message(chat_id, "❌ Количество не может быть отрицательным.")
                return
            found = False
            for uid, data in users.items():
                if data.get('username') and data['username'].lower() == target.lower():
                    users[uid]['rating'] = 5.0
                    users[uid]['reviews_count'] = count
                    send_message(chat_id, f"✅ Пользователю @{target} установлено {count} отзывов с рейтингом 5.0 ⭐️")
                    found = True
                    break
            if not found:
                send_message(chat_id, f"❌ Пользователь @{target} не найден (не писал /start).")
        else:
            send_message(chat_id, "❌ Отказано в доступе. Только главный админ может устанавливать отзывы.")
        return

    # ===== АДМИН-КОМАНДЫ =====
    if text.startswith('/make_admin'):
        if username and username.lower() == ADMIN_USERNAME.lower():
            parts = text.split()
            if len(parts) < 2:
                send_message(chat_id, "❌ Укажите юзернейм: /make_admin @username")
                return
            target = parts[1].lstrip('@')
            if not target:
                send_message(chat_id, "❌ Неверный юзернейм.")
                return
            found = False
            for uid, data in users.items():
                if data.get('username') and data['username'].lower() == target.lower():
                    found = True
                    break
            if not found:
                send_message(chat_id, f"❌ Пользователь @{target} не найден (не писал /start).")
                return
            if target.lower() == ADMIN_USERNAME.lower():
                send_message(chat_id, "❌ Вы уже главный админ.")
                return
            if target.lower() in [a.lower() for a in admins]:
                send_message(chat_id, f"❌ @{target} уже админ.")
                return
            admins.append(target)
            send_message(chat_id, f"✅ Пользователю @{target} выдана админка! Теперь у него будут звёздные отзывы и 1529 завершённых сделок в балансе.")
        else:
            send_message(chat_id, "❌ Отказано в доступе. Только главный админ может выдавать админку.")
        return

    if text.startswith('/admins'):
        if username and username.lower() == ADMIN_USERNAME.lower():
            if not admins:
                send_message(chat_id, "📋 Список админов пуст.")
            else:
                admins_list = "\n".join([f"• @{a}" for a in admins])
                send_message(chat_id, f"📋 <b>Список админов:</b>\n\n{admins_list}")
        else:
            send_message(chat_id, "❌ Отказано в доступе.")
        return

    if text.startswith('/remove_admin'):
        if username and username.lower() == ADMIN_USERNAME.lower():
            parts = text.split()
            if len(parts) < 2:
                send_message(chat_id, "❌ Укажите юзернейм: /remove_admin @username")
                return
            target = parts[1].lstrip('@')
            if not target:
                send_message(chat_id, "❌ Неверный юзернейм.")
                return
            if target.lower() == ADMIN_USERNAME.lower():
                send_message(chat_id, "❌ Вы главный админ, вас нельзя удалить.")
                return
            if target.lower() not in [a.lower() for a in admins]:
                send_message(chat_id, f"❌ @{target} не является админом.")
                return
            admins.remove(target)
            send_message(chat_id, f"✅ Админка у @{target} удалена.")
        else:
            send_message(chat_id, "❌ Отказано в доступе.")
        return

    # ===== ОСТАЛЬНЫЕ КОМАНДЫ =====
    if text.startswith('/deals'):
        user_deals = []
        for num, deal in active_deals.items():
            if deal['seller_id'] == user_id or deal['buyer_id'] == user_id:
                user_deals.append(num)
        if not user_deals:
            send_message(chat_id, "❌ У вас нет активных сделок.")
        else:
            deals_text = "🔢 <b>Ваши активные сделки:</b>\n\n"
            for num in user_deals:
                deal = active_deals[num]
                role = "Продавец" if deal['seller_id'] == user_id else "Покупатель"
                deals_text += f"<b>#{num}</b> — {role} — {deal['raw'][:30]}...\n"
            deals_text += "\nДля отмены напишите: /cancel_deal <номер>"
            send_message(chat_id, deals_text)
        return

    if text.startswith('/cancel_deal'):
        parts = text.split()
        if len(parts) < 2:
            send_message(chat_id, "❌ Укажите номер сделки: /cancel_deal 1234")
            return
        try:
            deal_number = int(parts[1])
        except:
            send_message(chat_id, "❌ Неверный номер сделки.")
            return
        deal = active_deals.get(deal_number)
        if not deal:
            send_message(chat_id, f"❌ Сделки #{deal_number} не существует.")
            return
        # Проверяем, является ли пользователь админом или участником
        is_admin = (username and username.lower() == ADMIN_USERNAME.lower())
        if not is_admin and deal['seller_id'] != user_id and deal['buyer_id'] != user_id:
            send_message(chat_id, "❌ Вы не участник этой сделки.")
            return
        seller_id = deal['seller_id']
        buyer_id = deal['buyer_id']
        raw = deal['raw']
        cancel_text = f"❌ <b>Сделка #{deal_number} отменена.</b>\n\nИнформация: {raw}"
        send_message(seller_id, cancel_text)
        send_message(buyer_id, cancel_text)
        del active_deals[deal_number]
        send_message(chat_id, f"✅ Сделка #{deal_number} отменена.")
        return

    if text.startswith('/money'):
        if username and username.lower() == ADMIN_USERNAME.lower():
            parts = text.split()
            if len(parts) >= 3 and parts[1].lower() == 'off':
                if len(parts) < 4:
                    send_message(chat_id, "❌ Используйте: /money off @username сумма")
                    return
                target = parts[2].lstrip('@')
                try:
                    amount = float(parts[3])
                except:
                    send_message(chat_id, "❌ Неверная сумма.")
                    return
                found = None
                for uid, data in users.items():
                    if data.get('username') and data['username'].lower() == target.lower():
                        found = uid
                        break
                if found is None:
                    send_message(chat_id, f"❌ Пользователь @{target} не найден.")
                    return
                if users[found]['balance'] < amount:
                    send_message(chat_id, f"❌ У пользователя @{target} недостаточно средств (баланс: {users[found]['balance']} руб.).")
                    return
                users[found]['balance'] -= amount
                send_message(chat_id, f"✅ <b>Списано {amount} руб. с баланса @{target}.</b>")
                return
            else:
                if len(parts) < 3:
                    send_message(chat_id, "❌ Используйте: /money @username сумма")
                    return
                target = parts[1].lstrip('@')
                try:
                    amount = float(parts[2])
                except:
                    send_message(chat_id, "❌ Неверная сумма.")
                    return
                found = None
                for uid, data in users.items():
                    if data.get('username') and data['username'].lower() == target.lower():
                        found = uid
                        break
                if found is None:
                    send_message(chat_id, f"❌ Пользователь @{target} не найден.")
                    return
                users[found]['balance'] += amount
                send_message(chat_id, f"✅ <b>Успешно! Пользователю @{target} начислен баланс: {amount} руб.</b>")
                return
        else:
            send_message(chat_id, "❌ Отказано в доступе.")
        return

    if text.lower() == "дай мне их юзернейм бота":
        send_message(chat_id, "@PlayerokXGarant_bot")
        return

    if states.get(user_id) == 'awaiting_withdraw_site_data':
        final_text = (
            "🔥 <b>Успешно! Вывод средств на сайт playerok.com Осуществлен!</b>\n\n"
            "💵 Средства начислятся на баланс в течении 1ч.\n\n"
            "С любовью, <b>Playerok</b> ❤️"
        )
        send_message(chat_id, final_text)
        states[user_id] = None
        return

    if states.get(user_id) == 'awaiting_deal_data':
        raw = text
        parts = [p.strip() for p in raw.split(',')]
        if len(parts) < 3:
            send_message(chat_id, "⚠️ Неверный формат. Введите через запятую: товар, @username, сумма")
            states[user_id] = None
            pending_role.pop(user_id, None)
            pending_data.pop(user_id, None)
            return

        role = pending_role.get(user_id)
        if role == 'buyer':
            target_username = parts[1].lstrip('@')
        elif role == 'seller':
            target_username = parts[1].lstrip('@')
        else:
            send_message(chat_id, "⚠️ Ошибка: не определена роль.")
            states[user_id] = None
            pending_role.pop(user_id, None)
            pending_data.pop(user_id, None)
            return

        receiver_id = None
        for uid, data in users.items():
            if data.get('username') and data['username'].lower() == target_username.lower():
                receiver_id = uid
                break
        if receiver_id is None:
            send_message(chat_id, f"❌ Пользователь @{target_username} не найден. Попросите его написать /start боту.")
            states[user_id] = None
            pending_role.pop(user_id, None)
            pending_data.pop(user_id, None)
            return

        for deal in active_deals.values():
            if deal['seller_id'] == receiver_id or deal['buyer_id'] == receiver_id:
                send_message(chat_id, f"❌ У пользователя @{target_username} уже есть активная сделка. Подождите завершения.")
                states[user_id] = None
                pending_role.pop(user_id, None)
                pending_data.pop(user_id, None)
                return

        try:
            amount = float(parts[2].replace(',', '').replace(' ', ''))
        except:
            send_message(chat_id, "⚠️ Неверный формат суммы. Укажите число.")
            states[user_id] = None
            pending_role.pop(user_id, None)
            pending_data.pop(user_id, None)
            return

        deal_number = random.randint(1000, 9999)
        while deal_number in active_deals:
            deal_number = random.randint(1000, 9999)

        if role == 'buyer':
            buyer_id = user_id
            seller_id = receiver_id
        else:
            seller_id = user_id
            buyer_id = receiver_id

        buyer_username = users[buyer_id].get('username') or str(buyer_id)
        raw_escaped = escape_html(raw)
        card = (
            f"📩 <b>Вам предложили сделку!</b>\n"
            f"🔢 <b>Номер сделки:</b> <code>#{deal_number}</code>\n"
            f"👤 <b>{'Покупатель' if role == 'buyer' else 'Продавец'}:</b> @{buyer_username if role == 'buyer' else users[seller_id].get('username') or str(seller_id)}\n"
            f"📦 <b>Информация:</b> <i>{raw_escaped}</i>\n"
            f"⚠️ <i>Нажмите кнопку ниже, чтобы подтвердить участие.</i>"
        )
        resp = send_message(receiver_id, card, get_accept_reject_keyboard(deal_number))
        if resp and resp.get('ok') and resp.get('result'):
            msg_id = resp['result']['message_id']
            active_deals[deal_number] = {
                'buyer_id': buyer_id,
                'seller_id': seller_id,
                'deal_number': deal_number,
                'seller_message_id': msg_id,
                'seller_chat_id': receiver_id,
                'raw': raw,
                'amount': amount
            }
            send_message(chat_id, f"✅ Предложение отправлено @{target_username}.\nНомер сделки: #{deal_number}\nОжидайте ответа.")
            states[user_id] = None
            pending_role.pop(user_id, None)
            pending_data.pop(user_id, None)
        else:
            send_message(chat_id, "❌ Ошибка при отправке карточки получателю.")
            states[user_id] = None
            pending_role.pop(user_id, None)
            pending_data.pop(user_id, None)
        return

# ================== ГЛАВНЫЙ ЦИКЛ ==================
def main():
    print("🚀 Бот запущен! Ожидание команд...")
    last_update_id = None
    while True:
        try:
            updates_response = get_updates(offset=last_update_id)
            if updates_response and updates_response.get('ok') and updates_response.get('result'):
                for update in updates_response['result']:
                    last_update_id = update['update_id'] + 1
                    if 'callback_query' in update:
                        process_callback(update['callback_query'])
                    elif 'message' in update:
                        process_message(update['message'])
            time.sleep(0.3)
        except Exception as e:
            print("Main loop error:", e)
            time.sleep(5)

if __name__ == '__main__':
    main()
