"""Bitcoin checker"""
import requests
from ecdsa import SigningKey, SECP256k1
import hashlib
import base58
from typing import Dict
from domain.interfaces import INetworkChecker
from domain.models import NetworkResult, WalletBalance
from infrastructure.config import BITCOIN_APIS, REQUEST_TIMEOUT


class BitcoinChecker(INetworkChecker):
    """Bitcoin wallet checker"""
    
    def get_address(self, private_key: str) -> str:
        """Generates Bitcoin address from private key"""
        try:
            private_key_bytes = bytes.fromhex(private_key)
            sk = SigningKey.from_string(private_key_bytes, curve=SECP256k1)
            vk = sk.get_verifying_key()
            public_key = vk.to_string("compressed")
            
            sha256 = hashlib.sha256(public_key).digest()
            ripemd160 = hashlib.new('ripemd160', sha256).digest()
            
            versioned = b'\x00' + ripemd160
            checksum = hashlib.sha256(hashlib.sha256(versioned).digest()).digest()[:4]
            address_bytes = versioned + checksum
            return base58.b58encode(address_bytes).decode('ascii')
        except Exception:
            return "bc1" + hashlib.sha256(bytes.fromhex(private_key)).hexdigest()[:40]
    
    def check_balance(self, private_key: str) -> NetworkResult:
        """Checks Bitcoin balance"""
        address = self.get_address(private_key)
        balances: Dict[str, WalletBalance] = {}
        
        try:
            url = f"https://blockstream.info/api/address/{address}"
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                balance_satoshi = data.get('chain_stats', {}).get('funded_txo_sum', 0) - \
                                 data.get('chain_stats', {}).get('spent_txo_sum', 0)
                balance_btc = balance_satoshi / 100000000
                
                if balance_btc > 0:
                    balances['BTC'] = WalletBalance('BTC', balance_btc, 8)
            else:
                # Fallback
                url2 = f"https://blockchain.info/rawaddr/{address}"
                response2 = requests.get(url2, timeout=REQUEST_TIMEOUT)
                if response2.status_code == 200:
                    data2 = response2.json()
                    balance_satoshi = data2.get('final_balance', 0)
                    balance_btc = balance_satoshi / 100000000
                    if balance_btc > 0:
                        balances['BTC'] = WalletBalance('BTC', balance_btc, 8)
        except Exception:
            pass
        
        return NetworkResult(
            network='Bitcoin',
            address=address,
            balances=balances
        )

