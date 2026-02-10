# Chat_Simulation_App/encryption.py
"""
Double-Layer Hybrid Encryption System for Secure Communication
===============================================================

ENCRYPTION FLOW:
    Plaintext → 7-Key Polyalphabetic Cipher → Ciphertext1 → DES → Ciphertext2 (stored)

DECRYPTION FLOW:
    Ciphertext2 → DES Decryption → Ciphertext1 → Polyalphabetic Decryption → Plaintext

Security Services Demonstrated:
    - Confidentiality (double encryption)
    - Integrity (SHA-256 hash)
    - Key Management (dynamic rotation)

Author: Computer Engineering Student
Subject: Basics of Information Security & Cloud Computing
"""

from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
import hashlib


class PolyalphabeticEncryption:
    """
    Complete double-layer encryption system for secure chat communication.

    Features:
    - Layer 1: Custom 7-key polyalphabetic cipher (classical cryptography)
    - Layer 2: DES encryption (symmetric cryptography)
    - Integrity: SHA-256 hash verification
    - Key Rotation: Message count-based dynamic selection
    """

    def __init__(self):
        # ==========================================
        # LAYER 1: 7-KEY POLYALPHABETIC CIPHER
        # ==========================================

        # Three base keys
        self.K1 = "SECUREKEY"
        self.K2 = "CLOUDBASE"
        self.K3 = "NOSQLDATA"

        # Generate 7 key combinations
        self.keys = [
            self.K1,  # Key 0: K1
            self.K2,  # Key 1: K2
            self.K3,  # Key 2: K3
            self._add_keys(self.K1, self.K2),  # Key 3: K1+K2
            self._add_keys(self.K2, self.K3),  # Key 4: K2+K3
            self._add_keys(self.K1, self.K3),  # Key 5: K1+K3
            self._add_keys(self.K1, self.K2, self.K3)  # Key 6: K1+K2+K3
        ]

        # Key names for display and logging
        self.key_names = [
            "K1", "K2", "K3",
            "K1+K2", "K2+K3", "K1+K3", "K1+K2+K3"
        ]

        # ==========================================
        # LAYER 2: DES CONFIGURATION
        # ==========================================

        # Generate deterministic 8-byte DES key from passphrase
        self.des_key = hashlib.sha256(b"SECURE_DES_KEY_2025").digest()[:8]

    def _add_keys(self, *keys):
        """
        Combine multiple keys using numeric addition (modulo 26).

        Algorithm:
            For each position i:
                sum = Σ(value of keys[j][i]) mod 26
                result[i] = chr(sum + 'A')

        Args:
            *keys: Variable number of key strings

        Returns:
            str: Combined key
        """
        max_len = max(len(k) for k in keys)
        result = []

        for i in range(max_len):
            sum_value = 0
            for key in keys:
                if i < len(key):
                    char = key[i].upper()
                    if char.isalpha():
                        sum_value += ord(char) - ord('A')

            # Modulo 26 and convert to letter
            result_char = chr((sum_value % 26) + ord('A'))
            result.append(result_char)

        return ''.join(result)

    def get_key_index(self, message_count):
        """
        Select key based on message count (dynamic rotation).

        Formula: key_index = message_count % 7

        Args:
            message_count: Total messages sent by this user

        Returns:
            int: Key index (0-6)
        """
        return message_count % 7

    def get_key_name(self, key_index):
        """Get human-readable key name."""
        if 0 <= key_index < 7:
            return self.key_names[key_index]
        return "Unknown"

    # ==========================================
    # PUBLIC INTERFACE: ENCRYPT & DECRYPT
    # ==========================================

    def encrypt(self, plaintext, message_count):
        """
        COMPLETE ENCRYPTION PIPELINE

        Process:
            1. Select key based on message_count
            2. Apply polyalphabetic cipher (Layer 1)
            3. Apply DES encryption (Layer 2)
            4. Generate integrity hash (SHA-256)

        Args:
            plaintext (str): Original message
            message_count (int): Current message number for key selection

        Returns:
            dict: {
                'ciphertext': final double-encrypted message,
                'key_index': key used for polyalphabetic encryption,
                'key_used': human-readable key name,
                'integrity_hash': SHA-256 hash for verification
            }
        """
        # Step 1: Select key
        key_index = self.get_key_index(message_count)
        poly_key = self.keys[key_index]

        # Step 2: Layer 1 - Polyalphabetic encryption
        ciphertext1 = self._encrypt_polyalphabetic(plaintext, poly_key)

        # Step 3: Layer 2 - DES encryption
        ciphertext2 = self._encrypt_des(ciphertext1)

        # Step 4: Generate integrity hash
        integrity_hash = hashlib.sha256(ciphertext2.encode()).hexdigest()

        return {
            'ciphertext': ciphertext2,
            'key_index': key_index,
            'key_used': self.key_names[key_index],
            'integrity_hash': integrity_hash
        }

    def decrypt(self, ciphertext, key_index, verify_hash=None):
        """
        COMPLETE DECRYPTION PIPELINE

        Process:
            1. Verify integrity hash (optional)
            2. Apply DES decryption (Layer 2)
            3. Apply polyalphabetic decryption (Layer 1)
            4. Return original plaintext

        Args:
            ciphertext (str): Final double-encrypted message
            key_index (int): Key used during encryption
            verify_hash (str, optional): Expected SHA-256 hash

        Returns:
            str: Original plaintext message

        Raises:
            ValueError: If integrity check fails or invalid key_index
        """
        # Step 1: Optional integrity verification
        if verify_hash:
            current_hash = hashlib.sha256(ciphertext.encode()).hexdigest()
            if current_hash != verify_hash:
                raise ValueError("INTEGRITY CHECK FAILED: Message may be tampered!")

        # Validate key index
        if not (0 <= key_index < 7):
            raise ValueError(f"Invalid key_index: {key_index}")

        # Step 2: Layer 2 - DES decryption
        ciphertext1 = self._decrypt_des(ciphertext)

        # Step 3: Layer 1 - Polyalphabetic decryption
        poly_key = self.keys[key_index]
        plaintext = self._decrypt_polyalphabetic(ciphertext1, poly_key)

        return plaintext

    # ==========================================
    # LAYER 1: POLYALPHABETIC CIPHER
    # ==========================================

    def _encrypt_polyalphabetic(self, plaintext, key):
        """
        Encrypt using polyalphabetic substitution cipher (Vigenère-style).

        Algorithm:
            For each character c at position i:
                if c is letter:
                    k = key[i % len(key)]
                    encrypted = (c + k) mod 26
                else:
                    encrypted = c (unchanged)

        Args:
            plaintext (str): Message to encrypt
            key (str): Encryption key

        Returns:
            str: Encrypted message (ciphertext1)
        """
        ciphertext = []
        key_length = len(key)

        for i, char in enumerate(plaintext):
            if char.isalpha():
                # Get key character
                key_char = key[i % key_length]

                # Convert to uppercase for calculation
                char_upper = char.upper()
                key_upper = key_char.upper()

                # Get numeric values (A=0, B=1, ..., Z=25)
                char_pos = ord(char_upper) - ord('A')
                key_pos = ord(key_upper) - ord('A')

                # Encrypt: (plaintext + key) mod 26
                encrypted_pos = (char_pos + key_pos) % 26
                encrypted_char = chr(encrypted_pos + ord('A'))

                # Preserve case
                if char.islower():
                    encrypted_char = encrypted_char.lower()

                ciphertext.append(encrypted_char)
            else:
                # Non-alphabetic characters pass through
                ciphertext.append(char)

        return ''.join(ciphertext)

    def _decrypt_polyalphabetic(self, ciphertext, key):
        """
        Decrypt using polyalphabetic substitution cipher.

        Algorithm:
            For each character c at position i:
                if c is letter:
                    k = key[i % len(key)]
                    decrypted = (c - k) mod 26
                else:
                    decrypted = c (unchanged)

        Args:
            ciphertext (str): Encrypted message
            key (str): Decryption key (same as encryption key)

        Returns:
            str: Original plaintext
        """
        plaintext = []
        key_length = len(key)

        for i, char in enumerate(ciphertext):
            if char.isalpha():
                # Get key character
                key_char = key[i % key_length]

                # Convert to uppercase
                char_upper = char.upper()
                key_upper = key_char.upper()

                # Get numeric values
                char_pos = ord(char_upper) - ord('A')
                key_pos = ord(key_upper) - ord('A')

                # Decrypt: (ciphertext - key) mod 26
                decrypted_pos = (char_pos - key_pos) % 26
                decrypted_char = chr(decrypted_pos + ord('A'))

                # Preserve case
                if char.islower():
                    decrypted_char = decrypted_char.lower()

                plaintext.append(decrypted_char)
            else:
                plaintext.append(char)

        return ''.join(plaintext)

    # ==========================================
    # LAYER 2: DES ENCRYPTION
    # ==========================================

    def _encrypt_des(self, plaintext):
        """
        Encrypt using DES (Data Encryption Standard).

        Process:
            1. Convert text to bytes (UTF-8)
            2. Pad to 8-byte blocks (PKCS7)
            3. Encrypt with DES in ECB mode
            4. Encode as hex string for storage

        Args:
            plaintext (str): Text to encrypt (ciphertext1)

        Returns:
            str: Hex-encoded DES ciphertext (ciphertext2)
        """
        try:
            # Convert to bytes
            plaintext_bytes = plaintext.encode('utf-8')

            # Pad to DES block size (8 bytes)
            padded_data = pad(plaintext_bytes, DES.block_size)

            # Create DES cipher
            cipher = DES.new(self.des_key, DES.MODE_ECB)

            # Encrypt
            ciphertext_bytes = cipher.encrypt(padded_data)

            # Convert to hex for storage
            return ciphertext_bytes.hex()

        except Exception as e:
            raise ValueError(f"DES encryption failed: {str(e)}")

    def _decrypt_des(self, ciphertext_hex):
        """
        Decrypt DES-encrypted text.

        Process:
            1. Decode hex string to bytes
            2. Decrypt with DES
            3. Remove padding (PKCS7)
            4. Convert back to string (UTF-8)

        Args:
            ciphertext_hex (str): Hex-encoded DES ciphertext

        Returns:
            str: Decrypted text (ciphertext1)
        """
        try:
            # Convert hex to bytes
            ciphertext_bytes = bytes.fromhex(ciphertext_hex)

            # Create DES cipher
            cipher = DES.new(self.des_key, DES.MODE_ECB)

            # Decrypt
            padded_plaintext = cipher.decrypt(ciphertext_bytes)

            # Remove padding
            plaintext_bytes = unpad(padded_plaintext, DES.block_size)

            # Convert to string
            return plaintext_bytes.decode('utf-8')

        except Exception as e:
            raise ValueError(f"DES decryption failed: {str(e)}")

    # ==========================================
    # UTILITY METHODS
    # ==========================================

    def get_system_info(self):
        """
        Get detailed information about the encryption system.
        Useful for documentation and academic presentation.
        """
        return {
            'encryption_architecture': 'Double-Layer Hybrid',
            'layer_1': {
                'name': 'Polyalphabetic Cipher',
                'type': 'Classical Cryptography',
                'total_keys': 7,
                'base_keys': ['K1', 'K2', 'K3'],
                'combinations': self.key_names,
                'rotation_method': 'message_count % 7',
                'algorithm': 'Vigenère-style substitution'
            },
            'layer_2': {
                'name': 'DES',
                'type': 'Symmetric Cryptography',
                'standard': 'NIST FIPS 46-3',
                'key_size': '64 bits (8 bytes)',
                'block_size': '64 bits (8 bytes)',
                'mode': 'ECB',
                'padding': 'PKCS7'
            },
            'integrity': {
                'method': 'SHA-256',
                'purpose': 'Detect tampering',
                'output_size': '256 bits (32 bytes)'
            },
            'security_services': [
                'Confidentiality (double encryption)',
                'Integrity (hash verification)',
                'Key Management (dynamic rotation)'
            ]
        }


# ==========================================
# TESTING CODE (for development only)
# ==========================================
if __name__ == "__main__":
    print("=" * 70)
    print("DOUBLE-LAYER ENCRYPTION SYSTEM - TEST")
    print("=" * 70)

    # Initialize encryptor
    encryptor = PolyalphabeticEncryption()

    # Test message
    test_msg = "Hello Secure World"

    print(f"\n📝 Original: {test_msg}")

    # Encrypt
    result = encryptor.encrypt(test_msg, 0)
    print(f"\n🔒 Encrypted:")
    print(f"   Key: {result['key_used']}")
    print(f"   Ciphertext: {result['ciphertext'][:60]}...")
    print(f"   Hash: {result['integrity_hash'][:32]}...")

    # Decrypt
    decrypted = encryptor.decrypt(
        result['ciphertext'],
        result['key_index'],
        result['integrity_hash']
    )
    print(f"\n🔓 Decrypted: {decrypted}")

    # Verify
    if decrypted == test_msg:
        print("\n✅ SUCCESS: Encryption/Decryption working perfectly!")
    else:
        print("\n❌ FAILED: Mismatch detected!")