"""Authenticated encryption helpers."""

import json
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def associated_data(subject_id: str, key_id: str) -> bytes:
    return json.dumps(
        ["eraseproof-v1", subject_id, key_id],
        separators=(",", ":"),
    ).encode("utf-8")


def encrypt(
    key: bytes,
    payload: bytes,
    subject_id: str,
    key_id: str,
) -> tuple[bytes, bytes]:
    nonce = os.urandom(12)

    ciphertext = AESGCM(key).encrypt(
        nonce,
        payload,
        associated_data(subject_id, key_id),
    )

    return nonce, ciphertext


def decrypt(
    key: bytes,
    nonce: bytes,
    ciphertext: bytes,
    subject_id: str,
    key_id: str,
) -> bytes:
    return AESGCM(key).decrypt(
        nonce,
        ciphertext,
        associated_data(subject_id, key_id),
    )
