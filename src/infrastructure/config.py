"""Application configuration"""
from typing import Dict, List, Optional

# Supported networks
SUPPORTED_NETWORKS = ['btc', 'eth', 'sol', 'arb', 'base', 'bsc', 'polygon', 'linea', 'op']

# Tokens to check in each network
TOKENS_BY_NETWORK: Dict[str, List[str]] = {
    'btc': ['BTC'],
    'eth': ['ETH', 'USDT', 'USDC'],
    'sol': ['SOL'],
    'arb': ['ETH', 'USDT', 'USDC', 'ARB'],
    'base': ['ETH', 'USDT', 'USDC'],
    'bsc': ['BNB', 'USDT', 'USDC'],
    'polygon': ['MATIC', 'USDT', 'USDC'],
    'linea': ['ETH', 'USDT', 'USDC'],
    'op': ['ETH', 'USDT', 'USDC', 'OP'],
}

# RPC endpoints для сетей
RPC_ENDPOINTS: Dict[str, List[str]] = {
    'eth': [
        'https://eth.llamarpc.com',
        'https://rpc.ankr.com/eth',
        'https://ethereum.publicnode.com',
    ],
    'arb': [
        'https://arb1.arbitrum.io/rpc',
        'https://rpc.ankr.com/arbitrum',
        'https://arbitrum.public-rpc.com',
    ],
    'base': [
        'https://mainnet.base.org',
        'https://base.publicnode.com',
        'https://rpc.ankr.com/base',
    ],
    'bsc': [
        'https://bsc-dataseed1.binance.org',
        'https://bsc-dataseed.binance.org',
        'https://rpc.ankr.com/bsc',
    ],
    'polygon': [
        'https://polygon-rpc.com',
        'https://rpc.ankr.com/polygon',
        'https://polygon.llamarpc.com',
    ],
    'linea': [
        'https://rpc.linea.build',
    ],
    'op': [
        'https://mainnet.optimism.io',
        'https://rpc.ankr.com/optimism',
        'https://optimism.publicnode.com',
    ],
}

# Bitcoin API endpoints
BITCOIN_APIS = [
    "https://blockstream.info/api/address/{}",
    "https://blockchain.info/rawaddr/{}",
]

# Solana RPC endpoints
SOLANA_RPC_URLS = [
    "https://api.mainnet-beta.solana.com",
    "https://solana-api.projectserum.com",
    "https://rpc.ankr.com/solana",
]

# Token contracts by network
TOKEN_CONTRACTS: Dict[str, Dict[str, Optional[str]]] = {
    'eth': {
        'ETH': None,
        'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
        'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0c3606eB48',
    },
    'arb': {
        'ETH': None,
        'USDT': '0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9',
        'USDC': '0xaf88d065e77c8cC2239327C5EDb3A432268e5831',
        'ARB': '0x912CE59144191C1204E64559FE8253a0e49E6548',
    },
    'base': {
        'ETH': None,
        'USDT': '0xfde4C96c8593536E31F229EA8f37b2ADa2699bb2',
        'USDC': '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913',
    },
    'bsc': {
        'BNB': None,
        'USDT': '0x55d398326f99059fF775485246999027B3197955',
        'USDC': '0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d',
    },
    'polygon': {
        'MATIC': None,
        'USDT': '0xc2132D05D31c914a87C6611C10748AEb04B58e8F',
        'USDC': '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',
    },
    'linea': {
        'ETH': None,
        'USDT': '0xA219439258ca9da29E9Cc4cE5596924745e12B93',
        'USDC': '0x176211869cA2b568f2A7D4EE941E073a821EE1ff',
    },
    'op': {
        'ETH': None,
        'USDT': '0x94b008aA00579c1307B0EF2c499aD98a8ce58e58',
        'USDC': '0x7F5c764cBc14f9669B88837ca1490cCa17c31607',
        'OP': '0x4200000000000000000000000000000000000042',
    },
}

# Settings
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3
DEFAULT_THREADS = 15

# Database settings
DB_FILE = "checked_wallets.json"
DB_SAVE_INTERVAL = 60  # seconds
DB_MAX_PENDING_CHANGES = 100

# Output settings
FOUND_WALLETS_FILE = "found_wallets.txt"

# Telegram settings (optional)
# Uncomment and fill in to enable Telegram notifications
TELEGRAM_BOT_TOKEN = None  # Your Telegram bot token (e.g., "123456789:ABCdefGHIjklMNOpqrsTUVwxyz")
TELEGRAM_USER_ID = None  # Your Telegram Chat ID (integer, e.g., 123456789)

