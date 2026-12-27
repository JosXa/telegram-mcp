from telethon.crypto import aes


def test_telethon_encrypts_uploads_with_native_aes():
    assert aes.cryptg is not None
