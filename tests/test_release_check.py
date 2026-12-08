from scripts.release_check import findings


def test_scanner_detects_credentials_without_returning_values():
    key = b"AIza" + b"A" * 35
    assert "google_api_key" in findings(key)
    assert "configured_gemini_key" in findings(b"data=" + key, key)
    assert all(key.decode() not in label for label in findings(key, key))


def test_scanner_detects_credentials_in_url_and_ignores_test_placeholders():
    example = b"https://account" + b":private-value@example.invalid/path"
    assert findings(example) == ["credentials_in_url"]
    assert findings(b'api_key="your_replacement_key"') == []
