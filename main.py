import requests
import urllib.parse
import argparse
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

token = os.getenv('TELEGRAM_BOT_TOKEN')
chat_id = os.getenv('TELEGRAM_CHAT_ID')
DEFAULT_MESSAGE = 'Hello, I\'m vengomattoBot!'

# Validate that required environment variables are set
if not token or not chat_id:
    raise ValueError("Missing required environment variables. Please set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env file")


def send_message(message):
    """Send a message to the Telegram chat"""
    url = f'https://api.telegram.org/bot{token}/sendMessage?chat_id={chat_id}&text={urllib.parse.quote_plus(message)}'
    response = requests.get(url)
    print(f"Message sent: {message}")
    return response.json()


def get_updates(offset=None):
    """Get updates (messages) from Telegram"""
    url = f'https://api.telegram.org/bot{token}/getUpdates'
    if offset:
        url += f'?offset={offset}'
    response = requests.get(url)
    return response.json()


def listen_for_messages():
    """Listen for incoming messages and respond"""
    print("Bot listening... (Press Ctrl+C to stop)")
    offset = None
    
    try:
        while True:
            updates = get_updates(offset)
            
            if updates.get('ok') and updates.get('result'):
                for update in updates['result']:
                    # Update offset to avoid processing same message twice
                    offset = update['update_id'] + 1
                    
                    # Check if update contains a message
                    if 'message' in update:
                        message = update['message']
                        chat_id_from = message['chat']['id']
                        text = message.get('text', '')
                        user = message.get('from', {}).get('first_name', 'Unknown')
                        
                        print(f"\n📩 Message received from {user}: {text}")
                        
                        # You can add custom responses here
                        if text.lower() == '/start':
                            send_message("Hello! I'm vengomattoBot. How can I help you?")
                        elif text.lower() == '/help':
                            send_message("Available commands:\n/start - Start conversation\n/help - Show this message")
                        else:
                            # Echo the message back
                            send_message(f"You said: {text}")
            
            time.sleep(1)  # Wait 1 second before next check
            
    except KeyboardInterrupt:
        print("\n\nBot stopped.")


def main():
    parser = argparse.ArgumentParser(description='Send a message via Telegram bot or listen for messages')
    parser.add_argument('-m', '--message', 
                        type=str,
                        help=f'Message to send (default: "{DEFAULT_MESSAGE}")')
    parser.add_argument('-l', '--listen',
                        action='store_true',
                        help='Listen for incoming messages')
    
    args = parser.parse_args()
    
    if args.listen:
        listen_for_messages()
    else:
        message = args.message if args.message else DEFAULT_MESSAGE
        send_message(message)


if __name__ == "__main__":
    main()
