import sqlite3
from src.data.universe import exchange_map

CUTOFF = "2026-11-30"

c = sqlite3.connect("data/liquidity.db")
cols = [r[1] for r in c.execute("PRAGMA table_info(daily_ohlc)")]
print("Cột daily_ohlc:", cols)
v = [x for x in cols if "val" in x.lower()][0]
d = [x for x in cols if "date" in x.lower()][0]
print("Ngày mới nhất trong DB:", c.execute(f"SELECT MAX({d}) FROM daily_ohlc").fetchone()[0])

rows = c.execute(
    f"SELECT {v} FROM daily_ohlc WHERE symbol='FPT' AND {d} <= ? "
    f"ORDER BY {d} DESC LIMIT 20", (CUTOFF,)
).fetchall()
adv = sum(r[0] or 0 for r in rows) / 20
print("ADV20 FPT (đồng):", adv)
print("DTL 50 tỷ, 20%:", 50e9 / (0.2 * adv))

have = {r[0] for r in c.execute("SELECT DISTINCT symbol FROM daily_ohlc")}
em = exchange_map()
miss = sorted(s for s in em if s not in have)
print("Có trong danh sách nhưng không có giá:", {s: em[s] for s in miss})