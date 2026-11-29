import sqlite3

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from security_toolkit import __version__


def test_package_import():
    assert __version__ == "0.1.0"


def test_sqlite_available():
    with sqlite3.connect(":memory:") as connection:
        result = connection.execute("SELECT 1").fetchone()
        assert result == (1,)


def test_encryption_roundtrip():
    key = AESGCM.generate_key(bit_length=256)
    aes = AESGCM(key)

    # Fixed nonce for this isolated test with a fresh key only.
    nonce = b"\x00" * 12
    plaintext = b"test data"

    ciphertext = aes.encrypt(nonce, plaintext, None)
    decrypted = aes.decrypt(nonce, ciphertext, None)

    assert decrypted == plaintext
    assert ciphertext != plaintext
