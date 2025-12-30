"""Use cases for wallet checking"""
import concurrent.futures
import threading
from typing import List, Optional, Callable
from datetime import datetime
from domain.interfaces import IMultiNetworkChecker, IWalletRepository, IPrivateKeyGenerator
from domain.models import WalletCheckResult, WalletInfo


class CheckWalletUseCase:
    """Use case for checking a single wallet"""
    
    def __init__(
        self,
        network_checker: IMultiNetworkChecker,
        repository: IWalletRepository,
        telegram_notifier=None
    ):
        self.network_checker = network_checker
        self.repository = repository
        self.telegram_notifier = telegram_notifier
    
    def execute(self, private_key: str) -> WalletCheckResult:
        """Executes wallet check"""
        result = self.network_checker.check_all_networks(private_key)
        
        # Save only if there is a balance
        if result.has_balance:
            addresses = {net: res.address for net, res in result.networks.items() if res.address}
            balances = {}
            for net, res in result.networks.items():
                if res.balances:
                    balances[net] = {symbol: bal.balance for symbol, bal in res.balances.items()}
            
            wallet_info = WalletInfo(
                private_key=private_key,
                addresses=addresses,
                balances=balances,
                checked_at=result.checked_at
            )
            
            # Check if already checked
            should_save = True
            for net, address in addresses.items():
                if self.repository.is_checked(address, net):
                    should_save = False
                    break
            
            if should_save:
                self.repository.save_wallet(wallet_info)
                
                # Send Telegram notification
                if self.telegram_notifier:
                    try:
                        self.telegram_notifier.notify_wallet_found(
                            private_key,
                            result.networks,
                            result.total_balance
                        )
                    except Exception as e:
                        # Don't fail if notification fails
                        pass
        
        return result


class CheckWalletsBatchUseCase:
    """Use case for batch wallet checking"""
    
    def __init__(
        self,
        check_wallet_use_case: CheckWalletUseCase,
        progress_callback: Optional[Callable] = None
    ):
        self.check_wallet_use_case = check_wallet_use_case
        self.progress_callback = progress_callback
        self.scan_count = 0
        self.scan_count_lock = threading.Lock()
    
    def execute(
        self,
        private_keys: List[str],
        max_workers: int = 50
    ) -> List[WalletCheckResult]:
        """Executes batch wallet checking"""
        results = []
        completed = 0
        total = len(private_keys)
        
        def check_with_progress(private_key: str, index: int):
            nonlocal completed
            result = self.check_wallet_use_case.execute(private_key)
            completed += 1
            
            if self.progress_callback:
                self.progress_callback({
                    'completed': completed,
                    'total': total,
                    'current': private_key,
                    'result': result
                })
            
            return result
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(check_with_progress, pk, i+1)
                for i, pk in enumerate(private_keys)
            ]
            
            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    # Log errors but don't interrupt the process
                    if self.progress_callback:
                        self.progress_callback({
                            'error': str(e)
                        })
        
        return results


class GetWalletInfoUseCase:
    """Use case for getting wallet information"""
    
    def __init__(self, repository: IWalletRepository):
        self.repository = repository
    
    def execute(self, private_key: str) -> Optional[WalletInfo]:
        """Gets wallet information"""
        return self.repository.get_wallet(private_key)


class GetStatisticsUseCase:
    """Use case for getting statistics"""
    
    def __init__(self, repository: IWalletRepository):
        self.repository = repository
    
    def execute(self) -> dict:
        """Gets statistics"""
        return self.repository.get_statistics()


class ClearDatabaseUseCase:
    """Use case for clearing database"""
    
    def __init__(self, repository: IWalletRepository):
        self.repository = repository
    
    def execute(self) -> None:
        """Clears the database"""
        self.repository.clear_all()

