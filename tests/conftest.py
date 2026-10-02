import pytest

@pytest.fixture(autouse=True)
def synthetic_key(tmp_path, monkeypatch):
    path = tmp_path / 'hmac-key'
    path.write_bytes(b'only-synthetic-test-key-material!'*2)
    monkeypatch.setenv('IXTLI_HMAC_KEY_FILE', str(path))
