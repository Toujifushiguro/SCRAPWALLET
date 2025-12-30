"""Multi-network checker"""
import concurrent.futures
from datetime import datetime
from typing import Dict
from domain.interfaces import IMultiNetworkChecker
from domain.models import WalletCheckResult, NetworkResult
from infrastructure.checkers.bitcoin_checker import BitcoinChecker
from infrastructure.checkers.solana_checker import SolanaChecker
from infrastructure.checkers.token_checker import TokenChecker
from infrastructure.config import SUPPORTED_NETWORKS


class MultiNetworkChecker(IMultiNetworkChecker):
    """Wallet checker for all networks"""
    
    def __init__(self):
        self.checkers = {
            'btc': BitcoinChecker(),
            'sol': SolanaChecker(),
        }
        
        # EVM networks use TokenChecker for token checking
        self.evm_networks = ['eth', 'arb', 'base', 'bsc', 'polygon', 'linea', 'op']
        self.token_checkers = {}
        for network in self.evm_networks:
            self.token_checkers[network] = TokenChecker(network)
    
    def check_all_networks(self, private_key: str) -> WalletCheckResult:
        """Checks private key in all networks in parallel"""
        networks = SUPPORTED_NETWORKS
        results: Dict[str, NetworkResult] = {}
        
        def check_network(network: str) -> NetworkResult:
            try:
                if network == 'btc':
                    return self.checkers['btc'].check_balance(private_key)
                elif network == 'sol':
                    return self.checkers['sol'].check_balance(private_key)
                elif network in self.evm_networks:
                    return self.token_checkers[network].check_balance(private_key)
                else:
                    return NetworkResult(network=network, address="", balances={}, error="Unknown network")
            except Exception as e:
                return NetworkResult(network=network, address="", balances={}, error=str(e))
        
        # Parallel checking of all networks
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(networks)) as executor:
            future_to_network = {
                executor.submit(check_network, network): network
                for network in networks
            }
            
            for future in concurrent.futures.as_completed(future_to_network):
                network = future_to_network[future]
                try:
                    result = future.result()
                    results[network] = result
                except Exception as e:
                    results[network] = NetworkResult(
                        network=network,
                        address="",
                        balances={},
                        error=str(e)
                    )
        
        return WalletCheckResult(
            private_key=private_key,
            networks=results,
            checked_at=datetime.now()
        )

