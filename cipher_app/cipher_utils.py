"""
Encryption and Decryption utilities for ATBASH, Caesar, and Vigenere ciphers.
"""

import string
import random


class AtbashCipher:
    """ATBASH cipher implementation."""
    
    @staticmethod
    def encrypt(text):
        """Encrypt text using ATBASH cipher."""
        result = ""
        for char in text:
            if char.isalpha():
                if char.isupper():
                    result += chr(90 - (ord(char) - 65))
                else:
                    result += chr(122 - (ord(char) - 97))
            else:
                result += char
        return result
    
    @staticmethod
    def decrypt(text):
        """Decrypt text using ATBASH cipher (same as encrypt)."""
        return AtbashCipher.encrypt(text)


class CaesarCipher:
    """Caesar cipher implementation."""
    
    @staticmethod
    def encrypt(text, shift):
        """Encrypt text using Caesar cipher."""
        result = ""
        for char in text:
            if char.isalpha():
                if char.isupper():
                    result += chr((ord(char) + shift - 65) % 26 + 65)
                else:
                    result += chr((ord(char) + shift - 97) % 26 + 97)
            else:
                result += char
        return result
    
    @staticmethod
    def decrypt(text, shift):
        """Decrypt text using Caesar cipher."""
        return CaesarCipher.encrypt(text, -shift)


class VigenereCipher:
    """Vigenere cipher implementation."""
    
    @staticmethod
    def encrypt(text, key):
        """Encrypt text using Vigenere cipher."""
        result = ""
        key = key.upper()
        key_index = 0
        
        for char in text:
            if char.isalpha():
                if char.isupper():
                    shift = ord(key[key_index % len(key)]) - 65
                    result += chr((ord(char) + shift - 65) % 26 + 65)
                else:
                    shift = ord(key[key_index % len(key)]) - 65
                    result += chr((ord(char) + shift - 97) % 26 + 97)
                key_index += 1
            else:
                result += char
        return result
    
    @staticmethod
    def decrypt(text, key):
        """Decrypt text using Vigenere cipher."""
        result = ""
        key = key.upper()
        key_index = 0
        
        for char in text:
            if char.isalpha():
                if char.isupper():
                    shift = ord(key[key_index % len(key)]) - 65
                    result += chr((ord(char) - shift - 65) % 26 + 65)
                else:
                    shift = ord(key[key_index % len(key)]) - 65
                    result += chr((ord(char) - shift - 97) % 26 + 97)
                key_index += 1
            else:
                result += char
        return result


def generate_random_key(length=10):
    """Generate a random key for Vigenere cipher."""
    return ''.join(random.choices(string.ascii_letters, k=length))


def generate_random_shift():
    """Generate a random shift for Caesar cipher."""
    return random.randint(1, 25)

