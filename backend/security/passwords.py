from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
_hasher = PasswordHasher()
def hash_password(raw): return _hasher.hash(raw)

def verify_password(hashed, raw):
    try: return _hasher.verify(hashed, raw)
    except VerifyMismatchError: return False
