"""Data models"""
from dataclasses import dataclass
from typing import Dict, Optional
from datetime import datetime


@dataclass
class WalletBalance:
    """Token balance in wallet"""
    symbol: str
    balance: float
    decimals: int = 18
    contract_address: Optional[str] = None


@dataclass
class NetworkResult:
    """Network check result"""
    network: str
    address: str
    balances: Dict[str, WalletBalance]
    error: Optional[str] = None
    
    @property
    def has_balance(self) -> bool:
        return any(b.balance > 0 for b in self.balances.values())
    
    @property
    def total_balance(self) -> float:
        return sum(b.balance for b in self.balances.values())


@dataclass
class WalletCheckResult:
    """Wallet check result"""
    private_key: str
    networks: Dict[str, NetworkResult]
    checked_at: datetime
    
    @property
    def has_balance(self) -> bool:
        return any(n.has_balance for n in self.networks.values())
    
    @property
    def total_balance(self) -> float:
        return sum(n.total_balance for n in self.networks.values())


@dataclass
class WalletInfo:
    """Wallet information in database"""
    private_key: str
    addresses: Dict[str, str]
    balances: Dict[str, Dict[str, float]]
    checked_at: Optional[datetime] = None

