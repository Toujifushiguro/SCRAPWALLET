"""Token checker for EVM networks"""
from web3 import Web3
from typing import Dict, Optional
from domain.interfaces import INetworkChecker
from domain.models import NetworkResult, WalletBalance
from infrastructure.config import RPC_ENDPOINTS, TOKEN_CONTRACTS, REQUEST_TIMEOUT


ERC20_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    }
]

NATIVE_SYMBOLS = {
    'eth': 'ETH',
    'arb': 'ETH',
    'base': 'ETH',
    'bsc': 'BNB',
    'polygon': 'MATIC',
    'linea': 'ETH',
    'op': 'ETH',
}


class TokenChecker(INetworkChecker):
    """Token checker for EVM networks"""
    
    def __init__(self, network: str):
        self.network = network
        self.w3 = None
        self._init_web3()
    
    def _init_web3(self):
        """Initializes Web3 connection"""
        endpoints = RPC_ENDPOINTS.get(self.network, [])
        for url in endpoints:
            try:
                self.w3 = Web3(Web3.HTTPProvider(url, request_kwargs={'timeout': REQUEST_TIMEOUT}))
                if self.w3.is_connected():
                    if self.network in ['bsc', 'polygon']:
                        from web3.middleware import geth_poa_middleware
                        self.w3.middleware_onion.inject(geth_poa_middleware, layer=0)
                    return
            except:
                continue
    
    def get_address(self, private_key: str) -> str:
        """Generates address from private key"""
        from eth_account import Account
        account = Account.from_key(private_key)
        return account.address
    
    def get_native_balance(self, address: str) -> float:
        """Gets native coin balance"""
        try:
            if self.w3 and self.w3.is_connected():
                balance_wei = self.w3.eth.get_balance(address)
                balance = self.w3.from_wei(balance_wei, 'ether')
                return float(balance)
        except:
            pass
        return 0.0
    
    def get_token_balance(self, address: str, token_contract: str, token_symbol: str) -> Optional[WalletBalance]:
        """Gets token balance"""
        try:
            if not self.w3 or not self.w3.is_connected():
                return None
            
            contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(token_contract),
                abi=ERC20_ABI
            )
            
            balance_raw = contract.functions.balanceOf(Web3.to_checksum_address(address)).call()
            
            try:
                decimals = contract.functions.decimals().call()
            except:
                decimals = 18
            
            balance = balance_raw / (10 ** decimals)
            
            if balance > 0:
                return WalletBalance(token_symbol, float(balance), decimals, token_contract)
        except Exception:
            pass
        return None
    
    def check_balance(self, private_key: str) -> NetworkResult:
        """Checks all token balances in the network"""
        address = self.get_address(private_key)
        balances: Dict[str, WalletBalance] = {}
        
        # Check native coin
        native_symbol = NATIVE_SYMBOLS.get(self.network, 'ETH')
        native_balance = self.get_native_balance(address)
        if native_balance > 0:
            balances[native_symbol] = WalletBalance(native_symbol, native_balance, 18)
        
        # Check tokens
        tokens = TOKEN_CONTRACTS.get(self.network, {})
        for token_symbol, token_contract in tokens.items():
            if token_contract:  # None means native coin (already checked)
                token_balance = self.get_token_balance(address, token_contract, token_symbol)
                if token_balance:
                    balances[token_symbol] = token_balance
        
        network_names = {
            'eth': 'Ethereum',
            'arb': 'Arbitrum',
            'base': 'Base',
            'bsc': 'BSC',
            'polygon': 'Polygon',
            'linea': 'Linea',
            'op': 'Optimism',
        }
        
        return NetworkResult(
            network=network_names.get(self.network, self.network.upper()),
            address=address,
            balances=balances
        )

