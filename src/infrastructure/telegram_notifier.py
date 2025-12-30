"""Telegram notification service"""
import requests
from typing import List, Optional
from infrastructure.config import TELEGRAM_BOT_TOKEN, TELEGRAM_USER_ID


class TelegramNotifier:
    """Telegram notification service"""
    
    def __init__(self):
        self.bot_token = TELEGRAM_BOT_TOKEN
        self.user_id = TELEGRAM_USER_ID
        
        # Only set API URL if bot token is configured
        if self.bot_token:
            self.api_url = f"https://api.telegram.org/bot{self.bot_token}"
        else:
            self.api_url = None
    
    def get_users(self) -> List[int]:
        """Gets list of users"""
        if self.user_id:
            return [self.user_id]
        return []
    
    def send_message(self, chat_id: int, message: str) -> bool:
        """Sends message to specific chat"""
        if not self.api_url:
            return False
        
        try:
            url = f"{self.api_url}/sendMessage"
            payload = {
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Error sending Telegram message: {e}")
            return False
    
    def notify_wallet_found(self, private_key: str, networks: dict, total_balance: float) -> bool:
        """Sends notification about found wallet to configured user"""
        if not self.user_id or not self.bot_token:
            return False
        
        message = self._format_wallet_message(private_key, networks, total_balance)
        return self.send_message(self.user_id, message)
    
    def _format_wallet_message(self, private_key: str, networks: dict, total_balance: float) -> str:
        """Formats wallet found message"""
        message = f"<b>💰 Wallet Found!</b>\n\n"
        message += f"<b>Private Key:</b> <code>{private_key}</code>\n"
        message += f"<b>Total Balance:</b> {total_balance:.8f}\n\n"
        message += "<b>Networks:</b>\n"
        
        for net, net_result in networks.items():
            if net_result.has_balance:
                message += f"\n<b>{net_result.network}</b>\n"
                message += f"Address: <code>{net_result.address}</code>\n"
                for symbol, balance in net_result.balances.items():
                    message += f"  {symbol}: {balance.balance:.8f}\n"
        
        return message
    
    def test_connection(self, chat_id: int) -> bool:
        """Tests connection to Telegram API"""
        if not self.api_url:
            return False
        
        try:
            url = f"{self.api_url}/getMe"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # Try to send test message
                return self.send_message(chat_id, "✅ Telegram notifications are working!")
            return False
        except:
            return False

