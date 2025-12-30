"""Wallet repository implementation"""
import os
import json
import threading
import time
from datetime import datetime
from typing import Dict, Optional
from domain.interfaces import IWalletRepository
from domain.models import WalletInfo
from infrastructure.config import DB_FILE, DB_SAVE_INTERVAL, DB_MAX_PENDING_CHANGES


class WalletRepository(IWalletRepository):
    """Repository for storing checked wallets"""
    
    def __init__(self, db_file: str = DB_FILE):
        self.db_file = db_file
        self.data: Dict[str, Dict] = {}
        self.lock = threading.Lock()
        self.address_index: Dict[tuple, str] = {}  # {(address, network): private_key}
        self.pending_changes = 0
        self.max_pending_changes = DB_MAX_PENDING_CHANGES
        self.last_save_time = time.time()
        self.save_interval = DB_SAVE_INTERVAL
        self.load_database()
    
    def load_database(self):
        """Loads database from JSON file"""
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if not content:
                        self.data = {}
                    else:
                        self.data = json.loads(content)
                self._build_index()
            except (json.JSONDecodeError, Exception):
                self.data = {}
                self.address_index = {}
        else:
            self.data = {}
            self.address_index = {}
    
    def _build_index(self):
        """Builds address index for fast lookup"""
        self.address_index = {}
        for private_key, wallet_data in self.data.items():
            addresses = wallet_data.get('addresses', {})
            for network, address in addresses.items():
                self.address_index[(address, network)] = private_key
    
    def save_database(self, force: bool = False):
        """Saves database to JSON file"""
        with self.lock:
            current_time = time.time()
            if not force and self.pending_changes < self.max_pending_changes:
                if current_time - self.last_save_time < self.save_interval:
                    return
            
            try:
                temp_file = self.db_file + '.tmp'
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(self.data, f, ensure_ascii=False, separators=(',', ':'))
                
                if os.path.exists(self.db_file):
                    os.replace(temp_file, self.db_file)
                else:
                    os.rename(temp_file, self.db_file)
                
                self.pending_changes = 0
                self.last_save_time = current_time
            except Exception as e:
                if os.path.exists(self.db_file + '.tmp'):
                    try:
                        os.remove(self.db_file + '.tmp')
                    except:
                        pass
    
    def is_checked(self, address: str, network: str) -> bool:
        """Checks if address was already checked"""
        with self.lock:
            return (address, network) in self.address_index
    
    def save_wallet(self, wallet_info: WalletInfo) -> None:
        """Saves wallet information (only if there is a balance)"""
        # Check if there is at least one balance > 0
        has_any_balance = False
        for network_balances in wallet_info.balances.values():
            for balance in network_balances.values():
                if float(balance) > 0:
                    has_any_balance = True
                    break
            if has_any_balance:
                break
        
        if not has_any_balance:
            return
        
        with self.lock:
            if wallet_info.private_key not in self.data:
                self.data[wallet_info.private_key] = {
                    'addresses': {},
                    'balances': {},
                    'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
            
            wallet_data = self.data[wallet_info.private_key]
            
            # Update addresses
            for network, address in wallet_info.addresses.items():
                old_address = wallet_data['addresses'].get(network)
                wallet_data['addresses'][network] = address
                
                # Update index
                index_key = (address, network)
                if index_key not in self.address_index:
                    self.address_index[index_key] = wallet_info.private_key
                    if old_address and old_address != address:
                        old_index_key = (old_address, network)
                        if old_index_key in self.address_index:
                            del self.address_index[old_index_key]
            
            # Update balances
            for network, balances in wallet_info.balances.items():
                if network not in wallet_data['balances']:
                    wallet_data['balances'][network] = {}
                wallet_data['balances'][network].update(balances)
            
            wallet_data['checked_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.pending_changes += 1
            self.save_database()
    
    def get_wallet(self, private_key: str) -> Optional[WalletInfo]:
        """Gets wallet information"""
        with self.lock:
            wallet_data = self.data.get(private_key)
            if not wallet_data:
                return None
            
            checked_at_str = wallet_data.get('checked_at')
            checked_at = None
            if checked_at_str:
                try:
                    checked_at = datetime.strptime(checked_at_str, '%Y-%m-%d %H:%M:%S')
                except:
                    pass
            
            return WalletInfo(
                private_key=private_key,
                addresses=wallet_data.get('addresses', {}),
                balances=wallet_data.get('balances', {}),
                checked_at=checked_at
            )
    
    def get_statistics(self) -> Dict:
        """Gets statistics"""
        with self.lock:
            checked_count = sum(len(wallet.get('addresses', {})) for wallet in self.data.values())
            return {
                'wallets_count': len(self.data),
                'addresses_count': checked_count
            }
    
    def clear_all(self) -> None:
        """Clears all data"""
        with self.lock:
            if os.path.exists(self.db_file):
                os.remove(self.db_file)
            self.data = {}
            self.address_index = {}
            self.pending_changes = 0

