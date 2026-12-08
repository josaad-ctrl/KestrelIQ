import pytest

from app.config import get_settings


def test_default_settings(monkeypatch):
    monkeypatch.delenv("HOST", raising=False)
    monkeypatch.delenv("PORT", raising=False)
    settings = get_settings()
    assert (settings.host, settings.port) == ("127.0.0.1", 8000)


def test_custom_settings(monkeypatch):
    monkeypatch.setenv("HOST", "0.0.0.0")
    monkeypatch.setenv("PORT", "8123")
    assert get_settings().port == 8123
    assert get_settings().host == "0.0.0.0"


@pytest.mark.parametrize("port", ["invalid", "0", "65536", ""])
def test_invalid_port(monkeypatch, port):
    monkeypatch.setenv("PORT", port)
    with pytest.raises(ValueError, match="PORT"):
        get_settings()


def test_blank_host(monkeypatch):
    monkeypatch.setenv("HOST", " ")
    with pytest.raises(ValueError, match="HOST"):
        get_settings()


def test_embedding_settings(monkeypatch):
    from app.config import BASE_DIR

    monkeypatch.setenv("POLICY_DIR", "policy")
    monkeypatch.setenv("EMBEDDING_THREADS", "3")
    monkeypatch.setenv("EMBEDDING_MODEL", "local/model")
    monkeypatch.setenv("EMBEDDING_DEVICE", "cpu")
    settings = get_settings()
    assert settings.policy_dir == BASE_DIR / "policy"
    assert settings.embedding_threads == 3
    assert settings.embedding_model == "local/model"


def test_retrieval_settings(monkeypatch):
    monkeypatch.delenv("TOP_K", raising=False)
    assert get_settings().top_k == 9
    monkeypatch.setenv("TOP_K", "3")
    assert get_settings().top_k == 3


@pytest.mark.parametrize("name,value", [
    ("EMBEDDING_THREADS", "0"), ("EMBEDDING_THREADS", "33"),
    ("EMBEDDING_THREADS", "bad"), ("EMBEDDING_MODEL", " "),
    ("EMBEDDING_DEVICE", "cuda"),
    ("POLICY_DIR", " "),
    ("TOP_K", "0"), ("TOP_K", "49"), ("TOP_K", "invalid"),
    ("EMBEDDING_REVISION", "main"), ("EMBEDDING_REVISION", ""),
])
def test_invalid_embedding_settings(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError, match=name):
        get_settings()
