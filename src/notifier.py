import requests

def send_telegram_message(token, chat_id, message):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    params = {
        'chat_id': chat_id,
        'text': message
    }
    try:
        response = requests.post(url, data=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error sending Telegram message: {e}")
        return None
