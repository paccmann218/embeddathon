"""Make a key pair for browser notifications, to paste into api/.env.   python -m scripts.gen_vapid"""

import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec


def _text(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


if __name__ == "__main__":
    key = ec.generate_private_key(ec.SECP256R1())
    public = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    print(f"SURAKSHA_VAPID_PUBLIC_KEY={_text(public)}")
    print(f"SURAKSHA_VAPID_PRIVATE_KEY={_text(key.private_numbers().private_value.to_bytes(32, 'big'))}")
