from flask import Flask, Response, request, redirect, url_for, session
import mysql.connector
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Задайте секретный ключ для сессий

# Конфигурация базы данных
db_config = {
    'host': '127.0.1.28',
    'user': 'root',
    'password': '',
    'database': 'forum_message'
}

# Функция для получения типа текущего пользователя
def get_current_user_type():
    if 'user_id' not in session:
        return None
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT type FROM Users WHERE userID = %s", (session['user_id'],))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user['type'] if user else None
    except Exception as e:
        print(f"Ошибка при получении типа пользователя: {e}")
        return None

# Страница регистрации
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fio = request.form.get('fio')
        phone = request.form.get('phone')
        login_input = request.form.get('login')
        password = request.form.get('password')
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Users WHERE login=%s OR phone=%s", (login_input, phone))
        existing_user = cursor.fetchone()
        if existing_user:
            cursor.close()
            conn.close()
            errors = []
            if existing_user['login'] == login_input:
                errors.append("Этот логин уже занят.")
            if existing_user['phone'] == phone:
                errors.append("Этот телефон уже зарегистрирован.")
            return render_registration(" ".join(errors))
        cursor.execute(
            "INSERT INTO Users (fio, phone, login, password, type) VALUES (%s, %s, %s, %s, %s)",
            (fio, phone, login_input, password, 'Заказчик')
        )
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('login'))
    return render_registration()

def render_registration(error_msg=''):
    return f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8" />
        <title>Регистрация</title>
        <style>
            body {{
                background-color: #f0f0f0;
                font-family: 'Candara', sans-serif;
                display: flex;
                align-items: center;
                justify-content: center;
                height: 100vh;
                margin: 0;
            }}
            .container {{
                background-color: #fff;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                max-width: 400px;
                width: 100%;
                box-sizing: border-box;
            }}
            h2 {{
                text-align: center;
                color: #355CBD;
                margin-bottom: 20px;
            }}
            form {{
                display: flex;
                flex-direction: column;
            }}
            input[type=text], input[type=password] {{
                padding: 10px;
                margin: 10px 0;
                border-radius: 5px;
                border: 1px solid #ccc;
                font-size: 1em;
            }}
            button {{
                padding: 12px;
                background-color: #355CBD;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 1em;
                cursor: pointer;
                margin-top: 10px;
            }}
            button:hover {{
                background-color: #2E4FAF;
            }}
            .error {{
                color: red;
                text-align: center;
                margin-top: 10px;
            }}
            .bottom-links {{
                margin-top: 15px;
                text-align: center;
                font-size: 0.95em;
            }}
            .bottom-links a {{
                color: #0066cc;
                text-decoration: none;
                font-weight: bold;
            }}
            .bottom-links a:hover {{
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Регистрация</h2>
            <form method="POST">
                <input type="text" name="fio" placeholder="ФИО" required />
                <input type="text" name="phone" placeholder="Телефон" required />
                <input type="text" name="login" placeholder="Логин" required />
                <input type="password" name="password" placeholder="Пароль" required />
                <button type="submit">Зарегистрироваться</button>
            </form>
            {'<div class="error">' + error_msg + '</div>' if error_msg else ''}
            <div class="bottom-links">
                Уже есть аккаунт? <a href="/login">Войти</a>
            </div>
        </div>
    </body>
    </html>
    """

# Страница входа
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_input = request.form.get('login')
        password = request.form.get('password')
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Users WHERE login=%s AND password=%s", (login_input, password))
        user = cursor.fetchone()
        if user:
            session['user_id'] = user['userID']
            session['username'] = user['fio']
            session['user_type'] = user['type']  # Сохраняем тип пользователя в сессии
            cursor.close()
            conn.close()
            return redirect(url_for('main_page'))
        else:
            cursor.execute("SELECT * FROM Users WHERE login=%s", (login_input,))
            user_exists = cursor.fetchone()
            cursor.close()
            conn.close()
            if user_exists:
                return render_login("Неверный пароль.")
            else:
                return render_login("Пользователь с таким логином не найден.")
    return render_login()

def render_login(error_msg=''):
    return f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8" />
        <title>Вход</title>
        <style>
            body {{
                background-color: #f0f0f0;
                font-family: 'Candara', sans-serif;
                display: flex;
                align-items: center;
                justify-content: center;
                height: 100vh;
                margin: 0;
            }}
            .container {{
                background-color: #fff;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                max-width: 400px;
                width: 100%;
                box-sizing: border-box;
            }}
            h2 {{
                text-align: center;
                color: #355CBD;
                margin-bottom: 20px;
            }}
            form {{
                display: flex;
                flex-direction: column;
            }}
            input[type=text], input[type=password] {{
                padding: 10px;
                margin: 10px 0;
                border-radius: 5px;
                border: 1px solid #ccc;
                font-size: 1em;
            }}
            button {{
                padding: 12px;
                background-color: #355CBD;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 1em;
                cursor: pointer;
                margin-top: 10px;
            }}
            button:hover {{
                background-color: #2E4FAF;
            }}
            .error {{
                color: red;
                text-align: center;
                margin-top: 10px;
            }}
            .bottom-links {{
                margin-top: 15px;
                text-align: center;
                font-size: 0.95em;
            }}
            .bottom-links a {{
                color: #0066cc;
                text-decoration: none;
                font-weight: bold;
            }}
            .bottom-links a:hover {{
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Вход в систему</h2>
            <form method="POST">
                <input type="text" name="login" placeholder="Логин" required />
                <input type="password" name="password" placeholder="Пароль" required />
                <button type="submit">Войти</button>
            </form>
            {'<div class="error">' + error_msg + '</div>' if error_msg else ''}
            <div class="bottom-links">
                Нет аккаунта? <a href="/register">Зарегистрироваться</a>
            </div>
        </div>
    </body>
    </html>
    """

# Выход
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Основная страница с заявками
@app.route('/')
def main_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return index()

def index():
    # Получение типа пользователя
    user_type = get_current_user_type()
    is_customer = user_type == 'Заказчик'
    
    # Получение фильтра статуса
    status_filter = request.args.get('status', '')
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    # Для всех пользователей показываем все заявки
    if status_filter:
        cursor.execute("SELECT * FROM Requests WHERE requestStatus = %s", (status_filter,))
    else:
        cursor.execute("SELECT * FROM Requests")
    
    requests_data = cursor.fetchall()
    cursor.close()
    conn.close()

    # Формируем кнопки фильтров
    status_options = ['Новая заявка', 'В процессе ремонта', 'Готова к выдаче']
    all_btn_class = "filter-btn active" if not status_filter else "filter-btn"
    filter_buttons = f"""
    <a href="/" class="{all_btn_class}">
        Все заявки
    </a>
    """
    for status in status_options:
        is_active = status_filter == status
        filter_buttons += f"""
        <a href="/{'?status=' + status if status else ''}" 
           class="filter-btn {'active' if is_active else ''}">
            {status}
        </a>
        """
    
    # Добавляем "Аккаунты" и "Статистика" только для не-заказчиков
    if not is_customer:
        filter_buttons += f"""
        <a href="/accounts" class="filter-btn">
            Аккаунты
        </a>
        <a href="/statistics" class="filter-btn">
            Статистика
        </a>
        """
    
    # Кнопка "Создать заявку" для всех пользователей
    filter_buttons += f"""
    <a href="/create_request" class="filter-btn" style="background-color:#4CAF50; color:white;">
        + Создать заявку
    </a>
    """

    # Формируем HTML для заявок
    items_html = ""
    for req in requests_data:
        status_lower = req['requestStatus'].lower()
        if 'готова к выдаче' in status_lower:
            status_color = "#4CAF50"
        elif 'в процессе ремонта' in status_lower:
            status_color = "#FF9800"
        elif 'новая заявка' in status_lower:
            status_color = "#2196F3"
        elif 'выполнено' in status_lower:
            status_color = "#2196F3"
        elif 'отклонено' in status_lower:
            status_color = "#F44336"
        else:
            status_color = "#9C27B0"
        
        # Добавляем кнопки управления для менеджеров и специалистов (но не для заказчиков)
        action_buttons = ""
        if not is_customer:
            action_buttons = f"""
            <div class="request-actions">
                <div class="action-buttons">
                    <a href="/change_request_status/{req['requestID']}" class="action-btn change-status-btn">
                        Изменить статус
                    </a>
                    <a href="/delete_request/{req['requestID']}" class="action-btn delete-btn" onclick="return confirm('Вы уверены, что хотите удалить эту заявку?')">
                        Удалить
                    </a>
                </div>
            </div>
            """
        
        items_html += f"""
        <div class="request-box">
            <div class="request-header">
                <h3>Заявка #{req['requestID']}</h3>
                <span class="request-status" style="background-color: {status_color}">
                    {req['requestStatus']}
                </span>
            </div>
            <div class="request-details">
                <p><strong>Дата создания:</strong> {req['startDate']}</p>
                <p><strong>Тип техники:</strong> {req['climateTechType']}</p>
                <p><strong>Модель:</strong> {req['climateTechModel']}</p>
                <p><strong>Описание проблемы:</strong></p>
                <div class="problem-desc">
                    {req['problemDescryption'] if req['problemDescryption'] else 'Нет описания'}
                </div>
                <div class="additional-info">
                    {f"<p><strong>Дата завершения:</strong> {req['completionDate']}</p>" if req['completionDate'] else ''}
                    {f"<p><strong>Запчасти:</strong> {req['repairParts']}</p>" if req['repairParts'] else ''}
                    {f"<p><strong>ID мастера:</strong> {req['masterID']}</p>" if req['masterID'] else ''}
                    {f"<p><strong>ID клиента:</strong> {req['clientID']}</p>" if req['clientID'] else ''}
                </div>
            </div>
            {action_buttons}
        </div>
        """

    status_text = f" - {status_filter}" if status_filter else ""
    total_count = len(requests_data)
    
    # Добавляем информацию о типе пользователя
    user_type_badge = ""
    if user_type:
        badge_color = "#4CAF50" if user_type == 'Заказчик' else "#FF9800" if user_type == 'Менеджер' else "#2196F3"
        user_type_badge = f"""
        <div style="display: inline-block; margin-left: 20px; padding: 5px 15px; background-color: {badge_color}; color: white; border-radius: 15px; font-size: 0.9em; font-weight: bold;">
            {user_type}
        </div>
        """

    # Основной HTML
    html = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8" />
        <title>Заявки на ремонт климатической техники</title>
        <style>
            body {{
                margin: 0;
                font-family: 'Candara', sans-serif;
                background-color: #f0f0f0;
                padding: 20px;
            }}
            .header {{
                text-align: center;
                margin-bottom: 30px;
                padding: 25px;
                background-color: #fff;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #355CBD;
                margin: 0 0 10px 0;
                font-size: 2em;
            }}
            .subtitle {{
                color: #666;
                font-size: 1.1em;
                margin-bottom: 20px;
            }}
            .filters-container {{
                display: flex;
                justify-content: center;
                flex-wrap: wrap;
                gap: 10px;
                margin-top: 10px;
                padding-top: 20px;
                border-top: 2px solid #f0f0f0;
            }}
            .filter-btn {{
                padding: 10px 20px;
                background-color: #e0e0e0;
                color: #333;
                text-decoration: none;
                border-radius: 25px;
                font-weight: bold;
                transition: all 0.3s ease;
                border: 2px solid transparent;
                min-width: 150px;
                text-align: center;
                font-size: 0.95em;
            }}
            .filter-btn:hover {{
                background-color: #355CBD;
                color: white;
                transform: translateY(-2px);
                box-shadow: 0 4px 8px rgba(53, 92, 189, 0.3);
            }}
            .filter-btn.active {{
                background-color: #355CBD;
                color: white;
                border-color: #2E4FAF;
            }}
            .stats-container {{
                margin-top: 25px;
                padding-top: 20px;
                border-top: 2px solid #f0f0f0;
            }}
            .stats {{
                background-color: #f8f9fa;
                padding: 12px 20px;
                border-radius: 8px;
                display: inline-block;
                font-size: 1.1em;
                color: #355CBD;
                font-weight: bold;
                border-left: 4px solid #355CBD;
            }}
            .stats span {{
                color: #4CAF50;
                font-size: 1.2em;
            }}
            .requests-container {{
                display: flex;
                flex-wrap: wrap;
                gap: 20px;
                justify-content: center;
            }}
            .request-box {{
                background-color: #fff;
                border-radius: 10px;
                padding: 20px;
                width: 350px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                transition: transform 0.2s, box-shadow 0.2s;
                border-left: 4px solid #355CBD;
                display: flex;
                flex-direction: column;
            }}
            .request-box:hover {{
                transform: translateY(-5px);
                box-shadow: 0 8px 16px rgba(0,0,0,0.2);
            }}
            .request-header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 15px;
                padding-bottom: 10px;
                border-bottom: 1px solid #eee;
            }}
            .request-header h3 {{
                margin: 0;
                color: #355CBD;
                font-size: 1.2em;
            }}
            .request-status {{
                padding: 4px 10px;
                border-radius: 15px;
                color: white;
                font-size: 0.85em;
                font-weight: bold;
                min-width: 120px;
                text-align: center;
            }}
            .request-details {{
                font-size: 0.95em;
                flex-grow: 1;
            }}
            .request-details p {{
                margin: 8px 0;
                line-height: 1.4;
            }}
            .request-details strong {{
                color: #333;
            }}
            .problem-desc {{
                background-color: #f9f9f9;
                padding: 10px;
                border-radius: 5px;
                margin: 10px 0;
                border-left: 3px solid #ddd;
                font-size: 0.9em;
                line-height: 1.4;
                color: #555;
                max-height: 100px;
                overflow-y: auto;
            }}
            .additional-info {{
                margin-top: 15px;
                padding-top: 15px;
                border-top: 1px dashed #eee;
                font-size: 0.9em;
                color: #666;
            }}
            .request-actions {{
                margin-top: 15px;
                padding-top: 15px;
                border-top: 2px solid #f0f0f0;
            }}
            .action-buttons {{
                display: flex;
                gap: 10px;
                justify-content: space-between;
            }}
            .action-btn {{
                flex: 1;
                padding: 8px 12px;
                color: white;
                text-decoration: none;
                border-radius: 4px;
                font-size: 0.9em;
                text-align: center;
                transition: background-color 0.3s;
            }}
            .change-status-btn {{
                background-color: #2196F3;
            }}
            .change-status-btn:hover {{
                background-color: #0b7dda;
            }}
            .delete-btn {{
                background-color: #f44336;
            }}
            .delete-btn:hover {{
                background-color: #d32f2f;
            }}
            .no-results {{
                text-align: center;
                padding: 40px;
                background-color: #fff;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                color: #666;
                font-size: 1.2em;
                width: 100%;
                margin-top: 20px;
            }}
            .user-info {{
                position: absolute;
                top: 20px;
                right: 20px;
                display: flex;
                align-items: center;
                gap: 10px;
            }}
            .user-name {{
                font-weight: bold;
                color: #355CBD;
            }}
            .logout-btn {{
                padding: 5px 15px;
                background-color: #f44336;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                font-size: 0.9em;
            }}
            .logout-btn:hover {{
                background-color: #d32f2f;
            }}
            @media(max-width:768px){{
                .requests-container {{
                    justify-content: center;
                }}
                .request-box {{
                    width: 100%;
                    max-width: 400px;
                }}
                .filters-container {{
                    flex-direction: column;
                    align-items: center;
                }}
                .filter-btn {{
                    width: 90%;
                    max-width: 300px;
                }}
                h1 {{
                    font-size: 1.6em;
                }}
                .user-info {{
                    position: relative;
                    top: 0;
                    right: 0;
                    justify-content: center;
                    margin-bottom: 15px;
                }}
                .action-buttons {{
                    flex-direction: column;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="user-info">
            <div class="user-name">{session.get('username', 'Гость')}</div>
            {user_type_badge}
            <a href="/logout" class="logout-btn">Выйти</a>
        </div>
        <div class="header">
            <h1>Заявки на ремонт климатической техники{status_text}</h1>
            <div class="subtitle">Управление и отслеживание заявок</div>
            <div class="filters-container">
                {filter_buttons}
            </div>
            <div class="stats-container">
                <div class="stats">
                    Найдено заявок: <span>{total_count}</span>
                </div>
            </div>
        </div>
        <div class="requests-container">
            {items_html if items_html else '<div class="no-results"><p>Нет заявок для отображения</p></div>'}
        </div>
    </body>
    </html>
    """
    return Response(html, content_type='text/html')

# Изменение статуса заявки
@app.route('/change_request_status/<int:request_id>')
def change_request_status(request_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    user_type = get_current_user_type()
    if user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав для изменения статуса заявок.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Requests WHERE requestID = %s", (request_id,))
        request_data = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not request_data:
            return f"""
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка</h2>
                <p>Заявка с ID {request_id} не найдена!</p>
                <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← На главную
                </a>
            </div>
            """
        
        # HTML форма для выбора статуса
        html_form = f"""
        <!DOCTYPE html>
        <html lang="ru">
        <head>
            <meta charset="UTF-8" />
            <title>Изменение статуса заявки</title>
            <style>
                body {{
                    font-family: 'Candara', sans-serif;
                    background-color: #f0f0f0;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #fff;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                }}
                h2 {{
                    color: #355CBD;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .request-info {{
                    background-color: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    margin-bottom: 20px;
                    border-left: 4px solid #355CBD;
                }}
                .request-info p {{
                    margin: 5px 0;
                }}
                .status-buttons {{
                    display: flex;
                    flex-direction: column;
                    gap: 15px;
                    margin: 30px 0;
                }}
                .status-btn {{
                    padding: 15px;
                    border: none;
                    border-radius: 8px;
                    font-size: 16px;
                    cursor: pointer;
                    font-weight: bold;
                    transition: all 0.3s;
                    text-decoration: none;
                    text-align: center;
                    color: white;
                }}
                .status-btn:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                }}
                .status-new {{
                    background-color: #2196F3;
                }}
                .status-new:hover {{
                    background-color: #0b7dda;
                }}
                .status-inprogress {{
                    background-color: #FF9800;
                }}
                .status-inprogress:hover {{
                    background-color: #e68900;
                }}
                .status-ready {{
                    background-color: #4CAF50;
                }}
                .status-ready:hover {{
                    background-color: #45a049;
                }}
                .current-status {{
                    background-color: #355CBD;
                    padding: 10px 20px;
                    border-radius: 5px;
                    color: white;
                    font-weight: bold;
                    margin: 10px 0;
                    display: inline-block;
                }}
                .back-button {{
                    display: inline-block;
                    margin-top: 20px;
                    padding: 10px 20px;
                    background-color: #6c757d;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    font-weight: bold;
                }}
                .back-button:hover {{
                    background-color: #5a6268;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h2>Изменение статуса заявки</h2>
                <div class="request-info">
                    <p><strong>Заявка #:</strong> {request_data['requestID']}</p>
                    <p><strong>Тип техники:</strong> {request_data['climateTechType']}</p>
                    <p><strong>Модель:</strong> {request_data['climateTechModel']}</p>
                    <p><strong>Текущий статус:</strong> <span class="current-status">{request_data['requestStatus']}</span></p>
                </div>
                <div class="status-buttons">
                    <a href="/set_request_status/{request_id}/Новая заявка" class="status-btn status-new">
                        Новая заявка
                    </a>
                    <a href="/set_request_status/{request_id}/В процессе ремонта" class="status-btn status-inprogress">
                        В процессе ремонта
                    </a>
                    <a href="/set_request_status/{request_id}/Готова к выдаче" class="status-btn status-ready">
                        Готова к выдаче
                    </a>
                </div>
                <div style="text-align:center;">
                    <a href="/" class="back-button">← Назад к списку заявок</a>
                </div>
            </div>
        </body>
        </html>
        """
        
        return Response(html_form, content_type='text/html')
        
    except Exception as e:
        return f"""
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Ошибка</h2>
            <p>Ошибка при получении данных заявки: {str(e)}</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """

# Установка нового статуса заявки
@app.route('/set_request_status/<int:request_id>/<string:status>')
def set_request_status(request_id, status):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    user_type = get_current_user_type()
    if user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав для изменения статуса заявок.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    try:
        # Проверяем валидность статуса
        valid_statuses = ['Новая заявка', 'В процессе ремонта', 'Готова к выдаче']
        if status not in valid_statuses:
            return f"""
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка</h2>
                <p>Неверный статус заявки!</p>
                <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← На главную
                </a>
            </div>
            """
        
        # Обновляем статус заявки в базе данных
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # Если статус "Готова к выдаче", устанавливаем дату завершения
        if status == 'Готова к выдаче':
            current_date = datetime.now().strftime('%Y-%m-%d')
            cursor.execute("UPDATE Requests SET requestStatus = %s, completionDate = %s WHERE requestID = %s", 
                          (status, current_date, request_id))
        else:
            cursor.execute("UPDATE Requests SET requestStatus = %s WHERE requestID = %s", (status, request_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        # Перенаправляем обратно на главную страницу
        return redirect(url_for('main_page'))
        
    except Exception as e:
        return f"""
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Ошибка</h2>
            <p>Ошибка при изменении статуса заявки: {str(e)}</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """

# Удаление заявки
@app.route('/delete_request/<int:request_id>')
def delete_request(request_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    user_type = get_current_user_type()
    if user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав для удаления заявок.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # Удаляем заявку
        cursor.execute("DELETE FROM Requests WHERE requestID = %s", (request_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        # Перенаправляем обратно на главную страницу
        return redirect(url_for('main_page'))
    except Exception as e:
        return f"""
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Ошибка при удалении заявки</h2>
            <p>Ошибка: {str(e)}</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """

# Страница /statistics
@app.route('/statistics', methods=['GET', 'POST'])
def statistics():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    user_type = get_current_user_type()
    if user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав доступа к статистике.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    start_date = request.form.get('start_date', '')
    end_date = request.form.get('end_date', '')
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    total_all = total_new = total_in_progress = total_ready = 0
    if start_date and end_date:
        cursor.execute("SELECT COUNT(*) as count FROM Requests WHERE startDate BETWEEN %s AND %s", (start_date, end_date))
        total_all = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM Requests WHERE startDate BETWEEN %s AND %s AND requestStatus = 'Новая заявка'", (start_date, end_date))
        total_new = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM Requests WHERE startDate BETWEEN %s AND %s AND requestStatus = 'В процессе ремонта'", (start_date, end_date))
        total_in_progress = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM Requests WHERE startDate BETWEEN %s AND %s AND requestStatus = 'Готова к выдаче'", (start_date, end_date))
        total_ready = cursor.fetchone()['count']
    cursor.close()
    conn.close()
    max_value = max(total_all, total_new, total_in_progress, total_ready, 1)
    percent_all = (total_all / max_value) * 100 if max_value > 0 else 0
    percent_new = (total_new / max_value) * 100 if max_value > 0 else 0
    percent_in_progress = (total_in_progress / max_value) * 100 if max_value > 0 else 0
    percent_ready = (total_ready / max_value) * 100 if max_value > 0 else 0

    # Полный HTML для статистики
    html_stats = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8" />
        <title>Статистика заявок</title>
        <style>
            body {{
                font-family: 'Candara', sans-serif;
                background-color: #f0f0f0;
                margin: 0;
                padding: 20px;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                background-color: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.2);
            }}
            h2 {{
                color: #355CBD;
                text-align: center;
                margin-bottom: 30px;
                font-size: 2em;
            }}
            .date-filter {{
                background-color: #f8f9fa;
                padding: 20px;
                border-radius: 8px;
                margin-bottom: 30px;
                border-left: 4px solid #355CBD;
            }}
            .date-filter h3 {{
                margin-top: 0;
                color: #355CBD;
            }}
            .date-inputs {{
                display: flex;
                gap: 20px;
                margin-bottom: 15px;
                flex-wrap: wrap;
            }}
            .date-group {{
                flex: 1;
                min-width: 200px;
            }}
            label {{
                display: block;
                margin-bottom: 5px;
                color: #333;
                font-weight: bold;
            }}
            input[type="date"] {{
                width: 100%;
                padding: 10px;
                border: 1px solid #ccc;
                border-radius: 5px;
                font-size: 16px;
                font-family: 'Candara', sans-serif;
                box-sizing: border-box;
            }}
            .filter-button {{
                background-color: #355CBD;
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 5px;
                font-size: 16px;
                cursor: pointer;
                font-weight: bold;
                margin-top: 10px;
            }}
            .filter-button:hover {{
                background-color: #2E4FAF;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-top: 30px;
            }}
            .stat-card {{
                background-color: #fff;
                border-radius: 10px;
                padding: 20px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                text-align: center;
                border-top: 4px solid #355CBD;
            }}
            .stat-card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 6px 12px rgba(0,0,0,0.15);
            }}
            .stat-card.all {{
                border-top-color: #355CBD;
            }}
            .stat-card.new {{
                border-top-color: #2196F3;
            }}
            .stat-card.in-progress {{
                border-top-color: #FF9800;
            }}
            .stat-card.ready {{
                border-top-color: #4CAF50;
            }}
            .stat-card h3 {{
                margin-top: 0;
                color: #333;
                font-size: 1.3em;
            }}
            .stat-number {{
                font-size: 2.5em;
                font-weight: bold;
                margin: 15px 0;
                color: #355CBD;
            }}
            .stat-card.new .stat-number {{
                color: #2196F3;
            }}
            .stat-card.in-progress .stat-number {{
                color: #FF9800;
            }}
            .stat-card.ready .stat-number {{
                color: #4CAF50;
            }}
            .chart-container {{
                height: 150px;
                display: flex;
                align-items: flex-end;
                justify-content: center;
                margin: 20px 0;
            }}
            .chart-bar {{
                width: 40px;
                background-color: #355CBD;
                border-radius: 5px 5px 0 0;
                margin: 0 10px;
                position: relative;
            }}
            .stat-card.new .chart-bar {{
                background-color: #2196F3;
            }}
            .stat-card.in-progress .chart-bar {{
                background-color: #FF9800;
            }}
            .stat-card.ready .chart-bar {{
                background-color: #4CAF50;
            }}
            .chart-value {{
                position: absolute;
                top: -25px;
                left: 50%;
                transform: translateX(-50%);
                font-weight: bold;
                color: #333;
            }}
            .period-info {{
                background-color: #f0f8ff;
                padding: 15px;
                border-radius: 8px;
                margin-top: 20px;
                text-align: center;
                border-left: 4px solid #4CAF50;
            }}
            .period-info p {{
                margin: 5px 0;
                font-size: 1.1em;
            }}
            .back-button {{
                display: inline-block;
                margin-top: 30px;
                padding: 12px 25px;
                background-color: #355CBD;
                color: #fff;
                text-decoration: none;
                border-radius: 5px;
                font-weight: bold;
                text-align: center;
            }}
            .back-button:hover {{
                background-color: #2E4FAF;
            }}
            @media(max-width:768px){{
                .stats-grid {{
                    grid-template-columns: 1fr;
                }}
                .date-inputs {{
                    flex-direction: column;
                }}
                h2 {{
                    font-size: 1.6em;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Статистика заявок</h2>
            <div class="date-filter">
                <h3>Выберите период для статистики</h3>
                <form method="POST">
                    <div class="date-inputs">
                        <div class="date-group">
                            <label for="start_date">Дата начала:</label>
                            <input type="date" id="start_date" name="start_date" value="{start_date}" required>
                        </div>
                        <div class="date-group">
                            <label for="end_date">Дата окончания:</label>
                            <input type="date" id="end_date" name="end_date" value="{end_date}" required>
                        </div>
                    </div>
                    <button type="submit" class="filter-button">Показать статистику</button>
                </form>
                {f"<div class='period-info'><p>Статистика за период: <strong>{start_date}</strong> до <strong>{end_date}</strong></p></div>" if start_date and end_date else ""}
            </div>
            <div class="stats-grid">
                <div class="stat-card all">
                    <h3>Все заявки</h3>
                    <div class="chart-container">
                        <div class="chart-bar" style="height: {percent_all}%;">
                            <span class="chart-value">{total_all}</span>
                        </div>
                    </div>
                    <div class="stat-number">{total_all}</div>
                    <p>Общее количество заявок за выбранный период</p>
                </div>
                <div class="stat-card new">
                    <h3>Новые заявки</h3>
                    <div class="chart-container">
                        <div class="chart-bar" style="height: {percent_new}%;">
                            <span class="chart-value">{total_new}</span>
                        </div>
                    </div>
                    <div class="stat-number">{total_new}</div>
                    <p>Заявки со статусом "Новая заявка"</p>
                </div>
                <div class="stat-card in-progress">
                    <h3>В процессе ремонта</h3>
                    <div class="chart-container">
                        <div class="chart-bar" style="height: {percent_in_progress}%;">
                            <span class="chart-value">{total_in_progress}</span>
                        </div>
                    </div>
                    <div class="stat-number">{total_in_progress}</div>
                    <p>Заявки со статусом "В процессе ремонта"</p>
                </div>
                <div class="stat-card ready">
                    <h3>Готовые к выдаче</h3>
                    <div class="chart-container">
                        <div class="chart-bar" style="height: {percent_ready}%;">
                            <span class="chart-value">{total_ready}</span>
                        </div>
                    </div>
                    <div class="stat-number">{total_ready}</div>
                    <p>Заявки со статусом "Готова к выдаче"</p>
                </div>
            </div>
            <div class="button-container" style="text-align:center; margin-top:20px;">
                <a href="/" class="back-button">Вернуться к заявкам</a>
            </div>
        </div>
    </body>
    </html>
    """

    return Response(html_stats, content_type='text/html')


# Страница /accounts с кнопками удаления и изменения типа
@app.route('/accounts')
def accounts():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    user_type = get_current_user_type()
    if user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав доступа к управлению аккаунтами.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    # Получение всех пользователей
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT userID, fio, phone, login, password, type FROM Users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()

    # Формируем стильные квадратики для каждого аккаунта с кнопками удаления и изменения типа
    account_cards_html = ""
    for user in users:
        # Определяем цвет типа пользователя
        type_color = "#355CBD"  # синий по умолчанию
        if user['type'] == 'Заказчик':
            type_color = "#4CAF50"  # зеленый
        elif user['type'] == 'Менеджер':
            type_color = "#FF9800"  # оранжевый
        elif user['type'] == 'Специалист':
            type_color = "#2196F3"  # голубой
        
        account_cards_html += f"""
        <div class="account-card">
            <div class="account-info">
                <p><strong>ID:</strong> {user['userID']}</p>
                <p><strong>ФИО:</strong> {user['fio']}</p>
                <p><strong>Телефон:</strong> {user['phone']}</p>
                <p><strong>Логин:</strong> {user['login']}</p>
                <p><strong>Пароль:</strong> {user['password']}</p>
                <p><strong>Тип:</strong> <span style="color:{type_color}; font-weight:bold;">{user['type']}</span></p>
            </div>
            <div class="account-actions">
                <a href="/delete_account/{user['userID']}" class="delete-btn" onclick="return confirm('Вы уверены, что хотите удалить этого пользователя?')">Удалить</a>
                <a href="/change_user_type/{user['userID']}" class="change-type-btn">Изменить тип</a>
            </div>
        </div>
        """

    # Стиль для квадратиков аккаунтов
    html_style = """
    <style>
        body {
            font-family: 'Candara', sans-serif;
            background-color: #f0f0f0;
            margin: 0;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        h2 {
            text-align: center;
            color: #355CBD;
            margin-bottom: 20px;
        }
        .accounts-grid {
            display: flex;
            flex-wrap: wrap;
            gap: 20px;
            justify-content: center;
        }
        .account-card {
            background-color: #fff;
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            padding: 15px;
            width: 280px;
            min-height: 150px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            transition: transform 0.2s, box-shadow 0.2s;
            border-top: 4px solid #355CBD;
        }
        .account-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        }
        .account-info p {
            margin: 8px 0;
            font-size: 0.95em;
        }
        .account-actions {
            margin-top: 10px;
            text-align: center;
            display: flex;
            gap: 10px;
        }
        .delete-btn, .change-type-btn {
            flex: 1;
            padding: 8px 12px;
            color: white;
            text-decoration: none;
            border-radius: 4px;
            font-size: 0.9em;
            transition: background-color 0.3s;
            text-align: center;
        }
        .delete-btn {
            background-color: #f44336;
        }
        .delete-btn:hover {
            background-color: #d32f2f;
        }
        .change-type-btn {
            background-color: #4CAF50;
        }
        .change-type-btn:hover {
            background-color: #45a049;
        }
        a.back {
            display: inline-block;
            margin-top: 20px;
            padding: 10px 20px;
            background-color: #355CBD;
            color: #fff;
            text-decoration: none;
            border-radius: 5px;
        }
        a.back:hover {
            background-color: #2E4FAF;
        }
        @media(max-width:768px){
            .accounts-grid {
                flex-direction: column;
                align-items: center;
            }
            .account-card {
                width: 90%;
            }
            .account-actions {
                flex-direction: column;
            }
        }
    </style>
    """

    # Полный HTML
    html_page = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8" />
        <title>Аккаунты пользователей</title>
        {html_style}
    </head>
    <body>
        <div class="container">
            <h2>Список аккаунтов пользователей</h2>
            <div class="accounts-grid">
                {account_cards_html}
            </div>
            <div style="text-align:center; margin-top:20px;">
                <a href="/" class="back">Вернуться к заявкам</a>
            </div>
        </div>
    </body>
    </html>
    """

    return Response(html_page, content_type='text/html')


# Функция изменения типа пользователя
@app.route('/change_user_type/<int:user_id>')
def change_user_type(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    user_type = get_current_user_type()
    if user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав для изменения типов пользователей.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Users WHERE userID = %s", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not user:
            return f"""
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка</h2>
                <p>Пользователь с ID {user_id} не найден!</p>
                <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← Назад к аккаунтам
                </a>
            </div>
            """
        
        # Проверяем, не пытается ли пользователь изменить свой собственный тип
        if user_id == session['user_id']:
            return f"""
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка</h2>
                <p>Вы не можете изменить тип своего собственного аккаунта!</p>
                <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← Назад к аккаунтам
                </a>
            </div>
            """
        
        # HTML форма для выбора типа
        html_form = f"""
        <!DOCTYPE html>
        <html lang="ru">
        <head>
            <meta charset="UTF-8" />
            <title>Изменение типа пользователя</title>
            <style>
                body {{
                    font-family: 'Candara', sans-serif;
                    background-color: #f0f0f0;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #fff;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                }}
                h2 {{
                    color: #355CBD;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .user-info {{
                    background-color: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    margin-bottom: 20px;
                    border-left: 4px solid #355CBD;
                }}
                .user-info p {{
                    margin: 5px 0;
                }}
                .type-buttons {{
                    display: flex;
                    flex-direction: column;
                    gap: 15px;
                    margin: 30px 0;
                }}
                .type-btn {{
                    padding: 15px;
                    border: none;
                    border-radius: 8px;
                    font-size: 16px;
                    cursor: pointer;
                    font-weight: bold;
                    transition: all 0.3s;
                    text-decoration: none;
                    text-align: center;
                    color: white;
                }}
                .type-btn:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                }}
                .type-customer {{
                    background-color: #4CAF50;
                }}
                .type-customer:hover {{
                    background-color: #45a049;
                }}
                .type-manager {{
                    background-color: #FF9800;
                }}
                .type-manager:hover {{
                    background-color: #e68900;
                }}
                .type-specialist {{
                    background-color: #2196F3;
                }}
                .type-specialist:hover {{
                    background-color: #0b7dda;
                }}
                .current-type {{
                    background-color: #355CBD;
                    padding: 10px 20px;
                    border-radius: 5px;
                    color: white;
                    font-weight: bold;
                    margin: 10px 0;
                    display: inline-block;
                }}
                .back-button {{
                    display: inline-block;
                    margin-top: 20px;
                    padding: 10px 20px;
                    background-color: #6c757d;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    font-weight: bold;
                }}
                .back-button:hover {{
                    background-color: #5a6268;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h2>Изменение типа пользователя</h2>
                <div class="user-info">
                    <p><strong>Пользователь:</strong> {user['fio']}</p>
                    <p><strong>ID:</strong> {user['userID']}</p>
                    <p><strong>Логин:</strong> {user['login']}</p>
                    <p><strong>Текущий тип:</strong> <span class="current-type">{user['type']}</span></p>
                </div>
                <div class="type-buttons">
                    <a href="/set_user_type/{user_id}/Заказчик" class="type-btn type-customer">
                        Заказчик
                    </a>
                    <a href="/set_user_type/{user_id}/Менеджер" class="type-btn type-manager">
                        Менеджер
                    </a>
                    <a href="/set_user_type/{user_id}/Специалист" class="type-btn type-specialist">
                        Специалист
                    </a>
                </div>
                <div style="text-align:center;">
                    <a href="/accounts" class="back-button">← Назад к аккаунтам</a>
                </div>
            </div>
        </body>
        </html>
        """
        
        return Response(html_form, content_type='text/html')
        
    except Exception as e:
        return f"""
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Ошибка</h2>
            <p>Ошибка при получении данных пользователя: {str(e)}</p>
            <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← Назад к аккаунтам
            </a>
        </div>
        """


# Функция установки нового типа пользователя
@app.route('/set_user_type/<int:user_id>/<string:user_type>')
def set_user_type(user_id, user_type):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    current_user_type = get_current_user_type()
    if current_user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав для изменения типов пользователей.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    try:
        # Проверяем валидность типа
        valid_types = ['Заказчик', 'Менеджер', 'Специалист']
        if user_type not in valid_types:
            return f"""
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка</h2>
                <p>Неверный тип пользователя!</p>
                <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← Назад к аккаунтам
                </a>
            </div>
            """
        
        # Проверяем, не пытается ли пользователь изменить свой собственный тип
        if user_id == session['user_id']:
            return f"""
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка</h2>
                <p>Вы не можете изменить тип своего собственного аккаунта!</p>
                <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← Назад к аккаунтам
                </a>
            </div>
            """
        
        # Обновляем тип пользователя в базе данных
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("UPDATE Users SET type = %s WHERE userID = %s", (user_type, user_id))
        conn.commit()
        cursor.close()
        conn.close()
        
        # Успешное сообщение
        html_success = f"""
        <!DOCTYPE html>
        <html lang="ru">
        <head>
            <meta charset="UTF-8" />
            <title>Тип пользователя изменен</title>
            <style>
                body {{
                    font-family: 'Candara', sans-serif;
                    background-color: #f0f0f0;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #fff;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                    text-align: center;
                }}
                h2 {{
                    color: #4CAF50;
                    margin-bottom: 20px;
                }}
                .success-icon {{
                    font-size: 60px;
                    color: #4CAF50;
                    margin: 20px 0;
                }}
                .type-badge {{
                    background-color: #4CAF50;
                    color: white;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-weight: bold;
                    margin: 10px 0;
                    display: inline-block;
                }}
                .button-container {{
                    margin-top: 30px;
                }}
                .btn {{
                    display: inline-block;
                    padding: 12px 25px;
                    margin: 0 10px;
                    background-color: #355CBD;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    font-weight: bold;
                }}
                .btn:hover {{
                    background-color: #2E4FAF;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="success-icon">✓</div>
                <h2>Тип пользователя успешно изменен!</h2>
                <p>Пользователю с ID {user_id} был установлен новый тип:</p>
                <div class="type-badge">{user_type}</div>
                <div class="button-container">
                    <a href="/accounts" class="btn">Вернуться к списку аккаунтов</a>
                </div>
            </div>
        </body>
        </html>
        """
        
        return Response(html_success, content_type='text/html')
        
    except Exception as e:
        return f"""
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Ошибка</h2>
            <p>Ошибка при изменении типа пользователя: {str(e)}</p>
            <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← Назад к аккаунтам
            </a>
        </div>
        """


# Функция удаления аккаунта
@app.route('/delete_account/<int:user_id>')
def delete_account(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Проверяем, является ли пользователь заказчиком
    user_type = get_current_user_type()
    if user_type == 'Заказчик':
        return """
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Доступ запрещен</h2>
            <p>У вас нет прав для удаления пользователей.</p>
            <a href="/" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← На главную
            </a>
        </div>
        """
    
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        # Проверяем, не пытается ли пользователь удалить самого себя
        if user_id == session['user_id']:
            return """
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка</h2>
                <p>Вы не можете удалить свой собственный аккаунт!</p>
                <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← Назад к аккаунтам
                </a>
            </div>
            """
        
        # Удаляем пользователя
        cursor.execute("DELETE FROM Users WHERE userID = %s", (user_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        # Перенаправляем обратно на страницу аккаунтов
        return redirect(url_for('accounts'))
    except Exception as e:
        return f"""
        <div style="text-align:center; padding:50px;">
            <h2 style="color:red;">Ошибка при удалении аккаунта</h2>
            <p>Ошибка: {str(e)}</p>
            <a href="/accounts" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                ← Назад к аккаунтам
            </a>
        </div>
        """


# Создание заявки
@app.route('/create_request', methods=['GET', 'POST'])
def create_request():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        climateTechType = request.form.get('climateTechType')
        climateTechModel = request.form.get('climateTechModel')
        problemDescryption = request.form.get('problemDescryption')
        clientID = session['user_id']
        current_date = datetime.now().strftime('%Y-%m-%d')
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO Requests 
                (startDate, climateTechType, climateTechModel, problemDescryption, 
                 requestStatus, clientID) 
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (current_date, climateTechType, climateTechModel, problemDescryption, 'Новая заявка', clientID)
            )
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for('main_page'))
        except Exception as e:
            return f"""
            <div style="text-align:center; padding:50px;">
                <h2 style="color:red;">Ошибка при создании заявки</h2>
                <p>Ошибка: {str(e)}</p>
                <a href="/create_request" style="display:inline-block; padding:10px 20px; background:#355CBD; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    ← Попробовать снова
                </a>
                <a href="/" style="display:inline-block; padding:10px 20px; background:#4CAF50; color:white; text-decoration:none; border-radius:5px; margin:10px;">
                    На главную
                </a>
            </div>
            """

    # HTML форма
    html_form = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8" />
        <title>Создание заявки на ремонт</title>
        <style>
            body {{
                font-family: 'Candara', sans-serif;
                background-color: #f0f0f0;
                margin: 0;
                padding: 20px;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                background-color: #fff;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.2);
            }}
            h1 {{
                color: #355CBD;
                text-align: center;
                margin-bottom: 30px;
            }}
            .form-group {{
                margin-bottom: 20px;
            }}
            label {{
                display: block;
                margin-bottom: 8px;
                color: #333;
                font-weight: bold;
            }}
            input[type="text"], textarea {{
                width: 100%;
                padding: 10px;
                border: 1px solid #ccc;
                border-radius: 5px;
                font-size: 16px;
                font-family: 'Candara', sans-serif;
                box-sizing: border-box;
            }}
            textarea {{
                height: 120px;
                resize: vertical;
            }}
            .button-group {{
                display: flex;
                gap: 10px;
                margin-top: 30px;
            }}
            button, .btn {{
                flex: 1;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                cursor: pointer;
                text-decoration: none;
                text-align: center;
                font-family: 'Candara', sans-serif;
            }}
            .btn-submit {{
                background-color: #4CAF50;
                color: white;
            }}
            .btn-submit:hover {{
                background-color: #45a049;
            }}
            .btn-cancel {{
                background-color: #f44336;
                color: white;
            }}
            .btn-cancel:hover {{
                background-color: #d32f2f;
            }}
            .info-box {{
                background-color: #f8f9f9;
                padding: 15px;
                border-radius: 5px;
                border-left: 4px solid #355CBD;
                margin-bottom: 20px;
            }}
            .info-box p {{
                margin: 5px 0;
                color: #666;
            }}
            .example-text {{
                font-size: 14px;
                color: #666;
                margin-top: 5px;
                font-style: italic;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Создание новой заявки</h1>
            <div class="info-box">
                <p><strong>Ваш ID клиента:</strong> {session.get('user_id', 'Неизвестно')}</p>
                <p><strong>Имя пользователя:</strong> {session.get('username', 'Неизвестно')}</p>
                <p><strong>Дата создания:</strong> {datetime.now().strftime('%d.%m.%Y')}</p>
                <p><strong>Статус:</strong> <span style="color:#2196F3; font-weight:bold;">Новая заявка</span></p>
            </div>
            <form method="POST">
                <div class="form-group">
                    <label for="climateTechType">Тип техники *</label>
                    <input type="text" id="climateTechType" name="climateTechType" placeholder="Например: Кондиционер, Увлажнитель воздуха, Обогреватель" required>
                    <div class="example-text">Укажите тип климатической техники</div>
                </div>
                <div class="form-group">
                    <label for="climateTechModel">Модель техники *</label>
                    <input type="text" id="climateTechModel" name="climateTechModel" placeholder="Например: TCL TAC-12CHSA/TPG-W белый, Xiaomi Smart Humidifier 2" required>
                    <div class="example-text">Укажите полное название модели, марку и цвет</div>
                </div>
                <div class="form-group">
                    <label for="problemDescryption">Описание проблемы *</label>
                    <textarea id="problemDescryption" name="problemDescryption" placeholder="Подробно опишите проблему..."></textarea>
                </div>
                <div class="button-group">
                    <button type="submit" class="btn-submit">Создать заявку</button>
                    <a href="/" class="btn btn-cancel">Отмена</a>
                </div>
            </form>
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; font-size: 14px;">
                <p><strong>Примечание:</strong></p>
                <ul style="margin: 10px 0; padding-left: 20px;">
                    <li>Поля, отмеченные * обязательны для заполнения</li>
                    <li>Заявке автоматически присваивается статус "Новая заявка"</li>
                    <li>Дата создания проставляется автоматически</li>
                    <li>Мастер будет назначен позднее администратором</li>
                    <li>Вы можете указать любой тип климатической техники</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """
    return Response(html_form, content_type='text/html')


if __name__ == '__main__':
    app.run(debug=True, port=5001)