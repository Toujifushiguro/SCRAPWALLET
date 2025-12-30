"""CLI interface"""
import os
import sys
import argparse
import time
import threading
from datetime import datetime
from typing import Optional
from colorama import Fore, Style, init
from application.use_cases import (
    CheckWalletUseCase,
    CheckWalletsBatchUseCase,
    GetStatisticsUseCase
)
from infrastructure.private_key_generator import PrivateKeyGenerator
from infrastructure.wallet_repository import WalletRepository
from infrastructure.multi_network_checker import MultiNetworkChecker
from infrastructure.telegram_notifier import TelegramNotifier
from infrastructure.config import FOUND_WALLETS_FILE

init(autoreset=True)


def clear_screen():
    """Clears the screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


class CLI:
    """Console interface"""
    
    def __init__(self):
        # Initialize dependencies
        self.repository = WalletRepository()
        self.network_checker = MultiNetworkChecker()
        self.private_key_generator = PrivateKeyGenerator()
        self.telegram_notifier = TelegramNotifier()
        
        # Use cases
        self.check_wallet_use_case = CheckWalletUseCase(
            self.network_checker,
            self.repository,
            self.telegram_notifier
        )
        self.check_batch_use_case = CheckWalletsBatchUseCase(
            self.check_wallet_use_case,
            self._progress_callback
        )
        self.get_statistics_use_case = GetStatisticsUseCase(self.repository)
        
        # Statistics
        self.scan_count = 0
        self.found_count = 0
        self.total_value = 0.0
        self.print_lock = threading.Lock()
    
    def _progress_callback(self, data: dict):
        """Progress callback"""
        if 'result' in data:
            result = data['result']
            with self.print_lock:
                self._print_result(result)
                print(f"{Fore.CYAN}[{data['completed']}/{data['total']}] Checked{Style.RESET_ALL}", end="\r")
    
    def _print_result(self, result):
        """Prints check result"""
        scan_num = self.scan_count + 1
        self.scan_count = scan_num
        
        if result.has_balance:
            status_color = Fore.GREEN
            status_text = f"BALANCE FOUND: {result.total_balance:.8f}"
            self.found_count += 1
            self.total_value += result.total_balance
            self._save_found_wallet(result)
        else:
            status_color = Fore.RED
            status_text = "NO BALANCE"
        
        print(f"{Fore.WHITE}Scan: {scan_num:6d}  {Fore.YELLOW}PrivateKey: {result.private_key}{Style.RESET_ALL}  {status_color}{status_text}{Style.RESET_ALL}")
    
    def _save_found_wallet(self, result):
        """Saves found wallet"""
        with open(FOUND_WALLETS_FILE, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*80}\n")
            f.write(f"Found at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Scan: {self.scan_count}\n")
            f.write(f"PrivateKey: {result.private_key}\n")
            
            for net, net_result in result.networks.items():
                if net_result.has_balance:
                    f.write(f"\n{net_result.network}:\n")
                    f.write(f"Address: {net_result.address}\n")
                    for symbol, balance in net_result.balances.items():
                        f.write(f"  {symbol}: {balance.balance:.8f}\n")
            
            f.write(f"{'='*80}\n")
    
    def _format_balance(self, balance: float, token: str) -> str:
        """Formats balance"""
        if token == "BTC":
            return f"{balance:.8f} BTC"
        elif token in ["ETH", "ARB"]:
            return f"{balance:.6f} {token}"
        elif token == "SOL":
            return f"{balance:.4f} SOL"
        elif token in ["USDT", "USDC"]:
            return f"{balance:.2f} {token}"
        elif token in ["BNB", "MATIC"]:
            return f"{balance:.6f} {token}"
        return f"{balance:.8f} {token}"
    
    def print_header(self):
        """Prints header"""
        clear_screen()
        print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{' '*20}Crypto Wallet Balance Checker{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")
        print(f"{Fore.YELLOW}Networks: BTC, ETH, SOL, ARB, BASE, BSC, POLYGON, LINEA, OP{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Tokens: USDT, USDC, BTC, ETH, ARB, BNB, MATIC{Style.RESET_ALL}")
        stats = self.get_statistics_use_case.execute()
        print(f"{Fore.YELLOW}Checked wallets: {stats['wallets_count']} | Checked addresses: {stats['addresses_count']}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Press Ctrl+C to stop{Style.RESET_ALL}\n")
        print(f"{Fore.WHITE}{'='*80}{Style.RESET_ALL}\n")
    
    def interactive_menu(self):
        """Interactive menu"""
        while True:
            self.print_header()
            print(f"{Fore.CYAN}MENU:{Style.RESET_ALL}")
            print(f"{Fore.WHITE}1. Start{Style.RESET_ALL}")
            print(f"{Fore.WHITE}2. Statistics{Style.RESET_ALL}")
            print(f"{Fore.WHITE}3. Exit{Style.RESET_ALL}")
            print()
            
            choice = input(f"{Fore.YELLOW}Select action: {Style.RESET_ALL}").strip()
            
            if choice == '1':
                self.menu_random_generation()
            elif choice == '2':
                self.menu_show_stats()
            elif choice == '3':
                print(f"{Fore.YELLOW}Exiting...{Style.RESET_ALL}")
                break
            else:
                print(f"{Fore.RED}Invalid choice!{Style.RESET_ALL}")
                time.sleep(1)
    
    def menu_random_generation(self):
        """Random private keys generation menu"""
        self.print_header()
        print(f"{Fore.CYAN}Generate and check random private keys{Style.RESET_ALL}\n")
        
        try:
            count = int(input(f"{Fore.YELLOW}Number of private keys to check: {Style.RESET_ALL}").strip() or "100")
            threads = int(input(f"{Fore.YELLOW}Number of threads (10-100): {Style.RESET_ALL}").strip() or "50")
        except ValueError:
            print(f"{Fore.RED}Invalid input!{Style.RESET_ALL}")
            time.sleep(2)
            return
        
        self.print_header()
        print(f"{Fore.CYAN}Generating {count} random private keys...{Style.RESET_ALL}\n")
        
        private_keys = self.private_key_generator.generate_random_batch(count)
        start_time = time.time()
        
        try:
            results = self.check_batch_use_case.execute(private_keys, max_workers=threads)
        finally:
            self.repository.save_database(force=True)
        
        print()  # New line after progress
        elapsed_time = time.time() - start_time
        self._print_summary(count, elapsed_time)
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def menu_show_stats(self):
        """Shows statistics"""
        self.print_header()
        print(f"{Fore.CYAN}STATISTICS{Style.RESET_ALL}\n")
        print(f"{Fore.WHITE}Total scans: {self.scan_count}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}Found wallets with balance: {self.found_count}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}Total value: {self.total_value:.8f}{Style.RESET_ALL}")
        stats = self.get_statistics_use_case.execute()
        print(f"{Fore.WHITE}Checked wallets in database: {stats['wallets_count']}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Checked addresses in database: {stats['addresses_count']}{Style.RESET_ALL}")
        print()
        
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def _print_summary(self, total: int, elapsed_time: float):
        """Prints summary statistics"""
        print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{' '*25}SUMMARY{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Total Scans: {self.scan_count}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}Found Wallets: {self.found_count}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}Total Value: {self.total_value:.8f}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Time Elapsed: {elapsed_time:.2f} seconds{Style.RESET_ALL}")
        if elapsed_time > 0:
            print(f"{Fore.WHITE}Speed: {self.scan_count/elapsed_time:.2f} scans/sec{Style.RESET_ALL}")
        
        if self.found_count > 0:
            print(f"\n{Fore.GREEN}Found wallets saved to: {FOUND_WALLETS_FILE}{Style.RESET_ALL}")
        
        print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Crypto Wallet Balance Checker',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--key', type=str, help='Single private key to check (64 hex chars)')
    parser.add_argument('--random', type=int, help='Number of random private keys to check')
    parser.add_argument('--file', type=str, help='File with private keys to check')
    parser.add_argument('--threads', type=int, default=50, help='Max concurrent requests (default: 50)')
    
    args = parser.parse_args()
    
    cli = CLI()
    
    try:
        if args.key:
            cli.print_header()
            if cli.private_key_generator.validate(args.key):
                result = cli.check_wallet_use_case.execute(args.key)
                cli._print_result(result)
            else:
                print(f"{Fore.RED}Invalid private key! Must be 64 hex characters.{Style.RESET_ALL}")
        
        elif args.random:
            cli.print_header()
            private_keys = cli.private_key_generator.generate_random_batch(args.random)
            start_time = time.time()
            results = cli.check_batch_use_case.execute(private_keys, max_workers=args.threads)
            elapsed_time = time.time() - start_time
            cli._print_summary(args.random, elapsed_time)
        
        elif args.file:
            cli.print_header()
            private_keys = list(cli.private_key_generator.generate_from_file(args.file))
            start_time = time.time()
            results = cli.check_batch_use_case.execute(private_keys, max_workers=args.threads)
            elapsed_time = time.time() - start_time
            cli._print_summary(len(private_keys), elapsed_time)
        
        else:
            cli.interactive_menu()
    
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Stopped by user{Style.RESET_ALL}")
        try:
            cli.repository.save_database(force=True)
            print(f"{Fore.GREEN}Database saved{Style.RESET_ALL}")
        except:
            pass
        sys.exit(0)
    except Exception as e:
        print(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        try:
            cli.repository.save_database(force=True)
        except:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()

