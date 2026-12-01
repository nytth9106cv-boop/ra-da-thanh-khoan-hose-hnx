import pandas as pd
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
from src.analytics.scoring import build_snapshot, rank_stability
from src.data import store
from src.data.universe import exchange_map, load_universe

conn = store.connect()
o, f, l = store.load_ohlc(conn), store.load_foreign(conn), store.load_limits(conn)
ex = exchange_map()

print("== Dữ liệu ==")
print("OHLC:", len(o), "dòng,", o.symbol.nunique(), "mã,",
      o.trading_date.min().date(), "->", o.trading_date.max().date(),
      ",", o.trading_date.nunique(), "phiên")
print("Khối ngoại:", len(f), "dòng | Trần/sàn:", len(l), "dòng")

snap = build_snapshot(o, f, l, exchange_of=ex)
print("\n== Số mã mỗi sàn ==")
print(snap.groupby("exchange").size())
print("\n== Mức rủi ro ==")
print(snap.groupby("exchange")["level"].value_counts().unstack(fill_value=0))

print("\n== Số cảnh báo theo loại ==")
flags = ["stale", "thin", "at_ceiling", "at_floor", "dtl_alert", "vol_low",
         "vol_high", "foreign_out", "room_anomaly", "room_full", "room_missing"]
print(snap.groupby("exchange")[flags].sum().T)

print("\n== VN30: 5 mã điểm cao nhất, 5 mã thấp nhất ==")
v = snap[snap.symbol.isin(load_universe("vn30"))].sort_values("risk_score", ascending=False)
cols = ["symbol", "risk_score", "level", "adv", "amihud", "days_to_liq"]
print(v[cols].head(5).to_string(index=False))
print(v[cols].tail(5).to_string(index=False))

print("\n== Độ ổn định thứ hạng (HOSE) ==")
print(rank_stability(o, f, l, universe=load_universe("hose"), exchange_of=ex).round(3))