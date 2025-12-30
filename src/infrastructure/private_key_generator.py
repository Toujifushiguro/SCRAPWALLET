"""Private key generator implementation"""
import secrets
from typing import List
from domain.interfaces import IPrivateKeyGenerator


class PrivateKeyGenerator(IPrivateKeyGenerator):
    """Private key generator"""
    
    def generate_random(self) -> str:
        """Generates random private key (64 hex characters = 32 bytes)"""
        private_key_bytes = secrets.token_bytes(32)
        return private_key_bytes.hex()
    
    def validate(self, private_key: str) -> bool:
        """Validates private key"""
        try:
            if len(private_key) != 64:
                return False
            int(private_key, 16)
            return True
        except:
            return False
    
    def generate_from_file(self, filepath: str):
        """Generates private keys from file (one per line)"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    private_key = line.strip()
                    if private_key and self.validate(private_key):
                        yield private_key
        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {filepath}")
    
    def generate_random_batch(self, count: int) -> List[str]:
        """Generates batch of random private keys"""
        private_keys = set()
        while len(private_keys) < count:
            private_key = self.generate_random()
            private_keys.add(private_key)
        return list(private_keys)

