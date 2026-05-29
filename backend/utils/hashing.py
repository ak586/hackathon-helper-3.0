import bcrypt

def hash_password(plain_password: str) -> str:
    """Hash a plain-text password. Store ONLY the returned hash."""
    # Bcrypt truncates silently at 72 bytes if we don't truncate manually (wait, bcrypt 4.0 throws exception. So we should truncate it)
    pwd_bytes = plain_password.encode('utf-8')[:72]
    salt = bcrypt.gensalt(rounds=8)
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True if plain_password matches the stored hash."""
    try:
        pwd_bytes = plain_password.encode('utf-8')[:72]
        hash_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(pwd_bytes, hash_bytes)
    except Exception:
        return False

