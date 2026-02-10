# Chat_Simulation_App/encryption.py
"""
Double-Layer Hybrid Encryption System
Layer 1: Modified Polyalphabetic Cipher with Dynamic Key Rotation (7 Keys)
Layer 2: DES Symmetric Encryption
Demonstrates: Confidentiality through layered security
"""

from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
import hashlib


class PolyalphabeticEncryption:
    """
    Double-layer encryption system combining:
    1. Custom polyalphabetic cipher (educational)
    2. DES encryption (industry-standard symmetric cipher)

    Security Features:
    - 7 rotating keys for polyalphabetic cipher
    - DES encryption for additional security layer
    - SHA-256 integrity verification
    - Message count-based key rotation
    """

    def __init__(self):
        # ==========================================
        # LAYER 1: Polyalphabetic Cipher Keys
        # ==========================================
        # Three base keys
        self.K1 = "SECUREKEY"
        self.K2 = "CLOUDBASE"
        self.K3 = "NOSQLDATA"

        # Seven key combinations (using numeric addition for combined keys)
        self.keys = [
            self.K1,  # Index 0: K1
            self.K2,  # Index 1: K2
            self.K3,  # Index 2: K3
            self._add_keys(self.K1, self.K2),  # Index 3: K1+K2
            self._add_keys(self.K2, self.K3),  # Index 4: K2+K3
            self._add_keys(self.K1, self.K3),  # Index 5: K1+K3
            self._add_keys(self.K1, self.K2, self.K3)  # Index 6: K1+K2+K3
        ]

        # Key names for display
        self.key_names = [
            "K1", "K2", "K3",
            "K1+K2", "K2+K3", "K1+K3", "K1+K2+K3"
        ]

        # ==========================================
        # LAYER 2: DES Configuration
        # ==========================================
        # DES requires exactly 8-byte key
        # Using SHA-256 hash and taking first 8 bytes for deterministic key
        self.des_key = hashlib.sha256(b"SECURE_DES_KEY_2025").digest()[:8]

    def _add_keys(self, *keys):
        """
        Add multiple keys numerically (A=0, B=1, ..., Z=25).
        Each position adds values mod 26 and converts back to letters.
        """
        # Find maximum length
        max_len = max(len(k) for k in keys)
        result = []

        for i in range(max_len):
            sum_value = 0
            for key in keys:
                if i < len(key):
                    # Convert letter to number (A=0, B=1, ..., Z=25)
                    char = key[i].upper()
                    if char.isalpha():
                        sum_value += ord(char) - ord('A')

            # Mod 26 and convert back to letter
            result_char = chr((sum_value % 26) + ord('A'))
            result.append(result_char)

        return ''.join(result)

    def get_key_index(self, message_count):
        """
        Determine which polyalphabetic key to use based on message count.
        Uses modulo 7 for rotation.

        Args:
            message_count: Current message number

        Returns:
            int: Key index (0-6)
        """
        return message_count % 7

    def get_key_name(self, key_index):
        """Get display name for key index"""
        if 0 <= key_index < 7:
            return self.key_names[key_index]
        return "Unknown"

    def encrypt(self, plaintext, message_count):
        """
        DOUBLE-LAYER ENCRYPTION PROCESS

        Step 1: Polyalphabetic cipher encryption
        Step 2: DES encryption
        Step 3: Generate integrity hash

        Args:
            plaintext: Original message
            message_count: Current message number (for key selection)

        Returns:
            dict: {
                'ciphertext': final encrypted message (double-encrypted),
                'key_index': polyalphabetic key index used,
                'key_used': name of polyalphabetic key,
                'integrity_hash': SHA-256 hash for verification
            }
        """
        # ==========================================
        # LAYER 1: Polyalphabetic Cipher
        # ==========================================
        # Select key based on message count
        key_index = self.get_key_index(message_count)
        poly_key = self.keys[key_index]

        # First encryption layer
        intermediate_ciphertext = self._encrypt_polyalphabetic(plaintext, poly_key)

        # ==========================================
        # LAYER 2: DES Encryption
        # ==========================================
        # Encrypt the polyalphabetic ciphertext with DES
        final_ciphertext = self._encrypt_des(intermediate_ciphertext)

        # ==========================================
        # INTEGRITY CHECK: Generate SHA-256 Hash
        # ==========================================
        integrity_hash = hashlib.sha256(final_ciphertext.encode()).hexdigest()

        return {
            'ciphertext': final_ciphertext,
            'key_index': key_index,
            'key_used': self.key_names[key_index],
            'integrity_hash': integrity_hash
        }

    def decrypt(self, ciphertext, key_index, verify_hash=None):
        """
        DOUBLE-LAYER DECRYPTION PROCESS

        Step 1: Verify integrity hash (optional)
        Step 2: DES decryption
        Step 3: Polyalphabetic cipher decryption

        Args:
            ciphertext: Double-encrypted message
            key_index: Which polyalphabetic key was used
            verify_hash: Optional SHA-256 hash for integrity check

        Returns:
            str: Original plaintext message

        Raises:
            ValueError: If integrity check fails or invalid key_index
        """
        # ==========================================
        # INTEGRITY VERIFICATION (Optional)
        # ==========================================
        if verify_hash:
            current_hash = hashlib.sha256(ciphertext.encode()).hexdigest()
            if current_hash != verify_hash:
                raise ValueError("INTEGRITY CHECK FAILED: Message may be tampered!")

        # Validate key index
        if not (0 <= key_index < 7):
            raise ValueError(f"Invalid key_index: {key_index}")

        # ==========================================
        # LAYER 2 DECRYPTION: DES
        # ==========================================
        intermediate_ciphertext = self._decrypt_des(ciphertext)

        # ==========================================
        # LAYER 1 DECRYPTION: Polyalphabetic Cipher
        # ==========================================
        poly_key = self.keys[key_index]
        plaintext = self._decrypt_polyalphabetic(intermediate_ciphertext, poly_key)

        return plaintext

    # ==========================================
    # LAYER 1: Polyalphabetic Cipher Methods
    # ==========================================

    def _encrypt_polyalphabetic(self, plaintext, key):
        """
        Internal method: Encrypt using polyalphabetic substitution cipher.
        Classical cryptography technique (Vigenère-style).
        """
        ciphertext = []
        key_length = len(key)

        for i, char in enumerate(plaintext):
            if char.isalpha():
                # Get key character for this position
                key_char = key[i % key_length]

                # Convert to uppercase
                char_upper = char.upper()
                key_upper = key_char.upper()

                # Get positions (A=0, B=1, ..., Z=25)
                char_pos = ord(char_upper) - ord('A')
                key_pos = ord(key_upper) - ord('A')

                # Encrypt: (char + key) mod 26
                encrypted_pos = (char_pos + key_pos) % 26

                # Convert back to character
                encrypted_char = chr(encrypted_pos + ord('A'))

                # Preserve original case
                if char.islower():
                    encrypted_char = encrypted_char.lower()

                ciphertext.append(encrypted_char)
            else:
                # Non-alphabetic characters pass through unchanged
                ciphertext.append(char)

        return ''.join(ciphertext)

    def _decrypt_polyalphabetic(self, ciphertext, key):
        """
        Internal method: Decrypt using polyalphabetic substitution cipher.
        """
        plaintext = []
        key_length = len(key)

        for i, char in enumerate(ciphertext):
            if char.isalpha():
                # Get key character for this position
                key_char = key[i % key_length]

                # Convert to uppercase
                char_upper = char.upper()
                key_upper = key_char.upper()

                # Get positions
                char_pos = ord(char_upper) - ord('A')
                key_pos = ord(key_upper) - ord('A')

                # Decrypt: (char - key) mod 26
                decrypted_pos = (char_pos - key_pos) % 26

                # Convert back to character
                decrypted_char = chr(decrypted_pos + ord('A'))

                # Preserve original case
                if char.islower():
                    decrypted_char = decrypted_char.lower()

                plaintext.append(decrypted_char)
            else:
                # Non-alphabetic characters pass through unchanged
                plaintext.append(char)

        return ''.join(plaintext)

    # ==========================================
    # LAYER 2: DES Encryption Methods
    # ==========================================

    def _encrypt_des(self, plaintext):
        """
        Encrypt text using DES (Data Encryption Standard).

        Process:
        1. Convert text to bytes
        2. Pad to 8-byte blocks (DES requirement)
        3. Encrypt with DES in ECB mode
        4. Encode as hex string for storage

        Args:
            plaintext: Text to encrypt

        Returns:
            str: Hex-encoded DES ciphertext
        """
        try:
            # Convert text to bytes
            plaintext_bytes = plaintext.encode('utf-8')

            # Pad to multiple of 8 bytes (DES block size)
            padded_data = pad(plaintext_bytes, DES.block_size)

            # Create DES cipher object
            cipher = DES.new(self.des_key, DES.MODE_ECB)

            # Encrypt
            ciphertext_bytes = cipher.encrypt(padded_data)

            # Convert to hex string for easy storage
            ciphertext_hex = ciphertext_bytes.hex()

            return ciphertext_hex

        except Exception as e:
            raise ValueError(f"DES encryption failed: {str(e)}")

    def _decrypt_des(self, ciphertext_hex):
        """
        Decrypt DES-encrypted text.

        Process:
        1. Decode hex string to bytes
        2. Decrypt with DES
        3. Unpad data
        4. Convert back to text

        Args:
            ciphertext_hex: Hex-encoded DES ciphertext

        Returns:
            str: Decrypted plaintext
        """
        try:
            # Convert hex string back to bytes
            ciphertext_bytes = bytes.fromhex(ciphertext_hex)

            # Create DES cipher object
            cipher = DES.new(self.des_key, DES.MODE_ECB)

            # Decrypt
            padded_plaintext = cipher.decrypt(ciphertext_bytes)

            # Remove padding
            plaintext_bytes = unpad(padded_plaintext, DES.block_size)

            # Convert back to string
            plaintext = plaintext_bytes.decode('utf-8')

            return plaintext

        except Exception as e:
            raise ValueError(f"DES decryption failed: {str(e)}")

    # ==========================================
    # Utility Methods
    # ==========================================

    def get_key_info(self):
        """
        Get information about the encryption system.
        Useful for documentation, testing, and academic presentation.
        """
        return {
            'encryption_layers': 2,
            'layer_1': {
                'type': 'Polyalphabetic Cipher',
                'total_keys': 7,
                'base_keys': {
                    'K1': self.K1,
                    'K2': self.K2,
                    'K3': self.K3
                },
                'key_combinations': self.key_names,
                'rotation_method': 'message_count % 7'
            },
            'layer_2': {
                'type': 'DES (Data Encryption Standard)',
                'key_size': '64 bits (8 bytes)',
                'block_size': '64 bits (8 bytes)',
                'mode': 'ECB (Electronic Codebook)',
                'padding': 'PKCS7'
            },
            'integrity': {
                'method': 'SHA-256 Hash',
                'purpose': 'Detect message tampering'
            },
            'security_features': [
                'Dynamic key rotation',
                'Two-layer encryption',
                'Integrity verification',
                'Confidentiality through DES'
            ]
        }

    def demonstrate_encryption_flow(self, sample_text="Hello World", message_num=0):
        """
        Demonstrate the complete encryption/decryption flow.
        Useful for academic presentation and debugging.

        Args:
            sample_text: Text to encrypt
            message_num: Message number for key selection

        Returns:
            dict: Step-by-step encryption process details
        """
        # Get key info
        key_index = self.get_key_index(message_num)
        poly_key = self.keys[key_index]

        # Step 1: Polyalphabetic encryption
        layer1_output = self._encrypt_polyalphabetic(sample_text, poly_key)

        # Step 2: DES encryption
        layer2_output = self._encrypt_des(layer1_output)

        # Step 3: Hash
        final_hash = hashlib.sha256(layer2_output.encode()).hexdigest()

        # Complete encryption
        encrypted_result = self.encrypt(sample_text, message_num)

        # Decrypt to verify
        decrypted = self.decrypt(
            encrypted_result['ciphertext'],
            encrypted_result['key_index']
        )

        return {
            'original_plaintext': sample_text,
            'message_number': message_num,
            'encryption_steps': {
                'step_1_polyalphabetic': {
                    'key_used': self.key_names[key_index],
                    'key_value': poly_key,
                    'output': layer1_output
                },
                'step_2_des': {
                    'input': layer1_output,
                    'output_hex': layer2_output[:50] + '...' if len(layer2_output) > 50 else layer2_output
                },
                'step_3_integrity': {
                    'hash_algorithm': 'SHA-256',
                    'hash_value': final_hash
                }
            },
            'final_ciphertext': encrypted_result['ciphertext'][:50] + '...',
            'decrypted_plaintext': decrypted,
            'verification': 'SUCCESS' if decrypted == sample_text else 'FAILED'
        }


# ==========================================
# Testing Code (Remove in production)
# ==========================================
if __name__ == "__main__":
    print("=" * 70)
    print("DOUBLE-LAYER ENCRYPTION SYSTEM TEST")
    print("=" * 70)

    # Initialize encryptor
    encryptor = PolyalphabeticEncryption()

    # Test message
    test_message = "Confidential Data Transmission"

    print(f"\n📝 Original Message: {test_message}")
    print("\n" + "-" * 70)

    # Encrypt
    encrypted_data = encryptor.encrypt(test_message, 0)
    print(f"\n🔒 ENCRYPTION RESULTS:")
    print(f"   Key Used: {encrypted_data['key_used']}")
    print(f"   Final Ciphertext: {encrypted_data['ciphertext'][:60]}...")
    print(f"   Integrity Hash: {encrypted_data['integrity_hash'][:32]}...")

    # Decrypt
    print("\n" + "-" * 70)
    decrypted = encryptor.decrypt(
        encrypted_data['ciphertext'],
        encrypted_data['key_index'],
        encrypted_data['integrity_hash']
    )
    print(f"\n🔓 DECRYPTION RESULT: {decrypted}")

    # Verify
    print("\n" + "-" * 70)
    print(f"\n✅ Verification: {'SUCCESS' if decrypted == test_message else 'FAILED'}")

    # Show system info
    print("\n" + "=" * 70)
    print("SYSTEM INFORMATION:")
    print("=" * 70)
    info = encryptor.get_key_info()
    print(f"Encryption Layers: {info['encryption_layers']}")
    print(f"Layer 1: {info['layer_1']['type']} ({info['layer_1']['total_keys']} keys)")
    print(f"Layer 2: {info['layer_2']['type']}")
    print(f"Integrity: {info['integrity']['method']}")

    print("\n" + "=" * 70)