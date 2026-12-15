"""Arabic RTL restaurant menu generator with WhatsApp ordering.

Problem: small restaurants/cafes need a phone-friendly Arabic menu they can
share as one link/QR code, without a full ordering platform or app install.
Solution: turn a simple JSON menu into a self-contained RTL HTML page with
categories, search, and a cart that sends the order via WhatsApp.
"""
from __future__ import annotations
import html, json, urllib.parse
from dataclasses import dataclass

@dataclass
class Item:
    name: str
    price: float
    description: str = ""
    available: bool = True

def validate(menu: dict) -> None:
    if not menu.get("restaurant"):
        raise ValueError("restaurant name is required")
    cats = menu.get("categories") or []
    if not cats:
        raise ValueError("at least one category is required")
    for cat in cats:
        if not cat.get("name"):
            raise ValueError("category name is required")
        for it in cat.get("items", []):
            if not it.get("name"):
                raise ValueError("item name is required")
            if float(it.get("price", -1)) < 0:
                raise ValueError(f"invalid price for {it.get('name')}")

def cart_total(lines: list[dict]) -> float:
    return round(sum(float(l["price"]) * int(l["qty"]) for l in lines), 2)

def whatsapp_link(phone: str, lines: list[dict], currency: str = "") -> str:
    digits = "".join(c for c in phone if c.isdigit())
    if len(digits) < 8:
        raise ValueError("invalid WhatsApp phone")
    body = ["طلب جديد:"]
    for l in lines:
        body.append(f"- {l['name']} × {l['qty']} = {float(l['price'])*int(l['qty']):.2f} {currency}".strip())
    body.append(f"المجموع: {cart_total(lines):.2f} {currency}".strip())
    return f"https://wa.me/{digits}?text=" + urllib.parse.quote("\n".join(body))

def render_html(menu: dict) -> str:
    validate(menu)
    cur = html.escape(str(menu.get("currency", "")))
    sections = []
    for cat in menu["categories"]:
        cards = []
        for it in cat.get("items", []):
            if not it.get("available", True):
                continue
            name = html.escape(it["name"]); desc = html.escape(it.get("description", ""))
            price = float(it["price"])
            cards.append(
                f'<article class="card" data-name="{name}"><div><h3>{name}</h3>'
                f'<p>{desc}</p></div><div class="price">{price:.2f} {cur}</div>'
                f'<button onclick="add(this)" data-n="{name}" data-p="{price}">أضف</button></article>')
        sections.append(f'<section><h2>{html.escape(cat["name"])}</h2>' + "".join(cards) + "</section>")
    phone = html.escape(str(menu.get("whatsapp", "")))
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(menu['restaurant'])} — القائمة</title>
<style>body{{font-family:system-ui,sans-serif;background:#0f1411;color:#f2f2f2;margin:0;padding:16px;max-width:720px;margin:auto}}
h1{{color:#d4af37}} .card{{display:flex;gap:12px;align-items:center;background:#1a211c;border:1px solid #2b352e;border-radius:14px;padding:12px;margin:8px 0}}
.card h3{{margin:0}} .card p{{margin:4px 0;color:#b9c4bb}} .price{{margin-inline-start:auto;color:#7bd88a;font-weight:700;white-space:nowrap}}
button{{background:#1f9d55;color:#fff;border:0;border-radius:10px;padding:9px 14px;cursor:pointer}}
input{{width:100%;padding:12px;border-radius:12px;border:1px solid #2b352e;background:#151b17;color:#fff;box-sizing:border-box}}
#bar{{position:sticky;bottom:10px;background:#d4af37;color:#111;border-radius:14px;padding:14px;font-weight:700;text-align:center;cursor:pointer}}</style></head>
<body><h1>{html.escape(menu['restaurant'])}</h1><p>قائمة تجريبية — الأسعار للعرض فقط.</p>
<input placeholder="ابحث في القائمة…" oninput="document.querySelectorAll('.card').forEach(c=>c.style.display=c.dataset.name.includes(this.value)?'flex':'none')">
{''.join(sections)}<div id="bar" onclick="send()">إرسال الطلب عبر واتساب — <span id="t">0.00</span> {cur}</div>
<script>let cart={{}};function add(b){{let n=b.dataset.n;cart[n]=cart[n]||{{name:n,price:+b.dataset.p,qty:0}};cart[n].qty++;
document.getElementById('t').textContent=Object.values(cart).reduce((s,l)=>s+l.price*l.qty,0).toFixed(2)}}
function send(){{let lines=Object.values(cart);if(!lines.length)return alert('أضف صنفاً أولاً');
let txt='طلب جديد:\\n'+lines.map(l=>`- ${{l.name}} × ${{l.qty}}`).join('\\n');
location.href='https://wa.me/{phone}?text='+encodeURIComponent(txt)}}</script></body></html>"""

if __name__ == "__main__":
    import sys, pathlib
    data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    pathlib.Path(sys.argv[2]).write_text(render_html(data), encoding="utf-8")
    print("written", sys.argv[2])
