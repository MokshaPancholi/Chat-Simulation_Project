# chat/encryption.py
"""
        self.K1 = "bdioviuw4ew19dk9205jb"
        self.K2 = "ojn@3bvyf6vd816bsk4jf"
        self.K3 = "ewbq230ni55&e7oc01lI1"
"""# Chat_Simulation_App/encryption.py
"""
Modified Polyalphabetic Encryption with Dynamic Key Rotation
Uses 3 base keys to create 7 unique key combinations
"""

class PolyalphabeticEncryption:
    """
    Custom encryption system with dynamic key rotation.
    NOT for production use - educational demonstration only.
    """

    def __init__(self):
        # Three base keys
        self.K1 = "SECUREKEY"
        self.K2 = "CLOUDBASE"
        self.K3 = "NOSQLDATA"

        # Seven key combinations (using numeric addition for combined keys)
        self.keys = [
            self.K1,                           # Index 0
            self.K2,                           # Index 1
            self.K3,                           # Index 2
            self._add_keys(self.K1, self.K2),  # Index 3: K1+K2
            self._add_keys(self.K2, self.K3),  # Index 4: K2+K3
            self._add_keys(self.K1, self.K3),  # Index 5: K1+K3
            self._add_keys(self.K1, self.K2, self.K3)  # Index 6: K1+K2+K3
        ]

        # Key names for display
        self.key_names = [
            "K1",
            "K2",
            "K3",
            "K1+K2",
            "K2+K3",
            "K1+K3",
            "K1+K2+K3"
        ]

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
        Determine which key to use based on message count.
        Uses modulo 7 for rotation.
        """
        return message_count % 7

    def get_key_name(self, key_index):
        """Get display name for key index"""
        if 0 <= key_index < 7:
            return self.key_names[key_index]
        return "Unknown"

    def encrypt(self, plaintext, message_count):
        """
        Encrypt plaintext using polyalphabetic cipher.

        Args:
            plaintext: Message to encrypt
            message_count: Current message number (for key selection)

        Returns:
            dict: {
                'ciphertext': encrypted message,
                'key_index': index of key used,
                'key_used': name of key combination
            }
        """
        # Select key based on message count
        key_index = self.get_key_index(message_count)
        key = self.keys[key_index]

        # Encrypt
        ciphertext = self._encrypt_with_key(plaintext, key)

        return {
            'ciphertext': ciphertext,
            'key_index': key_index,
            'key_used': self.key_names[key_index]
        }

    def decrypt(self, ciphertext, key_index):
        """
        Decrypt ciphertext using the specified key.

        Args:
            ciphertext: Encrypted message
            key_index: Which key was used for encryption

        Returns:
            str: Decrypted plaintext
        """
        if not (0 <= key_index < 7):
            raise ValueError(f"Invalid key_index: {key_index}")

        key = self.keys[key_index]
        return self._decrypt_with_key(ciphertext, key)

    def _encrypt_with_key(self, plaintext, key):
        """
        Internal method: Encrypt using polyalphabetic substitution.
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

    def _decrypt_with_key(self, ciphertext, key):
        """
        Internal method: Decrypt using polyalphabetic substitution.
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

    def get_key_info(self):
        """
        Get information about all available keys.
        Useful for documentation and testing.
        """
        return {
            'total_keys': 7,
            'base_keys': {
                'K1': self.K1,
                'K2': self.K2,
                'K3': self.K3
            },
            'combinations': self.key_names,
            'rotation_method': 'message_count % 7'
        }