import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from server_health_tray import create_icon


def test_create_icon_ok_is_green():
    img = create_icon("C", True)
    assert img.size == (64, 64)
    assert img.mode == "RGBA"
    # Check near top of circle (y=10), above any letter — pure background color
    r, g, b, a = img.getpixel((32, 10))
    assert g > r and g > b


def test_create_icon_error_is_red():
    img = create_icon("I", False)
    r, g, b, a = img.getpixel((32, 10))
    assert r > g and r > b


def test_create_icon_unknown_is_gray():
    img = create_icon("U", None)
    r, g, b, a = img.getpixel((32, 10))
    assert abs(r - g) < 20 and abs(g - b) < 20


def test_create_icon_letter_appears_in_image():
    img_c = create_icon("C", True)
    img_i = create_icon("I", True)
    # Different letters → different pixels somewhere in the image
    assert list(img_c.get_flattened_data()) != list(img_i.get_flattened_data())


from unittest.mock import patch, MagicMock
from server_health_tray import check_health


def test_check_health_returns_true_on_200():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    with patch("server_health_tray.requests.get", return_value=mock_resp):
        ok, msg = check_health("http://example.com/health")
    assert ok is True
    assert "200" in msg


def test_check_health_returns_false_on_500():
    mock_resp = MagicMock()
    mock_resp.status_code = 500
    with patch("server_health_tray.requests.get", return_value=mock_resp):
        ok, msg = check_health("http://example.com/health")
    assert ok is False
    assert "500" in msg


def test_check_health_returns_false_on_network_error():
    import requests as req
    with patch("server_health_tray.requests.get", side_effect=req.ConnectionError()):
        ok, msg = check_health("http://example.com/health")
    assert ok is False
    assert "ConnectionError" in msg
