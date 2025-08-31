from flask import Flask, request, redirect, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid
import json
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///links.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Конфигурация домена - используем бесплатные варианты
# Вы можете заменить на свой домен или использовать локальный хост
DOMAIN = "localhost:5000"  # Для локального использования
# Или используйте бесплатные сервисы:
# - ngrok: получите временный домен
# - pythonanywhere: бесплатный хостинг с доменом username.pythonanywhere.com
# - heroku: бесплатный хостинг с доменом appname.herokuapp.com

BASE_URL = f"http://{DOMAIN}"  # HTTP для локального использования

# Модель для хранения ссылок
class Link(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(500), nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связь с переходами
    clicks = db.relationship('Click', backref='link', lazy=True)

# Модель для хранения данных о переходами
class Click(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    link_id = db.Column(db.Integer, db.ForeignKey('link.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    referrer = db.Column(db.String(500))
    country = db.Column(db.String(100))
    city = db.Column(db.String(100))
    device_type = db.Column(db.String(50))
    browser = db.Column(db.String(100))
    platform = db.Column(db.String(100))

# Создаем таблицы
with app.app_context():
    db.create_all()

def get_client_info():
    """Получаем информацию о клиенте"""
    ip = request.remote_addr
    user_agent = request.headers.get('User-Agent', '')
    referrer = request.headers.get('Referer', '')
    
    # Простая детекция устройства
    device_type = 'Desktop'
    if 'Mobile' in user_agent:
        device_type = 'Mobile'
    elif 'Tablet' in user_agent:
        device_type = 'Tablet'
    
    # Детекция браузера
    browser = 'Unknown'
    if 'Chrome' in user_agent:
        browser = 'Chrome'
    elif 'Firefox' in user_agent:
        browser = 'Firefox'
    elif 'Safari' in user_agent:
        browser = 'Safari'
    elif 'Edge' in user_agent:
        browser = 'Edge'
    elif 'Opera' in user_agent:
        browser = 'Opera'
    elif 'YaBrowser' in user_agent:
        browser = 'Yandex'
    
    # Детекция платформы
    platform = 'Unknown'
    if 'Windows' in user_agent:
        platform = 'Windows'
    elif 'Mac' in user_agent:
        platform = 'Mac'
    elif 'Linux' in user_agent:
        platform = 'Linux'
    elif 'Android' in user_agent:
        platform = 'Android'
    elif 'iOS' in user_agent:
        platform = 'iOS'
    
    return {
        'ip': ip,
        'user_agent': user_agent,
        'referrer': referrer,
        'device_type': device_type,
        'browser': browser,
        'platform': platform
    }

@app.route('/')
def index():
    """Главная страница для создания ссылок"""
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Создание ссылки-переходника</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ 
                font-family: Arial, sans-serif; 
                max-width: 800px; 
                margin: 0 auto; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }}
            .container {{ 
                background: rgba(255, 255, 255, 0.1); 
                padding: 30px; 
                border-radius: 15px; 
                backdrop-filter: blur(10px);
            }}
            input, button {{ 
                padding: 12px; 
                margin: 10px 0; 
                width: 100%; 
                border: none;
                border-radius: 8px;
                font-size: 16px;
            }}
            input {{ 
                background: rgba(255, 255, 255, 0.9);
                color: #333;
            }}
            button {{ 
                background: #4CAF50;
                color: white;
                cursor: pointer;
                transition: background 0.3s;
            }}
            button:hover {{
                background: #45a049;
            }}
            .link {{ 
                background: rgba(255, 255, 255, 0.2); 
                padding: 15px; 
                margin: 15px 0; 
                border-radius: 10px;
            }}
            a {{
                color: #4CAF50;
                text-decoration: none;
                font-weight: bold;
            }}
            a:hover {{
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎯 Создать ссылку-переходник</h1>
            <p>Домен: <strong>{DOMAIN}</strong></p>
            <p style="font-size: 14px; color: #ccc;">
                💡 Для публичного доступа используйте ngrok или разместите на бесплатном хостинге
            </p>
            
            <form method="POST" action="/create">
                <input type="url" name="url" placeholder="Введите полный URL (https://...)" required>
                <button type="submit">🚀 Создать ссылку</button>
            </form>
            
            <div class="link">
                <h2>📊 Статистика</h2>
                <a href="/stats">📈 Посмотреть статистику переходов</a>
            </div>

            <div style="margin-top: 20px; padding: 15px; background: rgba(255,255,255,0.1); border-radius: 10px;">
                <h3>🌐 Бесплатные варианты размещения:</h3>
                <ul>
                    <li><strong>Ngrok</strong>: ngrok http 5000 (получите временный домен)</li>
                    <li><strong>PythonAnywhere</strong>: Бесплатный хостинг с вашим доменом</li>
                    <li><strong>Heroku</strong>: Бесплатное размещение приложений</li>
                    <li><strong>Railway</strong>: Современный хостинг с бесплатным тарифом</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/create', methods=['POST'])
def create_link():
    """Создание новой короткой ссылки"""
    original_url = request.form['url']
    
    # Проверяем, что URL начинается с http/https
    if not original_url.startswith(('http://', 'https://')):
        original_url = 'https://' + original_url
    
    # Генерируем уникальный код
    short_code = str(uuid.uuid4())[:8]
    
    # Сохраняем в базу
    new_link = Link(original_url=original_url, short_code=short_code)
    db.session.add(new_link)
    db.session.commit()
    
    short_url = f"{BASE_URL}/r/{short_code}"
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ссылка создана!</title>
        <style>
            body {{ 
                font-family: Arial, sans-serif; 
                max-width: 800px; 
                margin: 0 auto; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }}
            .container {{ 
                background: rgba(255, 255, 255, 0.1); 
                padding: 30px; 
                border-radius: 15px; 
            }}
            a {{ color: #4CAF50; text-decoration: none; font-weight: bold; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>✅ Ссылка создана!</h2>
            <p><strong>Оригинальная ссылка:</strong><br>{original_url}</p>
            <p><strong>Короткая ссылка:</strong><br>
            <a href="{short_url}" style="font-size: 18px;">{short_url}</a></p>
            
            <div style="background: rgba(255,255,255,0.2); padding: 15px; border-radius: 10px; margin: 20px 0;">
                <h3>📋 Для использования:</h3>
                <p>Просто скопируйте и отправьте эту ссылку:<br>
                <code style="background: rgba(0,0,0,0.3); padding: 10px; border-radius: 5px; display: block; margin: 10px 0;">
                {short_url}
                </code></p>
            </div>
            
            <p><a href="/">← Создать еще одну ссылку</a></p>
        </div>
    </body>
    </html>
    '''

@app.route('/r/<short_code>')
def redirect_link(short_code):
    """Перенаправление по короткой ссылке и сбор данных"""
    link = Link.query.filter_by(short_code=short_code).first()
    
    if not link:
        return "Ссылка не найдена", 404
    
    # Собираем данные о переходе
    client_info = get_client_info()
    
    # Сохраняем информацию о переходе
    click = Click(
        link_id=link.id,
        ip_address=client_info['ip'],
        user_agent=client_info['user_agent'],
        referrer=client_info['referrer'],
        device_type=client_info['device_type'],
        browser=client_info['browser'],
        platform=client_info['platform']
    )
    
    db.session.add(click)
    db.session.commit()
    
    # Перенаправляем на оригинальный URL
    return redirect(link.original_url)

@app.route('/stats')
def show_stats():
    """Показывает статистику всех переходов"""
    links = Link.query.all()
    
    stats = []
    for link in links:
        clicks = Click.query.filter_by(link_id=link.id).order_by(Click.timestamp.desc()).all()
        stats.append({
            'original_url': link.original_url,
            'short_code': link.short_code,
            'short_url': f"{BASE_URL}/r/{link.short_code}",
            'created_at': link.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'total_clicks': len(clicks),
            'clicks': [{
                'timestamp': click.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'ip': click.ip_address,
                'device': click.device_type,
                'browser': click.browser,
                'platform': click.platform,
                'referrer': click.referrer
            } for click in clicks]
        })
    
    # Создаем шаблон на лету если файла нет
    if not os.path.exists('templates/stats.html'):
        create_stats_template()
    
    return render_template('stats.html', stats=stats, domain=DOMAIN)

@app.route('/api/stats')
def api_stats():
    """API для получения статистики в JSON"""
    links = Link.query.all()
    
    result = []
    for link in links:
        clicks = Click.query.filter_by(link_id=link.id).all()
        result.append({
            'original_url': link.original_url,
            'short_code': link.short_code,
            'short_url': f"{BASE_URL}/r/{link.short_code}",
            'created_at': link.created_at.isoformat(),
            'total_clicks': len(clicks),
            'clicks': [{
                'timestamp': click.timestamp.isoformat(),
                'ip': click.ip_address,
                'device': click.device_type,
                'browser': click.browser,
                'platform': click.platform,
                'referrer': click.referrer,
                'user_agent': click.user_agent
            } for click in clicks]
        })
    
    return jsonify(result)

@app.route('/api/create', methods=['POST'])
def api_create_link():
    """API для создания ссылки"""
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'URL is required'}), 400
    
    original_url = data['url']
    if not original_url.startswith(('http://', 'https://')):
        original_url = 'https://' + original_url
    
    short_code = str(uuid.uuid4())[:8]
    
    new_link = Link(original_url=original_url, short_code=short_code)
    db.session.add(new_link)
    db.session.commit()
    
    short_url = f"{BASE_URL}/r/{short_code}"
    
    return jsonify({
        'original_url': original_url,
        'short_url': short_url,
        'short_code': short_code
    })

def create_stats_template():
    """Создает шаблон для статистики"""
    os.makedirs('templates', exist_ok=True)
    
    stats_template = '''<!DOCTYPE html>
<html>
<head>
    <title>Статистика переходов - {{ domain }}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { 
            font-family: Arial, sans-serif; 
            max-width: 1200px; 
            margin: 0 auto; 
            padding: 20px; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .container { 
            background: rgba(255, 255, 255, 0.1); 
            padding: 30px; 
            border-radius: 15px; 
            backdrop-filter: blur(10px);
        }
        .link { 
            background: rgba(255, 255, 255, 0.15); 
            padding: 20px; 
            margin: 15px 0; 
            border-radius: 10px; 
        }
        .click { 
            background: rgba(255, 255, 255, 0.1); 
            padding: 10px; 
            margin: 5px 0; 
            border-radius: 5px; 
        }
        table { 
            width: 100%; 
            border-collapse: collapse; 
            background: rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            overflow: hidden;
        }
        th, td { 
            border: 1px solid rgba(255, 255, 255, 0.2); 
            padding: 12px; 
            text-align: left; 
        }
        th { 
            background-color: rgba(255, 255, 255, 0.2);
            color: white;
        }
        td {
            color: #ddd;
        }
        a {
            color: #4CAF50;
            text-decoration: none;
            font-weight: bold;
        }
        a:hover {
            text-decoration: underline;
        }
        .badge {
            background: #4CAF50;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 12px;
            margin-left: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Статистика переходов - {{ domain }}</h1>
        <a href="/">← Назад к созданию ссылок</a>
        
        {% for stat in stats %}
        <div class="link">
            <h3>🔗 Ссылка: {{ stat.original_url }}</h3>
            <p>📝 Короткий код: {{ stat.short_code }}</p>
            <p>📅 Создана: {{ stat.created_at }}</p>
            <p>👆 Всего переходов: <span class="badge">{{ stat.total_clicks }}</span></p>
            <p>🌐 Короткая ссылка: <a href="{{ stat.short_url }}">{{ stat.short_url }}</a></p>
            
            {% if stat.clicks %}
            <h4>📈 Детали переходов:</h4>
            <table>
                <tr>
                    <th>⏰ Время</th>
                    <th>📍 IP</th>
                    <th>📱 Устройство</th>
                    <th>🌐 Браузер</th>
                    <th>💻 Платформа</th>
                    <th>🔗 Реферер</th>
                </tr>
                {% for click in stat.clicks %}
                <tr>
                    <td>{{ click.timestamp }}</td>
                    <td>{{ click.ip }}</td>
                    <td>{{ click.device }}</td>
                    <td>{{ click.browser }}</td>
                    <td>{{ click.platform }}</td>
                    <td>{{ click.referrer or 'Прямой переход' }}</td>
                </tr>
                {% endfor %}
            </table>
            {% else %}
            <p>😴 Пока нет переходов по этой ссылке</p>
            {% endif %}
        </div>
        {% endfor %}
        
        {% if not stats %}
        <div class="link">
            <h3>😴 Нет созданных ссылок</h3>
            <p>Создайте первую ссылку на <a href="/">главной странице</a></p>
        </div>
        {% endif %}
    </div>
</body>
</html>'''
    
    with open('templates/stats.html', 'w', encoding='utf-8') as f:
        f.write(stats_template)

# Создаем шаблон при запуске
create_stats_template()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)