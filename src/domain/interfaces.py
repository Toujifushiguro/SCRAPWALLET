"""Interfaces for dependency injection"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from .models import WalletCheckResult, WalletInfo, NetworkResult


class IPrivateKeyGenerator(ABC):
    """Private key generator interface"""
    
    @abstractmethod
    def generate_random(self) -> str:
        """Generates random private key"""
        pass
    
    @abstractmethod
    def validate(self, private_key: str) -> bool:
        """Validates private key"""
        pass
    
    @abstractmethod
    def generate_from_file(self, filepath: str):
        """Generates private keys from file"""
        pass
    
    @abstractmethod
    def generate_random_batch(self, count: int) -> List[str]:
        """Generates batch of random private keys"""
        pass


class INetworkChecker(ABC):
    """Network checker interface"""
    
    @abstractmethod
    def get_address(self, private_key: str) -> str:
        """Generates address from private key"""
        pass
    
    @abstractmethod
    def check_balance(self, private_key: str) -> NetworkResult:
        """Checks balance in network"""
        pass


class IMultiNetworkChecker(ABC):
    """Multi-network checker interface"""
    
    @abstractmethod
    def check_all_networks(self, private_key: str) -> WalletCheckResult:
        """Checks private key in all networks"""
        pass


class IWalletRepository(ABC):
    """Wallet repository interface"""
    
    @abstractmethod
    def is_checked(self, address: str, network: str) -> bool:
        """Checks if address was already checked"""
        pass
    
    @abstractmethod
    def save_wallet(self, wallet_info: WalletInfo) -> None:
        """Saves wallet information"""
        pass
    
    @abstractmethod
    def get_wallet(self, private_key: str) -> Optional[WalletInfo]:
        """Gets wallet information"""
        pass
    
    @abstractmethod
    def get_statistics(self) -> Dict:
        """Gets statistics"""
        pass
    
    @abstractmethod
    def clear_all(self) -> None:
        """Clears all data"""
        pass

