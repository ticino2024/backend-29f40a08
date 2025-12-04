from app.core.security import (
    TokenType,
    UserRole,
    create_access_token,
    decode_token,
    get_password_hash,
    verify_password,
)


def test_password_hash_roundtrip():
    password = "StrongPass123!"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong", hashed) is False


def test_access_token_contains_role():
    token = create_access_token("user-123", UserRole.ADMIN)
    payload = decode_token(token, token_type=TokenType.ACCESS)
    assert payload.sub == "user-123"
    assert payload.role == UserRole.ADMIN
