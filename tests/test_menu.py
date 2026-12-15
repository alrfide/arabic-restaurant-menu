import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src"))
from menu import render_html, cart_total, whatsapp_link, validate

MENU = {"restaurant": "مطعم تجريبي", "currency": "ر.س", "whatsapp": "967700000000",
        "categories": [{"name": "رئيسي", "items": [
            {"name": "مندي دجاج", "price": 25, "description": "أرز مدخن"},
            {"name": "صنف منتهي", "price": 10, "available": False}]}]}

class T(unittest.TestCase):
    def test_rtl_and_item(self):
        h = render_html(MENU); assert 'dir="rtl"' in h and "مندي دجاج" in h
    def test_unavailable_hidden(self):
        assert "صنف منتهي" not in render_html(MENU)
    def test_total(self):
        assert cart_total([{"price": 25, "qty": 2}, {"price": 5.5, "qty": 1}]) == 55.5
    def test_whatsapp(self):
        u = whatsapp_link("+967 700-000-000", [{"name": "مندي", "price": 25, "qty": 1}], "ر.س")
        assert u.startswith("https://wa.me/967700000000?text=")
    def test_validation(self):
        for bad in [{}, {"restaurant": "x"}, {"restaurant": "x", "categories": [{"name": "c", "items": [{"name": "i", "price": -1}]}]}]:
            try: validate(bad); assert False
            except ValueError: pass
    def test_escaping(self):
        m = dict(MENU, restaurant="<script>x</script>")
        assert "<script>x" not in render_html(m).split("<script>let")[0]

if __name__ == "__main__":
    unittest.main()
