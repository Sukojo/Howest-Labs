from src import sql_injector

def test_parse_url_with_parameters():
    url = "http://example.com/page.php?id=1&user=admin"
    base_url, params = sql_injector.parse_url(url)
    assert base_url == "http://example.com/page.php"
    assert params == ["id=1", "user=admin"]
    
def test_parse_url_without_parameters():
    url = "http://example.com/home"
    base_url, params = sql_injector.parse_url(url)
    assert base_url == "http://example.com/home"
    assert params == []
