from src.infrastructure.security.password_hasher import hash_password

raw_password = input("Password to hash: ")
if not raw_password:
    raise SystemExit("Password is required")
print(f"Hashed password: {hash_password(raw_password)}")
