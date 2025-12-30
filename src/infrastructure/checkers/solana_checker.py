"""Solana checker"""
import requests
import base58
import hashlib
from typing import Dict
from domain.interfaces import INetworkChecker
from domain.models import NetworkResult, WalletBalance
from infrastructure.config import SOLANA_RPC_URLS, REQUEST_TIMEOUT


class SolanaChecker(INetworkChecker):
    """Solana wallet checker"""
    
    def get_address(self, private_key: str) -> str:
        """Generates Solana address from private key"""
        try:
            private_key_bytes = bytes.fromhex(private_key)
            if len(private_key_bytes) > 32:
                private_key_bytes = private_key_bytes[:32]
            elif len(private_key_bytes) < 32:
                private_key_bytes = private_key_bytes + b'\x00' * (32 - len(private_key_bytes))
            
            try:
                from solana.keypair import Keypair
                keypair = Keypair.from_secret_key(private_key_bytes)
                return str(keypair.public_key)
            except ImportError:
                try:
                    from solders.keypair import Keypair
                    keypair = Keypair.from_seed(private_key_bytes)
                    return str(keypair.pubkey())
                except:
                    try:
                        from nacl.signing import SigningKey
                        signing_key = SigningKey(private_key_bytes)
                        public_key = signing_key.verify_key
                        pubkey_bytes = bytes(public_key)
                        return base58.b58encode(pubkey_bytes).decode('ascii')
                    except ImportError:
                        return self._simple_solana_address(private_key_bytes)
        except Exception:
            return base58.b58encode(bytes.fromhex(private_key)[:32]).decode('ascii')
    
    def _simple_solana_address(self, private_key_bytes: bytes) -> str:
        """Simplified Solana address generation"""
        key_32 = private_key_bytes[:32]
        pubkey_hash = hashlib.sha256(key_32).digest()[:32]
        try:
            return base58.b58encode(pubkey_hash).decode('ascii')
        except:
            return base58.b58encode(key_32).decode('ascii')
    
    def check_balance(self, private_key: str) -> NetworkResult:
        """Checks Solana balance"""
        address = self.get_address(private_key)
        balances: Dict[str, WalletBalance] = {}
        
        for rpc_url in SOLANA_RPC_URLS:
            try:
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "getBalance",
                    "params": [address]
                }
                response = requests.post(rpc_url, json=payload, timeout=REQUEST_TIMEOUT)
                
                if response.status_code == 200:
                    data = response.json()
                    if 'result' in data:
                        balance_lamports = data['result'].get('value', 0)
                        balance_sol = balance_lamports / 1e9
                        if balance_sol > 0:
                            balances['SOL'] = WalletBalance('SOL', balance_sol, 9)
                        break
            except:
                continue
        
        return NetworkResult(
            network='Solana',
            address=address,
            balances=balances
        )

