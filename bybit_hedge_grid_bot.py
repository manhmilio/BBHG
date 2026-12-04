#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bybit Scalping Bot - 7 CHIEN LUOC M5 CHAY SONG SONG (Testnet/Demo)
====================================================

Tom tat kien truc hien tai (thay hoan toan he thong 7 tang H1+M5/FOMO/M1-
pattern truoc do, theo yeu cau nguoi dung) - 7 CHIEN LUOC SCALPING M5 DOC
LAP, MOI chien luoc duoc nhan ban thanh SLOTS_PER_STRATEGY (mac dinh 3) LUONG
doc lap chay trong 1 thread rieng, CHAY SONG SONG - MOI luong duoc phep mo
TOI DA 1 lenh CUNG LUC, tren 1 coin KHAC voi tat ca luong con lai (theo yeu
cau nguoi dung "3 lenh cung 1 chien luoc chay o 3 coin khac nhau") => toi da
7 x SLOTS_PER_STRATEGY = 21 lenh mo dong thoi (mac dinh). Nguon: bo cong cu
backtest 7 phuong phap do nguoi dung cung cap (xem cac ham
evaluate_m1_triplema/.../evaluate_m7_kr_oot, port tu strategies.py):

- San: Bybit USDT Perpetual, HEDGE MODE (phai tu bat thu cong tren tai khoan
  truoc khi chay bot - xem README.md).
- Don bay: x10 (LEVERAGE) - chi anh huong margin/thanh ly, KHONG doi P&L.
- Chon coin: quet TOAN BO symbol TANG GIA 24h (khong gioi han so luong), loc
  thanh khoan toi thieu, uu tien bien dong CANG MANH cang quet truoc - xem
  get_top_movers().
- 7 CHIEN LUOC (deu chay tren khung M5, deu tra ve entry/sl/tp roi quy doi
  thanh 1 lenh SL/TP THAT tren san qua run_cycle()/_monitor_cycle() - xem
  chi tiet tung ham evaluate_mN_*):
    1. VN_TripleMA   - MA5/MA8/MA13 cross + loc theo MA13, SL=swing 5 nen, RR=2.0
    2. EN_EMA_ATR    - EMA9/21 cross, SL=1.5xATR14, RR=2.0
    3. ES_BollingerRegime - Bollinger(20,2)+EMA50, tu nhan dien range/trend:
       range -> reversal tai bien BB (TP=mid); trend -> pullback ve mid, RR=1.5
    4. RU_MeanReversionATR - vuot bien Bollinger, TP=0.35xATR (nho), SL=cuc
       tri 10 nen gan nhat (R thuong <1, mean-reversion "an chac")
    5. ZH_LevelMomentum - breakout moc tron (round_step rieng theo coin) kem
       volume>=1.5x TB20 + than nen>=60% range, SL/TP theo ATR, RR=1.5
    6. JP_EMAPullback3Step - state machine 3 buoc (cham EMA20 -> nen bounce ->
       vuot lai EMA8) trong xu huong EMA8/20, SL=EMA20, RR=1.8 - TAI TAO
       KHONG TRANG THAI (quet lui vai nen moi lan, khong dung instance-state
       nhu ban goc, vi bot quet lai tu dau moi vong qua API)
    7. KR_OutOfTrendEMA - EMA25/50/100 dang gian rong (Out-Of-Trend) + pullback
       ve EMA25, SL=EMA50, RR=2.0, can nhieu du lieu nhat (warmup~110 nen)
- SL/TP: KHONG hedge/martingale - moi tang moi vong CHI 1 lenh DUY NHAT, dong
  HET 100% tai SL hoac TP (KHONG chia 2 muc/bac thang nhu phien ban truoc -
  tai su dung he thong run_cycle()/_monitor_cycle() voi close_frac=1.0, tuc
  "muc 1" = "muc duy nhat" = TP goc cua tung chien luoc, khop voi dung logic
  backtest.py nguoi dung cung cap de ket qua song/backtest nhat quan).
  Khoi luong lenh = MAX_RISK_USD ($2 CO DINH cho CA 7 chien luoc, theo yeu
  cau nguoi dung) / |Entry-SL| - TU DONG DIEU CHINH theo tung chien luoc/coin
  (RU co the co qty lon do risk% nho, ZH/KR co the qty nho do SL rong hon).
  TAT CA lenh SL/TP la LENH LIMIT THAT dat SAN tren san (reduceOnly) NGAY
  sau khi Entry. KHONG GIOI HAN THOI GIAN giu lenh (khong TIME_EXIT) - giu
  lenh toi khi cham SL hoac TP, du mat bao lau.
- KIEN TRUC 21 LUONG CHAY SONG SONG (7 chien luoc x 3 luong/chien luoc, xem
  main()/_tier_worker()/_TIER_STRATEGIES): moi luong 1 thread rieng, file
  trang thai RIENG (cycle_state_tierN_k.json) de resume doc lap sau restart.
  CAC LUONG KHONG duoc trung symbol - kho ap dung CHUNG cho toan bo 21 luong
  (khong chi rieng 3 luong cung 1 chien luoc): 1 symbol chi do 1 luong quan
  ly tai 1 thoi diem (xem tracked_symbols trong main()), nen 3 luong cung 1
  chien luoc TU NHIEN se roi vao 3 coin khac nhau (luong sau quet se loai
  coin luong truoc da chiem khoi danh sach candidates).
- KHONG GIOI HAN so lenh/ngay (da bo MAX_TRADES_PER_DAY theo yeu cau nguoi
  dung - bot do lien tuc, khong dung lai du da mo bao nhieu lenh trong ngay).
  Van giu MAX_CONSECUTIVE_LOSSES (dung TRONG NGAY sau N lenh thua LIEN TIEP,
  CHUNG ca 7 tang) va circuit breaker lo rong ngay (DAILY_LOSS_LIMIT_PCT) -
  ap dung qua DailyRiskGuard (co khoa threading.Lock, dung chung an toan
  giua 7 thread). KHONG loc theo phien London/NY - crypto giao dich 24/7.
  KHONG loc tin tuc lon (NFP/CPI/lai suat) - can nguon lich tin tuc rieng
  CHUA tich hop (deferred).
- Don sach vi the "mo coi" (Exchange.cleanup_orphaned_positions()): CHI dong
  vi the KHONG thuoc symbol nao dang duoc 1 trong cac tang theo doi hop le -
  TUYET DOI khong dung lenh huy/dong toan san (settleCoin-wide), vi se huy
  nham SL/TP that cua tang khac dang co lenh mo hop le tren symbol khac.
- Sau khi 1 tang dong lenh (thang/thua) -> CHINH tang do tu quet lai va mo
  vong moi ngay lap tuc, cac tang con lai KHONG bi anh huong (van doc lap).
- Circuit breaker ngay: neu lo rong trong ngay (UTC) > 15% so du dau ngay,
  TAT CA cac tang dung MO VONG MOI (khong dong lenh dang mo).
- Thong bao Telegram: gui NGAY sau MOI vong lenh dong (17/08/2026, theo yeu
  cau nguoi dung "THÔNG BÁO TELEGRAM MỖI LỆNH" - truoc day gom theo lo).
  Ngoai ra: bot MO/DONG (run_forever.ps1) + bao cao tong hop 1 tuan/1 thang
  (_periodic_report_worker()).

QUAN TRONG - GIA DINH CAN BAN DOC XAC NHAN LAI TRUOC KHI CHAY:
  1. 7 chien luoc nay CHUA qua backtest thong ke day du tren du lieu Bybit
     that (nguoi dung cung cap bo backtest rieng - khuyen nghi chay
     backtest.py/main.py cua bo do tren du lieu M5 that TRUOC hoac SONG SONG
     voi viec chay live/demo nay de doi chieu). SL co dinh $2/lenh la gia tri
     nguoi dung chi dinh, KHONG phai da toi uu hoa.
  2. He thong 7 tang truoc do (H1+M5/FOMO/M1-pattern) DA BI GO BO HOAN TOAN
     theo yeu cau nguoi dung, thay bang 7 chien luoc nay.
  3. Nen ngoi theo doi vai gio dau tren Demo Trading, doi chieu grid_bot_log.csv
     voi man hinh Bybit, truoc khi de chay khong giam sat lau.

Khong dan API key/secret truc tiep vao file nay - dung .env / bien moi truong
(xem .env.example va README.md).
"""

import os
import csv
import glob
import json
import time
import math
import logging
import threading
from decimal import Decimal, ROUND_DOWN
from dataclasses import dataclass
import calendar
from datetime import datetime, timezone
from typing import Optional, List, Dict, Tuple

import requests.adapters
from pybit.unified_trading import HTTP
from pybit import _helpers as _pybit_helpers

_ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
try:
    # Tu doc file .env cung thu muc voi script nay (khong phu thuoc cwd).
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=_ENV_PATH)
except ImportError:
    pass


# ================= CONFIG (doc tu bien moi truong) =================

API_KEY = os.environ.get("BYBIT_API_KEY", "")
API_SECRET = os.environ.get("BYBIT_API_SECRET", "")
TESTNET = os.environ.get("BYBIT_TESTNET", "true").lower() != "false"
BYBIT_MODE = os.environ.get("BYBIT_MODE", "testnet").strip().lower()
# ^ "testnet" (mac dinh) = Bybit Testnet, du lieu/gia gia lap.
#   "demo"             = Bybit Demo Trading, du lieu thi truong THAT nhung
#                         lenh la ao (api-demo.bybit.com) - can API key rieng
#                         tao tren tai khoan Demo Trading, khong dung chung
#                         key voi Testnet hay Mainnet.

LEVERAGE = int(os.environ.get("LEVERAGE", "10"))
# 18/08/2026 (THEM theo yeu cau nguoi dung "một số coin sẽ chỉ có x10 nên
# cẩn thận khi tính toán"): dem AN TOAN toi thieu (% so du kha dung) PHAI
# con lai SAU KHI mo 1 vi the moi - xem kiem tra trong run_cycle() (dung
# effective_leverage THAT cho tung coin, KHONG gia dinh LEVERAGE co dinh vi
# co coin gioi han thap hon - xem ensure_hedge_mode_and_leverage()).
MIN_FREE_MARGIN_BUFFER_PCT = float(os.environ.get("MIN_FREE_MARGIN_BUFFER_PCT", "0.15"))
# 18/08/2026 (THEM sau su co REUSDT - xem orderbook_liquidity_within_bound()):
# so lenh (orderbook) trong khoang gia chap nhan phai co >= ty le nay x qty
# du dinh moi cho vao lenh - vd 0.9 = so lenh phai co >=90% khoi luong can,
# neu khong HUY vong nay (tranh khop 1 phan tren coin thanh khoan mong roi
# lien tuc vao lai gay lo phi lap lai).
MIN_LIQUIDITY_FILL_RATIO = float(os.environ.get("MIN_LIQUIDITY_FILL_RATIO", "1.3"))
MIN_24H_TURNOVER_USDT = float(os.environ.get("MIN_24H_TURNOVER_USDT", "5000000"))
# San bien dong 24h TOI THIEU (vd 0.10 = 10%) de coin duoc coi la ung vien -
# loai coin dang "yen tinh" (vd BTC luc thi truong it bien dong) du EMA_
# Distance_Ratio (chuan hoa theo ATR RIENG cua coin do) co the "trong to" mot
# cach gia tao khi ATR coin dang rat nho (xem giai thich thuc te da phat
# hien: BTCUSDT 24h chi +0.79%, 5 phut gan nhat chi bien dong 0.0125% gia,
# nhung van dat diem 100 vi ATR luc do cuc nho).
MIN_24H_PCNT_MOVE = float(os.environ.get("MIN_24H_PCNT_MOVE", "0.10"))
POLL_INTERVAL_SEC = float(os.environ.get("POLL_INTERVAL_SEC", "5"))
POSITION_SANITY_CHECK_SEC = float(os.environ.get("POSITION_SANITY_CHECK_SEC", "60"))
# ^ Dinh ky (moi X giay) xac nhan VI THE THAT tren san van con khop voi
#   remaining_qty dang theo doi trong _monitor_cycle() - phat hien truong
#   hop vi the "bien mat" KHONG qua viec SL/TP Filled binh thuong (vd bi
#   thanh ly margin, bi dong tay ngoai bot, loi he thong san) - neu khong co
#   kiem tra nay, thread se TREO VINH VIEN cho 1 su kien se khong bao gio
#   xay ra (da phat hien thuc te: tier3_1 treo ~19 tieng vi CYSUSDT bi mat
#   vi the nhung lenh SL cu con "Untriggered" mai mai tren san).
DAILY_LOSS_LIMIT_PCT = float(os.environ.get("DAILY_LOSS_LIMIT_PCT", "0.15"))
LOG_FILE = os.environ.get("LOG_FILE", "grid_bot_log.csv")
COOLDOWN_MIN = float(os.environ.get("COOLDOWN_MIN", "30"))

DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "")
TELEGRAM_BATCH_SIZE = int(os.environ.get("TELEGRAM_BATCH_SIZE", "20"))
# ^ [KHONG CON DUNG 17/08/2026 - xem _handle_cycle_result()] truoc day gom
#   du TELEGRAM_BATCH_SIZE vong lenh moi gui 1 tin nhan tong hop; nguoi dung
#   yeu cau gui NGAY tung lenh nen bien nay khong con tac dung. Giu lai
#   trong .env/code de tranh loi neu con noi nao doc toi.
TRADE_EVENTS_FILE = os.environ.get("TRADE_EVENTS_FILE", "trade_events.jsonl")
# ^ Log rieng, sach (1 dong JSON/lenh dong), CHI de _periodic_report_worker()
#   tong hop bao cao Telegram 1 tuan/1 thang doc lai - KHONG dung LOG_FILE
#   (grid_bot_log.csv) vi file do co header/cot khong dong nhat qua thoi
#   gian (nhieu loai su kien voi so cot khac nhau ghi chung 1 file).
PERIODIC_REPORT_STATE_FILE = os.environ.get("PERIODIC_REPORT_STATE_FILE", "periodic_report_state.json")
PERIODIC_REPORT_CHECK_SEC = 1800.0  # 30 phut - kiem tra dinh ky xem da toi han gui bao cao chua

LIMIT_SLIPPAGE_BUFFER_PCT = float(os.environ.get("LIMIT_SLIPPAGE_BUFFER_PCT", "0.001"))
# ^ Tat ca lenh trong bot deu la Limit (khong dung Market). Buffer nay (~0.1%)
#   duoc cong/tru vao gia de lenh Limit tro thanh "marketable" (khop ngay nhu
#   Market) khi mo tang 1 / dong vi the, va tang xac suat khop cho lenh Limit
#   dat sau khi trigger kich hoat o cac tang 2..4.

STATS_FILE = os.environ.get("STATS_FILE", "trade_stats.json")
# ^ TradeHistory ghi lai ty le thang (pnl > 0) theo "gio vao lenh" (UTC, chia
#   khoi 4 gio) va "muc bien dong 24h" cua coin luc chon, luu ra STATS_FILE
#   (ton tai qua cac lan restart) - CHI de thong ke/theo doi, KHONG dung de
#   loc/tranh vao lenh (da bo bo loc lich su theo yeu cau nguoi dung).

# File luu trang thai cycle DANG MO (entry + hedge da khop, huong, ATR...) -
# ghi lai sau moi lan khop lenh, xoa khi cycle dong. Dung de KHOI PHUC (khong
# dong nham) neu bot bi crash/kill giua chung mot cycle - xem resume_cycle_
# after_restart() va muc "chay 24/7" trong docstring dau file.
CYCLE_STATE_FILE = os.environ.get("CYCLE_STATE_FILE", "cycle_state.json")

# --- Chi bao dung chung cho 7 chien luoc M5 (port tu indicators.py nguoi
# dung cung cap: sma/ema/bollinger_bands/atr) ---
EMA_FAST = 9
EMA_SLOW = 21
ATR_PERIOD = 14
ADX_PERIOD = 14  # khong tang nao trong 7 tang moi dung ADX truc tiep - giu lai nhu chi bao chung (_adx_di_series)
MACD_FAST, MACD_SLOW, MACD_SIGNAL = 12, 26, 9  # tuong tu - giu lam chi bao chung (_macd_series)
STOCH_K_PERIOD, STOCH_K_SMOOTH, STOCH_D_SMOOTH = 14, 3, 3  # giu lam chi bao chung (_stochastic_series)
BB_PERIOD, BB_MULT = 20, 2.0
M5_INTERVAL = "5"
M5_LOOKBACK = int(os.environ.get("M5_LOOKBACK", "250"))
# ^ Chien luoc can nhieu du lieu nhat la M7 KR_OutOfTrendEMA (warmup~110 nen
#   cho EMA100 on dinh) - 250 nen du buffer cho ca 7 chien luoc.
MIN_KLINES_REQUIRED_M5 = 130

MAX_RISK_USD = float(os.environ.get("MAX_RISK_USD", "2.0"))
# ^ Rui ro TOI DA moi lenh - CO DINH cho CA 7 chien luoc (theo yeu cau nguoi
#   dung: "tat ca deu SL co dinh 2$"). Khoi luong = MAX_RISK_USD / |Entry-SL|
#   - TU DONG dieu chinh theo tung chien luoc/coin (KHONG co san notional
#   toi thieu nao khac vuot qua muc nay).
MIN_RISK_TICKS = int(os.environ.get("MIN_RISK_TICKS", "10"))
# ^ |Entry-SL| toi thieu phai >= MIN_RISK_TICKS x buoc gia (tick_size) cua
#   coin do - CHAN tin hieu co R qua sat gia (chi la nhieu bid/ask, khong
#   phai bien dong that).

TP1_R_MULT = float(os.environ.get("TP1_R_MULT", "1.5"))
TP2_R_MULT = float(os.environ.get("TP2_R_MULT", "3.0"))
# ^ GIA TRI FALLBACK CHUNG cho run_cycle()/_monitor_cycle() (tham so mac
#   dinh cua _tp_r_mult_for_level/_tp_price_for_level) - CA 7 CHIEN LUOC M5
#   deu tu cung cap tp1_r_mult RIENG (quy doi tu TP goc cua tung chien luoc,
#   xem _finalize_m5_signal()) va close_frac=1.0 (chot HET tai muc 1, khong
#   con muc 2) nen 2 hang so nay TREN THUC TE khong con dieu khien hanh vi
#   giao dich - chi giu lai vi dinh nghia ham dung lam gia tri mac dinh.
BREAKEVEN_BUFFER_ATR = float(os.environ.get("BREAKEVEN_BUFFER_ATR", "0.05"))
# ^ Chi co y nghia neu 1 chien luoc nao do dung close_frac<1.0 (hien khong
#   co chien luoc nao trong 7 chien luoc dung < 1.0) - giu lai de an toan.

UNIFORM_TP_R_MULT = float(os.environ.get("UNIFORM_TP_R_MULT", "1.5"))
# ^ TP DONG NHAT (theo yeu cau nguoi dung "tp o 1.5r het") - GHI DE tp/
#   tp1_r_mult/close_frac ma tung chien luoc (M3/M4/M6/M8, sau khi da xoa
#   M1/M2/M5/M7/M9/M10 - xem _BASE_STRATEGIES) tu tinh rieng, xem
#   _apply_uniform_tp() (goi trong 2 ham quet _make_scan_fn/_make_scan_fn_m8).

MAX_CONSECUTIVE_LOSSES = int(os.environ.get("MAX_CONSECUTIVE_LOSSES", "20"))
# ^ Dung giao dich TRONG NGAY (UTC) sau khi thua MAX_CONSECUTIVE_LOSSES lan
#   LIEN TIEP (tinh CHUNG ca 7 tang). KHONG con gioi han so lenh/ngay (da bo
#   MAX_TRADES_PER_DAY theo yeu cau nguoi dung - bot do lien tuc, khong
#   dung lai du da mo bao nhieu lenh). KHONG loc theo phien London/NY -
#   crypto giao dich 24/7. KHONG loc tin tuc lon (NFP/CPI/lai suat) - can
#   nguon lich tin tuc rieng CHUA tich hop (deferred).

DISABLED_STRATEGIES = set(x.strip() for x in os.environ.get("DISABLED_STRATEGIES", "").split(",") if x.strip())
# ^ Danh sach base-tier (vd "tier4") TAM DUNG MO LENH MOI - dung khi 1 chien
#   luoc cho thay hieu suat kem (qua backtest/live) nhung KHONG muon dong ep
#   cac lenh dang mo cua chien luoc do (van giu dung nguyen tac "giu lenh
#   toi SL/TP"). Cac luong (tier4_1/2/3...) cua chien luoc bi tat VAN chay
#   thread binh thuong (van resume + theo doi lenh dang mo cu neu co, cho
#   toi khi tu nhien dong qua SL/TP that) - CHI khong quet tin hieu MOI nua
#   sau khi lenh cu (neu co) da dong. Xem _disabled_scan_fn()/_tier_worker().

SLOTS_PER_STRATEGY = int(os.environ.get("SLOTS_PER_STRATEGY", "3"))
# ^ Moi chien luoc trong 7 chien luoc duoc phep chay N "luong" DOC LAP cung
#   luc, MOI luong tren 1 coin KHAC NHAU (theo yeu cau nguoi dung) - vi du
#   N=3 => 7 chien luoc x 3 = 21 luong = toi da 21 lenh mo dong thoi. Cac
#   luong CUNG 1 chien luoc dung chung 1 ham tin hieu (evaluate_mN_*) nhung
#   moi luong co file trang thai RIENG (cycle_state_tierN_k.json) va tu quet
#   coin TRONG (chua bi luong nao khac - CUNG chien luoc hay KHAC chien luoc
#   - chiem) - xem _TIER_STRATEGIES/main().

RSI_PERIOD = 14  # khong tang nao trong 7 tang moi dung RSI truc tiep - giu lai nhu chi bao chung

# ---- Tham so rieng cho 4 chien luoc con giu lai (M3/M4/M6/M8 - da xoa
# M1/M2/M5/M7/M9/M10 khoi codebase 11/08/2026 theo yeu cau nguoi dung "CHI
# GIU LAI 4 PHUONG PHAP CO TI LE THANG CAO NHAT" de bot nhe hon: it thread
# hon (8 thay vi 20) va khong con quet API cho 6 chien luoc da tat) ----
M3_BB_WIDTH_THRESHOLD = float(os.environ.get("M3_BB_WIDTH_THRESHOLD", "0.02"))
M3_BB_RR = float(os.environ.get("M3_BB_RR", "1.5"))

M4_MEANREV_ATR_K = float(os.environ.get("M4_MEANREV_ATR_K", "0.35"))
M4_MEANREV_SL_LOOKBACK = int(os.environ.get("M4_MEANREV_SL_LOOKBACK", "10"))

M6_PULLBACK_RR = float(os.environ.get("M6_PULLBACK_RR", "1.8"))

# ---- M8 - Impulse MACD confluence (nguoi dung cung cap 09/08/2026) ----
# CHIEN LUOC 2 KHUNG (khac 7 chien luoc con lai, thuan M5): H1 loc xu huong
# (EMA200) + M15 vao lenh (diem cat Impulse MACD) + RSI14(M15) xac nhan.
# Dung ham quet RIENG _make_scan_fn_m8() (xem duoi), khong dung chung
# _make_scan_fn() voi 7 chien luoc M5 con lai.
M8_TREND_INTERVAL = os.environ.get("M8_TREND_INTERVAL", "60")     # H1
M8_ENTRY_INTERVAL = os.environ.get("M8_ENTRY_INTERVAL", "15")     # M15
M8_TREND_EMA_LEN = int(os.environ.get("M8_TREND_EMA_LEN", "200"))
M8_TREND_LOOKBACK = int(os.environ.get("M8_TREND_LOOKBACK", "260"))  # H1: EMA200 + du dem
M8_ENTRY_LOOKBACK = int(os.environ.get("M8_ENTRY_LOOKBACK", "220"))  # M15: Impulse MACD (ma_len=34) + du dem
# ^ da doi chieu bang pandas (ban goc): _smma_series/_zlema_series warm-start
#   KHAC ban goc (NaN) o vai chuc diem dau, nhung sai lech giam theo cap so
#   nhan (dac tinh EMA) - con ~0.0001 (khong dang ke) tu index ~200 tro di,
#   nen can toi thieu ~200 nen M15 truoc diem tin hieu de dam bao chinh xac.
M8_MACD_LEN = int(os.environ.get("M8_MACD_LEN", "34"))
M8_SIGNAL_LEN = int(os.environ.get("M8_SIGNAL_LEN", "9"))
M8_RSI_LEN = int(os.environ.get("M8_RSI_LEN", "14"))
M8_ATR_LEN = int(os.environ.get("M8_ATR_LEN", "14"))
M8_ATR_MULT = float(os.environ.get("M8_ATR_MULT", "1.5"))
M8_RR = float(os.environ.get("M8_RR", "2.0"))
M8_RSI_BULL_LEVEL = float(os.environ.get("M8_RSI_BULL_LEVEL", "50"))
M8_RSI_BEAR_LEVEL = float(os.environ.get("M8_RSI_BEAR_LEVEL", "50"))

# ---- Trailing-stop ENGINE dung chung (_monitor_cycle()/_trail_check(),
# state["trailing"]=True) - ban dau viet rieng cho M10_DonchianBreakout (da
# xoa 11/08/2026), gio TAI SU DUNG HOAN TOAN cho M13 moi (17/08/2026, xem
# block config M13_* - Trend-Following Donchian). Cac hang so chu ky/do dai
# kenh thoat gio doc TU M13_* (M13_H4_INTERVAL/M13_TRAIL_EXIT_LEN/
# M13_TRAIL_CHECK_SEC) thay vi M10_* cu - xem duoi trong _monitor_cycle().

# ---- M11 - Hammer tai ho tro H4 + dong thuan RSI/Volume/MACD/EMA (11/08/2026,
# tim ra qua backtest tham so tren 10 coin bien dong manh, KIEM CHUNG OUT-OF-
# SAMPLE that su tren du lieu tach rieng - xem pattern_search_v4_holdout.py) ----
# 11/08/2026: theo yeu cau nguoi dung "BO GIOI HAN 10 COIN, CHO PHEP QUET TAT
# CA COIN" - quet DONG qua candidates/get_top_movers() nhu 4 chien luoc con
# lai (xem _make_scan_fn_m11()), KHONG con gioi han danh sach coin co dinh.
# CANH BAO: backtest/kiem chung out-of-sample CHI thuc hien tren 10 coin bien
# dong manh cu the - quet toan bo coin la NGOAI PHAM VI DA KIEM CHUNG.
# TUTUSDT van bi LOAI vi hieu suat backtest rat kem (13.6% thang).
# 18/08/2026 (THEM theo yeu cau nguoi dung, xem bt128/bt129 trong scratchpad
# - phan tich win/loss cua M12): PAXGUSDT/XAUTUSDT la tai san BAM GIA VANG
# (PAX Gold/Tether Gold) - ban chat khac han altcoin thong thuong (bien dong
# thap, khong theo chu ky crypto), lam loang edge cua M12. XMRUSDT/KAITOUSDT
# co PnL AM ro rang trong backtest M12 (n=18/34 lenh, du de tin cay o muc do
# nhat dinh). Loai ca 4 khoi TAT CA chien luoc dung chung set nay (M11/M12).
# 23/08/2026 (BO HET theo yeu cau truc tiep nguoi dung "hiện tại bot có
# chặn coin nào k, hãy bỏ chặn tất cả" - truoc day loai TUTUSDT/PAXGUSDT/
# XAUTUSDT/XMRUSDT/KAITOUSDT khoi TAT CA chien luoc dung chung set nay
# (M11/M12/M14/M14-TOP3), xem lich su/ly do o duoi. Giu lai bien rong de
# khong loi cac noi con tham chieu "if symbol in M11_EXCLUDED_SYMBOLS".
M11_EXCLUDED_SYMBOLS = set()
M11_H4_INTERVAL = os.environ.get("M11_H4_INTERVAL", "240")   # H4 - xac dinh ho tro (ZigZag)
M11_M15_INTERVAL = os.environ.get("M11_M15_INTERVAL", "15")  # M15 - nen tin hieu + chi bao
M11_H4_LOOKBACK = int(os.environ.get("M11_H4_LOOKBACK", "400"))    # ~66 ngay H4, du cho ZigZag on dinh
M11_M15_LOOKBACK = int(os.environ.get("M11_M15_LOOKBACK", "60"))   # du cho EMA21/RSI14/MACD warmup
M11_ZIGZAG_PCT = float(os.environ.get("M11_ZIGZAG_PCT", "0.02"))   # % dao chieu toi thieu de tinh 1 diem ho tro H4
M11_SR_TOL_PCT = float(os.environ.get("M11_SR_TOL_PCT", "0.005"))  # gia phai cach ho tro <=0.5%
M11_RSI_TH = float(os.environ.get("M11_RSI_TH", "40"))             # RSI14(M15) <= nguong nay
M11_VOL_MULT = float(os.environ.get("M11_VOL_MULT", "1.6"))        # volume nen tin hieu >= 1.6x TB20
M11_WICK_MIN = float(os.environ.get("M11_WICK_MIN", "0.4"))        # dinh nghia Hammer: bong duoi >=40% range
M11_BODY_MAX = float(os.environ.get("M11_BODY_MAX", "0.5"))        # ...va than <=50% range
M11_LOWER_WICK_MAX = float(os.environ.get("M11_LOWER_WICK_MAX", "0.5862"))  # loc tinh chinh (validate set)
M11_UPPER_WICK_MIN = float(os.environ.get("M11_UPPER_WICK_MIN", "0.1739"))  # loc tinh chinh (validate set)
M11_SL_BUFFER_PCT = float(os.environ.get("M11_SL_BUFFER_PCT", "0.002"))    # SL = day nen - 0.2%
M11_RR = float(os.environ.get("M11_RR", "2.5"))                    # R:R mac dinh (coin bien dong manh)

# 11/08/2026: LICH SU quyet dinh R:R cho M11 (tu danh sach coin CO DINH sang
# QUY LUAT DONG dua tren bien dong):
#   1) Backtest Top 20 coin von hoa lon nhat: R:R 3.0 (mac dinh) THUA NANG
#      (win_rate 21.7%, expectancy -0.13R) vi coin von hoa lon it "da" hon.
#      R:R 1.5 (de dat hon) CO LAI ro rang (win_rate 47.5%, expectancy
#      +0.19R) - nhung CHI khi BTC dang tang CA M15 LAN M5 (EMA9>EMA21 ca 2
#      khung): khong loc BTC thi nhom nay LO NANG tren du lieu 15 thang
#      (-46R, win_rate 36.9%); co loc BTC thi CO LAI (+16.5R, win_rate 56.1%,
#      n=41) - xem m11_btc_trend.py trong scratchpad.
#   2) Thu MO RONG danh sach coin len Top 50 (them 30 coin nhu UNI/DOT/ARB/
#      OP/INJ/TIA/SAND...) thi 30 coin them vao lai PHAN UNG NGUOC HAN (giong
#      coin bien dong manh: loc BTC LAM HAI, R:R 3.0 tot hon 1.5) - danh sach
#      COIN CO DINH khong dang tin cay de phan loai.
#   3) => Gop TOAN BO 1.370 tin hieu tu 98 coin da tung backtest (10 coin bien
#      dong manh + 20 largecap + 30 mo rong + 39 random von hoa be/trung),
#      chia theo NGU PHAN VI "bien dong trung binh cua coin" (TB (H4.high-
#      H4.low)/H4.close) - phat hien QUY LUAT RO RANG (xem bt16_volatility_
#      rule.py trong scratchpad):
#        - Bien dong TB < ~2.4% (coin "yen tinh", vd BTC/ETH/BNB...): M11 LO
#          o CA 2 R:R neu KHONG loc gi them (Q1: -0.10R/-0.30R, Q2: -0.04R/
#          -0.17R) - CAN loc BTC (M15+M5 cung tang) + dung R:R 1.5.
#        - Bien dong TB >= ~2.4%: M11 CO LAI ngay ca KHONG loc BTC (Q3..Q5
#          deu duong), R:R 3.0 thuong cho TONG loi nhuan cao hon (Q3: 41R>
#          19.5R, Q5: 59R>29.5R) - KHONG can loc BTC (loc BTC con LAM HAI
#          nhom nay, xem M11_LARGECAP_RR cu).
#      => THAY danh sach coin CO DINH bang CONG THUC tinh bien dong TU DONG
#      cho MOI coin bot gap phai - xem _m11_coin_volatility_pct()/_make_scan_
#      fn_m11(). AP DUNG CHO MOI COIN, khong can liet ke tay nua.
M11_VOLATILITY_LOOKBACK_H4 = int(os.environ.get("M11_VOLATILITY_LOOKBACK_H4", "42"))  # ~7 ngay H4
M11_VOLATILITY_THRESHOLD_PCT = float(os.environ.get("M11_VOLATILITY_THRESHOLD_PCT", "0.024"))  # 2.4%
M11_LARGECAP_RR = float(os.environ.get("M11_LARGECAP_RR", "1.5"))   # R:R cho coin bien dong THAP (< nguong)
M11_BTC_SYMBOL = os.environ.get("M11_BTC_SYMBOL", "BTCUSDT")
M11_BTC_FILTER_LOOKBACK = int(os.environ.get("M11_BTC_FILTER_LOOKBACK", "30"))  # du cho EMA21 on dinh

# ---- M12 - Short "dang tien gan ho tro" (thay THAY THE HOAN TOAN cho he
# thong Hedge 3 tang Long cu ngay 14/08/2026, theo yeu cau nguoi dung sau khi
#: (1) phat hien + sua loi tinh phi trong logic hedge cu khien toan bo loi
# nhuan da bao cao truoc do la AO; (2) do lai 80 to hop tham so VOI PHI DUNG,
# CHI 5/80 co lai tren Train va ngay ca to hop tot nhat cung LO tren Holdout
# that (-$88.80) - xac nhan LAP LAI tren bo du lieu THU 2 doc lap (50 coin/2
# nam) - KET LUAN: he thong Hedge Long khong co edge dang tin; (3) kham pha
# + kiem chung KY LUONG y tuong nguoc lai - SHORT khi gia dang tien gan ho
# tro (CHUA cham) voi da giam con manh, dat cuoc tiep tuc giam XUYEN QUA ho
# tro thay vi cho bat len - xem lich su backtest day du bt37..bt46 trong
# scratchpad.
#
# 1 LENH SL/TP DON GIAN (KHONG hedge/martingale, dung chung run_cycle()/
# _monitor_cycle() voi cac chien luoc M3/M4/M6/M8/M11 - close_frac=1.0).
# Dieu kien vao lenh (evaluate_m12_short_approach_support(), TAT CA phai
# dung):
#   1) Nen M15 GIAM (dong<mo), than day >=M12_BODY_MIN (khong phai doji).
#   2) RSI14(M15) < M12_RSI_TH (con du "room" de giam tiep, khong qua ban).
#   3) Volume nen tin hieu >= M11_VOL_MULT x TB20 (co xac nhan luc mua/ban).
#   4) MACD histogram(M15) XAU DI (tiep tuc suy yeu, momentum giam con song).
#   5) Gia CHUA cham ho tro (H4 ZigZag HOAC M15 rolling-min-20) - cach ho tro
#      trong khoang (M12_SR_TOL_PCT, M12_SHORT_APPROACH_BAND] - "dang tien
#      gan" chu KHONG "da cham" (da cham thi Short LO nang qua backtest, vi
#      ho tro hay giu duoc dung luc do).
#   6) COIN_OWN_TREND: CHINH coin do KHONG duoc dang tang cau truc tren H4
#      (EMA9<=EMA21) - day la bo loc QUAN TRONG NHAT tim duoc: loc theo xu
#      huong CUA CHINH COIN (khong phai BTC) la thu DUY NHAT sua duoc muc lo
#      nang o giai doan BTC tang manh (+49.9%) trong qua trinh kiem chung.
#   7) DIST_FROM_HIGH: gia da lui it nhat M12_DIST_FROM_HIGH_TH (8%) so voi
#      dinh cao nhat trong M12_HIGH_LOOKBACK (20) nen H4 gan day - tranh
#      Short ngay tai dinh moi (con dang tang manh).
#   8) [DA BO 14/08/2026 theo yeu cau nguoi dung] Truoc day chan 16h-23h UTC
#      (ty le thua cao qua phan tich lenh thua thuc te) - gio giao dich 24/7,
#      M12_BAD_HOURS mac dinh rong. Xem bt69 trong scratchpad ve danh doi.
# SL/TP = KHOA CO DINH % tu Entry (M12_SL_PCT/M12_TP_PCT, xem chi tiet + ket
# qua kiem chung o block M12_SL_PCT/M12_TP_PCT ben duoi) - THAY THE cach cu
# (SL=dinh nen tin hieu, TP=RR x risk) ngay 14/08/2026.
# 14/08/2026 (SUA THEO YEU CAU NGUOI DUNG "TP1 luon co dinh la 3, xac dinh
# Entry/TP TRUOC roi tinh khoi luong SAU"): Khoi luong KHONG con tinh theo
# rui ro co dinh (_qty_for_risk) nhu M11 nua - thay vao do tinh NGUOC LAI tu
# LOI NHUAN MUC TIEU co dinh ($3) neu TP khop, xem _qty_for_target_profit().
#
# 16/08/2026 (SUA THEO YEU CAU NGUOI DUNG): DOI SANG tinh khoi luong tu RUI
# RO SL (nguoc lai voi cach tren) - vi voi TP%=SL% (hoac gan bang nhau), qty
# co dinh tu 1 phia LUON lam phia con lai lech xa hon $3 do phi giao dich
# (da chung minh bang toan hoc: net_SL = net_TP + 2 x phi, dung voi MOI qty
# - vd cach cu cho avg_win=$3.00 DUNG nhung avg_loss=-$3.58, LECH 19%). Cach
# MOI: qty = M12_TARGET_RISK_USD / |entry-SL| (KHONG tru phi truoc, phi tru
# SAU o CA HAI phia mot cach doi xung) - xem _qty_for_target_risk_from_sl().
# Ket hop voi TP=1.2%/SL=1.0% (R:R=1.2:1, xem M12_TP_PCT/M12_SL_PCT) va bo
# loc ATR<=1.2% moi (M12_ATR_MAX_PCT) - xem bt91/bt93 trong scratchpad:
#   - Baseline cu (SL=TP=1.25%, sizing tu TP): PnL 2 nam +$312.10 (+78.0%),
#     wr=56.5%, avgWin=$3.00/avgLoss=-$3.58, MaxDD=$133.63.
#   - MOI (SL=1.0%/TP=1.2%, sizing tu SL rui ro $2, + ATR<=1.2%): PnL 2 nam
#     +$290.06 (+72.5%), wr=53.9%, avgWin=$2.18/avgLoss=-$2.22 (GAN NHU CAN
#     BANG, thay vi lech 19%), Holdout +$51.66 (cao hon cach cu +$38.77),
#     MaxDD=$69.18 (thap hon nhieu so voi $133.63 cu).
# 16/08/2026 (SUA THEO YEU CAU NGUOI DUNG "1R la $5"): nang tu $2 len $5 -
# CHI doi ty le KHOI LUONG (notional/margin ~2.5x), KHONG doi tin hieu vao
# lenh/ty le thang (qty ty le thuan voi target_risk_usd, cac dieu kien
# entry khac giu nguyen). Da kiem tra margin: SL=1%, entry~$500 notional/
# lenh, margin ~$50/lenh (x10 don bay) - toi da 3 lenh cung luc ~$150,
# trong pham vi von $400 (con du ~$250).
M12_TARGET_RISK_USD = float(os.environ.get("M12_TARGET_RISK_USD", "5.0"))  # RUI RO CO DINH neu SL khop
M12_ATR_MAX_PCT = float(os.environ.get("M12_ATR_MAX_PCT", "0.012"))  # ATR(14,M15)/gia toi da - loc bien dong qua manh (bt88/91/93)
# 14/08/2026: do RR (TP ngan hon, RR=TP_pct/SL_pct co dinh voi SL dong theo
# dinh nen) - xem bt56 - RR=1.0/1.25 LOAI vi Validate am/gan 0. RR=2.5 tung
# la lua chon tot nhat kieu nay (Train $105.75, Validate $70.37, Holdout
# $100.10, tong 2 nam $271.84 +68.0%, max_dd $34.43).
# SAU DO, theo yeu cau nguoi dung, doi HOAN TOAN sang KHOA CA SL VA TP CO
# DINH THEO % TU ENTRY (khong con phu thuoc dinh nen tin hieu nua) - xem
# bt65 (chi khoa SL 2%, KEM hon baseline RR=2.5 o moi RR thu) -> bt66 (chi
# khoa TP, SL van dong - TP=1% cho winrate 68%/tong +97.2% nhung max_dd gap
# ~3.5 lan) -> bt67 (khoa CA HAI, quet luoi 9x9 tu 1% den 3% buoc 0.25%).
# NGUOI DUNG CHON TP=1.25%: ket hop voi SL=2.75% (top ket qua Train, AP
# THANG khong chinh vao Validate/Holdout van RAT on dinh) - ty le thang
# ~73-74% CA 3 giai doan (Train 73.7%/Validate 73.7%/Holdout 74.3% - gan
# nhu bang nhau, dau hieu KHONG qua khop), mo phong 2 nam $400->$903.69
# (+125.9%, GAP DOI baseline RR=2.5 cu +68.0%), 18/25 thang lai, von thap
# nhat $392.37 (CAO HON ca baseline cu $384.91). Danh doi: max_dd cao hon
# ro ret ($80.40 vs $34.50 cu) - vi khoi luong lenh PHAI LON HON de van dat
# dung $3 loi co dinh khi TP gan hon nhieu (1.25% thay vi ~4-5% trung binh
# cua cach RR=2.5 cu), nen moi lan dinh SL cung lo nhieu hon tuong ung.
M12_TP_PCT = float(os.environ.get("M12_TP_PCT", "0.012"))          # TP KHOA CO DINH 1.2% tu Entry (16/08/2026, xem bt93)
# 14/08/2026: do them ty le SL/TP (giu TP=1.25% co dinh, quet SL tu 1x den
# 4x TP) - xem bt68 trong scratchpad. SL=2.5xTP=3.12% VUOT TROI 2.2x=2.75%
# cu o MOI mat: ty le thang cao hon (76.6/80.0/78.0% vs 74.1/77.2/74.6%),
# tong 2 nam cao hon (+135.8% vs +116.8%), thang lai/lo tot nhat toan dai
# (20/5). CHU Y: da thu them "martingale" (nhan loi nhuan muc tieu len X
# lan sau khi thua) - REJECT vi khoi luong lenh no toi $21k/lenh (gap 53
# lan von $400) khi gap chuoi thua dai - KHONG dua vao code.
# 16/08/2026 (theo yeu cau nguoi dung): doi TP:SL sang 1:1 (SL=1.25%=TP,
# thay vi 2.5x TP=3.12% truoc do). Cau hinh nay DA CO trong bt68 (xem
# scratchpad): SL=1.0xTP cho ket qua DUONG nhung THAP HON nhieu so voi
# 2.5x - Train wr=54.7% pnl=$18.22, Validate wr=56.7% pnl=$26.87, Holdout
# wr=57.8% pnl=$51.30, mo phong 2 nam $90.97 (+22.7%, 14 lai/11 lo,
# MaxDD $124.27) - so voi 2.5x cho +135.8% (gap ~6 lan). Doi lai: voi
# TP:SL=1:1, LO moi lan dinh SL ~$3 (bang LAI) thay vi ~$7.49 nhu truoc -
# nguong hoa von chi con 50% winrate (thay vi ~71.4%) - AN TOAN HON ro ret
# moi lenh du tong loi nhuan thap hon.
# 16/08/2026 (SUA THEO YEU CAU NGUOI DUNG, sau khi quet nhieu muc SL/TP% -
# xem bt93 trong scratchpad): SIET SL xuong 1.0% (tu 1.25%), TP=1.2% (R:R=
# 1.2:1) - KET HOP voi sizing tu rui ro SL $2 (M12_TARGET_RISK_USD) va bo
# loc ATR<=1.2% (M12_ATR_MAX_PCT) cho PnL 2 nam +$290.06 (+72.5%, CAO HON
# baseline 1:1 cu +$271.19), Holdout +$51.66 (cao hon +$38.77 cu), du ty le
# thang thap hon (53.9% vs 58.0%) va MaxDD cao hon mot chut ($69.18 vs
# $45.96). Da thu ca SL=0.8%/TP=1.0% (KEM hon, PnL chi $236.10) va nhieu
# muc TP rong hon 1.2% (deu lam Holdout am tu TP>=1.4%) - 1.2:1 la diem can
# bang tot nhat tim duoc.
M12_SL_PCT = float(os.environ.get("M12_SL_PCT", "0.01"))           # SL KHOA CO DINH 1.0% tu Entry (16/08/2026, xem bt93)
M12_BODY_MIN = float(os.environ.get("M12_BODY_MIN", "0.3"))        # nen tin hieu phai la nen GIAM co than du day (>=30% range)
# 15/08/2026: do luoi RSI x Volume x MACD x khoang cach ho tro (192 to hop)
# tren cau hinh live hien tai (TP=1.25%/SL=3.12%, 24/7) - xem bt70 trong
# scratchpad. RSI<35 + VOL>=2.5x (MACD/khoang cach GIU NGUYEN) la to hop tot
# nhat: ty le thang ~80% CA 3 giai doan (Train 80.3/Validate 82.6/Holdout
# 77.5%, rat nhat quan), mo phong 2 nam +171.9% (vs +117.5% truoc do) VA
# max_dd giam gan 3 lan ($54.49 vs $151.48) - CAI THIEN THAT, khong danh
# doi. Von 2 nam CHUA BAO GIO xuong duoi $400 ban dau.
M12_RSI_TH = float(os.environ.get("M12_RSI_TH", "35.0"))           # RSI14(M15) < nguong nay
M12_VOL_MULT = float(os.environ.get("M12_VOL_MULT", "2.5"))        # Volume nen tin hieu >= x lan TB20 (RIENG cho M12, KHONG dung chung M11_VOL_MULT)
M12_SHORT_APPROACH_BAND = float(os.environ.get("M12_SHORT_APPROACH_BAND", "0.02"))  # "dang tien gan" ho tro: cach (SR_TOL, 2%]
# 16/08/2026 (THEM theo yeu cau nguoi dung, xem bt98/bt99 trong scratchpad):
# RIENG cho M12 (KHONG dung chung M11_SR_TOL_PCT=0.5% - M11 dang TAT qua
# DISABLED_STRATEGIES nhung van giu constant rieng de tranh anh huong ngam
# neu M11 bat lai sau nay). Nang tu 0.5% len 1.0% - khong cho vao lenh khi
# gia DA QUA SAT/gan cham ho tro (loai cac tin hieu "gia nhu da cham roi"
# ra khoi vung "dang tien gan"). Ket hop voi M12_REQUIRE_H4_BEARISH ben
# duoi: wr Train/Validate/Holdout 61.1/60.2/59.4% (dong deu, khong overfit),
# FULL2Y wr=60.8% (vuot muc tieu 60%), PnL 2 nam $494.70 (+59% so voi
# $310.55 truoc do), MaxDD $27.21 (giam 60% so voi $68.50 truoc do). Danh
# doi: so lenh giam gan mot nua (43.4/thang thay vi 82.0/thang).
M12_SR_TOL_PCT = float(os.environ.get("M12_SR_TOL_PCT", "0.01"))  # gia phai cach ho tro > nguong nay (1.0%, KHONG qua sat)
# THEM: yeu cau nen H4 tai thoi diem tin hieu CUNG phai do (dong<mo) - xac
# nhan da giam o CA khung H4, khong chi M15 - xem bt98/bt99: mot minh loc
# nay da nang wr Train 53.2%->57.0%, PnL Train tang hon gap doi ($175.82->
# $369.89), n_train gan nhu KHONG doi (1409->1280, mat rat it tin hieu).
M12_REQUIRE_H4_BEARISH = os.environ.get("M12_REQUIRE_H4_BEARISH", "true").strip().lower() in ("1", "true", "yes")
# 18/08/2026 (THEM theo yeu cau nguoi dung, xem bt127 trong scratchpad + giai
# thich day du o dieu kien 11 cua evaluate_m12_short_approach_support()):
# coin phai YEU HON BTC it nhat M12_REL_STRENGTH_TH trong M12_REL_STRENGTH_
# LOOKBACK nen H4 gan nhat - phat hien tu phan tich 2 lenh live thua thuc te
# 17/08 (ca 2 deu mo dung luc BTC dang tang). Kiem chung lan 1 (th=0%): PnL
# 2 nam $1441.90->$1618.36 (+12%), wr 59.5%->62.2%, MaxDD $81.63->$70.42.
# 18/08/2026 (SIET THEM theo yeu cau nguoi dung, xem bt129 trong scratchpad -
# phan tich sau backtest phat hien margin 0-1% co win rate thap hon han
# margin >=2%): nang nguong tu 0% len 1% (M12_REL_STRENGTH_TH). Kiem chung
# TREN 2 BO DU LIEU DOC LAP: d24m_ (50 coin/2 nam) wr 62.2%->63.4%, PnL
# $1618->$1539 (giam nhe); d1y_ (150 coin/1 nam, doc lap) wr 61.1%->62.8%,
# PnL $1834->$1983 (TANG) - CAI THIEN tren bo du lieu doc lap, xac nhan
# vung hon th=0% cu. Ket hop THEM loai token vang (PAXG/XAUT - tai san bam
# gia vang, khac ban chat crypto thong thuong) + 2 coin co PnL am rieng le
# trong backtest (XMR/KAITO) - xem M11_EXCLUDED_SYMBOLS.
M12_REL_STRENGTH_LOOKBACK = int(os.environ.get("M12_REL_STRENGTH_LOOKBACK", "8"))  # 8 nen H4 = ~32h
M12_REL_STRENGTH_TH = float(os.environ.get("M12_REL_STRENGTH_TH", "0.01"))  # coin phai yeu hon BTC >= 1%
# 16/08/2026 (SUA THEO YEU CAU NGUOI DUNG "muon bot co nhieu lenh hon", xem
# bt95 trong scratchpad): do 10 muc DIST_FROM_HIGH_TH (0% den 15%). Ha tu 8%
# xuong 7% KHONG PHAI DANH DOI - ca tan suat lenh (82.0/thang vs 74.5/thang)
# LAN loi nhuan (+$310.55 vs +$290.06/2 nam) LAN MaxDD ($68.50 vs $69.18)
# deu TOT HON. Ha sau hon nua (0-6%) thi tan suat tang manh nhung loi nhuan
# GIAM va Holdout co luc AM (vd 4%: -$13.68/2 nam) - KHONG dang danh doi.
#
# 17/08/2026 (SUA THEO YEU CAU NGUOI DUNG "bo co che loc, quet het 2-7% uu
# tien % lon truoc"): BO HOAN TOAN co che tu dong ha THEO THOI GIAN/VONG
# QUET (khong con doi kho han moi ha nguong nua). Thay vao do: CHAP NHAN
# NGAY tu dau bat ky coin nao co dist_from_high >= M12_DIST_FROM_HIGH_FLOOR
# (2%, san duy nhat, khong con "muc binh thuong 7%" rieng) - trong 1 vong
# quet, danh gia HET moi coin ung vien (khong dung lai o coin dau tien qua
# duoc) roi CHON coin co dist_from_high CAO NHAT (uu tien % lon = da lui xa
# dinh hon, "chat luong" hon) trong so tat ca coin qua duoc - xem
# _make_scan_fn_m12(). M12_DIST_FROM_HIGH_TH (7%) giu lai CHI de tham chieu/
# comment, KHONG con dung de gate entry.
M12_DIST_FROM_HIGH_TH = float(os.environ.get("M12_DIST_FROM_HIGH_TH", "0.07"))  # muc "ly tuong" - CHI de tham chieu, KHONG con la gate
M12_DIST_FROM_HIGH_FLOOR = float(os.environ.get("M12_DIST_FROM_HIGH_FLOOR", "0.02"))  # san DUY NHAT - dist_from_high phai >= muc nay
M12_HIGH_LOOKBACK = int(os.environ.get("M12_HIGH_LOOKBACK", "20"))  # so nen H4 gan nhat de tim dinh (M12_DIST_FROM_HIGH_TH)
M12_M15_SUPPORT_LOOKBACK = int(os.environ.get("M12_M15_SUPPORT_LOOKBACK", "20"))  # ho tro M15 thay the (rolling-min, dung dung nhu backtest)
# 14/08/2026: theo yeu cau nguoi dung, BO loc gio xau - giao dich 24/7
# (mac dinh rong, khong chan gio nao nua). Da do lai tren cau hinh TP/SL
# hien tai (TP=1.25%/SL=3.12%) truoc khi bo - xem bt69 trong scratchpad:
# CO loc (cu) $513.21 (+128.3%) 19/6 thang MaxDD $108.47; KHONG loc (moi,
# 24/7) $469.90 (+117.5%) 19/6 thang MaxDD $151.48 - giam ~$43 loi nhuan/2
# nam va tang ~40% max drawdown, nhung nguoi dung chu dong chon danh doi
# nay de giao dich lien tuc khong gian doan.
M12_BAD_HOURS = set(int(x) for x in os.environ.get("M12_BAD_HOURS", "").split(",") if x.strip())
M12_SLOTS = int(os.environ.get("M12_SLOTS", "3"))                  # toi da 3 vi the dong thoi (RIENG, khong dung chung SLOTS_PER_STRATEGY)
# 15/08/2026 (theo yeu cau nguoi dung): CHI dung pivot ho tro H4 trong
# M12_SUPPORT_LOOKBACK_DAYS ngay GAN NHAT (mac dinh 14 ngay = 2 tuan), loai
# ho tro qua cu. 1 ngay = 6 nen H4 (4 gio/nen).
M12_SUPPORT_LOOKBACK_DAYS = float(os.environ.get("M12_SUPPORT_LOOKBACK_DAYS", "14"))
M12_SUPPORT_LOOKBACK_H4_CANDLES = int(M12_SUPPORT_LOOKBACK_DAYS * 6)
# 15/08/2026: nguoi dung phat hien get_top_movers() (dung chung toan bot)
# tra ve ~127 coin trong khi M12 chi moi backtest kiem chung tren 50 coin -
# ĐÃ THU thu gioi han lai (M12_VALIDATED_COINS) nhung nguoi dung yeu cau BO
# gioi han, GIU quet FULL coin nhu cu (uu tien coin bien dong manh truoc,
# dung logic sap xep san co cua get_top_movers() theo % bien dong 24h giam
# dan). KHONG con whitelist coin cho M12 - LUU Y ro rui ro: phan lon tin
# hieu live co the roi vao coin CHUA duoc backtest kiem chung.
# Do tham so MACD (14/08/2026, xem bt51 trong scratchpad): 4 bo chu ky x 3
# kieu dieu kien ("histogram xau di" hien tai / "MACD line<signal line" /
# ca 2) tren cung bo du lieu 50 coin/2 nam - CA 12/12 to hop deu DUONG ca
# 3 giai doan (Train/Validate/Holdout), xac nhan chien luoc RAT ben vung voi
# lua chon MACD. Dieu kien "histogram xau di" (hien tai) ON DINH HON kieu
# "below_signal" o MOI bo chu ky (below_signal luon la nhom yeu nhat) - GIU
# NGUYEN kieu dieu kien nay, KHONG doi sang MACD line cat signal line.
# Bo chu ky CHAM HON (19,39,9) thay vi mac dinh (12,26,9) cho tong PnL 3 giai
# doan CAO NHAT: Train $136.83, Validate $192.43, Holdout $217.56 (tong
# $546.82 - so voi $482.55 cua bo mac dinh 12,26,9). Dung constant RIENG cho
# M12 (khong doi MACD_FAST/SLOW/SIGNAL toan cuc) de KHONG anh huong M11 dang
# tat (DISABLED_STRATEGIES) neu sau nay bat lai.
M12_MACD_FAST = int(os.environ.get("M12_MACD_FAST", "19"))
M12_MACD_SLOW = int(os.environ.get("M12_MACD_SLOW", "39"))
M12_MACD_SIGNAL = int(os.environ.get("M12_MACD_SIGNAL", "9"))
# Do tham so (14/08/2026, xem bt55 trong scratchpad): OUT LENH tai gia thi
# truong neu giu QUA LAU ma chua cham SL/TP - dò 11 moc (2h-66h + khong gioi
# han) tren cung du lieu 50 coin/2 nam. Vung 18h-36h la diem roi tot nhat (ca
# Train/Validate/Holdout deu duong, giam ro so thang lo); chon 24h vi TRAIN
# cao nhat trong nhom (it nguy co qua khop nhat) + Validate/Holdout manh +
# giam thang lo tu 11 xuong con 8/25 thang so voi KHONG gioi han (PnL 2 nam
# $225.22 vs $202.22, +56.3% vs +50.6%). Out som hon (2h-8h) LAM GIAM loi
# nhuan ro ret (cat lenh truoc khi kip chay du 3R). CHI ap dung cho M12
# (rieng entry_signal["max_hold_sec"], KHONG anh huong chien luoc khac).
M12_MAX_HOLD_HOURS = float(os.environ.get("M12_MAX_HOLD_HOURS", "24"))

# ---- M13 - Trend-Following Donchian/Turtle-style (VIET LAI HOAN TOAN
# 17/08/2026 theo yeu cau nguoi dung "viet chien thuat nay cho M13" - THAY
# THE HOAN TOAN "Short impulse volume" cu, DA XAC NHAN 0% winrate live +
# khong co edge qua backtest, xem lich su cu trong .env). Chien luoc MOI:
# breakout kenh Donchian tren khung H4 (CA Long va Short - khac M11=Long/
# M12=Short), SL ban dau theo ATR, THOAT bang TRAILING STOP (kenh Donchian
# hep hon, SIET dan theo huong co loi - "de loi chay, cat lo nhanh" dung
# tinh than CTA trend-following that, KHONG dat TP co dinh) - dung LAI
# engine trailing-stop co san trong code (truoc day thuoc ve M10, da xoa
# M10 nhung engine _monitor_cycle()/_trail_check() van giu nguyen, gio danh
# rieng cho M13 - xem _trail_check()).
#
# QUA TRINH KIEM CHUNG (xem bt117-122 trong scratchpad, dung du lieu H4
# THUAN, portfolio 3-slot/$400 von, Train/Validate/Holdout 70/15/15):
#   - bt117: phat hien + sua 1 loi logic trailing-exit (tu tham chieu nen
#     hien tai khien dieu kien khong bao gio dung) - sau khi sua, LAN DAU
#     TIEN trong toan bo qua trinh tim M13/M11 co chien luoc PnL DUONG o
#     CA 3 giai doan.
#   - bt118: do luoi sau 130 to hop (ENTRY_LOOKBACK x EXIT_LOOKBACK x
#     ATR_STOP_MULT) tren d24m_ (50 coin/2 nam, dai dien) - 36/130 (28%) to
#     hop DUONG CA 3 giai doan (so voi 0% cua M11/M13 cu qua ~4500 backtest).
#   - bt119: kiem chung cheo tren top20_ (20 coin von hoa lon, ~15 thang,
#     KHONG thien lech) - 4/5 to hop van DUONG -> edge THAT, khong chi
#     rieng bo du lieu goc.
#   - bt120: tach d24m_ thanh 4 giai doan 6 thang - edge ON DINH qua HAU
#     HET giai doan (kha ca giai doan gan nhat).
#   - bt121: do lai tren d1y_ (150 coin/1 nam, CHON LOC theo coin GIAM
#     MANH cho M12) - CHI 1.5% to hop on dinh (so voi 28% tren d24m_) ->
#     xac nhan PnL am truoc do tren d1y_/d6m_ la do THIEN LECH CHON COIN
#     (coin da crash de gap/spike pha vo trailing-stop), KHONG phai do
#     edge mat theo thoi gian.
#   - bt122: them bo loc chat luong (ADX/bien do breakout/volume/EMA50)
#     len 3 to hop tot nhat - to hop CUOI CUNG chon: E40/X10/ATR3.0 +
#     bien do breakout>=0.5% + volume>=1.2x (can bang tot nhat PnL/MaxDD,
#     96/384 to hop van on dinh ca 3 giai doan sau khi them loc).
#
# 19/08/2026 (CAP NHAT LON theo yeu cau nguoi dung "cập nhật các vấn đề trên
# tốt nhất và chạy demo"): phien lam viec sau (cung ngay 17-19/08) audit lai
# TOAN BO phuong phap backtest M13 (kiem tra loi look-ahead giong da phat
# hien o M12) va tim thay 1 loi nho o gia thoat trailing (exit_price lay tu
# GIA DONG CUA CUNG NEN thay vi gia MO nen KE TIEP - sua trong bt117, xem
# scratchpad). Sau khi sua, do lai luoi RONG HON (175 to hop, bt151) THUAN
# Donchian (KHONG con loc ADX/bien do breakout/volume nhu bt122 - cac loc do
# duoc tim TRUOC khi sua loi tren nen CHUA duoc kiem chung lai) - to hop
# DUY NHAT sau do van ON DINH tren CA d24m_ (2 nam), top20_ (doc lap) VA gan
# nhat tren d1y_ (1 nam, du chua qua het bai kiem 3-giai-doan do Holdout
# mong/nhieu): E=90/X=10/ATR=2.0. Rieng kiem tra E=10-40 (tan suat cao hon)
# tren d1y_: 0/90 to hop duong -> KHONG ha ENTRY_LOOKBACK duoi 90. Vi vay:
#   - M13_ENTRY_LOOKBACK: 40 -> 90, M13_ATR_STOP_MULT: 3.0 -> 2.0 (khop dung
#     to hop da kiem chung, KHONG con la uoc luong tu ban da bi loi).
#   - M13_BREAKOUT_MARGIN_PCT: 0.005 -> 0.0, M13_VOL_MULT: 1.2 -> 0.0 (TAT
#     ca loc chat luong bt122 - chua duoc kiem chung lai SAU khi sua loi
#     exit-price nen KHONG con co so tin cay; logic vao lenh hien khop
#     CHINH XAC voi ham gen_trades_for_coin() dung trong backtest, khong con
#     sai lech gia live vs backtest).
# DIEU KIEN VAO LENH (evaluate_m13_trend_donchian(), CHI can H4, khong can
# M15/M5 nhu M11/M12):
#   1) LONG: dong cua H4 vuot dinh M13_ENTRY_LOOKBACK nen H4 truoc do (KHONG
#      tinh nen hien tai), SHORT doi xung (vuot day) - M13_BREAKOUT_MARGIN_PCT
#      de o 0 mac dinh (co the tang lai neu muon loc breakout "gia").
#   2) (TUY CHON, mac dinh TAT) Volume nen breakout >= M13_VOL_MULT x TB20
#      nen H4 - chi ap dung neu M13_VOL_MULT > 0.
#   3) ATR(14,H4) > 0 (co du du lieu tinh bien dong).
# SL ban dau = entry -/+ M13_ATR_STOP_MULT x ATR14(H4). KHONG co TP co dinh
# - trailing=True, _monitor_cycle() tu dong SIET SL moi M13_TRAIL_CHECK_SEC
# giay theo kenh Donchian HEP hon M13_TRAIL_EXIT_LEN nen H4 (_trail_check()),
# CONG THEM breakeven-stop: mot khi lai >= M13_BREAKEVEN_R_MULT lan R, SL
# khong bao gio te hon gia vao lenh nua (xem _trail_check() - giam rui ro
# "tra lai" cho cac lenh da co lai ma khong thu hep kenh trailing goc). Size
# theo rui ro co dinh M13_TARGET_RISK_USD (giong M12). Backstop
# M13_MAX_HOLD_HOURS (60 ngay, hiem khi cham toi - trailing thuong dong
# som hon nhieu). M13_MAX_SAME_DIRECTION: gioi han so lenh M13 CUNG HUONG
# (Buy/Sell) mo dong thoi qua nhieu tang - tranh tap trung rui ro khi nhieu
# coin cung breakout mot luc do 1 cu bien dong chung (thuong la BTC).
M13_H4_INTERVAL = os.environ.get("M13_H4_INTERVAL", "240")
M13_ENTRY_LOOKBACK = int(os.environ.get("M13_ENTRY_LOOKBACK", "90"))
M13_EXIT_LOOKBACK = int(os.environ.get("M13_EXIT_LOOKBACK", "10"))    # = M13_TRAIL_EXIT_LEN (kenh thoat trailing)
M13_ATR_STOP_MULT = float(os.environ.get("M13_ATR_STOP_MULT", "2.0"))
M13_BREAKOUT_MARGIN_PCT = float(os.environ.get("M13_BREAKOUT_MARGIN_PCT", "0.0"))
M13_VOL_MULT = float(os.environ.get("M13_VOL_MULT", "0.0"))
M13_TARGET_RISK_USD = float(os.environ.get("M13_TARGET_RISK_USD", "5.0"))
M13_MAX_HOLD_HOURS = float(os.environ.get("M13_MAX_HOLD_HOURS", str(60 * 24)))
M13_TRAIL_EXIT_LEN = M13_EXIT_LOOKBACK          # dung 1 gia tri DUY NHAT cho ca entry-side check lan trailing engine
M13_TRAIL_CHECK_SEC = float(os.environ.get("M13_TRAIL_CHECK_SEC", "300"))  # 5 phut - H4 khong can kiem tra day nhu M10 (M15)
M13_SLOTS = int(os.environ.get("M13_SLOTS", "2"))
M13_BREAKEVEN_R_MULT = float(os.environ.get("M13_BREAKEVEN_R_MULT", "1.0"))
M13_MAX_SAME_DIRECTION = int(os.environ.get("M13_MAX_SAME_DIRECTION", "2"))
# 19/08/2026 (THEM theo yeu cau nguoi dung "trên Bybit bể coin lớn hơn nên
# bot cần phải có bộ lọc có thể chọn lọc coin cho M13"): backtest M13 (d24m_/
# top20_) kiem chung tren coin CO LICH SU DAI (1-2 nam), nhung Bybit thuc te
# co RAT NHIEU coin moi list bien dong bat thuong (vd BTWUSDT chi ~75 ngay
# da vao lenh Demo thuc te 19/08) khong duoc dai dien trong mau kiem chung -
# loai coin qua moi truoc khi cho M13 xet tin hieu, xem get_listing_days()
# + _make_scan_fn_m13(). 180 ngay (~6 thang) la muc san toi thieu hop ly,
# van thap hon nhieu so voi 2 nam cua d24m_ nhung du loai cac coin "vua bom"
# nhu BTWUSDT/SNXXUSDT/CAPUSDT da gap.
M13_MIN_LISTING_DAYS = float(os.environ.get("M13_MIN_LISTING_DAYS", "180"))
# 19/08/2026 (THEM theo yeu cau nguoi dung "chia khối lượng ra 2 lần để
# vào, 1 lần vào ngay khi nến breakout và 1 để ở biên - để chắc chắn K miss
# lệnh cũng như bị entry xấu" - da kiem chung bt163/bt164 trong scratchpad):
# CHIA rui ro M13_TARGET_RISK_USD lam 2 "chan":
#   - Chan A (M13_SPLIT_ENTRY_RATIO, mac dinh 30%): vao NGAY o nen H4 ke
#     tiep sau breakout - giong co che cu, dam bao KHONG BAO GIO miss lenh
#     du gia co hoi ve hay khong.
#   - Chan B (phan con lai, 70%): dat cho san tai DUNG bien Donchian vua bi
#     pha (M13_RETEST_TOLERANCE_PCT dung sai) - CHI khop neu gia quay lai
#     trong M13_RETEST_WINDOW_BARS nen H4 (~80h o gia tri mac dinh 20) TRUOC
#     khi vi the da thoat qua SL/trailing. Neu khong hoi ve, Chan B khong
#     bao gio khop - vi the chi con Chan A (rui ro nho hon, khong sao).
# Kiem chung tren CA d24m_/top20_/d1y_: PnL/MaxDD/winrate deu tot hon 100%
# vao ngay (baseline) o MOI ty le chia da thu, so lenh giu NGUYEN (khong bao
# gio bo lo breakout) - xem bt163/bt164. 30/70 la diem can bang nguoi dung
# chon (khong qua nghieng ve Chan B, van giu Chan A "chac" o muc dang ke).
M13_SPLIT_ENTRY_RATIO = float(os.environ.get("M13_SPLIT_ENTRY_RATIO", "0.3"))
M13_RETEST_WINDOW_BARS = int(os.environ.get("M13_RETEST_WINDOW_BARS", "20"))
M13_RETEST_TOLERANCE_PCT = float(os.environ.get("M13_RETEST_TOLERANCE_PCT", "0.01"))

# ---- M14 - Momentum Breakout tren coin bien dong TANG MANH NHAT (20/08/2026,
# THAY THE M13 theo yeu cau truc tiep nguoi dung "TẮT M13 Ở CẢ 2 BOT VÀ THAY
# BẰNG M14 NÀY") - xem giai thich day du + ket qua backtest (bt169-175 trong
# scratchpad) trong hoi thoai. Y tuong: quet TOP M14_TOP_N_MOMENTUM coin dang
# BIEN DONG TANG MANH NHAT tai chinh thoi diem quet (dung % thay doi 24h co
# san tu get_top_movers(), da sap xep san giam dan - PROXY cho momentum thoi
# gian thuc, re hon nhieu so voi tinh rieng % 4h qua nhieu lenh kline nhu
# backtest), CHI vao lenh Donchian breakout M15 (M14_ENTRY_LOOKBACK nen)
# TRONG so cac coin do, CHI LONG (khong Short). SL = ATR14(M15) x
# M14_ATR_STOP_MULT, TP = entry + M14_RR x risk (RR co dinh, KHONG trailing -
# dung LAI he thong TP/SL don gian co san cho M1-M9, qua max_risk_usd +
# tp1_r_mult/close_frac=1.0, TU DONG tinh phi giao dich vao SL qua _qty_for_
# risk() - xem run_cycle()). Backtest (1 tuan tang manh nhat gan day, top 10
# coin THUC quet tren toan Bybit, khong hindsight): wr=45.0%, MaxDD=$16.38 -
# CHUA kiem chung qua nhieu tuan/TR-VA-HO nhu M12/M13, la thu nghiem quy mo
# nho ban dau.
M14_ENTRY_INTERVAL = os.environ.get("M14_ENTRY_INTERVAL", "15")   # M15
M14_ENTRY_LOOKBACK = int(os.environ.get("M14_ENTRY_LOOKBACK", "20"))
M14_ATR_STOP_MULT = float(os.environ.get("M14_ATR_STOP_MULT", "1.5"))
# 20/08/2026 (HA tu 2.0 -> 1.5 theo yeu cau nguoi dung, di kem co che
# "SHOTGUN" duoi - xem bt181/183 trong scratchpad): RR thap hon bu lai
# winrate, ket hop shotgun cho ket qua tot nhat trong moi phuong an da thu.
M14_RR = float(os.environ.get("M14_RR", "2.0"))
M14_TOP_N_MOMENTUM = int(os.environ.get("M14_TOP_N_MOMENTUM", "10"))
# 20/08/2026 (BO LOC 15+15 - theo yeu cau truc tiep nguoi dung "thay đổi bộ
# lọc như sau: 15 coin top 1 và 15 coin có biến động mạnh nhất trong 1h",
# xac nhan qua AskUserQuestion "15 (24h) + 15 (1h) = 30"): thay vi CHI quet
# M14_TOP_N_MOMENTUM coin xep hang theo % 24h, gio HOP NHAT 2 nhom - M14_
# TOP_N_24H coin dau bang theo % 24h (nhu truoc) VA M14_TOP_N_1H coin dau
# bang theo % 1h RIENG (prevPrice1h co san tu get_tickers(), KHONG ton them
# API) - bat duoc ca xu huong ca ngay LAN cu bien dong manh vua xay ra trong
# gio gan nhat ma % 24h co the chua phan anh kip. Xem _m14_scan_cache_worker().
M14_TOP_N_24H = int(os.environ.get("M14_TOP_N_24H", "15"))
M14_TOP_N_1H = int(os.environ.get("M14_TOP_N_1H", "15"))
# 20/08/2026 (theo yeu cau truc tiep nguoi dung "sửa bộ lọc 15 coin biến
# động mạnh trong một giờ nhưng 24h vẫn phải dương không" - da sua lai tu
# "12h" theo dinh chinh cua nguoi dung "24h không phải 12"): bang "top theo
# 1h" CHI nhan coin co % thay doi 24h (pcnt, DA CO SAN tu get_top_movers(),
# KHONG can goi API rieng) > 0 - tranh chon coin dang "bat lai" ngan han
# (1h) TRONG 1 xu huong giam ca ngay (vi du coin am 20% trong 24h nhung vua
# tang manh trong 1h gan nhat - khong phai muc tieu tot cho chien luoc Long
# theo dong momentum).
M14_TARGET_RISK_USD = float(os.environ.get("M14_TARGET_RISK_USD", "1.0"))
M14_MAX_HOLD_HOURS = float(os.environ.get("M14_MAX_HOLD_HOURS", "12"))
# 20/08/2026 (SHOTGUN - theo yeu cau nguoi dung "bot nên limit nhiều lệnh
# hơn là 6 khi những lệnh khác khớp thì hủy limit những lệnh còn lại", da
# kiem chung bt183 trong scratchpad): TACH RIENG so LUONG theo doi/dat lenh
# cho hoi (M14_SLOTS, tang len de "quang luoi rong" tren nhieu coin cung
# luc, KHONG con dong nghia voi so vi the mo toi da nua) khoi so VI THE MO
# THUC SU toi da (M14_MAX_OPEN_POSITIONS, gia tri cu cua M14_SLOTS truoc
# day). Khi du M14_MAX_OPEN_POSITIONS vi the dang mo, CAC LENH CHO HOI con
# dang treo (chua khop) BI HUY chu dong (xem _wait_m14_retest_and_monitor())
# va KHONG dat lenh moi (xem run_cycle_m14_retest()) cho toi khi co vi the
# dong bot ra. Ket qua kiem chung (dung dung boi canh 6 vi the mo cua LIVE):
# n=222->339 (+53%), winrate 51.8%->59.3%, PnL $99.97->$132.07 (+32%),
# MaxDD $8.54->$11.19 (+31%, danh doi chap nhan duoc).
M14_SLOTS = int(os.environ.get("M14_SLOTS", "5"))
M14_MAX_OPEN_POSITIONS = int(os.environ.get("M14_MAX_OPEN_POSITIONS", "5"))
# 20/08/2026 (THEM theo yeu cau nguoi dung "nếu để giá quay lại test hỗ trợ
# 10-20 nến M5 gần nhất để Long thì sao" - da kiem chung bt178 trong
# scratchpad): THAY VI vao Long NGAY khi breakout M15 (duoi gia), CHO gia
# hoi ve muc HO TRO (day thap nhat cua M14_M5_SUPPORT_LOOKBACK nen M5 gan
# nhat TRUOC luc breakout) trong toi da M14_M5_RETEST_WINDOW_BARS nen M5,
# roi moi vao Long tai do (dat Limit GTC cho san, KHONG phai IOC duoi gia).
# Neu khong hoi ve trong cua so, BO QUA tin hieu do (RETEST_EXPIRED, khong
# tinh la loi). Ket qua kiem chung (1 tuan tang manh nhat, top 20 coin THUC
# quet toan Bybit): winrate 43.9% -> 54.7% (+10.8 diem%), PnL gan nhu khong
# doi ($159.74 -> $154.97) du chi con 44% so lenh, MaxDD giam gan mot nua
# ($18.23 -> $9.49) - xem run_cycle_m14_retest() + _make_scan_fn_m14().
M14_M5_SUPPORT_LOOKBACK = int(os.environ.get("M14_M5_SUPPORT_LOOKBACK", "10"))
M14_M5_RETEST_WINDOW_BARS = int(os.environ.get("M14_M5_RETEST_WINDOW_BARS", "48"))  # 48x5p = 4h
# 20/08/2026 (CACHE QUET DUNG CHUNG - theo yeu cau nguoi dung "nếu nâng lệnh
# chờ lên 20 mà k bị quá tải thì có được không"): nguyen nhan that su cua
# loi API Rate Limit khi tang M14_SLOTS KHONG PHAI so luong lenh cho, ma do
# MOI luong tu fetch klines RIENG cho CA top M14_TOP_N_MOMENTUM coin (12-20
# luong x 20 coin = qua nhieu goi API kline trung lap gan nhu cung luc). Gio
# CHI 1 luong nen (_m14_scan_cache_worker) quet + fetch klines 1 LAN moi
# M14_CACHE_REFRESH_SEC giay, luu vao cache dung chung; CAC luong tier14_*
# CHI DOC cache (_make_scan_fn_m14) thay vi tu fetch - giam ~90% goi API
# kline DU M14_SLOTS bao nhieu (tach hoan toan so luong "quang luoi" khoi
# tai API).
M14_CACHE_REFRESH_SEC = float(os.environ.get("M14_CACHE_REFRESH_SEC", "15"))

# 20/08/2026 (M14-TOP3 - CO CHE PHU, theo yeu cau truc tiep nguoi dung "thêm
# điều kiện 3 coin top tăng trưởng 24H dời lệnh mỗi 5 phút, không cần
# breakout"): THEM (KHONG thay the) 3 luong RIENG, CHI xet M14_TOP3_N coin
# dau bang % 24h (candidates[:N] tu get_top_movers(), da sap xep san) - BO
# QUA hoan toan dieu kien breakout Donchian M15 (evaluate_m14_top3_no_
# breakout()), CHI can ATR hop le. Entry = muc ho tro M5 (day thap nhat
# M14_M5_SUPPORT_LOOKBACK nen M5) nhung TINH LAI + DOI lenh (huy + dat lai)
# moi M14_TOP3_MOVE_EVERY_SEC giay neu muc thay doi, toi da M14_M5_RETEST_
# WINDOW_BARS*5*60 giay (dung chung window voi co che chinh). Kiem chung
# bt188 tren 4 tuan du lieu that (120 coin-tuan, dung dung cau hinh live):
# THEM co che nay lam n=1477->2328 (+58%), PnL $313.50->$493.29 (+57%),
# winrate 59.1%->58.2% (gan nhu khong doi), MaxDD TONG $19.48 THAP HON ca
# baseline rieng $20.52 (2 dong lenh khong trung dinh rui ro cung luc).
M14_TOP3_N = int(os.environ.get("M14_TOP3_N", "3"))
# 23/08/2026 (THAY DOI pool ung vien theo yeu cau truc tiep nguoi dung
# "sử dụng bộ lọc mới 5 coin top 1 24h và 2 coin top 1 1h về xu hướng
# tăng" - xac nhan qua cau hoi truoc do): THAY the pool "TOP M14_TOP3_N
# coin thuan tuy theo %1h" bang HOP NHAT 2 bang: top M14_TOP3_N_24H coin
# theo % 24h + top M14_TOP3_N_1H coin theo % 1h (CHI xet trong so coin
# con dang tang 24h, giong M14_TOP_N_1H cua co che chinh) - khu trung neu
# 1 coin lot ca 2 bang. Toi da M14_TOP3_N_24H + M14_TOP3_N_1H = 7 coin
# ung vien (M14_TOP3_SLOTS cung nang len 7 de phu het pool - xem .env).
M14_TOP3_N_24H = int(os.environ.get("M14_TOP3_N_24H", "5"))
M14_TOP3_N_1H = int(os.environ.get("M14_TOP3_N_1H", "2"))
M14_TOP3_SLOTS = int(os.environ.get("M14_TOP3_SLOTS", "3"))
M14_TOP3_MOVE_EVERY_SEC = float(os.environ.get("M14_TOP3_MOVE_EVERY_SEC", "300"))  # 5 phut
# 20/08/2026 (TACH RIENG theo yeu cau truc tiep nguoi dung "Tiêng top3 coin
# biến động chỉ 5p k cần 1 tiếng"): window cho lenh M14-TOP3 KHONG con dung
# chung M14_M5_RETEST_WINDOW_BARS (1h, danh cho co che chinh) nua - rieng
# rung, mac dinh CHI 5 phut (= M14_TOP3_MOVE_EVERY_SEC). Qua han ma khong
# khop, huy lenh NGAY va quet lai coin moi/tuoi hon.
M14_TOP3_WINDOW_SEC = float(os.environ.get("M14_TOP3_WINDOW_SEC", "300"))  # 5 phut
# 20/08/2026 (TACH RIENG theo yeu cau truc tiep nguoi dung "tăng sl lên 1$
# thay vì 0.5$" cho rieng co che TOP3/TOP5 - KHONG dung chung M14_TARGET_
# RISK_USD voi co che chinh nua, de co the chinh rui ro rieng cho tung
# co che).
M14_TOP3_TARGET_RISK_USD = float(os.environ.get("M14_TOP3_TARGET_RISK_USD", "1.0"))
# 23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "Thêm điều kiện cho
# bot: nếu vốn 410$ thì dừng. Vốn dưới 435 thì 1r 0.5$ vốn trên 435 thì 1r
# 1$" - THAY THE co che dung bot THU CONG (assistant tu kill process khi
# thay so du <= nguong) bang CO CHE TU DONG trong chinh code: (1)
# DailyRiskGuard.trading_allowed() se tra ve False (dung mo lenh MOI, giu
# nguyen lenh dang mo tu bao ve qua SL/TP that) khi so du kha dung <=
# M14_TOP3_BALANCE_STOP_USD; (2) rui ro moi lenh (1R) tu dong doi theo so
# du hien tai qua _get_dynamic_m14_top3_risk_usd() - duoi nguong thi dung
# M14_TOP3_RISK_LOW_USD, tu nguong tro len dung M14_TOP3_RISK_HIGH_USD -
# THAY THE gia tri tinh cua M14_TOP3_TARGET_RISK_USD o tren (bien nay gio
# CHI con la fallback neu khong lay duoc so du).
M14_TOP3_BALANCE_STOP_USD = float(os.environ.get("M14_TOP3_BALANCE_STOP_USD", "410"))
M14_TOP3_RISK_BALANCE_THRESHOLD = float(os.environ.get("M14_TOP3_RISK_BALANCE_THRESHOLD", "435"))
M14_TOP3_RISK_LOW_USD = float(os.environ.get("M14_TOP3_RISK_LOW_USD", "0.5"))
M14_TOP3_RISK_HIGH_USD = float(os.environ.get("M14_TOP3_RISK_HIGH_USD", "1.0"))
# 23/08/2026 (TAT theo yeu cau truc tiep nguoi dung "Sl 1$ bất kể vốn bao
# nhiêu và không bao giờ dừng" - DAO NGUOC yeu cau truoc do trong CUNG
# ngay). Khi = false: (1) rui ro moi lenh LUON co dinh = M14_TOP3_TARGET_
# RISK_USD (khong con doi theo so du), (2) DailyRiskGuard.trading_allowed()
# BO QUA hoan toan kiem tra M14_TOP3_BALANCE_STOP_USD (khong bao gio tu
# dung vi ly do so du thap). Giu lai TOAN BO code/bien phia tren (khong
# xoa) de de bat lai sau nay neu can.
M14_TOP3_ENABLE_DYNAMIC_RISK_STOP = os.environ.get("M14_TOP3_ENABLE_DYNAMIC_RISK_STOP", "false").strip().lower() in ("1", "true", "yes")
# 21/08/2026 (TACH RIENG theo yeu cau truc tiep nguoi dung "vẫn giữ 1:1.2
# nhưng giảm hành trình từ entry tới TP và SL" cho rieng TOP3/TOP5 - KHONG
# dung chung M14_ATR_STOP_MULT voi co che chinh nua). Kiem chung bt199 tren
# 4 tuan du lieu that (RR=1.2 giu nguyen, chi doi ATR_MULT): 0.75 cho PnL
# TONG $1102.85 (so voi $744.79 o 1.5 hien tai), MaxDD $23.54 - nguoi dung
# chon 0.75 (an toan hon 0.5 - SL qua sat de bi truot gia/quet rau nen).
M14_TOP3_ATR_STOP_MULT = float(os.environ.get("M14_TOP3_ATR_STOP_MULT", "0.75"))
# 21/08/2026 (THEM theo yeu cau truc tiep nguoi dung "cơ chế lọc phương án
# B" - xem AskUserQuestion da chon B trong so 3 phuong an test o bt200):
# CHI vao lenh TOP3/TOP5 khi gia dong cua M5 (nen da dong gan nhat) > EMA20
# tren M5 (xu huong tang). Neu tut xuong duoi EMA20 (xu huong giam), CHAN
# vao lenh moi (va HUY lenh cho dang doi khop) cho toi khi gia dong cua
# quay lai tren EMA20 ("co dao chieu") - vi kiem tra lai MOI lan (entry +
# moi lan doi gia), tu dong cho phep vao lenh LIEN TUC ngay khi dieu kien
# con dung, KHONG can them cooldown gi khac. Kiem chung bt200: PnL TOP5
# $234.13->$285.51 (+22%), winrate 54.7%->62.1%, MaxDD $16.32->$9.06 (-44%).
M14_TOP3_TREND_EMA_PERIOD = int(os.environ.get("M14_TOP3_TREND_EMA_PERIOD", "20"))
# 22/08/2026 (THEM bo loc thi truong CHUNG theo yeu cau truc tiep nguoi dung
# "hãy dùng m15 cho bot" sau khi backtest bt234/bt236/bt237: mo phong toan
# thi truong (314 lenh, dung cau hinh live) cho thay loc BTC M5/M15/H1/H4
# gan nhu KHONG cai thien wr/MaxDD (chi cat bot lenh); NHUNG doi chieu tren
# 441 LENH THAT da dong (20-22/08, nhieu cau hinh cu lan lon) lai cho thay
# M5/M15 co chenh lech wr 5-7 diem% co loi khi BTC dang tang (H1/H4 khong
# chenh lech). Da bao ro 2 nguon du lieu chua thong nhat hoan toan, nguoi
# dung van chon trien khai M15. CHI Long khi BTC dong cua M15 > EMA20 M15
# (dung chung EMA period voi loc M5 tren tung coin) - xem _get_btc_m15_
# trend() + _compute_m5_support_and_trend() duoi.
M14_TOP3_REQUIRE_BTC_M15_TREND = os.environ.get("M14_TOP3_REQUIRE_BTC_M15_TREND", "false").strip().lower() in ("1", "true", "yes")
# 24/08/2026 (THAY THE loc BTC M5 o tren theo yeu cau truc tiep nguoi dung
# "m5 m15 đồng pha tăng và h1 đang xanh thì long điều kiện là long khi h4
# btc xanh" - da backtest tren 105 coin/4.5 ngay (toan bo lich su bot): 352
# tin hieu, wr 54.5%, TongR +110.11 (tot hon ro ret ban truoc: 250 tin
# hieu, wr 55.6%, TongR +69.87). Long CHI khi nen H1 CUA CHINH coin dang
# HINH THANH la nen xanh (dong cua hien tai > mo cua nen do) VA nen H4 CUA
# BTC dang hinh thanh la nen xanh - xem _get_symbol_h1_current_green()/
# _get_btc_h4_current_green() duoi.
M14_TOP3_REQUIRE_H1_CANDLE_GREEN = os.environ.get("M14_TOP3_REQUIRE_H1_CANDLE_GREEN", "true").strip().lower() in ("1", "true", "yes")
# 24/08/2026 (DOI tu H4 sang H1 theo yeu cau truc tiep nguoi dung "đổi lại
# lọc 1h btc xanh thay vì h4" - xem _get_btc_h1_current_green() duoi, dung
# gia BTC HIEN TAI so voi mo cua nen H1 BTC dang hinh thanh, thay vi H4).
M14_TOP3_REQUIRE_BTC_H1_GREEN = os.environ.get("M14_TOP3_REQUIRE_BTC_H1_GREEN", "true").strip().lower() in ("1", "true", "yes")
# 22/08/2026 (SUA tu 20 -> 15 theo yeu cau truc tiep nguoi dung "có" sau khi
# do luoi 1-EMA 5->60 buoc 5, bt239: EMA15 cho win rate CAO NHAT tren CA 2
# nguon du lieu - mo phong ngoai (79.4% vs 78.9% o EMA20) VA 441 lenh that
# da dong (45.9% vs 45.0% o EMA20), PnL cung tot hon ca 2 phia ($226.82 vs
# $222.37 ngoai; -$30.42 vs -$36.07 that). EMA cang lon (40+) cang bao hoa
# ve "luon tang" (giong H1/H4), mat tac dung loc.
M14_TOP3_BTC_M15_EMA_PERIOD = int(os.environ.get("M14_TOP3_BTC_M15_EMA_PERIOD", "15"))
# 22/08/2026 (THEM bo loc CHAT LUONG rieng tung coin theo yeu cau truc tiep
# nguoi dung "M5 EMA15 + M15 (SMA34>EMA89 & close>SMA34) back test lại cả
# dữ liệu ở ngoài" roi "hãy thay đổi bộ lọc để lệnh chất lượng hơn" - xem
# bt257 (kiem chung CA r3d_ 3.3 ngay VA ext30_ 30 ngay): mau lon (30 ngay,
# 867->489 lenh) cho wr 97.0%->98.6% (+1.6 diem%), avg/lenh $3.56->$4.04
# (+13.5%), danh doi mat 44% so lenh + 36% tong PnL (mau nho 3.3 ngay gan
# nhu khong doi). MaxDD KHONG doi o ca 4 truong hop ($2.73) - bo loc nay
# nang chat luong TRUNG BINH tung lenh, KHONG giam duoc rui ro toi te nhat.
# Dieu kien: tren M15 CUA CHINH COIN dang xet (KHAC voi loc BTC M15 o
# tren) - SMA34 phai > EMA89 (dong pha xu huong trung/dai han) VA gia dong
# cua M15 phai > SMA34 (gia dang tren duong trung binh trung han).
M14_TOP3_REQUIRE_M15_MA_ALIGNMENT = os.environ.get("M14_TOP3_REQUIRE_M15_MA_ALIGNMENT", "true").strip().lower() in ("1", "true", "yes")
M14_TOP3_M15_SMA_PERIOD = int(os.environ.get("M14_TOP3_M15_SMA_PERIOD", "34"))
M14_TOP3_M15_EMA_PERIOD = int(os.environ.get("M14_TOP3_M15_EMA_PERIOD", "89"))
# 23/08/2026 (SUA theo yeu cau truc tiep nguoi dung "Ema34 k phải sma34"):
# duong 34 ky tren TINH BANG EMA (khong phai SMA nhu backtest bt257 ban
# dau) - xem _get_m15_ma_alignment(). Bien M14_TOP3_M15_SMA_PERIOD GIU
# NGUYEN TEN (chi la chu ky 34, khong phai loai duong trung binh) de
# khong can doi .env.
# 23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "sửa lại bot theo cấu
# hình chỉ báo hiện tại... thêm điều kiện không vào khi h4 hiện tại đang
# đỏ" - khop voi ban Pine dang dung): KHONG vao lenh neu nen H4 CUA CHINH
# coin dang xet dang HINH THANH (chua dong) la nen GIAM (dong cua hien tai
# < mo cua). Xem _get_h4_current_red() duoi.
M14_TOP3_REQUIRE_H4_NOT_RED = os.environ.get("M14_TOP3_REQUIRE_H4_NOT_RED", "true").strip().lower() in ("1", "true", "yes")
# 23/08/2026 (THEM "loc tho" theo yeu cau truc tiep nguoi dung "không vào
# lệnh nếu h1 hoặc h4 trước đó đóng nến có râu trên dài hơn thân nến" - xem
# _get_upper_wick_dominant()). KHONG vao lenh neu nen H1 HOAC H4 DA DONG gan
# nhat co rau tren (high - max(open,close)) dai hon than (|close-open|). DA
# backtest tren 420 lenh that (loc lam KEM hon: giu-lenh wr 39.2% vs blocked
# 44.8%) VA 1458 tin hieu doc lap 30 coin/45 ngay (loc CAI THIEN: R trung
# binh 0.161->0.224 khi giu lenh khong bi chan) - 2 nguon MAU THUAN nhau,
# nguoi dung CHU DONG chon trien khai du da duoc bao ro ca 2 chieu ket qua.
M14_TOP3_REQUIRE_NO_UPPER_WICK = os.environ.get("M14_TOP3_REQUIRE_NO_UPPER_WICK", "true").strip().lower() in ("1", "true", "yes")
# 21/08/2026 (TACH RIENG theo yeu cau truc tiep nguoi dung "ngoại trừ TOP 5
# ra thì đổi R:R thành 1:1.5" - M14_RR (co che chinh) doi thanh 1.5, TOP5
# GIU NGUYEN 1.2 qua bien rieng nay). Kiem chung bt204 tren ca 2 tap du
# lieu: tap tune (gw+lw1-3) RR=1.5 cho PnL co che chinh cao hon ($553.05 vs
# $510.66 o 1.2, MaxDD tot hon $9.45 vs $10.47) NHUNG winrate thap hon
# (59.6% vs 64.9%); tap kiem chung ngoai mau (vw1/vw2) lai cho ket qua
# NGUOC LAI - PnL thap hon nhe ($248.26 vs $257.97), MaxDD kem hon ($10.88
# vs $8.40) - KHONG nhat quan nhu cac thay doi truoc (vd ATR_MULT TOP5).
# Da bao ro cho nguoi dung truoc khi trien khai, van thuc hien theo dung
# yeu cau truc tiep.
M14_TOP3_RR = float(os.environ.get("M14_TOP3_RR", "1.2"))
# 21/08/2026 (THEM theo yeu cau truc tiep nguoi dung "ở những điểm entry
# hiện tại của bot thay vì long thì hãy short, tôi muốn thử nghiệm" - sau
# khi CANH BAO RO bt213 cho thay dao nguoc huong tai chinh cac diem entry
# nay (coin dang tang manh top-5 1h, xu huong M5 tang, nen tang xac nhan
# luc mua) cho ket qua RAT XAU: wr chi 19-23%, PnL am sau ($-1288/$-550
# tren 2 tap du lieu), MaxDD VUOT CA von hien co (~$400) - nguoi dung VAN
# CHON trien khai LIVE (tien that) sau khi duoc canh bao va xac nhan qua
# AskUserQuestion. Mac dinh TAT (False) - CHI bat khi nguoi dung muon thu
# nghiem, de mac dinh an toan cho code dung chung.
M14_TOP3_REVERSE_SHORT = os.environ.get("M14_TOP3_REVERSE_SHORT", "false").strip().lower() == "true"
# 22/08/2026 (THEM loc PULLBACK + TRAILING-TP cho TOP5 - "Phuong an 3" theo
# yeu cau truc tiep nguoi dung, sau khi phan tich nguyen nhan chuoi thua dem
# 21-22/08 khien von tu ~$410 xuong ~$348 (xem scratchpad analyze_yesterday.py):
# KHONG phai loi code - loss/win size deu dung nhu thiet ke, van de la RR
# thuc te sau phi (~1:0.94) can win rate hoa von >=51.65% nhung win rate
# thuc te chi 43.1% (353 lenh). Phan tich sau (analyze_peak_signal.py) phat
# hien: lenh vao SAT DINH gan nhat (dinh hinh thanh trong vai nen M5 truoc
# do, gia CHUA kip pullback that) co win rate RAT THAP (20-27%), trong khi
# lenh da pullback >=1-2% tu dinh co win rate 50-56%.
#
# (1) LOC PULLBACK: chan vao lenh neu gia hien tai chua giam >=M14_TOP3_MIN_
# PULLBACK_PCT% so voi dinh cao nhat trong M14_TOP3_PULLBACK_LOOKBACK nen M5
# gan nhat - tranh mua ngay tai/gan dinh con nong.
#
# (2) TRAILING-TP: thay TP co dinh 1.2R bang co che khoa hoa von tai +
# M14_TOP3_TRAIL_TRIGGER_R x R, sau do SL bam theo dinh gia moi (giu lai
# M14_TOP3_TRAIL_FRAC ty le loi nhuan da dat duoc so voi dinh) - de loi
# chay thay vi chot cung 1.2R.
#
# KIEM CHUNG (bt_combined.py, mo phong LAI tren CHINH 328 lenh THAT da chay,
# entry/SL giu nguyen tu log that, KHONG nhin truoc tuong lai): mo phong
# baseline (khong loc, RR=1.2) cho ra 44.0%/-$34.18, RAT GAN voi ket qua
# THAT da xay ra (43.1%/-$65.37) - xac nhan phuong phap mo phong dang tin
# cay. Ket hop CA HAI co che tren (loc pullback>=2% + trailing) cho ra
# 83.0% win rate, PnL +$923.59, MaxDD chi $2.18 (so voi -$34.18/$65.27 khi
# khong ap dung gi). CANH BAO: mau chi 2 ngay (147 lenh sau loc), PnL muc
# nay co the bi vai lenh "an to" hiem gap phong dai - CAN THEO DOI SAT khi
# vua trien khai LIVE, chua nen coi day la ky vong on dinh dai han.
M14_TOP3_MIN_PULLBACK_PCT = float(os.environ.get("M14_TOP3_MIN_PULLBACK_PCT", "2.0"))
M14_TOP3_PULLBACK_LOOKBACK = int(os.environ.get("M14_TOP3_PULLBACK_LOOKBACK", "40"))  # so nen M5 nhin lai tim dinh
M14_TOP3_USE_TRAILING = os.environ.get("M14_TOP3_USE_TRAILING", "true").strip().lower() == "true"
M14_TOP3_TRAIL_TRIGGER_R = float(os.environ.get("M14_TOP3_TRAIL_TRIGGER_R", "1.0"))
M14_TOP3_TRAIL_LOCK_R = float(os.environ.get("M14_TOP3_TRAIL_LOCK_R", "0.0"))  # 0 = hoa von
M14_TOP3_TRAIL_FRAC = float(os.environ.get("M14_TOP3_TRAIL_FRAC", "0.5"))  # giu lai 50% loi nhuan dinh
M14_TOP3_TRAIL_CHECK_SEC = float(os.environ.get("M14_TOP3_TRAIL_CHECK_SEC", "20"))
# 23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "Thay đổi bot trailing
# giá 0.5%" - xem giai thich day du + so lieu do tham so 50 phuong an tai
# block xu ly "top3_chandelier" trong _monitor_cycle(). SL = dinh gia x (1 -
# M14_TOP3_TRAIL_PCT%) cho Long - THAY THE HOAN TOAN co che bac thang theo
# R (M14_TOP3_TRAIL_TRIGGER_R/LOCK_R/FRAC/TIER_* o tren KHONG con duoc doc
# nua, giu lai bien de khong loi neu code khac con tham chieu).
M14_TOP3_TRAIL_PCT = float(os.environ.get("M14_TOP3_TRAIL_PCT", "0.5"))
# 22/08/2026 (TRAIL 2 TANG - theo yeu cau truc tiep nguoi dung sau khi xem
# lenh that MUBARAKUSDT: dinh loi nhuan dat 10.78R nhung chi thoat duoc
# ~4.89R vi M14_TOP3_TRAIL_FRAC=0.5 giu lai CHI 50% loi nhuan dinh cho MOI
# muc R. Backtest (bt220, mo phong CA full-pipeline 105 coin LAN replay
# 328 lenh that) cho thay: bam sat hon (frac thap) TOT hon tren tap full-
# pipeline nhung LAI KEM hon tren tap co cac lenh "an to" that (vi cat
# ngang cac dot hoi gia binh thuong giua chung 1 xu huong dang chay tot).
# GIAI PHAP CAN BANG: GIU NGUYEN M14_TOP3_TRAIL_FRAC=0.5 cho toi khi loi
# nhuan dinh dat M14_TOP3_TRAIL_TIER_THRESHOLD_R (mac dinh 5R) - lenh binh
# thuong (1-3R) van co du khong gian chay nhu truoc; CHI TU 5R tro len moi
# CHUYEN sang M14_TOP3_TRAIL_TIER_FRAC (mac dinh 0.3, bam sat hon) de bao
# ve tot hon phan loi nhuan "an to" vuot troi. Kiem chung bt220: tap full-
# pipeline PnL $58.85->$63.92 (+8.6%), tap 328 lenh that PnL $923.59->
# $895.35 (chi -3.1%, it thiet hai nhat trong cac phuong an bam sat hon
# da thu) - MUBARAKUSDT uoc tinh se chot ~7.55R thay vi 4.89R thuc te.
M14_TOP3_TRAIL_TIER_THRESHOLD_R = float(os.environ.get("M14_TOP3_TRAIL_TIER_THRESHOLD_R", "5.0"))
M14_TOP3_TRAIL_TIER_FRAC = float(os.environ.get("M14_TOP3_TRAIL_TIER_FRAC", "0.3"))
# 22/08/2026 (SL SUPPORT-BASED thay ATR-based - xem giai thich day du tai
# run_cycle_m14_top3_instant() - backtest bt228 tren ca 2 tap du lieu cho
# ket qua vuot troi ro ret so voi ATR_MULT cu).
M14_TOP3_SL_SUPPORT_BUFFER_PCT = float(os.environ.get("M14_TOP3_SL_SUPPORT_BUFFER_PCT", "0.3"))

# ---- M15 - Short Downtrend Resistance Retest (20/08/2026, THEM theo yeu
# cau truc tiep nguoi dung "Thêm cơ chế short top 10 coin downtrend khi quay
# lại đỉnh 10-20 nến 15m vào ngay") ----
# Y tuong: SHORT top M15_BOTTOM_N coin dang GIAM MANH NHAT theo % 24h (proxy
# "downtrend") - khi gia QUAY LAI cham/vuot dinh khang cu (gia CAO NHAT cua
# M15_RESISTANCE_LOOKBACK nen M15 DA DONG truoc do), VAO Short NGAY (IOC,
# giong M3/M4/M6/M8/M11/M12 - dung LAI run_cycle() co san, KHONG can GTC/cho
# hoi nhu M14). SL = dinh + M15_ATR_STOP_MULT x ATR14(M15) (neo tai dinh,
# KHONG phai tai entry thuc te), TP = entry - M15_RR x risk.
# Kiem chung bt189-191 tren 4 tuan du lieu that (120 coin-tuan, 10 vi the mo
# dong thoi): do luoi N=10-50 cho N=20 la diem PnL cao nhat (N<=15 LO nang -
# dinh tinh tu qua it nen de bi false signal). Do tiep RR x ATR_MULT quanh
# N=20: nguoi dung chon "cấu hình tốt nhất tìm được" = ATR_MULT=0.6/RR=1.5
# (n=378, winrate 84.9%, PnL $333.41, MaxDD $3.31) DU DA duoc canh bao SL sat
# dinh (0.6xATR) co the bi anh huong truot gia/spread thuc te nhieu hon
# backtest dua tren nen M1 dong (backtest khong mo phong het noise trong nen).
M15_RESISTANCE_LOOKBACK = int(os.environ.get("M15_RESISTANCE_LOOKBACK", "20"))
M15_ATR_STOP_MULT = float(os.environ.get("M15_ATR_STOP_MULT", "0.6"))
M15_RR = float(os.environ.get("M15_RR", "1.5"))
M15_BOTTOM_N = int(os.environ.get("M15_BOTTOM_N", "10"))
M15_SLOTS = int(os.environ.get("M15_SLOTS", "10"))
M15_TARGET_RISK_USD = float(os.environ.get("M15_TARGET_RISK_USD", "1.0"))
M15_MAX_HOLD_HOURS = float(os.environ.get("M15_MAX_HOLD_HOURS", "12"))
# 20/08/2026 (CACHE QUET DUNG CHUNG tu dau - rut kinh nghiem tu loi Rate
# Limit tung gap voi M14 khi nhieu luong tu fetch rieng): 1 luong DUY NHAT
# quet + fetch klines cho ca M15_BOTTOM_N coin moi M15_CACHE_REFRESH_SEC
# giay, cac luong tier15_* CHI DOC cache (_make_scan_fn_m15()).
M15_CACHE_REFRESH_SEC = float(os.environ.get("M15_CACHE_REFRESH_SEC", "15"))

FEE_TAKER = 0.00055                       # ~0.055% - phi THAT (lenh Limit-IOC "marketable" khop nhu taker)
FEE_MAKER = 0.0002                        # ~0.02% - chi tham khao, bot khong dat lenh cho khop kieu maker


# ================= LOGGING =================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)
log = logging.getLogger("grid_bot")


def send_discord(message: str):
    """Gui thong bao qua Discord Webhook. Bo qua neu chua cau hinh DISCORD_WEBHOOK_URL.

    Discord gioi han 2000 ky tu/tin - tin dai (bao cao tuan/thang) duoc cat
    thanh nhieu tin lien tiep de khong bi loi 400 tu Discord.
    """
    if not DISCORD_WEBHOOK_URL:
        return
    try:
        import requests
        chunk_size = 1900
        chunks = [message[i:i + chunk_size] for i in range(0, len(message), chunk_size)] or [""]
        for chunk in chunks:
            requests.post(DISCORD_WEBHOOK_URL, json={"content": chunk}, timeout=10)
    except Exception as e:
        log.warning("Gui Discord that bai: %s", e)


def _sync_clock_offset(session: HTTP):
    """Do lech gio giua may local va server Bybit (dung endpoint public
    get_server_time, khong can ky) roi PATCH ham tao timestamp cua pybit de
    tu dong bu tru - tranh ErrCode 10002 "invalid request...timestamp" khi
    Windows Time Service chua dong bo NTP (Leap Indicator: not synchronized).
    Day la giai phap tam thoi trong pham vi tien trinh nay; nen dong bo lai
    gio may (Settings > Date & time > Sync now) de xu ly tan goc."""
    try:
        t0 = time.time() * 1000
        resp = session.get_server_time()
        t1 = time.time() * 1000
        server_ms = int(resp["result"]["timeNano"]) / 10**6
        offset_ms = (t0 + t1) / 2 - server_ms  # duong = may local nhanh hon server
    except Exception as e:
        log.warning("Khong do duoc do lech gio voi server Bybit: %s", e)
        return

    if abs(offset_ms) < 300:
        return  # lech khong dang ke, khong can bu

    def _patched_generate_timestamp():
        return int(time.time() * 1000 - offset_ms)

    _pybit_helpers.generate_timestamp = _patched_generate_timestamp
    log.warning(
        "Dong ho he thong lech %+.0fms so voi server Bybit (Windows Time chua dong bo NTP) "
        "- da tu dong bu tru trong request de tranh ErrCode 10002. Nen dong bo lai gio may "
        "(Settings > Date & time > Sync now, hoac w32tm /resync /force voi quyen Admin) "
        "de xu ly tan goc.",
        offset_ms,
    )


_log_csv_lock = threading.Lock()  # 7 tang chay song song co the ghi CSV cung luc


def log_csv(row: Dict):
    """Ghi 1 dong su kien vao CSV log (tao file + header neu chua co)."""
    with _log_csv_lock:
        file_exists = os.path.isfile(LOG_FILE)
        with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(row.keys()))
            if not file_exists:
                writer.writeheader()
            writer.writerow(row)


_trade_events_lock = threading.Lock()


def _log_trade_event(tier_name: str, symbol: str, pnl: float, result: str):
    """Ghi 1 dong JSON rieng (KHONG dung LOG_FILE - xem giai thich tai
    TRADE_EVENTS_FILE dau file) moi khi 1 lenh dong - nguon du lieu SACH,
    de doc lai cho _periodic_report_worker() tong hop bao cao Telegram 1
    tuan/1 thang. Loi ghi file KHONG duoc lam gian doan luong giao dich
    chinh - bat loi, chi log canh bao."""
    try:
        with _trade_events_lock:
            with open(TRADE_EVENTS_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": time.time(), "tier_name": tier_name, "symbol": symbol,
                                     "pnl": pnl, "result": result}) + "\n")
    except Exception as e:
        log.warning("Khong ghi duoc trade_event: %s", e)


def _load_periodic_report_state() -> Dict:
    default = {"last_daily_date": "", "last_weekly_date": "", "last_monthly_date": ""}
    if os.path.isfile(PERIODIC_REPORT_STATE_FILE):
        try:
            with open(PERIODIC_REPORT_STATE_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            default.update(loaded)
        except Exception as e:
            log.warning("Khong doc duoc %s, dung mac dinh: %s", PERIODIC_REPORT_STATE_FILE, e)
    return default


def _save_periodic_report_state(state: Dict):
    try:
        with open(PERIODIC_REPORT_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f)
    except Exception as e:
        log.warning("Khong luu duoc %s: %s", PERIODIC_REPORT_STATE_FILE, e)


def _read_trade_events_since(since_ts: float) -> List[Dict]:
    events = []
    if not os.path.isfile(TRADE_EVENTS_FILE):
        return events
    try:
        with open(TRADE_EVENTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except Exception:
                    continue
                if ev.get("ts", 0) >= since_ts:
                    events.append(ev)
    except Exception as e:
        log.warning("Khong doc duoc %s: %s", TRADE_EVENTS_FILE, e)
    return events


def _format_period_report(title: str, events: List[Dict]) -> str:
    if not events:
        return f"📊 {title}\nKhong co lenh nao dong trong giai doan nay."
    n = len(events)
    wins = [e for e in events if e.get("pnl", 0) > 0]
    losses = [e for e in events if e.get("pnl", 0) < 0]
    total_pnl = sum(e.get("pnl", 0.0) for e in events)
    wr = 100.0 * len(wins) / n if n else 0.0
    lines = [f"📊 {title}", f"Tong: {n} lenh | Win rate: {wr:.1f}% ({len(wins)} thang/{len(losses)} thua) | "
                            f"Tong PnL: {total_pnl:+.2f} USDT"]
    by_tier: Dict[str, List[Dict]] = {}
    for e in events:
        base = str(e.get("tier_name", "?")).split("_")[0]
        by_tier.setdefault(base, []).append(e)
    for base in sorted(by_tier.keys()):
        sub = by_tier[base]
        sub_wins = sum(1 for e in sub if e.get("pnl", 0) > 0)
        sub_pnl = sum(e.get("pnl", 0.0) for e in sub)
        sub_wr = 100.0 * sub_wins / len(sub) if sub else 0.0
        lines.append(f"  {base}: {len(sub)} lenh, wr={sub_wr:.1f}%, PnL={sub_pnl:+.2f}")
    return "\n".join(lines)


def _periodic_report_worker():
    """Thread nen DOC LAP (khong anh huong luong giao dich chinh neu loi) -
    30/08/2026 (SUA LAI HOAN TOAN theo yeu cau truc tiep nguoi dung "sửa lại
    thông báo telegram. thông báo vào 12h trưa mỗi ngày tổng lệnh trong vòng
    24H. cuối tuần tổng kết vào chủ nhật và tổng kết vào cuối tháng" - THAY
    THE co che "lap lai moi 7/30 ngay tinh tu luc bot khoi dong lan dau" cu
    (khong bam theo lich THAT) bang lich THAT, dua tren gio HE THONG (dia
    phuong, KHONG phai UTC):
      - MOI NGAY, tu 12:00 trua tro di: gui BAO CAO 24H (lenh dong trong 24
        gio gan nhat).
      - RIENG CHU NHAT (weekday()==6): THEM 1 bao cao TUAN (7 ngay gan nhat),
        gui CUNG luc voi bao cao 24H cua ngay hom do.
      - RIENG NGAY CUOI CUNG cua thang (xac dinh qua calendar.monthrange):
        THEM 1 bao cao THANG (tu ngay 1 thang nay den hien tai).
    Doc du lieu tu TRADE_EVENTS_FILE (ghi boi _log_trade_event() moi khi 1
    lenh dong). State (ngay da gui gan nhat cho tung loai) LUU LAI
    (PERIODIC_REPORT_STATE_FILE) - tranh gui 2 lan trong cung 1 ngay/tuan/
    thang neu bot restart nhieu lan trong ngay."""
    state = _load_periodic_report_state()
    log.info("[PeriodicReport] Da gui gan nhat: 24h=%s tuan=%s thang=%s",
              state.get("last_daily_date") or "(chua gui)",
              state.get("last_weekly_date") or "(chua gui)",
              state.get("last_monthly_date") or "(chua gui)")
    while True:
        try:
            now_local = datetime.now()
            today_str = now_local.strftime("%Y-%m-%d")
            if now_local.hour >= 12 and state.get("last_daily_date") != today_str:
                since = time.time() - 86400.0
                events = _read_trade_events_since(since)
                send_discord(_format_period_report(f"BAO CAO 24H ({today_str})", events))
                state["last_daily_date"] = today_str
                _save_periodic_report_state(state)

                if now_local.weekday() == 6 and state.get("last_weekly_date") != today_str:
                    since_w = time.time() - 7 * 86400.0
                    events_w = _read_trade_events_since(since_w)
                    send_discord(_format_period_report(f"BAO CAO TUAN (Chu Nhat {today_str})", events_w))
                    state["last_weekly_date"] = today_str
                    _save_periodic_report_state(state)

                days_in_month = calendar.monthrange(now_local.year, now_local.month)[1]
                if now_local.day == days_in_month and state.get("last_monthly_date") != today_str:
                    month_start = now_local.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                    since_m = month_start.timestamp()
                    events_m = _read_trade_events_since(since_m)
                    send_discord(_format_period_report(f"BAO CAO THANG ({now_local.strftime('%Y-%m')})", events_m))
                    state["last_monthly_date"] = today_str
                    _save_periodic_report_state(state)
        except Exception as e:
            log.warning("[PeriodicReport] Loi khong luong truoc (bo qua, thu lai vong sau): %s", e)
        time.sleep(PERIODIC_REPORT_CHECK_SEC)


# ================= CYCLE STATE PERSISTENCE (khoi phuc sau crash/restart) =================

# TIER_NAMES: chi de tham khao/tai lieu - danh sach tier_name THAT SU duoc
# tao dong trong _TIER_STRATEGIES (7 chien luoc x SLOTS_PER_STRATEGY luong).
TIER_NAMES = tuple(f"tier{n}_{s}" for n in range(1, 8) for s in range(1, SLOTS_PER_STRATEGY + 1))


def _cycle_state_path(tier_name: str) -> str:
    """Moi tang (tier1=chien luoc chinh, tier2=FOMO, tier3=M1-pattern) chay
    DOC LAP trong 1 thread rieng, co the mo 1 lenh CUNG LUC - can file trang
    thai RIENG cho tung tang de resume dung sau restart (khong the dung
    chung 1 file nhu truoc, khi chi co toi da 1 lenh mo cho toan bot)."""
    base, ext = os.path.splitext(CYCLE_STATE_FILE)
    return f"{base}_{tier_name}{ext}"


def _save_cycle_state(state: Dict, tier_name: str):
    """Luu TOAN BO dict trang thai cycle dang mo cua 1 TANG (xem schema
    trong _monitor_cycle() - entry/sl/remaining_qty/level/risk_per_unit/
    realized_pnl/tier_name...) - ghi nguyen tu (tmp + replace) tranh file
    hong neu crash dung luc ghi."""
    path = _cycle_state_path(tier_name)
    try:
        data = dict(state)
        data["saved_at"] = time.time()
        tmp_path = path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(tmp_path, path)
    except Exception as e:
        log.warning("[%s] Khong luu duoc cycle state: %s", tier_name, e)


def _load_cycle_state(tier_name: str) -> Optional[Dict]:
    path = _cycle_state_path(tier_name)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        log.warning("[%s] Khong doc duoc cycle state (%s) - bo qua, coi nhu khong co.", tier_name, e)
        return None


def _find_extra_slot_numbers(prefix: str, start: int, max_scan: int = 300) -> List[int]:
    """22/08/2026 (THEM sau su co THAT: giam M14_TOP3_SLOTS 10->5 khien 3
    vi the dang mo (BROCCOLIUSDT/BABYUSDT/POLUSDT o slot 8/9/10) bi BO SOT
    khong duoc thread nao resume theo doi, vi logic cu 'while True: kiem
    tra slot ke tiep, DUNG NGAY khi gap dau tien' - cac slot 6/7 khong con
    file state (da dong tu truoc) nen dung truoc khi kip kiem tra slot 8/9/
    10 con dang mo THAT. Vi the van duoc bao ve boi lenh Stop/TP THAT tren
    san (da xac minh qua API luc phat hien), khong mat an toan, nhung mat
    kha nang tiep tuc trail SL. Ham nay THAY THE moi vong lap 'while True'
    tuong tu (tier12/13/14/14top3/15 + _BASE_STRATEGIES) - quet HET
    max_scan slot ke tiep, KHONG dung som, tra ve TAT CA slot con file
    state du co gap giua chung."""
    return [i for i in range(start, start + max_scan) if _load_cycle_state(f"{prefix}_{i}") is not None]


def _clear_cycle_state(tier_name: str):
    path = _cycle_state_path(tier_name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as e:
        log.warning("[%s] Khong xoa duoc cycle state: %s", tier_name, e)


# ================= EXCHANGE CLIENT (wrapper quanh pybit) =================

class Exchange:
    def __init__(self):
        if not API_KEY or not API_SECRET:
            raise RuntimeError(
                "Thieu BYBIT_API_KEY / BYBIT_API_SECRET.\n"
                f"  Da tim file .env tai: {_ENV_PATH}\n"
                f"  File .env co ton tai khong: {os.path.isfile(_ENV_PATH)}\n"
                "  Kiem tra: file .env dung ten (khong phai .env.txt), dung dong "
                "BYBIT_API_KEY=... / BYBIT_API_SECRET=... khong co dau cach thua "
                "quanh dau '='."
            )
        if BYBIT_MODE == "demo":
            self.session = HTTP(testnet=False, demo=True, api_key=API_KEY, api_secret=API_SECRET)
            log.info("Ket noi Bybit che do: DEMO TRADING (du lieu thi truong THAT, api-demo.bybit.com)")
        else:
            self.session = HTTP(testnet=TESTNET, api_key=API_KEY, api_secret=API_SECRET)
            # 17/08/2026: SUA LOI - dong log truoc day LUON in "TESTNET" bat ke
            # gia tri TESTNET that (phat hien khi kiem tra bot dang chay MAINNET
            # THAT nhung log lai bao "TESTNET", gay hoang mang/de nham). Day CHI
            # la loi HIEN THI log - ket noi HTTP(testnet=TESTNET,...) o tren van
            # LUON dung dung gia tri TESTNET, giao dich khong bi anh huong.
            log.info("Ket noi Bybit che do: %s", "TESTNET (api-testnet.bybit.com)" if TESTNET
                     else "MAINNET THAT (api.bybit.com) - TIEN THAT")
        # pybit dung 1 requests.Session() dung chung cho MOI luong (21 luong x
        # SLOTS_PER_STRATEGY) - pool mac dinh CHI 10 ket noi/host, khong du cho
        # nhieu luong goi dong thoi (-> "Connection pool is full, discarding
        # connection" + chan cho ket noi moi, cham tre). Tang pool_maxsize du
        # cho ca so luong tier hien tai (co du thua).
        _pool_size = max(30, len(_TIER_STRATEGIES) * 2 + 10)
        _adapter = requests.adapters.HTTPAdapter(pool_connections=_pool_size, pool_maxsize=_pool_size)
        self.session.client.mount("https://", _adapter)
        self.session.client.mount("http://", _adapter)
        _sync_clock_offset(self.session)
        self._instrument_cache: Dict[str, Dict] = {}
        self._non_crypto_symbols: Optional[set] = None
        self._listing_days_cache: Dict[str, float] = {}

    # ---------- market data ----------

    def get_klines(self, symbol: str, interval: str, limit: int = 2) -> List[Dict]:
        """Lay nen (kline) theo interval bat ky (vd "1"=M1, "5"=M5), tra ve
        list dict theo thu tu THOI GIAN TANG DAN (cu -> moi): {open, high,
        low, close, volume, ts}. Bybit tra ve moi nhat truoc nen phai dao
        nguoc lai. Phan tu CUOI CUNG co the la nen dang hinh thanh (chua
        dong) - dung phan tu [-2] (hoac [0] khi limit=2) neu can nen DA
        DONG. 01/09/2026: THEM truong "ts" (epoch ms, thoi diem MO nen) - can
        de ghep nen M15 "hien tai" tu cac nen M5 (xem OB_FILTER_WICK_REJECT)
        - AN TOAN voi code cu (chi them field, khong doi field co san)."""
        resp = self.session.get_kline(category="linear", symbol=symbol,
                                       interval=interval, limit=limit)
        rows = list(reversed(resp["result"]["list"]))
        return [
            {"open": float(r[1]), "high": float(r[2]), "low": float(r[3]),
             "close": float(r[4]), "volume": float(r[5]), "ts": int(r[0])}
            for r in rows
        ]

    def get_klines_m5(self, symbol: str, limit: int = 2) -> List[Dict]:
        """Lay nen M5 (5 phut) - khung duy nhat ca 7 chien luoc su dung."""
        return self.get_klines(symbol, M5_INTERVAL, limit)

    def place_conditional_reduce_only(self, symbol: str, side: str, qty: float,
                                       trigger_price: float, trigger_direction: int,
                                       limit_price: float, position_idx: int) -> str:
        """Dat lenh TP THAT tren san: cho toi khi gia cham trigger_price thi
        kich hoat 1 lenh LIMIT (khong phai Market) reduceOnly tai limit_price.
        20/08/2026: KHONG con dung cho SL nua (xem place_conditional_market_
        reduce_only() + su co TREEUSDT ben duoi) - CHI con dung cho TP (_place_
        tp()), noi khong khop duoc chi la bo lo loi nhuan, khong phai rui ro
        mat von khong gioi han. trigger_direction: 1 = kich hoat khi gia TANG
        cham nguong, 2 = khi gia GIAM cham nguong."""
        resp = self.session.place_order(
            category="linear", symbol=symbol, side=side, orderType="Limit",
            qty=str(qty), price=str(limit_price), positionIdx=position_idx, timeInForce="GTC",
            triggerPrice=str(trigger_price), triggerDirection=trigger_direction,
            reduceOnly=True,
        )
        return resp["result"]["orderId"]

    def place_conditional_market_reduce_only(self, symbol: str, side: str, qty: float,
                                              trigger_price: float, trigger_direction: int,
                                              position_idx: int) -> str:
        """Dat lenh SL THAT tren san bang lenh MARKET (KHONG phai Limit) khi
        kich hoat - 20/08/2026 (SUA sau su co TREEUSDT thuc te tren Demo:
        gia GAP qua CA trigger_price LAN limit_price cua SL kieu Limit cu
        trong cung 1 buoc gia/nen bien dong manh - lenh Limit kich hoat
        nhung KHONG THE khop nguoc lai gia da vuot xa, vi the chay TIEP TUC
        KHONG CO BAO VE NAO trong nhieu gio cho toi khi phat hien thu cong,
        xem hoi thoai "CÕ LỖI VỚI TREE... GIÁ ĐÃ ĐI QÁU SL NHƯNG K ĐÓNG").
        Doi lay 1 chut truot gia (Market luon khop, co the te hon trigger_
        price mot chut trong thi truong bien dong manh) de doi lay CHAC CHAN
        dong duoc vi the du gia gap bao xa - dung tinh chat cot loi cua stop-
        loss: uu tien AN TOAN (chac chan dong) hon gia dep (co the khong
        dong duoc). Day la ham SL DUY NHAT nen dung cho _place_sl()."""
        resp = self.session.place_order(
            category="linear", symbol=symbol, side=side, orderType="Market",
            qty=str(qty), positionIdx=position_idx, timeInForce="IOC",
            triggerPrice=str(trigger_price), triggerDirection=trigger_direction,
            reduceOnly=True,
        )
        return resp["result"]["orderId"]

    def cancel_order(self, symbol: str, order_id: str):
        try:
            self.session.cancel_order(category="linear", symbol=symbol, orderId=order_id)
        except Exception as e:
            log.warning("Loi cancel_order %s/%s: %s", symbol, order_id, e)

    def get_non_crypto_symbols(self) -> set:
        """Tra ve tap symbol la CO PHIEU/HANG HOA token hoa (Tesla, Apple,
        vang, dau...) tren Bybit - PHAN BIET voi crypto that qua field
        `symbolType` cua get_instruments_info: "" (rong) hoac "innovation" =
        crypto that (ke ca altcoin moi/rui ro cao); "stock"/"commodity" =
        khong phai crypto, PHAI LOAI. Fetch 1 lan roi cache ca doi Exchange
        (danh sach nay hiem khi doi trong 1 phien chay)."""
        if self._non_crypto_symbols is not None:
            return self._non_crypto_symbols
        try:
            resp = self.session.get_instruments_info(category="linear", limit=1000)
            lst = resp["result"]["list"]
            self._non_crypto_symbols = {i["symbol"] for i in lst if i.get("symbolType") in ("stock", "commodity")}
            log.info("Da loc %d ma co phieu/hang hoa token hoa (khong phai crypto) khoi danh sach quet.",
                      len(self._non_crypto_symbols))
        except Exception as e:
            log.warning("Khong lay duoc danh sach loai symbolType (%s) - tam thoi khong loc co phieu.", e)
            self._non_crypto_symbols = set()
        return self._non_crypto_symbols

    def get_top_movers(self, min_turnover: float) -> List[Dict]:
        """Quet TOAN BO symbol USDT-Perp CRYPTO (da loai co phieu/hang hoa
        token hoa - xem get_non_crypto_symbols()) TANG GIA >= MIN_24H_PCNT_MOVE
        (mac dinh 10% - loai coin dang qua yen tinh nhu BTC luc thi truong it
        bien dong, du EMA_Distance_Ratio chuan hoa theo ATR rieng cua coin do
        co the "trong to" gia tao khi ATR dang cuc nho), da loc thanh khoan
        toi thieu - KHONG gioi han so luong, de khong bo sot coin nao. Sap
        xep giam dan theo % bien dong 24h (bien dong cang manh cang uu tien
        quet truoc - de vao/thoat lenh nhanh, tranh hold lau ton phi
        funding). Dung de CHON COIN (diem vao lenh); huong Long/Short thuc te
        van do 1 trong 7 chien luoc M5 quyet dinh doc lap - xem evaluate_m1_triplema()..evaluate_m7_kr_oot()."""
        non_crypto = self.get_non_crypto_symbols()
        resp = self.session.get_tickers(category="linear")
        rows = resp["result"]["list"]
        candidates = []
        for r in rows:
            symbol = r.get("symbol", "")
            if not symbol.endswith("USDT") or symbol in non_crypto:
                continue
            try:
                turnover = float(r.get("turnover24h", 0))
                pcnt = float(r.get("price24hPcnt", 0))
                last_price = float(r.get("lastPrice", 0))
            except (TypeError, ValueError):
                continue
            if pcnt < MIN_24H_PCNT_MOVE or turnover < min_turnover or last_price <= 0:
                continue
            # 20/08/2026 (THEM cho bo loc 15+15 cua M14 - xem _m14_scan_cache_
            # worker()): Bybit tra san prevPrice1h trong CUNG 1 lan goi
            # get_tickers() nay (KHONG can them API rieng) - tu tinh % thay
            # doi 1 tieng gan nhat, dung lam tieu chi xep hang RIENG biet voi
            # % 24h (pcnt).
            try:
                prev_1h = float(r.get("prevPrice1h", 0))
                pcnt_1h = (last_price - prev_1h) / prev_1h if prev_1h > 0 else 0.0
            except (TypeError, ValueError):
                pcnt_1h = 0.0
            candidates.append({"symbol": symbol, "pcnt": pcnt, "pcnt_1h": pcnt_1h,
                                "turnover": turnover, "price": last_price})
        candidates.sort(key=lambda x: x["pcnt"], reverse=True)
        return candidates

    def get_last_price(self, symbol: str) -> float:
        resp = self.session.get_tickers(category="linear", symbol=symbol)
        return float(resp["result"]["list"][0]["lastPrice"])

    def get_instrument_info(self, symbol: str) -> Dict:
        if symbol in self._instrument_cache:
            return self._instrument_cache[symbol]
        resp = self.session.get_instruments_info(category="linear", symbol=symbol)
        info = resp["result"]["list"][0]
        parsed = {
            "qty_step": Decimal(info["lotSizeFilter"]["qtyStep"]),
            "min_qty": Decimal(info["lotSizeFilter"]["minOrderQty"]),
            "tick_size": Decimal(info["priceFilter"]["tickSize"]),
            # 18/08/2026 (THEM theo yeu cau nguoi dung "một số coin sẽ chỉ có
            # x10 nên cẩn thận khi tính toán"): moi coin co MAX LEVERAGE
            # RIENG (co coin chi cho toi da 10x du LEVERAGE mong muon cao
            # hon) - luu lai de ensure_hedge_mode_and_leverage() tu dong
            # GIOI HAN theo dung kha nang THAT cua tung coin, tranh dat
            # leverage that bai am tham + tinh sai margin kha dung.
            "max_leverage": float(info["leverageFilter"]["maxLeverage"]),
        }
        self._instrument_cache[symbol] = parsed
        return parsed

    def get_listing_days(self, symbol: str) -> float:
        """So ngay coin da niem yet tren Bybit (tu launchTime cua
        get_instruments_info) - 19/08/2026 (THEM theo yeu cau nguoi dung
        "trên Bybit bể coin lớn hơn nên bot cần phải có bộ lọc có thể chọn
        lọc coin cho M13"): backtest M13 kiem chung tren coin CO IT NHAT
        1-2 nam lich su (d24m_/top20_) - coin moi list (vd BTWUSDT chi ~75
        ngay, da vao 1 lenh Demo thuc te) bien dong bat thuong, KHONG duoc
        dai dien trong mau da kiem chung, nen can loc rieng qua
        M13_MIN_LISTING_DAYS truoc khi cho phep M13 vao lenh. Loi/khong ro
        launchTime -> tra ve 0.0 (coi nhu MOI NHAT, se bi loc AN TOAN HON la
        vo tinh cho qua coin rui ro)."""
        if symbol in self._listing_days_cache:
            return self._listing_days_cache[symbol]
        try:
            resp = self.session.get_instruments_info(category="linear", symbol=symbol)
            lst = resp["result"]["list"]
            launch_ms = int(lst[0]["launchTime"]) if lst and lst[0].get("launchTime") else None
            days = (time.time() * 1000 - launch_ms) / 86400000.0 if launch_ms else 0.0
        except Exception as e:
            log.warning("[%s] Khong lay duoc launchTime: %s - coi nhu coin MOI (loc an toan).", symbol, e)
            days = 0.0
        self._listing_days_cache[symbol] = days
        return days

    def round_qty(self, symbol: str, raw_qty: float) -> float:
        info = self.get_instrument_info(symbol)
        step = info["qty_step"]
        q = (Decimal(str(raw_qty)) / step).to_integral_value(rounding=ROUND_DOWN) * step
        if q < info["min_qty"]:
            q = info["min_qty"]
        return float(q)

    def round_price(self, symbol: str, raw_price: float) -> float:
        info = self.get_instrument_info(symbol)
        step = info["tick_size"]
        p = (Decimal(str(raw_price)) / step).to_integral_value(rounding=ROUND_DOWN) * step
        return float(p)

    # ---------- account setup ----------

    def ensure_hedge_mode_and_leverage(self, symbol: str) -> float:
        """Tra ve DON BAY THUC TE da dat cho symbol nay (co the < LEVERAGE
        mong muon neu coin gioi han thap hon - vd nhieu altcoin nho chi cho
        toi da 10x du LEVERAGE=20). Goi noi PHAI dung gia tri tra ve nay
        (khong phai hang so LEVERAGE) de tinh margin THAT SU can cho vi
        the, tranh tinh sai margin kha dung khi cac coin co gioi han khac
        nhau (theo yeu cau nguoi dung 18/08/2026)."""
        try:
            self.session.switch_position_mode(category="linear", symbol=symbol, mode=3)
        except Exception as e:
            log.warning(
                "Khong the tu bat Hedge Mode qua API cho %s (%s) - "
                "hay chac chan ban DA BAT THU CONG tren Bybit truoc khi chay bot.",
                symbol, e,
            )
        effective_leverage = float(LEVERAGE)
        try:
            max_leverage = self.get_instrument_info(symbol)["max_leverage"]
            if max_leverage and max_leverage < effective_leverage:
                log.warning("[%s] Coin nay CHI ho tro toi da %.0fx don bay (mong muon %.0fx) - "
                            "tu dong dung %.0fx, tinh margin theo dung muc nay.",
                            symbol, max_leverage, LEVERAGE, max_leverage)
                effective_leverage = max_leverage
        except Exception as e:
            log.warning("[%s] Khong lay duoc max leverage cho phep, gia dinh %.0fx (co the sai neu coin "
                        "gioi han thap hon): %s", symbol, effective_leverage, e)
        try:
            self.session.set_leverage(
                category="linear", symbol=symbol,
                buyLeverage=str(effective_leverage), sellLeverage=str(effective_leverage),
            )
        except Exception as e:
            log.warning("Khong the set leverage cho %s (%s) - co the da dung muc nay.", symbol, e)
        return effective_leverage

    def get_lowest_tier_mmr(self, symbol: str) -> Optional[float]:
        """30/08/2026 (don bay dong - xem OB_DYNAMIC_LEVERAGE_ENABLE dau file):
        tra ve Maintenance Margin Rate (MMR, vd 0.04 = 4%) cua bac rui ro THAP
        NHAT (isLowestRisk=1) cho symbol - vi the cua bot rat nho (vai tram
        USD notional, xem OB_TARGET_RISK_USD) nen HAU NHU LUON nam trong bac
        nay. None neu khong lay duoc (goi noi PHAI xu ly fallback an toan)."""
        try:
            resp = self.session.get_risk_limit(category="linear", symbol=symbol)
            for tier in resp["result"]["list"]:
                if tier.get("isLowestRisk") == 1:
                    return float(tier["maintenanceMargin"])
        except Exception as e:
            log.warning("[%s] Khong lay duoc MMR (risk limit tier): %s", symbol, e)
        return None

    def ensure_hedge_mode_and_dynamic_leverage(self, symbol: str, entry: float, sl: float,
                                                liq_buffer_r: float, safety_factor: float) -> float:
        """30/08/2026 (theo yeu cau truc tiep nguoi dung "Tôi muốn bot sử dụng
        bẩy cao hơn nhưng bot phải tính được mức thanh lý lệnh luôn cách sl
        bằng nửa khoảng cách từ sl tới entry. Vì tôi sẽ rút bớt vốn" - xem
        giai thich cong thuc day du + kiem chung thuc te (sai lech ~0.5% so
        voi lenh THAT tren LIVE) tai OB_DYNAMIC_LEVERAGE_ENABLE dau file):
        THAY THE ensure_hedge_mode_and_leverage() (don bay CO DINH) bang don
        bay TINH RIENG cho tung lenh sao cho gia thanh ly nam CACH SL mot
        khoang = liq_buffer_r x risk (mac dinh 0.5, dung _compute_dynamic_
        leverage()). Van BAT Hedge Mode + gioi han theo max_leverage cua
        coin giong het ham cu. Neu khong lay duoc MMR (loi mang), FALLBACK
        an toan ve don bay CO DINH (LEVERAGE) - KHONG bao gio doan mo MMR."""
        try:
            self.session.switch_position_mode(category="linear", symbol=symbol, mode=3)
        except Exception as e:
            log.warning(
                "Khong the tu bat Hedge Mode qua API cho %s (%s) - "
                "hay chac chan ban DA BAT THU CONG tren Bybit truoc khi chay bot.",
                symbol, e,
            )
        try:
            max_leverage = self.get_instrument_info(symbol)["max_leverage"] or float(LEVERAGE)
        except Exception as e:
            log.warning("[%s] Khong lay duoc max leverage cho phep, gia dinh %.0fx: %s",
                        symbol, LEVERAGE, e)
            max_leverage = float(LEVERAGE)

        mmr = self.get_lowest_tier_mmr(symbol)
        if mmr is None:
            log.warning("[%s] Khong lay duoc MMR - FALLBACK ve don bay CO DINH %.0fx (khong tinh dong duoc).",
                        symbol, LEVERAGE)
            effective_leverage = min(float(LEVERAGE), max_leverage)
        else:
            effective_leverage = _compute_dynamic_leverage(entry, sl, mmr, max_leverage,
                                                             liq_buffer_r, safety_factor)
            log.info("[%s] Don bay DONG: MMR=%.4f risk/entry=%.4f%% -> %.2fx (gioi han san %.0fx, "
                      "muc tieu thanh ly cach SL %.1fR, he so an toan %.2f).",
                      symbol, mmr, abs(entry - sl) / entry * 100 if entry > 0 else 0,
                      effective_leverage, max_leverage, liq_buffer_r, safety_factor)
        try:
            self.session.set_leverage(
                category="linear", symbol=symbol,
                buyLeverage=str(effective_leverage), sellLeverage=str(effective_leverage),
            )
        except Exception as e:
            log.warning("Khong the set leverage cho %s (%s) - co the da dung muc nay.", symbol, e)
        return effective_leverage

    def get_wallet_balance_usdt(self) -> float:
        resp = self.session.get_wallet_balance(accountType="UNIFIED", coin="USDT")
        coins = resp["result"]["list"][0]["coin"]
        for c in coins:
            if c["coin"] == "USDT":
                return float(c["walletBalance"])
        return 0.0

    def get_available_balance_usdt(self) -> Optional[float]:
        """So du KHA DUNG (chua bi khoa lam margin cho vi the dang mo) -
        18/08/2026, dung de kiem tra AN TOAN MARGIN truoc khi mo vi the moi
        (xem MIN_FREE_MARGIN_BUFFER_PCT trong run_cycle()). totalAvailable
        Balance co the RONG neu tai khoan chua co vi the/lenh nao (Bybit
        chua tinh cac truong margin) - khi do fallback ve totalWalletBalance
        (toan bo so du = kha dung, dung vi chua co gi bi khoa)."""
        resp = self.session.get_wallet_balance(accountType="UNIFIED", coin="USDT")
        acct = resp["result"]["list"][0]
        avail_str = acct.get("totalAvailableBalance", "")
        if avail_str not in (None, ""):
            return float(avail_str)
        wallet_str = acct.get("totalWalletBalance", "")
        return float(wallet_str) if wallet_str not in (None, "") else None

    def orderbook_liquidity_within_bound(self, symbol: str, side: str, price_bound: float) -> float:
        """Tong khoi luong (qty) co san trong so lenh (orderbook) trong khoang
        gia CHAP NHAN DUOC cho lenh IOC sap dat (>= price_bound cho Sell, <=
        price_bound cho Buy) - 18/08/2026, THEM sau su co REUSDT: lenh IOC
        khoi luong lon chi khop DUOC TUNG PHAN NHO tren coin thanh khoan mong,
        phan con lai bi IOC tu huy nhung bot van coi la "vao lenh thanh cong"
        (voi khoi luong thuc te nho hon nhieu) - vi the mini nay dong gan
        nhu ngay lap tuc, chu ky quet 2s sau tin hieu van con nen VAO LAI
        NGAY tren cung coin -> lap lai lien tuc, lo phi moi lan (xem
        MIN_LIQUIDITY_FILL_RATIO trong run_cycle()). Kiem tra TRUOC khi dat
        lenh de HUY som neu so lenh khong du sau, thay vi de IOC tu xu ly."""
        resp = self.session.get_orderbook(category="linear", symbol=symbol, limit=50)
        levels = resp["result"]["b"] if side == "Sell" else resp["result"]["a"]
        total = 0.0
        for price_str, size_str in levels:
            price = float(price_str)
            size = float(size_str)
            if side == "Sell" and price >= price_bound:
                total += size
            elif side == "Buy" and price <= price_bound:
                total += size
        return total

    # ---------- orders ----------

    def place_limit_entry(self, symbol: str, side: str, qty: float, price: float, position_idx: int) -> str:
        """Lenh Limit IOC voi gia da cong/tru buffer truot - khop gan nhu ngay lap
        tuc (tuong tu Market) nhung van la loai lenh Limit."""
        resp = self.session.place_order(
            category="linear", symbol=symbol, side=side, orderType="Limit",
            qty=str(qty), price=str(price), positionIdx=position_idx, timeInForce="IOC",
        )
        return resp["result"]["orderId"]

    def get_order_detail(self, symbol: str, order_id: str) -> Optional[Dict]:
        """Tra ve toan bo ban ghi lenh (status, avgPrice, cumExecQty, cumExecFee...).
        Thu open_orders truoc (lenh dang cho/vua khop), sau do order_history."""
        try:
            resp = self.session.get_open_orders(category="linear", symbol=symbol, orderId=order_id)
            lst = resp["result"]["list"]
            if lst:
                return lst[0]
        except Exception:
            pass
        try:
            resp = self.session.get_order_history(category="linear", symbol=symbol, orderId=order_id)
            lst = resp["result"]["list"]
            if lst:
                return lst[0]
        except Exception:
            pass
        return None

    def place_limit_entry_gtc(self, symbol: str, side: str, qty: float, price: float, position_idx: int) -> str:
        """Lenh Limit GTC (Good-Till-Cancel) - NGOAI LE so voi place_limit_
        entry() (IOC, khop ngay hoac huy) - danh RIENG cho Chan B cua M13
        split-entry (19/08/2026): dat san tren so lenh, CHO gia quay lai
        test bien Donchian cu, KHONG tu huy neu chua khop ngay (se bi HUY
        THU CONG qua cancel_order() khi qua han cho hoi hoac khi vi the da
        thoat qua SL/trailing - xem _monitor_cycle())."""
        resp = self.session.place_order(
            category="linear", symbol=symbol, side=side, orderType="Limit",
            qty=str(qty), price=str(price), positionIdx=position_idx, timeInForce="GTC",
        )
        return resp["result"]["orderId"]

    def get_order_status(self, symbol: str, order_id: str) -> Optional[str]:
        """Tra ve orderStatus (vd 'Filled', 'New', 'Untriggered', 'Cancelled')."""
        order = self.get_order_detail(symbol, order_id)
        return order["orderStatus"] if order else None

    def get_fill_price_and_fee(self, symbol: str, order_id: str) -> Optional[Dict]:
        """Lay gia khop VWAP + tong phi. Uu tien doc truc tiep tu ban ghi lenh
        (avgPrice/cumExecQty/cumExecFee) - cac truong nay co SAME LUC voi
        orderStatus=Filled, khong bi tre nhu feed executions rieng (da thay
        do tre nay tren Demo Trading gay bao nham ENTRY_FAILED du lenh da khop).
        Fallback sang get_executions neu ban ghi lenh chua co avgPrice (hiem)."""
        order = self.get_order_detail(symbol, order_id)
        if order:
            qty = float(order.get("cumExecQty", 0) or 0)
            avg_price = float(order.get("avgPrice", 0) or 0)
            if qty > 0 and avg_price > 0:
                fee = float(order.get("cumExecFee", 0) or 0)
                return {"price": avg_price, "qty": qty, "fee": fee}
        resp = self.session.get_executions(category="linear", symbol=symbol, orderId=order_id)
        execs = resp["result"]["list"]
        if not execs:
            return None
        total_qty = sum(float(e["execQty"]) for e in execs)
        if total_qty == 0:
            return None
        vwap = sum(float(e["execPrice"]) * float(e["execQty"]) for e in execs) / total_qty
        total_fee = sum(float(e["execFee"]) for e in execs)
        return {"price": vwap, "qty": total_qty, "fee": total_fee}

    def get_recent_closed_pnl_sum(self, symbol: str, since_ms: int) -> Optional[float]:
        """01/09/2026 (THEM sau su co THAT: nguoi dung TU CHOT TAY 1 lenh
        USELESSUSDT tren Bybit (+$161.32) nhung bot ghi nham -$0.53 vi
        POSITION_VANISHED khong biet gia dong that su - xem giai thich day
        du tai _finish()/pnl_override). Cong don TOAN BO closedPnl (Bybit tu
        tinh, DA gom phi) cua symbol nay co updatedTime >= since_ms (chi lay
        cac lan dong GAN DAY, tranh nham voi chu ky cu tren cung symbol).
        None neu khong lay duoc/khong co du lieu."""
        try:
            resp = self.session.get_closed_pnl(category="linear", symbol=symbol, limit=10)
            rows = resp["result"]["list"]
        except Exception as e:
            log.warning("[%s] Loi lay closed-pnl that tu Bybit: %s", symbol, e)
            return None
        matched = [r for r in rows if int(r.get("updatedTime", 0)) >= since_ms]
        if not matched:
            return None
        return sum(float(r["closedPnl"]) for r in matched)

    def cancel_all_open_orders(self, symbol: str):
        try:
            self.session.cancel_all_orders(category="linear", symbol=symbol)
        except Exception as e:
            log.warning("Loi cancel_all_orders %s: %s", symbol, e)

    def get_open_position_sizes(self, symbol: str) -> Dict[int, float]:
        """Tra ve {positionIdx: size} cho cac vi the dang mo (con hang) tren san."""
        resp = self.session.get_positions(category="linear", symbol=symbol)
        out = {}
        for p in resp["result"]["list"]:
            size = float(p.get("size", 0))
            if size > 0:
                out[int(p["positionIdx"])] = size
        return out

    def get_all_open_positions(self) -> List[Dict]:
        """Tra ve tat ca vi the dang mo (con hang) tren toan bo symbol USDT-Perp,
        dung de phat hien vi the con sot lai tu lan chay truoc (crash/restart)."""
        resp = self.session.get_positions(category="linear", settleCoin="USDT")
        return [p for p in resp["result"]["list"] if float(p.get("size", 0)) > 0]

    def cleanup_orphaned_positions(self, is_tracked_fn):
        """Huy lenh cho + dong vi the con sot lai tu lan chay truoc, CHI tren
        cac symbol MA is_tracked_fn(symbol) tra ve False (cac symbol dang
        duoc 1 trong 7 tang theo doi hop le - xem main()). QUAN TRONG: 7 tang
        chay DOC LAP, moi tang co the co 1 lenh mo CUNG LUC tren cac symbol
        KHAC nhau - TUYET DOI khong duoc dung cancel_all_orders/close toan
        san (se huy nham SL/TP that cua tang khac dang mo lenh hop le). Chi
        huy/dong THEO TUNG SYMBOL orphan, khong dung lenh settleCoin-wide.
        is_tracked_fn la 1 HAM (khong phai set tinh) de kiem tra tracked_
        symbols TUOI NHAT ngay tai thoi diem quyet dinh dong - neu dung 1
        snapshot chup TRUOC khi goi get_all_open_positions() (~100-300ms goi
        mang), 1 tang khac co the vua mo lenh THAT trong khoang thoi gian do
        va bi tang nay dong nham (da xay ra thuc te, xem lich su session)."""
        leftover = self.get_all_open_positions()
        orphaned = [p for p in leftover if not is_tracked_fn(p["symbol"])]
        if not orphaned:
            return
        symbols = {p["symbol"] for p in orphaned}
        log.warning("Phat hien %d vi the mo coi (khong thuoc tang nao dang theo doi: %s) - tu dong don sach.",
                    len(orphaned), sorted(symbols))
        for symbol in symbols:
            self.cancel_all_open_orders(symbol)
            self.close_all_positions_limit(symbol)

    def _marketable_close_price(self, symbol: str, close_side: str, last_price: float, buffer_pct: float) -> float:
        """Gia Limit 'marketable' de dong vi the ngay: Sell dat thap hon, Buy dat
        cao hon gia hien tai mot chut (buffer_pct) de dam bao khop."""
        raw = last_price * (1 - buffer_pct) if close_side == "Sell" \
            else last_price * (1 + buffer_pct)
        return self.round_price(symbol, raw)

    def close_all_positions_limit(self, symbol: str, max_retries: int = 5) -> Dict[int, Dict]:
        """Dong het vi the con lai tren san bang lenh Limit IOC reduce-only (khong
        dung Market). Sau moi lan gui lenh, KIEM TRA LAI vi the tren san - neu
        van con (vi du IOC khong khop vi gia bien dong manh), thu lai voi buffer
        truot gia tang dan, toi da max_retries lan. Neu van khong dong duoc,
        log loi ro rang de nguoi dung tu kiem tra thu cong (khong am tham bo qua).
        Tra ve {positionIdx: {"price","fee"}} GIA KHOP THAT cua lenh dong (tu
        avgPrice/cumExecFee that, khong phai gia dat lenh) - dung de tinh lai
        NET PnL THAT SU sau khi dong, vi gia luc quyet dinh dong (snapshot
        ticker) co the da troi so voi gia khop that luc lenh dong thuc su
        thuc hien (vi du thuc te da phat hien: PnL uoc tinh luc quyet dinh
        $1.00 nhung gia khop that cho NET PnL thap hon)."""
        exit_fills: Dict[int, Dict] = {}
        for attempt in range(1, max_retries + 1):
            sizes = self.get_open_position_sizes(symbol)
            if not sizes:
                return exit_fills
            last_price = self.get_last_price(symbol)
            buffer_pct = LIMIT_SLIPPAGE_BUFFER_PCT * attempt
            order_ids: Dict[int, str] = {}
            for idx, size in sizes.items():
                close_side = "Sell" if idx == 1 else "Buy"  # idx1=Buy(long) -> dong bang Sell; idx2=Sell(short) -> dong bang Buy
                price = self._marketable_close_price(symbol, close_side, last_price, buffer_pct)
                try:
                    resp = self.session.place_order(
                        category="linear", symbol=symbol, side=close_side, orderType="Limit",
                        qty=str(size), price=str(price), positionIdx=idx, timeInForce="IOC", reduceOnly=True,
                    )
                    order_ids[idx] = resp["result"]["orderId"]
                    log.info("Da gui lenh dong vi the %s idx=%s size=%s (%s) @ %.6f (lan %d)",
                             symbol, idx, size, close_side, price, attempt)
                except Exception as e:
                    log.error("Loi dong vi the %s idx=%s: %s", symbol, idx, e)
            time.sleep(1.5)  # cho lenh IOC xu ly xong tren san truoc khi kiem tra lai
            for idx, order_id in order_ids.items():
                fill = self.get_fill_price_and_fee(symbol, order_id)
                if fill:
                    exit_fills[idx] = fill  # de ghi de neu retry - lan khop THAT SU gan nhat thang

        remaining = self.get_open_position_sizes(symbol)
        if remaining:
            log.error("KHONG THE DONG HET VI THE %s sau %d lan thu: %s - CAN KIEM TRA/DONG THU CONG TREN BYBIT!",
                       symbol, max_retries, remaining)
            send_discord(
                f"CANH BAO: khong the tu dong dong het vi the {symbol} sau {max_retries} lan thu "
                f"(con lai: {remaining}). Vao Bybit kiem tra/dong thu cong ngay."
            )
        return exit_fills


# ================= VIRTUAL LEDGER (Cach A) =================

@dataclass
class Tier:
    tier_num: int
    side: str              # "Buy" hoac "Sell"
    qty: float
    order_id: Optional[str] = None
    entry_price: float = 0.0
    entry_fee: float = 0.0
    filled: bool = False
    filled_at: float = 0.0                # time.time() luc tang nay khop lenh
    next_order_id: Optional[str] = None   # order_id cua lenh dao chieu (mo tang ke)


# ================= CANDLE FEATURE ENGINE (muc 1-3 spec) =================

def _sma_series(values: List[float], period: int) -> List[float]:
    """SMA tai MOI diem (cung do dai voi values) - trung binh cua toi da
    `period` gia tri gan nhat (it hon o dau day, giong pandas rolling voi
    min_periods=1 - du de cac chien luoc M5 dung ngay tu som)."""
    out = []
    s = 0.0
    for i, v in enumerate(values):
        s += v
        if i >= period:
            s -= values[i - period]
        out.append(s / min(i + 1, period))
    return out


def _ema_series(values: List[float], period: int) -> List[float]:
    """EMA tai MOI diem (cung do dai voi values). Phan tu dau = values[0]."""
    k = 2.0 / (period + 1)
    ema = [values[0]]
    for v in values[1:]:
        ema.append(v * k + ema[-1] * (1 - k))
    return ema


def _smma_series(values: List[float], period: int) -> List[float]:
    """Smoothed Moving Average kieu Wilder (dung cho Impulse MACD - M8). Cac
    diem dau (i < period-1, chua du du lieu cho "hat giong" goc) warm-start
    bang trung binh cong don gian (giong quy uoc _sma_series trong file nay,
    KHONG dung NaN) - tu i=period-1 tro di dung dung cong thuc SMMA chuan."""
    n = len(values)
    out = [0.0] * n
    s = 0.0
    for i in range(n):
        s += values[i]
        if i < period - 1:
            out[i] = s / (i + 1)
        elif i == period - 1:
            out[i] = s / period
        else:
            out[i] = (out[i - 1] * (period - 1) + values[i]) / period
    return out


def _zlema_series(values: List[float], period: int) -> List[float]:
    """Zero-lag EMA (dung cho Impulse MACD - M8). Diem dau (i < lag, chua du
    du lieu de tinh do lech zero-lag) dung chinh gia tri goc lam gia tri
    dieu chinh tam thoi (warm-start, khong dung NaN)."""
    n = len(values)
    lag = max((period - 1) // 2, 1)
    adjusted = [values[i] + (values[i] - values[i - lag]) if i >= lag else values[i] for i in range(n)]
    return _ema_series(adjusted, period)


def _atr_series(klines: List[Dict], period: int = ATR_PERIOD) -> List[float]:
    """True Range kieu Wilder - CHUAN HOA bien dong theo tung coin, KHONG
    dung gia tuyet doi (muc 3 spec: Body/ATR, Range/ATR thay vi "body > 10 USD")."""
    n = len(klines)
    if n == 0:
        return []
    trs = [klines[0]["high"] - klines[0]["low"]]
    for i in range(1, n):
        h, l, pc = klines[i]["high"], klines[i]["low"], klines[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    atr = [trs[0]]
    for i in range(1, n):
        if i < period:
            atr.append(sum(trs[:i + 1]) / (i + 1))
        else:
            atr.append((atr[-1] * (period - 1) + trs[i]) / period)
    return atr


# ---- Chi bao ky thuat co dien (ADX/DI, MACD, Stochastic, Bollinger Bands) -
# dung cho chien luoc scalping H1+M5 (thay engine Support/Resistance M1+M3) ----

def _adx_di_series(klines: List[Dict], period: int = ADX_PERIOD):
    """ADX + DI kieu Wilder - do DO MANH xu huong (khong phai huong). Tra ve
    (adx, plus_di, minus_di), cung do dai voi klines (diem dau chua du du
    lieu = 0.0)."""
    n = len(klines)
    if n < 2:
        return [0.0] * n, [0.0] * n, [0.0] * n
    trs, plus_dm, minus_dm = [0.0], [0.0], [0.0]
    for i in range(1, n):
        h, l = klines[i]["high"], klines[i]["low"]
        ph, pl, pc = klines[i - 1]["high"], klines[i - 1]["low"], klines[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
        up_move, down_move = h - ph, pl - l
        plus_dm.append(up_move if (up_move > down_move and up_move > 0) else 0.0)
        minus_dm.append(down_move if (down_move > up_move and down_move > 0) else 0.0)

    def _wilder_smooth(vals):
        sm = [0.0] * n
        if n <= period:
            return sm
        sm[period] = sum(vals[1:period + 1])
        for i in range(period + 1, n):
            sm[i] = sm[i - 1] - (sm[i - 1] / period) + vals[i]
        return sm

    atr_sm = _wilder_smooth(trs)
    plus_dm_sm = _wilder_smooth(plus_dm)
    minus_dm_sm = _wilder_smooth(minus_dm)

    plus_di, minus_di, dx = [0.0] * n, [0.0] * n, [0.0] * n
    for i in range(period, n):
        if atr_sm[i] > 0:
            plus_di[i] = 100.0 * plus_dm_sm[i] / atr_sm[i]
            minus_di[i] = 100.0 * minus_dm_sm[i] / atr_sm[i]
        di_sum = plus_di[i] + minus_di[i]
        dx[i] = 100.0 * abs(plus_di[i] - minus_di[i]) / di_sum if di_sum > 0 else 0.0

    adx = [0.0] * n
    start = period * 2
    if n > start:
        adx[start] = sum(dx[period + 1:start + 1]) / period
        for i in range(start + 1, n):
            adx[i] = (adx[i - 1] * (period - 1) + dx[i]) / period
    return adx, plus_di, minus_di


def _compute_supertrend_series(bars: List[Dict], factor: float) -> List[float]:
    """25/08/2026 (THEM theo yeu cau truc tiep nguoi dung "hãy code phương
    pháp này vào demo và cho nó chạy 20 slot" - phuong phap la chi bao
    TradingView "Corys Buy and Sell" cua tac gia CoryBeevers, open-source,
    nguoi dung tu dua code Pine that). Bien the Supertrend dung "Keltner
    Channel" nhung cong thuc goc RUT GON con lai rangec=2*(high-low) (da
    doi chieu dung code Pine goc - KHONG phai loi doc, ma la trung ma
    trong cong thuc SMA cua Keltner trieu tieu). Sao chep CHINH XAC logic
    da dung xuyen suot backtest trong phien lam viec nay (bt_corys_
    supertrend.py va cac bien the) de dam bao code That KHOP DUNG voi
    nhung gi da kiem chung. Tra ve list Supertrend cung do dai voi bars."""
    n = len(bars)
    closes = [c["close"] for c in bars]
    rangec = [2.0 * (c["high"] - c["low"]) for c in bars]
    upper_raw = [closes[i] + factor * rangec[i] for i in range(n)]
    lower_raw = [closes[i] - factor * rangec[i] for i in range(n)]
    upper = [0.0] * n
    lower = [0.0] * n
    direction = [1] * n
    supertrend = [0.0] * n
    upper[0] = upper_raw[0]
    lower[0] = lower_raw[0]
    direction[0] = 1
    supertrend[0] = upper[0]
    for i in range(1, n):
        prev_lower = lower[i - 1]
        prev_upper = upper[i - 1]
        lower[i] = lower_raw[i] if (lower_raw[i] > prev_lower or closes[i - 1] < prev_lower) else prev_lower
        upper[i] = upper_raw[i] if (upper_raw[i] < prev_upper or closes[i - 1] > prev_upper) else prev_upper
        prev_supertrend = supertrend[i - 1]
        if prev_supertrend == prev_upper:
            direction[i] = -1 if closes[i] > upper[i] else 1
        else:
            direction[i] = 1 if closes[i] < lower[i] else -1
        supertrend[i] = lower[i] if direction[i] == -1 else upper[i]
    return supertrend


def evaluate_corys_supertrend(m5_closed: List[Dict]) -> Dict:
    """25/08/2026 (THEM theo yeu cau truc tiep nguoi dung, xem giai thich
    day du tai _compute_supertrend_series() o tren). BUY khi gia dong cua
    (nen M5 DA DONG gan nhat) CAT LEN tren duong Supertrend.
    CANH BAO DO TIN CAY (QUAN TRONG - doc truoc khi dieu chinh gi them):
    da backtest RAT KY trong phien lam viec nay (universe 105 coin/nhieu
    khung/nhieu tham so ngau nhien/downtrend that 2022-06) - KET LUAN: edge
    CHI the hien manh trong giai doan thi truong dang TANG chung (uptrend),
    GAN NHU BANG KHONG (tuong duong vao lenh ngau nhien) khi kiem chung
    trong downtrend that. Cac bo loc da thu (RSI phan ki, volume, momentum-
    ranking, H1-xanh, ADX/DI) DEU KHONG cai thien duoc mot cach on dinh qua
    ca 2 che do thi truong. CHI trien khai DEMO (KHONG dua vao LIVE) de
    tiep tuc theo doi bang du lieu forward that - KHONG phai vi da chung
    minh duoc day la edge ben vung.
    LONG: SL = gia tri Supertrend tai nen tin hieu, thoat bang trailing BAM
    duong Supertrend (trail_style="corys_supertrend" trong _monitor_cycle())
    - day la kieu thoat MANH NHAT cho Long qua backtest (avgR ~+0.386R tren
    M1/top50 von hoa).
    26/08/2026 (THEM SHORT - xem block config CORYS_SHORT_* dau file):
    nguoc lai voi Long, backtest cho thay Short lai TOT HON voi TP CO DINH
    cao (3R: avgR+0.234/totalR+105.99) so voi trailing (avgR+0.142) hay TP
    thap hon (1.3-1.5R) - vi vay Short dung tp1_r_mult=tp2_r_mult=
    CORYS_SHORT_FIXED_RR, close_frac=1.0 (chot het 1 lan, KHONG trailing)."""
    if len(m5_closed) < 40:
        return {"direction": None}
    closes = [c["close"] for c in m5_closed]
    st = _compute_supertrend_series(m5_closed, CORYS_SENSITIVITY)
    if len(st) < 2:
        return {"direction": None}
    bull = closes[-1] > st[-1] and closes[-2] <= st[-2]
    if bull:
        entry = closes[-1]
        sl = st[-1]
        if sl >= entry:
            return {"direction": None}
        return {
            "direction": "Buy",
            "entry": entry,
            "sl": sl,
            "atr": entry - sl,
            "max_risk_usd": CORYS_TARGET_RISK_USD,
            "trailing": True,
            "trail_style": "corys_supertrend",
            "pattern": "CorysSupertrendBuy",
        }
    bear = closes[-1] < st[-1] and closes[-2] >= st[-2]
    if bear and CORYS_SHORT_ENABLED:
        entry = closes[-1]
        sl = st[-1]
        if sl <= entry:
            return {"direction": None}
        if CORYS_SHORT_USE_TRAILING:
            return {
                "direction": "Sell",
                "entry": entry,
                "sl": sl,
                "atr": sl - entry,
                "max_risk_usd": CORYS_TARGET_RISK_USD,
                "trailing": True,
                "trail_style": "corys_supertrend",
                "pattern": "CorysSupertrendSell",
            }
        return {
            "direction": "Sell",
            "entry": entry,
            "sl": sl,
            "atr": sl - entry,
            "max_risk_usd": CORYS_TARGET_RISK_USD,
            "tp1_r_mult": CORYS_SHORT_FIXED_RR,
            "tp2_r_mult": CORYS_SHORT_FIXED_RR,
            "close_frac": 1.0,
            "pattern": "CorysSupertrendSell",
        }
    return {"direction": None}


def evaluate_top5gain(m5_closed: List[Dict], m15_closed: List[Dict]) -> Dict:
    """M_Top5GainerM5 (THEM 27/08/2026 - xem block config TOP5GAIN_* dau
    file de biet day du lich su backtest/kiem chung). CHI Long: gia dong
    cua M5 CAT LEN duong Supertrend (factor=TOP5GAIN_M5_SENSITIVITY) VA
    Supertrend M15 CUA CHINH COIN (factor=TOP5GAIN_HTF_SENSITIVITY) dang
    huong TANG (dieu kien loc da kiem chung tang PnL ro ret so voi khong
    loc). Loc BTC-M15 duoc kiem tra RIENG o _evaluate_top5gain_candidate()
    (can du lieu BTC, khong co san trong ham nay). SL = Supertrend M5, thoat
    trailing (trail_style="top5gain_m5", xem _monitor_cycle())."""
    if len(m5_closed) < 40 or len(m15_closed) < 40:
        return {"direction": None}
    closes5 = [c["close"] for c in m5_closed]
    st5 = _compute_supertrend_series(m5_closed, TOP5GAIN_M5_SENSITIVITY)
    if len(st5) < 2:
        return {"direction": None}
    bull = closes5[-1] > st5[-1] and closes5[-2] <= st5[-2]
    if not bull:
        return {"direction": None}
    entry = closes5[-1]
    sl = st5[-1]
    if sl >= entry:
        return {"direction": None}

    st15 = _compute_supertrend_series(m15_closed, TOP5GAIN_HTF_SENSITIVITY)
    closes15 = [c["close"] for c in m15_closed]
    if not st15 or closes15[-1] <= st15[-1]:  # M15 CUA CHINH COIN phai dang huong TANG
        return {"direction": None}

    return {
        "direction": "Buy",
        "entry": entry,
        "sl": sl,
        "atr": entry - sl,
        "max_risk_usd": TOP5GAIN_TARGET_RISK_USD,
        "trailing": True,
        "trail_style": "top5gain_m5",
        "pattern": "Top5GainerM5",
    }


def _wilder_atr_series(bars: List[Dict], period: int) -> List[float]:
    """ATR kieu Wilder chuan (dung rieng cho M_OrderBlockReaction - canh do
    rong vung Order Block + danh gia do dai rau nen phan ung). Khac
    _atr_series() o dau file o cho KHONG lam tron ky thuat khac, dung y
    het cong thuc ta.atr() cua Pine."""
    n = len(bars)
    if n == 0:
        return []
    trs = [bars[0]["high"] - bars[0]["low"]]
    for i in range(1, n):
        h, l, pc = bars[i]["high"], bars[i]["low"], bars[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    atr = [trs[0]]
    for i in range(1, n):
        if i < period:
            atr.append(sum(trs[:i + 1]) / (i + 1))
        else:
            atr.append((atr[-1] * (period - 1) + trs[i]) / period)
    return atr


def evaluate_orderblock_reaction(m5_closed: List[Dict]) -> Dict:
    """M_OrderBlockReaction (THEM 28/08/2026 - xem block config OB_* dau
    file de biet day du lich su backtest/kiem chung, dac biet KET QUA 6
    THANG MANH NHAT TOAN PHIEN: n=2942, PnL$+3858.14). CHI Long, dung DUNG
    cong thuc "FVG Order Blocks [BigBeluga]" de xac dinh vung Order Block
    TANG gan nhat con hieu luc (quet TOAN BO m5_closed 1 luot, cap nhat khi
    co imbalance moi, xoa neu bi "broken" - gia HIGH roi xuong duoi day
    vung), roi kiem tra 2 kieu phan ung TREN NEN CUOI CUNG (m5_closed[-1]):
      A) Cham vung roi rut rau LIEN (dong cua bat lai TREN vung, ty le rau
         duoi >= OB_WICK_RATIO_MIN). SL = day vung Order Block.
      B) Dam xuyen QUA het vung nhung dong cua LAI TRONG vung. SL = day rau
         nen do (neu rau dai >= ATR(OB_ATR_WICK_PERIOD)) hoac thap hon 1
         chut (rau ngan).
    Thoat trailing (trail_style="orderblock_m5", xem _monitor_cycle()) -
    dung BAN DA KIEM CHUNG (KHONG phai TP:SL 1:1 cua chi bao Pine rieng)."""
    if len(m5_closed) < OB_ATR_PERIOD + 20:
        return {"direction": None}
    highs = [c["high"] for c in m5_closed]
    lows = [c["low"] for c in m5_closed]
    closes = [c["close"] for c in m5_closed]
    opens = [c["open"] for c in m5_closed]
    n = len(m5_closed)
    atr200 = _wilder_atr_series(m5_closed, OB_ATR_PERIOD)
    atr14 = _wilder_atr_series(m5_closed, OB_ATR_WICK_PERIOD)

    ob_top = None
    ob_bottom = None
    ob_formation_i = None
    for i in range(2, n):
        low_i, high_im2, high_im1, low_im2 = lows[i], highs[i - 2], highs[i - 1], lows[i - 2]
        if low_i > 0:
            filt_up = (low_i - high_im2) / low_i * 100
            if high_im2 < low_i and high_im2 < high_im1 and low_im2 < low_i and filt_up > OB_GAP_FILTER_PCT:
                new_top = high_im2
                new_bottom = new_top - atr200[i]
                if new_bottom < new_top:
                    ob_top, ob_bottom, ob_formation_i = new_top, new_bottom, i
        if ob_bottom is not None and highs[i] < ob_bottom:
            ob_top, ob_bottom, ob_formation_i = None, None, None

    if ob_top is None:
        return {"direction": None}

    i = n - 1
    bar_high, bar_low, bar_close, bar_open = highs[i], lows[i], closes[i], opens[i]
    touched = bar_low <= ob_top
    rejected_above = bar_close > ob_top
    bar_range = bar_high - bar_low
    wick_ratio = (bar_close - bar_low) / bar_range if bar_range > 0 else 0.0

    pattern, sl = None, None
    if touched and rejected_above and wick_ratio >= OB_WICK_RATIO_MIN:
        pattern, sl = "A", ob_bottom
    else:
        pierced_through = bar_low < ob_bottom
        closed_inside = ob_bottom <= bar_close <= ob_top
        if pierced_through and closed_inside:
            lower_wick = min(bar_open, bar_close) - bar_low
            sl = bar_low if lower_wick >= atr14[i] else bar_low - 0.5 * atr14[i]
            pattern = "B"

    if pattern is None:
        return {"direction": None}
    entry = bar_close
    if sl is None or sl >= entry:
        return {"direction": None}

    # 29/08/2026 (THEM dieu kien mau nen theo yeu cau truc tiep nguoi dung
    # "Thêm điều kiện cho bot chỉ vào lệnh khi m5 là nến xanh, nếu là nến
    # đỏ thì râu phải dài hơn 2/3 thân" - xem OB_REQUIRE_GREEN_OR_LONG_WICK/
    # OB_RED_WICK_BODY_RATIO dau file. Nen XANH (close>open) luon duoc chap
    # nhan, khong can dieu kien them. Nen DO (close<=open, gom ca doji) CHI
    # duoc chap nhan neu rau duoi >= OB_RED_WICK_BODY_RATIO x TOAN BO nen
    # (high-low). Mac dinh TAT (giu nguyen hanh vi cu tren DEMO tru khi bat
    # rieng qua .env).
    # 02/09/2026 (SUA LOI theo yeu cau truc tiep nguoi dung, phat hien cong
    # thuc cu tinh SAI y muon: "rau > 2/3 x THAN" chi doi hoi rau dai bang
    # 2/3 CHIEU DAI THAN - dieu kien qua long neu than nho. Y dung cua nguoi
    # dung la "rau phai CHIEM 2/3 TOAN BO NEN, than chi chiem 1/3" - doi
    # mau so tu than sang toan bo nen (high-low)).
    if OB_REQUIRE_GREEN_OR_LONG_WICK:
        is_green = bar_close > bar_open
        if not is_green:
            total_range = bar_high - bar_low
            lower_wick = min(bar_open, bar_close) - bar_low
            candle_ok = lower_wick >= OB_RED_WICK_BODY_RATIO * total_range if total_range > 0 else False
            if not candle_ok:
                return {"direction": None}

    # 28/08/2026 (THEM loc do rong vung theo yeu cau truc tiep nguoi dung -
    # xem OB_ZONE_SIZE_MIN_PCT dau file: bucket zone_size_pct>=0.5% cho WR
    # va PnL/lenh cao hon ro ret qua 2 lan kiem chung doc lap). Mac dinh
    # OB_ZONE_SIZE_MIN_PCT=0.0 -> khong loc gi (giu nguyen hanh vi cu).
    zone_size_pct = (ob_top - ob_bottom) / entry * 100
    if zone_size_pct < OB_ZONE_SIZE_MIN_PCT:
        return {"direction": None}

    # 01/09/2026 (THEM loc "cho cooldown sau da xa" theo yeu cau truc tiep
    # nguoi dung "sau một cú xả thì bot thường tìm điểm vào liền nhưng lại hay
    # dính SL liên tục... nếu bot có thể chờ cho hình thành một xu hướng
    # sideway đi ngang sau đà xả... rồi vào thì sẽ tốt hơn": do luong bang so
    # nen DA TROI QUA tu luc vung OB hinh thanh (ob_formation_i, = cuoi da xa
    # tao imbalance) toi luc nen tin hieu phan ung (i) - gia tri NHO = vao
    # NGAY con "nong", gia tri LON = da co thoi gian sideway/cooldown truoc do.
    # Backtest 2463 tin hieu/70 coin/45 ngay xac nhan RO RET: bucket 0-2 nen
    # avgR=+0.059, 6-10 nen avgR=-0.071 (am!), nhung 11-20 nen avgR=+0.243,
    # >20 nen avgR=+0.287 - ngưỡng >=10 nen cho totalR CAO NHAT (+364.51 vs
    # +379.69 khong loc, giu 59% so lenh).
    candles_since_formation = i - ob_formation_i
    if candles_since_formation < OB_MIN_CANDLES_SINCE_FORMATION:
        return {"direction": None}

    # 01/09/2026 (THEM loc "quet thanh khoan day rong" theo yeu cau truc tiep
    # nguoi dung, sau khi phan tich 139 lenh THAT cho thay WR chenh lech manh
    # - xem giai thich day du tai OB_FILTER_LIQUIDITY_SWEEP dau file): neu
    # nen tin hieu da "quet" xuyen qua (low < muc thap nhat cua
    # OB_SWEEP_LOOKBACK nen M5 NGAY TRUOC do, roi dong cua tro lai TREN muc
    # do) thi LOAI tin hieu - khac vung OB (ob_bottom) o tren, day la muc cau
    # truc RONG HON, backtest 3208 tin hieu/70 coin/45 ngay xac nhan: nhom
    # "co quet" avgR=-0.069 (am) vs nhom "khong quet" avgR=+0.069 (duong),
    # loai bo nhom nay giup totalR TANG tu +138.81 len +180.29.
    if OB_FILTER_LIQUIDITY_SWEEP and n >= OB_SWEEP_LOOKBACK + 1:
        pre_sweep_lows = lows[i - OB_SWEEP_LOOKBACK:i]
        if len(pre_sweep_lows) == OB_SWEEP_LOOKBACK:
            swing_low_pre = min(pre_sweep_lows)
            if bar_low < swing_low_pre and bar_close > swing_low_pre:
                return {"direction": None}

    # 01/09/2026 (THEM loc "rau tren dai hon than nen" theo yeu cau truc tiep
    # nguoi dung "back test lại trên các lệnh cũ của bot và cả ở ngoài: không
    # vào nếu cây M15 hoặc cây M5 hiện tại đang có râu trên dài hơn thân nến
    # kể cả nến xanh": rau_tren = high - max(open,close); than = |close-open|;
    # reject = rau_tren > than - AP DUNG CA nen xanh. Kiem tra tren CA nen M5
    # tin hieu (bar_*) LAN nen M15 "hien tai" (ghep TU cac nen M5 trong CUNG
    # khung 15 phut, tinh toi HET nen tin hieu - co the chua dong). Backtest
    # 2945 tin hieu/70 coin/45 ngay (DA tinh tren nen filter sweep o tren):
    # nhom "co reject" (M5 HOAC M15) avgR=-0.058 (am, n=1063) vs "khong"
    # avgR=+0.112 (duong, n=1882) - loai bo giup totalR TANG tu +149.19 len
    # +211.16. Mac dinh BAT (true).
    if OB_FILTER_WICK_REJECT:
        m5_body = abs(bar_close - bar_open)
        m5_upper_wick = bar_high - max(bar_open, bar_close)
        m5_reject = m5_upper_wick > m5_body
        m15_reject = False
        ts_i = m5_closed[i].get("ts")
        if ts_i is not None:
            bucket_start = (ts_i // 900000) * 900000
            j = i
            while j - 1 >= 0 and (m5_closed[j - 1].get("ts") or -1) >= bucket_start:
                j -= 1
            m15_open = opens[j]
            m15_high = max(highs[j:i + 1])
            m15_low = min(lows[j:i + 1])
            m15_close = bar_close
            m15_body = abs(m15_close - m15_open)
            m15_upper_wick = m15_high - max(m15_open, m15_close)
            m15_reject = m15_upper_wick > m15_body
        if m5_reject or m15_reject:
            return {"direction": None}

    return {
        "direction": "Buy",
        "entry": entry,
        "sl": sl,
        "atr": entry - sl,
        "max_risk_usd": OB_TARGET_RISK_USD,
        "trailing": True,
        "trail_style": "orderblock_m5",
        "pattern": f"OrderBlockReaction{pattern}",
    }


def evaluate_orderblock_reaction_short(m5_closed: List[Dict], zone_min_pct: Optional[float] = None) -> Dict:
    """M_OrderBlockShort (THEM 02/09/2026 - xem block config OB_SHORT_* dau
    file de biet day du lich su backtest/kiem chung: tot nhat n=397/45 ngay,
    WR=55.2%, PnL=+$379). DAO NGUOC HOAN TOAN evaluate_orderblock_reaction():
    tim vung Order Block KHANG CU (thay vi CAU) gan nhat con hieu luc (cao/
    thap dao nguoc so voi ham goc), roi kiem tra 2 kieu phan ung:
      A_short) Cham vung roi rut rau LIEN xuong NGAY TREN NEN CUOI CUNG (dong
         cua bat lai DUOI vung, ty le rau tren >= OB_WICK_RATIO_MIN). SL =
         dinh vung Order Block.
      B_short) KHAC voi Pattern B cua ban Long (single-candle) - day la mau
         2 NEN CO DO TRE, dung DUNG logic da backtest/validate (xem
         bt_ob_short_mirror*.py trong lich su session): 1 nen BAT KY dam
         xuyen QUA dinh vung (high>ob_top) VA dong cua LA NEN DO (close<open)
         -> GHI NHAN pierce_high=high cua nen do (CHUA vao lenh). Sau do, MOT
         nen SAU (bat ky luc nao, khong nhat thiet nen ke tiep) neu gia quay
         lai cham vung (low<=ob_top) TRONG KHI pierce_high dang duoc ghi
         nhan -> VAO LENH tai nen do, SL = pierce_high (dinh nen dam xuyen
         GOC). 02/09/2026 (SUA LOI phat hien qua differential-test doi voi
         logic da backtest - ban dau vo tinh copy nham cau truc single-candle
         cua ham Long): PHAI di lai (replay) toan bo lich su tu i=2 de
         pierce_high duoc mang dung trang thai qua nhieu nen, KHONG THE chi
         kiem tra rieng nen cuoi cung nhu Pattern A.
    Thoat trailing dung CHUNG trail_style="orderblock_m5" voi ban Long (co che
    da tong quat hoa theo d_sign, khong can sua gi them - xem _monitor_cycle()
    va block config OB_SHORT_* de biet ly do khong tao style rieng)."""
    if len(m5_closed) < OB_ATR_PERIOD + 20:
        return {"direction": None}
    highs = [c["high"] for c in m5_closed]
    lows = [c["low"] for c in m5_closed]
    closes = [c["close"] for c in m5_closed]
    opens = [c["open"] for c in m5_closed]
    n = len(m5_closed)
    atr200 = _wilder_atr_series(m5_closed, OB_ATR_PERIOD)
    atr14 = _wilder_atr_series(m5_closed, OB_ATR_WICK_PERIOD)

    ob_top = None
    ob_bottom = None
    pierce_high = None
    pattern, sl = None, None
    last_i = n - 1
    for i in range(2, n):
        high_i, low_im2, low_im1, high_im2 = highs[i], lows[i - 2], lows[i - 1], highs[i - 2]
        if high_i > 0:
            filt_down = (low_im2 - high_i) / high_i * 100
            if low_im2 > high_i and low_im2 > low_im1 and high_im2 > high_i and filt_down > OB_GAP_FILTER_PCT:
                new_bottom = low_im2
                new_top = new_bottom + atr200[i]
                if new_top > new_bottom:
                    ob_top, ob_bottom = new_top, new_bottom
                    pierce_high = None
        if ob_top is not None and lows[i] > ob_top:
            ob_top, ob_bottom = None, None
            pierce_high = None

        if ob_top is None:
            continue
        bar_high, bar_low, bar_close, bar_open = highs[i], lows[i], closes[i], opens[i]
        touched = bar_high >= ob_bottom
        rejected_below = bar_close < ob_bottom
        bar_range = bar_high - bar_low
        wick_ratio = (bar_high - bar_close) / bar_range if bar_range > 0 else 0.0
        cur_pattern, cur_sl = None, None
        if touched and rejected_below and wick_ratio >= OB_WICK_RATIO_MIN:
            cur_pattern, cur_sl = "A_short", ob_top
        else:
            pierced = bar_high > ob_top
            is_red = bar_close < bar_open
            if pierced and is_red:
                pierce_high = bar_high
            elif pierce_high is not None and bar_low <= ob_top:
                cur_pattern, cur_sl = "B_short", pierce_high
                pierce_high = None
        if i == last_i:
            pattern, sl = cur_pattern, cur_sl

    if pattern is None:
        return {"direction": None}
    i = last_i
    bar_high, bar_low, bar_close, bar_open = highs[i], lows[i], closes[i], opens[i]
    entry = bar_close
    if sl is None or sl <= entry:
        return {"direction": None}

    # Mirror OB_REQUIRE_GREEN_OR_LONG_WICK: ben Long chap nhan nen XANH vo
    # dieu kien, chi kiem tra nen DO can rau duoi dai. Mirror dung cho Short:
    # chap nhan nen DO vo dieu kien, chi nen XANH can rau TREN dai (>=
    # OB_RED_WICK_BODY_RATIO x toan bo nen) - xem giai thich day du tai
    # evaluate_orderblock_reaction().
    if OB_REQUIRE_GREEN_OR_LONG_WICK:
        is_green = bar_close > bar_open
        if is_green:
            total_range = bar_high - bar_low
            upper_wick = bar_high - max(bar_open, bar_close)
            candle_ok = upper_wick >= OB_RED_WICK_BODY_RATIO * total_range if total_range > 0 else False
            if not candle_ok:
                return {"direction": None}

    # 02/09/2026 (backtest xac nhan zone rong hon giup Short - xem
    # OB_SHORT_ZONE_MIN_PCT dau file, KHAC nguong OB_ZONE_SIZE_MIN_PCT cua
    # Long).
    zone_size_pct = (ob_top - ob_bottom) / entry * 100
    _zmin = OB_SHORT_ZONE_MIN_PCT if zone_min_pct is None else zone_min_pct
    if zone_size_pct < _zmin:
        return {"direction": None}

    # Mirror loc "quet thanh khoan dinh rong" (nguoc chieu voi ban Long dung
    # pre-sweep LOWS) - xem giai thich day du tai evaluate_orderblock_reaction().
    if OB_FILTER_LIQUIDITY_SWEEP and n >= OB_SWEEP_LOOKBACK + 1:
        pre_sweep_highs = highs[i - OB_SWEEP_LOOKBACK:i]
        if len(pre_sweep_highs) == OB_SWEEP_LOOKBACK:
            swing_high_pre = max(pre_sweep_highs)
            if bar_high > swing_high_pre and bar_close < swing_high_pre:
                return {"direction": None}

    # Mirror loc "rau duoi dai hon than nen" (nguoc chieu voi ban Long kiem
    # tra rau TREN) - AP DUNG CA nen do. Kiem tra tren CA nen M5 tin hieu LAN
    # nen M15 "hien tai" - xem giai thich day du tai evaluate_orderblock_reaction().
    if OB_FILTER_WICK_REJECT:
        m5_body = abs(bar_close - bar_open)
        m5_lower_wick = min(bar_open, bar_close) - bar_low
        m5_reject = m5_lower_wick > m5_body
        m15_reject = False
        ts_i = m5_closed[i].get("ts")
        if ts_i is not None:
            bucket_start = (ts_i // 900000) * 900000
            j = i
            while j - 1 >= 0 and (m5_closed[j - 1].get("ts") or -1) >= bucket_start:
                j -= 1
            m15_open = opens[j]
            m15_high = max(highs[j:i + 1])
            m15_low = min(lows[j:i + 1])
            m15_close = bar_close
            m15_body = abs(m15_close - m15_open)
            m15_lower_wick = min(m15_open, m15_close) - m15_low
            m15_reject = m15_lower_wick > m15_body
        if m5_reject or m15_reject:
            return {"direction": None}

    return {
        "direction": "Sell",
        "entry": entry,
        "sl": sl,
        "atr": sl - entry,
        "max_risk_usd": OB_SHORT_TARGET_RISK_USD,
        "trailing": True,
        "trail_style": "orderblock_m5",
        "pattern": f"OrderBlockShort{pattern}",
    }


def _macd_series(closes: List[float], fast: int = MACD_FAST, slow: int = MACD_SLOW, signal: int = MACD_SIGNAL):
    """MACD chuan: EMA nhanh - EMA cham, signal = EMA(macd_line). Tra ve
    (macd_line, signal_line, histogram), cung do dai voi closes."""
    ema_fast = _ema_series(closes, fast)
    ema_slow = _ema_series(closes, slow)
    macd_line = [f - s for f, s in zip(ema_fast, ema_slow)]
    signal_line = _ema_series(macd_line, signal)
    histogram = [m - s for m, s in zip(macd_line, signal_line)]
    return macd_line, signal_line, histogram


def _stochastic_series(klines: List[Dict], k_period: int = STOCH_K_PERIOD,
                        k_smooth: int = STOCH_K_SMOOTH, d_smooth: int = STOCH_D_SMOOTH):
    """Stochastic Oscillator chuan (%K tho -> lam muot k_smooth -> %D lam
    muot d_smooth tiep). Tra ve (%K, %D), cung do dai voi klines."""
    n = len(klines)
    raw_k = [50.0] * n
    for i in range(n):
        window = klines[max(0, i - k_period + 1): i + 1]
        hh = max(k["high"] for k in window)
        ll = min(k["low"] for k in window)
        raw_k[i] = 100.0 * (klines[i]["close"] - ll) / (hh - ll) if hh > ll else 50.0

    def _sma(vals, period):
        out = []
        for i in range(len(vals)):
            w = vals[max(0, i - period + 1): i + 1]
            out.append(sum(w) / len(w))
        return out

    k_line = _sma(raw_k, k_smooth)
    d_line = _sma(k_line, d_smooth)
    return k_line, d_line


def _bollinger_bands(closes: List[float], period: int = BB_PERIOD, mult: float = BB_MULT):
    """Bollinger Bands chuan (SMA + do lech chuan). Tra ve (upper, mid,
    lower), cung do dai voi closes."""
    n = len(closes)
    upper, mid, lower = [0.0] * n, [0.0] * n, [0.0] * n
    for i in range(n):
        w = closes[max(0, i - period + 1): i + 1]
        m = sum(w) / len(w)
        var = sum((x - m) ** 2 for x in w) / len(w)
        sd = var ** 0.5
        mid[i], upper[i], lower[i] = m, m + mult * sd, m - mult * sd
    return upper, mid, lower


def _donchian_channel(klines: List[Dict], length: int):
    """Kenh Donchian (dung cho M10): Highest High / Lowest Low cua `length`
    nen TRUOC nen hien tai (KHONG bao gom chinh nen do). Day la diem de sai
    pho bien nhat khi lam Donchian breakout - neu lot ca nen hien tai vao
    cua so tinh, breakout se KHONG BAO GIO kich hoat duoc vi 1 nen khong the
    tu vuot qua chinh no. Tra ve (upper, lower, mid), cung do dai voi
    klines (0.0 o cac diem dau chua du `length` nen TRUOC do)."""
    n = len(klines)
    highs = [k["high"] for k in klines]
    lows = [k["low"] for k in klines]
    upper, lower, mid = [0.0] * n, [0.0] * n, [0.0] * n
    for i in range(length, n):
        window_high = highs[i - length:i]
        window_low = lows[i - length:i]
        upper[i] = max(window_high)
        lower[i] = min(window_low)
        mid[i] = (upper[i] + lower[i]) / 2
    return upper, lower, mid


def _rsi_series(closes: List[float], period: int = RSI_PERIOD) -> List[float]:
    """RSI kieu Wilder (dung cho FOMO scan - muc 1 file quy_tac_fomo). Tra ve
    list cung do dai voi closes, cac gia tri dau (chua du du lieu) = 50.0
    (trung tinh, khong gay canh bao qua mua/qua ban gia)."""
    n = len(closes)
    rsi = [50.0] * n
    if n < period + 1:
        return rsi
    gains = [max(closes[i] - closes[i - 1], 0.0) for i in range(1, n)]
    losses = [max(closes[i - 1] - closes[i], 0.0) for i in range(1, n)]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    rsi[period] = 100.0 if avg_loss == 0 else 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
    for i in range(period + 1, n):
        g, l = gains[i - 1], losses[i - 1]
        avg_gain = (avg_gain * (period - 1) + g) / period
        avg_loss = (avg_loss * (period - 1) + l) / period
        rsi[i] = 100.0 if avg_loss == 0 else 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
    return rsi


# ================= 7 CHIEN LUOC SCALPING M5 (port tu strategies.py nguoi
# dung cung cap) - moi ham la 1 "tang" doc lap, deu tra ve dict CUNG HINH
# DANG (direction/entry/sl/atr/risk_per_unit/tp1_r_mult=1.0*risk tuong duong
# TP goc/close_frac=1.0/max_risk_usd/pattern/reason) de tai su dung NGUYEN
# VEN run_cycle()/_monitor_cycle() - close_frac=1.0 nghia la CHOT HET 100%
# tai TP (khong chia 2 muc nhu truoc), dung logic voi backtest.py goc. =====

def _finalize_m5_signal(pattern_name: str, direction: str, entry: float, sl: float, tp: float,
                         atr_now: Optional[float], reason: str) -> Dict:
    risk = abs(entry - sl)
    if risk <= 0:
        return {"direction": None, "reason": f"{pattern_name}: risk=0 (SL trung Entry)"}
    tp1_r_mult = abs(tp - entry) / risk
    return {
        "direction": direction, "pattern": pattern_name, "entry": entry, "sl": sl,
        "atr": atr_now if atr_now and atr_now > 0 else risk, "risk_per_unit": risk,
        "tp1_r_mult": tp1_r_mult, "close_frac": 1.0, "max_risk_usd": MAX_RISK_USD,
        "is_fomo": False, "is_m1_pattern": False,
        "tp1": tp, "tp2": tp, "reason": reason,
    }


def evaluate_m3_bb_regime(m5_klines: List[Dict]) -> Dict:
    """M3 (ES) - Bollinger(20,2) + EMA50, TU NHAN DIEN range vs trend qua
    BandWidth=(BB_up-BB_low)/BB_mid. Range (BandWidth nho) -> danh dao chieu
    tai bien BB, TP=mid. Trend -> chi danh theo huong doc EMA50, entry khi
    gia pullback ve mid roi bat lai theo huong trend, TP=RR x risk."""
    n = len(m5_klines)
    if n < 60:
        return {"direction": None, "reason": "chua du du lieu (M3 BollingerRegime)"}
    closes = [k["close"] for k in m5_klines]
    up, mid, low = _bollinger_bands(closes, BB_PERIOD, BB_MULT)
    e50 = _ema_series(closes, 50)
    i = n - 1
    close, prev_close = closes[i], closes[i - 1]
    if mid[i] == 0:
        return {"direction": None, "reason": "M3 BollingerRegime: BB mid=0"}
    band_width = (up[i] - low[i]) / mid[i]
    is_range = band_width < M3_BB_WIDTH_THRESHOLD

    if is_range:
        if close <= low[i] and close > prev_close:
            sl = low[i] - (up[i] - low[i]) * 0.1
            tp = mid[i]
            if tp <= close:
                return {"direction": None, "reason": "M3 BollingerRegime: TP<=Entry (range long), bo qua"}
            return _finalize_m5_signal("M3_BollingerRegime", "Buy", close, sl, tp, None,
                                        "BB range: dao chieu tai bien duoi")
        if close >= up[i] and close < prev_close:
            sl = up[i] + (up[i] - low[i]) * 0.1
            tp = mid[i]
            if tp >= close:
                return {"direction": None, "reason": "M3 BollingerRegime: TP>=Entry (range short), bo qua"}
            return _finalize_m5_signal("M3_BollingerRegime", "Sell", close, sl, tp, None,
                                        "BB range: dao chieu tai bien tren")
        return {"direction": None, "reason": "M3 BollingerRegime: dang range nhung gia chua cham bien BB"}

    slope = e50[i] - e50[i - 5]
    cross_up_mid = prev_close <= mid[i - 1] and close > mid[i]
    cross_dn_mid = prev_close >= mid[i - 1] and close < mid[i]
    if slope > 0 and cross_up_mid:
        sl = low[i]
        tp = close + M3_BB_RR * (close - sl)
        if close - sl > 0:
            return _finalize_m5_signal("M3_BollingerRegime", "Buy", close, sl, tp, None,
                                        "BB trend: pullback mid, EMA50 dang tang")
    if slope < 0 and cross_dn_mid:
        sl = up[i]
        tp = close - M3_BB_RR * (sl - close)
        if sl - close > 0:
            return _finalize_m5_signal("M3_BollingerRegime", "Sell", close, sl, tp, None,
                                        "BB trend: pullback mid, EMA50 dang giam")
    return {"direction": None, "reason": "M3 BollingerRegime: dang trend nhung chua cat lai duong mid"}


def evaluate_m4_meanrev_atr(m5_klines: List[Dict]) -> Dict:
    """M4 (RU) - Mean reversion tai bien Bollinger(20,2). TP = k x ATR (nho,
    mac dinh 0.35xATR - "an chac" thay vi RR lon). SL = qua khoi diem cuc
    tri N nen gan nhat."""
    n = len(m5_klines)
    if n < 35:
        return {"direction": None, "reason": "chua du du lieu (M4 MeanReversionATR)"}
    closes = [k["close"] for k in m5_klines]
    up, mid, low = _bollinger_bands(closes, BB_PERIOD, BB_MULT)
    atr_s = _atr_series(m5_klines, ATR_PERIOD)
    i = n - 1
    close, cur_atr = closes[i], atr_s[i]
    if cur_atr <= 0:
        return {"direction": None, "reason": "M4 MeanReversionATR: ATR khong hop le"}
    lb = M4_MEANREV_SL_LOOKBACK

    if close < low[i]:
        sl = min(k["low"] for k in m5_klines[max(0, i - lb):i + 1]) - 0.1 * cur_atr
        tp = close + M4_MEANREV_ATR_K * cur_atr
        return _finalize_m5_signal("M4_MeanReversionATR", "Buy", close, sl, tp, cur_atr,
                                    "Mean reversion: gia duoi bien duoi BB")
    if close > up[i]:
        sl = max(k["high"] for k in m5_klines[max(0, i - lb):i + 1]) + 0.1 * cur_atr
        tp = close - M4_MEANREV_ATR_K * cur_atr
        return _finalize_m5_signal("M4_MeanReversionATR", "Sell", close, sl, tp, cur_atr,
                                    "Mean reversion: gia tren bien tren BB")
    return {"direction": None, "reason": "M4 MeanReversionATR: gia chua vuot bien Bollinger"}


def evaluate_m6_ema_pullback(m5_klines: List[Dict]) -> Dict:
    """M6 (JP) - EMA8/EMA20 pullback, 3 buoc: (1) cham EMA20 trong xu huong,
    (2) nen bounce (close>open) xac nhan, (3) gia vuot lai EMA8 -> VAO LENH.
    Ban goc (strategies.py) dung STATE MACHINE luu giua cac lan goi (path-
    dependent qua thoi gian); bot nay quet lai TU DAU moi vong qua API nen
    KHONG the giu instance-state - TAI TAO tuong duong bang cach QUET LUI
    (toi da 20 nen) tu nen hien tai de tim: xu huong GIU LIEN TUC + co nen
    cham EMA20 + sau do co nen bounce, roi kiem tra nen HIEN TAI da vuot lai
    EMA8 hay chua."""
    n = len(m5_klines)
    if n < 30:
        return {"direction": None, "reason": "chua du du lieu (M6 EMAPullback3Step)"}
    closes = [k["close"] for k in m5_klines]
    e8, e20 = _ema_series(closes, 8), _ema_series(closes, 20)
    i = n - 1
    close_i, open_i = m5_klines[i]["close"], m5_klines[i]["open"]
    max_lookback = 20

    def uptrend_at(j):
        return closes[j] > e20[j] and e8[j] > e20[j]

    def downtrend_at(j):
        return closes[j] < e20[j] and e8[j] < e20[j]

    if uptrend_at(i) and close_i > e8[i]:
        touch_idx = None
        for j in range(i - 1, max(0, i - max_lookback) - 1, -1):
            if not uptrend_at(j):
                break
            if m5_klines[j]["low"] <= e20[j]:
                touch_idx = j
                break
        if touch_idx is not None and any(m5_klines[k]["close"] > m5_klines[k]["open"]
                                          for k in range(touch_idx + 1, i)):
            sl = e20[i] * 0.999
            tp = close_i + M6_PULLBACK_RR * (close_i - sl)
            if close_i - sl > 0:
                return _finalize_m5_signal("M6_EMAPullback3Step", "Buy", close_i, sl, tp, None,
                                            "EMA20 pullback -> bounce -> vuot lai EMA8")

    if downtrend_at(i) and close_i < e8[i]:
        touch_idx = None
        for j in range(i - 1, max(0, i - max_lookback) - 1, -1):
            if not downtrend_at(j):
                break
            if m5_klines[j]["high"] >= e20[j]:
                touch_idx = j
                break
        if touch_idx is not None and any(m5_klines[k]["close"] < m5_klines[k]["open"]
                                          for k in range(touch_idx + 1, i)):
            sl = e20[i] * 1.001
            tp = close_i - M6_PULLBACK_RR * (sl - close_i)
            if sl - close_i > 0:
                return _finalize_m5_signal("M6_EMAPullback3Step", "Sell", close_i, sl, tp, None,
                                            "EMA20 pullback -> bounce -> vuot lai EMA8 (giam)")

    return {"direction": None, "reason": "M6 EMAPullback3Step: chua du 3 buoc (cham EMA20 -> bounce -> vuot EMA8)"}


def _impulse_macd(m_klines: List[Dict], ma_len: int, signal_len: int):
    """Loi Impulse MACD (dung cho M8): md=duong Impulse MACD, sb=duong tin
    hieu (SMA cua md qua signal_len nen). Nguon = HLC3 (trung binh High/Low/
    Close), bien tren/duoi = SMMA(High)/SMMA(Low), duong giua = ZLEMA(HLC3) -
    md = phan chenh lech cua duong giua ra khoi bien SMMA (0 neu nam trong)."""
    highs = [k["high"] for k in m_klines]
    lows = [k["low"] for k in m_klines]
    src = [(k["high"] + k["low"] + k["close"]) / 3 for k in m_klines]
    hi = _smma_series(highs, ma_len)
    lo = _smma_series(lows, ma_len)
    mi = _zlema_series(src, ma_len)
    md = []
    for m, h, l in zip(mi, hi, lo):
        if m > h:
            md.append(m - h)
        elif m < l:
            md.append(m - l)
        else:
            md.append(0.0)
    sb = _sma_series(md, signal_len)
    return md, sb


def evaluate_m8_impulse_macd(m15_klines: List[Dict], h1_klines: List[Dict]) -> Dict:
    """M8 - Impulse MACD confluence (chien luoc nguoi dung cung cap 09/08/2026,
    CHIEN LUOC 2 KHUNG - KHAC 7 chien luoc con lai vi can CA H1 lan M15):
    1) Loc xu huong: EMA200 tren H1 (gia dong cua > EMA200 = up, < = down).
    2) Tin hieu vao lenh: diem cat Impulse MACD (ma_len=34 mac dinh) TREN M15.
    3) Xac nhan: RSI14(M15) dong thuan huong (Buy: RSI>nguong va dang tang;
       Sell: RSI<nguong va dang giam) VA impulse MACD cung dau voi huong.
    SL = ATR14(M15) x M8_ATR_MULT, TP = RR co dinh (mac dinh 2.0R) x cung
    khoang SL - dung ham quet rieng _make_scan_fn_m8() (fetch ca H1 + M15),
    KHONG dung _make_scan_fn() dung chung cho 7 chien luoc M5 con lai."""
    if len(h1_klines) < M8_TREND_EMA_LEN:
        return {"direction": None, "reason": "chua du du lieu H1 cho EMA200 (M8)"}
    h1_closes = [k["close"] for k in h1_klines]
    h1_ema = _ema_series(h1_closes, M8_TREND_EMA_LEN)
    last_h1_close, last_h1_ema = h1_closes[-1], h1_ema[-1]
    if last_h1_close > last_h1_ema:
        trend_bias = "up"
    elif last_h1_close < last_h1_ema:
        trend_bias = "down"
    else:
        return {"direction": None, "reason": "M8: H1 chua ro xu huong (gia = EMA200)"}

    n = len(m15_klines)
    if n < M8_MACD_LEN + M8_SIGNAL_LEN + 2:
        return {"direction": None, "reason": "chua du du lieu M15 (M8 Impulse MACD)"}
    md, sb = _impulse_macd(m15_klines, M8_MACD_LEN, M8_SIGNAL_LEN)
    closes = [k["close"] for k in m15_klines]
    rsi_s = _rsi_series(closes, M8_RSI_LEN)
    atr_s = _atr_series(m15_klines, M8_ATR_LEN)
    i = n - 1
    cur_atr = atr_s[i]
    if cur_atr <= 0:
        return {"direction": None, "reason": "M8: ATR khong hop le"}

    crossed_up = md[i - 1] <= sb[i - 1] and md[i] > sb[i]
    crossed_dn = md[i - 1] >= sb[i - 1] and md[i] < sb[i]
    rsi_rising = rsi_s[i] > rsi_s[i - 1]
    rsi_falling = rsi_s[i] < rsi_s[i - 1]
    close = closes[i]

    if (trend_bias == "up" and crossed_up and md[i] > 0
            and rsi_s[i] > M8_RSI_BULL_LEVEL and rsi_rising):
        sl = close - M8_ATR_MULT * cur_atr
        tp = close + M8_ATR_MULT * cur_atr * M8_RR
        return _finalize_m5_signal("M8_ImpulseMACD", "Buy", close, sl, tp, cur_atr,
                                    "H1 tang + Impulse MACD cat len + RSI dong thuan")
    if (trend_bias == "down" and crossed_dn and md[i] < 0
            and rsi_s[i] < M8_RSI_BEAR_LEVEL and rsi_falling):
        sl = close + M8_ATR_MULT * cur_atr
        tp = close - M8_ATR_MULT * cur_atr * M8_RR
        return _finalize_m5_signal("M8_ImpulseMACD", "Sell", close, sl, tp, cur_atr,
                                    "H1 giam + Impulse MACD cat xuong + RSI dong thuan")
    return {"direction": None, "reason": "M8: chua du dieu kien confluence (xu huong+cat+RSI)"}


def _zigzag_pivots(klines: List[Dict], pct: float):
    """ZigZag % chuan tren 1 danh sach klines (dung high/low) - tra ve list
    (idx, 'H'/'L', price) CAC DIEM DA XAC NHAN (confirmed) theo thu tu thoi
    gian. Dung cho M11 de tim cac muc HO TRO (pivot 'L') tren khung H4."""
    highs = [k["high"] for k in klines]
    lows = [k["low"] for k in klines]
    n = len(highs)
    pivots = []
    if n < 2:
        return pivots
    mode = "seek_high"
    ext_price, ext_idx = highs[0], 0
    for i in range(1, n):
        if mode == "seek_high":
            if highs[i] > ext_price:
                ext_price, ext_idx = highs[i], i
            if (ext_price - lows[i]) / ext_price >= pct:
                pivots.append((ext_idx, "H", ext_price))
                mode = "seek_low"
                ext_price, ext_idx = lows[i], i
        else:
            if lows[i] < ext_price:
                ext_price, ext_idx = lows[i], i
            if (highs[i] - ext_price) / ext_price >= pct:
                pivots.append((ext_idx, "L", ext_price))
                mode = "seek_high"
                ext_price, ext_idx = highs[i], i
    return pivots


def _m11_btc_uptrend(ex: "Exchange") -> bool:
    """BTC co dang tang tren CA M15 LAN M5 hay khong (EMA9>EMA21 tren ca 2
    khung) - dieu kien loc CHI ap dung cho coin bien dong THAP (duoi
    M11_VOLATILITY_THRESHOLD_PCT, xem _m11_coin_volatility_pct()/_make_scan_
    fn_m11()). Loi mang -> tra ve False (an toan hon: bo qua tin hieu con hon
    la vao lenh khi khong chac chan trang thai BTC)."""
    try:
        m15_raw = ex.get_klines(M11_BTC_SYMBOL, M11_M15_INTERVAL, limit=M11_BTC_FILTER_LOOKBACK)
        m5_raw = ex.get_klines(M11_BTC_SYMBOL, M5_INTERVAL, limit=M11_BTC_FILTER_LOOKBACK)
    except Exception as e:
        log.warning("M11: khong lay duoc nen %s de kiem tra xu huong: %s", M11_BTC_SYMBOL, e)
        return False
    m15_closes = [k["close"] for k in m15_raw]
    m5_closes = [k["close"] for k in m5_raw]
    if len(m15_closes) < 22 or len(m5_closes) < 22:
        return False
    m15_up = _ema_series(m15_closes, 9)[-1] > _ema_series(m15_closes, 21)[-1]
    m5_up = _ema_series(m5_closes, 9)[-1] > _ema_series(m5_closes, 21)[-1]
    return m15_up and m5_up


def _m11_coin_volatility_pct(h4_klines: List[Dict], lookback: int = M11_VOLATILITY_LOOKBACK_H4) -> Optional[float]:
    """Bien dong TRUNG BINH cua 1 coin - TB (H4.high-H4.low)/H4.close tren
    `lookback` nen H4 GAN NHAT (mac dinh 42 nen ~7 ngay). Day la chi so THAY
    THE cho danh sach coin von hoa lon CO DINH truoc day - dung PHAN LOAI
    DONG moi coin bot gap phai thanh "yen tinh" (< M11_VOLATILITY_THRESHOLD_
    PCT, can loc BTC + R:R 1.5) hay "bien dong manh" (>= nguong, R:R 3.0,
    khong can loc BTC) - xem giai thich chi tiet tai M11_VOLATILITY_
    THRESHOLD_PCT. Tra ve None neu chua du du lieu."""
    if len(h4_klines) < lookback:
        return None
    window = h4_klines[-lookback:]
    ranges = [(k["high"] - k["low"]) / k["close"] for k in window if k.get("close", 0) > 0]
    if not ranges:
        return None
    return sum(ranges) / len(ranges)


def evaluate_m11_hammer_support(m15_klines: List[Dict], h4_klines: List[Dict],
                                 rr: float = M11_RR) -> Dict:
    """M11 - Hammer tai ho tro H4 + dong thuan RSI/Volume/MACD/EMA (tim ra
    qua backtest tham so tren 10 coin bien dong manh 11/08/2026, KIEM CHUNG
    OUT-OF-SAMPLE tren du lieu tach rieng - xem pattern_search_v4_holdout.py
    trong scratchpad). CHI GIAO DICH LONG (phia Short khong co edge dang tin
    qua backtest). Dieu kien (TAT CA phai dung):
      1) Nen M15 cuoi cung la Hammer "can doi" - bong duoi >=M11_WICK_MIN VA
         <=M11_LOWER_WICK_MAX (qua dai la DAU HIEU XAU, khong phai tot hon -
         phat hien nguoc truc giac tu phan tich SL vs TP), than <=M11_BODY_MAX,
         bong tren >=M11_UPPER_WICK_MIN (Hammer "hoan hao" khong bong tren it
         tin cay hon).
      2) Day nen cach 1 muc ho tro H4 (ZigZag pivot 'L' DA XAC NHAN truoc do)
         trong pham vi M11_SR_TOL_PCT.
      3) RSI14(M15) <= M11_RSI_TH (qua ban vua phai - QUA thap lai KEM hon).
      4) Volume nen tin hieu >= M11_VOL_MULT x TB20.
      5) MACD histogram(M15) dang CAI THIEN (tang so nen truoc).
      6) Gia dong cua <= EMA21(M15) x 1.01 (gan/duoi EMA21).
    SL = day nen - M11_SL_BUFFER_PCT. TP = entry + rr x risk - `rr` do NGUOI
    GOI truyen vao (KHONG qua _apply_uniform_tp): _make_scan_fn_m11() TU
    CHON rr theo bien dong TB cua coin (_m11_coin_volatility_pct()) - coin
    "yen tinh" (< nguong) dung M11_LARGECAP_RR=1.5, coin bien dong manh dung
    M11_RR=3.0 - xem ghi chu day du tai M11_VOLATILITY_THRESHOLD_PCT."""
    n15 = len(m15_klines)
    if n15 < 30:
        return {"direction": None, "reason": "M11: chua du du lieu M15"}
    if len(h4_klines) < 20:
        return {"direction": None, "reason": "M11: chua du du lieu H4"}

    i = n15 - 1
    c = m15_klines[i]
    o_, h_, l_, close = c["open"], c["high"], c["low"], c["close"]
    rng = h_ - l_
    if rng <= 0:
        return {"direction": None, "reason": "M11: nen tin hieu khong co bien do (rng=0)"}
    body_ratio = abs(close - o_) / rng
    lower_ratio = (min(o_, close) - l_) / rng
    upper_ratio = (h_ - max(o_, close)) / rng
    is_hammer = (M11_WICK_MIN <= lower_ratio <= M11_LOWER_WICK_MAX
                 and body_ratio <= M11_BODY_MAX and upper_ratio >= M11_UPPER_WICK_MIN)
    if not is_hammer:
        return {"direction": None, "reason": "M11: nen cuoi khong phai Hammer 'can doi' hop le"}

    pivots = _zigzag_pivots(h4_klines, M11_ZIGZAG_PCT)
    supports = [price for _, kind, price in pivots if kind == "L"]
    if not supports:
        return {"direction": None, "reason": "M11: chua co muc ho tro H4 nao duoc xac nhan"}
    dist_pct = min(abs(s - l_) / l_ for s in supports)
    if dist_pct > M11_SR_TOL_PCT:
        return {"direction": None, "reason": f"M11: gia cach ho tro gan nhat {dist_pct*100:.2f}% (>nguong)"}

    closes = [k["close"] for k in m15_klines]
    rsi_s = _rsi_series(closes, RSI_PERIOD)
    if rsi_s[i] > M11_RSI_TH:
        return {"direction": None, "reason": f"M11: RSI14={rsi_s[i]:.1f} > nguong {M11_RSI_TH}"}

    vols = [k.get("volume", 0.0) for k in m15_klines]
    vol_avg20 = _sma_series(vols, 20)
    if vol_avg20[i] <= 0 or vols[i] < M11_VOL_MULT * vol_avg20[i]:
        return {"direction": None, "reason": "M11: volume nen tin hieu chua du manh"}

    _, _, macd_hist = _macd_series(closes, MACD_FAST, MACD_SLOW, MACD_SIGNAL)
    if not (macd_hist[i] > macd_hist[i - 1]):
        return {"direction": None, "reason": "M11: MACD histogram chua cai thien"}

    ema21 = _ema_series(closes, 21)
    if not (close <= ema21[i] * 1.01):
        return {"direction": None, "reason": "M11: gia chua gan/duoi EMA21"}

    sl = l_ * (1 - M11_SL_BUFFER_PCT)
    risk = close - sl
    if risk <= 0:
        return {"direction": None, "reason": "M11: risk khong hop le (SL>=entry)"}
    tp = close + rr * risk
    return {
        "direction": "Buy", "pattern": "M11_HammerSupportMTF", "entry": close, "sl": sl,
        "atr": risk, "risk_per_unit": risk, "tp1_r_mult": rr, "tp2_r_mult": rr,
        "close_frac": 1.0, "max_risk_usd": MAX_RISK_USD, "is_fomo": False, "is_m1_pattern": False,
        "tp1": tp, "tp2": tp,
        "reason": f"Hammer tai ho tro H4 (cach {dist_pct*100:.2f}%) + RSI={rsi_s[i]:.1f} + "
                  f"Vol={vols[i]/vol_avg20[i]:.2f}x + MACD cai thien + gan EMA21 + R:R=1:{rr:g}",
    }


def _m12_coin_own_uptrend(h4_klines: List[Dict]) -> bool:
    """COIN_OWN_TREND: CHINH coin dang xet co dang tang cau truc tren H4 hay
    khong (EMA9>EMA21 CUA CHINH coin do, KHONG phai BTC) - bo loc QUAN TRONG
    NHAT tim duoc qua kiem chung (xem bt41 loc BTC KHONG sua duoc Train am,
    bt42/bt43 loc theo coin thi CO - 1/18 to hop kiem tra, la to hop DUY
    NHAT duong ca Train/Validate/Holdout). Neu chua du du lieu, tra ve True
    (an toan hon: coi nhu dang tang, CHAN lenh thay vi doan mo)."""
    closes = [k["close"] for k in h4_klines]
    if len(closes) < 21:
        return True
    ema9, ema21 = _ema_series(closes, 9), _ema_series(closes, 21)
    return ema9[-1] > ema21[-1]


def _m12_recent_h4_high(h4_klines: List[Dict], lookback: int = M12_HIGH_LOOKBACK) -> Optional[float]:
    """Dinh CAO NHAT trong `lookback` nen H4 GAN NHAT TRUOC nen hien tai
    (KHONG tinh nen H4 dang hinh thanh/gan nhat - tranh 1 dinh moi hom nay tu
    lam "dinh tham chieu" cho chinh no) - dung cho M12_DIST_FROM_HIGH_TH."""
    if len(h4_klines) <= lookback:
        return None
    window = h4_klines[-(lookback + 1):-1]
    if not window:
        return None
    return max(k["high"] for k in window)


def evaluate_m12_short_approach_support(m15_klines: List[Dict], h4_klines: List[Dict],
                                         btc_h4_klines: Optional[List[Dict]] = None) -> Dict:
    """M12 - Short "dang tien gan ho tro" (THAY THE HOAN TOAN he thong Hedge
    3 tang Long cu ngay 14/08/2026 - xem giai thich day du + ket qua kiem
    chung Train/Validate/Holdout + mo phong 2 nam tai block config M12_* dau
    file). CHI GIAO DICH SHORT, dat cuoc gia TIEP TUC GIAM XUYEN QUA ho tro
    (CHUA cham) - NGUOC voi M11 (Long, cho bat len tai ho tro DA cham). 1
    lenh SL/TP don gian (KHONG hedge), dung chung run_cycle()/_monitor_
    cycle() nhu M11 (close_frac=1.0). Dieu kien (TAT CA phai dung):
      1) Nen M15 GIAM (dong<mo), than day >=M12_BODY_MIN.
      2) RSI14(M15) < M12_RSI_TH.
      3) Volume >= M12_VOL_MULT x TB20.
      4) MACD histogram(M15) XAU DI (nguoc M11 "cai thien").
      5) Cach ho tro (H4 ZigZag HOAC M15 rolling-min-M12_M15_SUPPORT_LOOKBACK)
         trong khoang (M12_SR_TOL_PCT, M12_SHORT_APPROACH_BAND] - "dang tien
         gan", CHUA cham toi. Ho tro PHAI nam DUOI gia hien tai (dung huong -
         sua 15/08/2026, xem bt83 trong scratchpad).
      6) COIN_OWN_TREND: coin KHONG dang tang cau truc H4.
      7) DIST_FROM_HIGH: da lui >=M12_DIST_FROM_HIGH_FLOOR (san DUY NHAT,
         khong con nguong "binh thuong" rieng - xem sua doi 17/08/2026 o
         block config M12_DIST_FROM_HIGH_TH) so voi dinh M12_HIGH_LOOKBACK
         nen H4 gan day. Gia tri dist_from_high duoc TRA VE trong dict de
         _make_scan_fn_m12() so sanh/uu tien coin % cao nhat trong 1 vong
         quet (thay vi dung coin dau tien qua duoc theo thu tu bien dong).
      8) [DA BO 14/08/2026] Gio hien tai (UTC) khong nam trong M12_BAD_HOURS
         (nay mac dinh rong - giao dich 24/7, dieu kien nay luon dung).
      9) [THEM 16/08/2026] ATR(14,M15)/gia <= M12_ATR_MAX_PCT - loai bien
         dong qua manh (bien dong cao lam SL/TP % co dinh de bi quet nhieu
         hon boi nhieu binh thuong cua thi truong) - xem bt88/91/93 trong
         scratchpad: PnL 2 nam tang tu +$271.19 len +$406.79 (+50%) chi voi
         bo loc nay, nhat quan ca 3 giai doan Train/Validate/Holdout.
      10) [THEM 16/08/2026, xem bt98/bt99] Neu M12_REQUIRE_H4_BEARISH: nen
          H4 GAN NHAT (dang xet, h4_klines[-1]) cung phai GIAM (dong<mo) -
          xac nhan da giam o CA khung H4, khong chi rieng M15.
      11) [THEM 18/08/2026, phat hien tu phan tich 2 lenh live thua thuc te
          17/08 - ca 2 deu mo dung luc BTC/thi truong dang tang - xem bt127
          trong scratchpad] SUC MANH TUONG DOI vs BTC: % thay doi gia cua
          COIN trong M12_REL_STRENGTH_LOOKBACK (8) nen H4 gan nhat KHONG
          duoc CAO HON % thay doi cua BTC cung ky - neu coin dang tang
          MANH HON ca BTC thi KHONG Short du cac dieu kien khac deu dung
          (coin "manh hon thi truong" it co kha nang tiep tuc giam theo
          tin hieu rieng cua no). Kiem chung: PnL 2 nam $1441.90->$1618.36
          (+12%), win rate 59.5%->62.2%, MaxDD $81.63->$70.42 - cai thien
          CA 3 mat, on dinh ca Train/Validate/Holdout. Neu khong lay duoc
          du lieu BTC (btc_h4_klines=None/loi mang), BO QUA dieu kien nay
          (an toan hon: khong chan tin hieu chi vi loi mang tam thoi).
    SL = entry x (1+M12_SL_PCT). TP = entry x (1-M12_TP_PCT) - KHOA CO DINH %."""
    n15 = len(m15_klines)
    if n15 < M12_M15_SUPPORT_LOOKBACK + 2:
        return {"direction": None, "reason": "M12: chua du du lieu M15"}
    if len(h4_klines) < M12_HIGH_LOOKBACK + 1:
        return {"direction": None, "reason": "M12: chua du du lieu H4"}

    i = n15 - 1
    c = m15_klines[i]
    o_, h_, l_, close = c["open"], c["high"], c["low"], c["close"]
    rng = h_ - l_
    if rng <= 0:
        return {"direction": None, "reason": "M12: nen tin hieu khong co bien do (rng=0)"}
    body_ratio = abs(close - o_) / rng
    if not (close < o_ and body_ratio >= M12_BODY_MIN):
        return {"direction": None, "reason": "M12: nen tin hieu khong phai nen giam du day than"}

    closes = [k["close"] for k in m15_klines]
    rsi_s = _rsi_series(closes, RSI_PERIOD)
    if rsi_s[i] >= M12_RSI_TH:
        return {"direction": None, "reason": f"M12: RSI14={rsi_s[i]:.1f} >= nguong {M12_RSI_TH}"}

    vols = [k.get("volume", 0.0) for k in m15_klines]
    vol_avg20 = _sma_series(vols, 20)
    if vol_avg20[i] <= 0 or vols[i] < M12_VOL_MULT * vol_avg20[i]:
        return {"direction": None, "reason": "M12: volume nen tin hieu chua du manh"}

    _, _, macd_hist = _macd_series(closes, M12_MACD_FAST, M12_MACD_SLOW, M12_MACD_SIGNAL)
    if not (macd_hist[i] < macd_hist[i - 1]):
        return {"direction": None, "reason": "M12: MACD histogram chua xau di"}

    # 16/08/2026 (THEM theo yeu cau nguoi dung, xem bt88/91/93): loai bien
    # dong qua manh - ATR(14,M15) qua lon so voi gia lam SL/TP % co dinh de
    # bi quet boi nhieu binh thuong cua thi truong hon la tin hieu that.
    atr_s = _atr_series(m15_klines, ATR_PERIOD)
    if close <= 0 or atr_s[i] / close > M12_ATR_MAX_PCT:
        return {"direction": None,
                "reason": f"M12: ATR14/gia={atr_s[i]/close*100:.2f}% > nguong {M12_ATR_MAX_PCT*100:.1f}%"}

    # 15/08/2026 (SUA THEO YEU CAU NGUOI DUNG): dist gio CHI tinh khi ho tro
    # NAM DUOI gia hien tai (s < l_ / window_low < l_) - tuc gia CHUA
    # cham/pha vo ho tro do, dung dung y do "dang tien gan" (truoc day dung
    # abs() nen KHONG phan biet duoc gia dang o TREN hay DA o DUOI ho tro -
    # xem lenh COOKIEUSDT that ngay 15/08 phat hien dieu nay). LUU Y: da
    # backtest doi chieu (bt83 trong scratchpad) - cach MOI nay cho ket qua
    # KEM HON cach cu tren MOI mat (PnL 2 nam +133.5% vs +171.9% cu, MaxDD
    # $186.96 vs $54.49 cu, von tung am -20% vs chua bao gio am) - nguoi
    # dung VAN CHU DONG chon sua theo huong dung nay du biet danh doi.
    # 15/08/2026 (SUA THEO YEU CAU NGUOI DUNG): CHI xet pivot ho tro H4 trong
    # M12_SUPPORT_LOOKBACK_DAYS (14 ngay = 2 tuan) GAN NHAT - loai ho tro qua
    # cu (vd tu vai thang truoc) khong con lien quan toi hanh dong gia hien
    # tai. idx cua pivot la vi tri trong CHINH h4_klines truyen vao.
    n4 = len(h4_klines)
    h4_cutoff_idx = n4 - M12_SUPPORT_LOOKBACK_H4_CANDLES
    dist = None
    pivots = _zigzag_pivots(h4_klines, M11_ZIGZAG_PCT)
    supports_h4 = [price for idx, kind, price in pivots
                   if kind == "L" and price < l_ and idx >= h4_cutoff_idx]
    if supports_h4:
        dist = (l_ - max(supports_h4)) / l_  # ho tro GAN NHAT ben DUOI
    if i >= M12_M15_SUPPORT_LOOKBACK:
        window_low = min(k["low"] for k in m15_klines[i - M12_M15_SUPPORT_LOOKBACK:i])
        if window_low < l_:
            d_m15 = (l_ - window_low) / l_
            dist = d_m15 if dist is None else min(dist, d_m15)
    if dist is None or not (M12_SR_TOL_PCT < dist <= M12_SHORT_APPROACH_BAND):
        return {"direction": None, "reason": "M12: gia chua 'dang tien gan' ho tro (da cham/qua sat hoac con qua xa)"}

    if _m12_coin_own_uptrend(h4_klines):
        return {"direction": None, "reason": "M12: coin dang tang cau truc H4 - bo qua (COIN_OWN_TREND)"}

    if M12_REQUIRE_H4_BEARISH and not (h4_klines[-1]["close"] < h4_klines[-1]["open"]):
        return {"direction": None, "reason": "M12: nen H4 hien tai chua giam (yeu cau xac nhan ca khung H4)"}

    recent_high = _m12_recent_h4_high(h4_klines)
    if recent_high is None or recent_high <= 0:
        return {"direction": None, "reason": "M12: chua du du lieu H4 de tinh dinh gan nhat"}
    dist_from_high = (recent_high - close) / recent_high
    # 17/08/2026 (SUA THEO YEU CAU NGUOI DUNG "bo co che loc, quet het 2-7%
    # uu tien % lon truoc"): CHI con 1 san DUY NHAT M12_DIST_FROM_HIGH_FLOOR
    # (2%), KHONG con nguong "binh thuong 7%"/co che tu ha nua. dist_from_
    # high duoc TRA VE trong dict de _make_scan_fn_m12() so sanh/chon coin
    # co % cao nhat trong so cac coin qua duoc (uu tien "chat luong" - da
    # lui xa dinh hon).
    if dist_from_high < M12_DIST_FROM_HIGH_FLOOR:
        return {"direction": None,
                "reason": f"M12: gia moi cach dinh {dist_from_high*100:.1f}% (< san {M12_DIST_FROM_HIGH_FLOOR*100:.0f}%)"}

    hour_now = datetime.now(timezone.utc).hour
    if hour_now in M12_BAD_HOURS:
        return {"direction": None, "reason": f"M12: gio hien tai ({hour_now}h UTC) nam trong khung gio xau"}

    # 18/08/2026 (xem giai thich day du + so lieu kiem chung o docstring dieu
    # kien 11 phia tren): coin phai "yeu hon hoac bang" BTC trong
    # M12_REL_STRENGTH_LOOKBACK nen H4 gan nhat.
    if btc_h4_klines is not None and len(h4_klines) > M12_REL_STRENGTH_LOOKBACK \
            and len(btc_h4_klines) > M12_REL_STRENGTH_LOOKBACK:
        coin_ref_close = h4_klines[-1 - M12_REL_STRENGTH_LOOKBACK]["close"]
        btc_ref_close = btc_h4_klines[-1 - M12_REL_STRENGTH_LOOKBACK]["close"]
        if coin_ref_close > 0 and btc_ref_close > 0:
            coin_pctchange = (h4_klines[-1]["close"] - coin_ref_close) / coin_ref_close
            btc_pctchange = (btc_h4_klines[-1]["close"] - btc_ref_close) / btc_ref_close
            rel_margin = btc_pctchange - coin_pctchange  # duong = coin yeu hon BTC bao nhieu
            if rel_margin < M12_REL_STRENGTH_TH:
                return {"direction": None,
                        "reason": f"M12: coin chua yeu hon BTC du {M12_REL_STRENGTH_TH*100:.0f}% trong "
                                  f"{M12_REL_STRENGTH_LOOKBACK} nen H4 gan nhat (coin {coin_pctchange*100:+.2f}% "
                                  f"vs BTC {btc_pctchange*100:+.2f}%, chenh lech {rel_margin*100:+.2f}%)"}

    # 14/08/2026: KHOA SL/TP CO DINH THEO % TU ENTRY (TP=1.25%, SL=2.75%) theo
    # yeu cau nguoi dung, THAY THE hoan toan cach cu (SL=dinh nen tin hieu,
    # TP=RR x risk) - xem bt67 trong scratchpad: quet luoi 9x9 (TP/SL tu 1%
    # den 3%, buoc 0.25%) tren Train, AP THANG top 5 vao Validate/Holdout.
    # TP=1.25%/SL=2.75% la lua chon NGUOI DUNG CHON: ty le thang ON DINH
    # ~73-74% CA 3 giai doan (Train/Validate/Holdout), mo phong 2 nam $400 ->
    # $903.69 (+125.9%, gap doi baseline RR=2.5 cu +68.0%), 18/25 thang lai,
    # von thap nhat $392.37 (CAO HON baseline cu $384.91) - danh doi: max
    # drawdown cao hon ($80.40 vs $34.50 cu) do khoi luong lenh phai lon hon
    # de dat dung $3 loi co dinh voi TP gan hon.
    # tp1_r_mult = TP_PCT/SL_PCT de _tp_price_for_level() (dung risk_per_unit
    # x tp1_r_mult) tu dong ra dung gia TP muc tieu = entry x (1 - TP_PCT),
    # KHONG can sua engine dung chung.
    # 16/08/2026: khoi luong gio tinh tu RUI RO SL (target_risk_usd, xem
    # _qty_for_target_risk_from_sl() trong run_cycle()) THAY VI tu loi nhuan
    # TP nhu truoc - xem giai thich + so lieu kiem chung o block config
    # M12_TARGET_RISK_USD dau file.
    sl = close * (1 + M12_SL_PCT)
    risk = sl - close
    if risk <= 0:
        return {"direction": None, "reason": "M12: risk khong hop le (SL<=entry)"}
    tp_r_mult = M12_TP_PCT / M12_SL_PCT
    tp = close * (1 - M12_TP_PCT)
    return {
        "direction": "Sell", "pattern": "M12_ShortApproachSupport", "entry": close, "sl": sl,
        "atr": risk, "risk_per_unit": risk, "tp1_r_mult": tp_r_mult, "tp2_r_mult": tp_r_mult,
        "close_frac": 1.0, "target_risk_usd": M12_TARGET_RISK_USD,
        "max_hold_sec": M12_MAX_HOLD_HOURS * 3600.0,
        "is_fomo": False, "is_m1_pattern": False,
        "tp1": tp, "tp2": tp,
        "dist_from_high": dist_from_high,  # 17/08/2026: de _make_scan_fn_m12() chon coin % cao nhat trong 1 vong quet
        "reason": f"Short dang tien gan ho tro (cach {dist*100:.2f}%, toi thieu {M12_SR_TOL_PCT*100:.1f}%) + "
                  f"RSI={rsi_s[i]:.1f} + da lui {dist_from_high*100:.1f}% khoi dinh "
                  f"(san {M12_DIST_FROM_HIGH_FLOOR*100:.0f}%) + coin khong tang cau truc + "
                  f"{'H4 xac nhan giam + ' if M12_REQUIRE_H4_BEARISH else ''}"
                  f"TP={M12_TP_PCT*100:.2f}%/SL={M12_SL_PCT*100:.2f}% co dinh + "
                  f"rui ro co dinh ${M12_TARGET_RISK_USD:g} neu thua",
    }


def evaluate_m13_trend_donchian(h4_klines: List[Dict]) -> Dict:
    """M13 - Trend-Following Donchian breakout (Turtle-style) - xem giai
    thich day du + ket qua kiem chung Train/Validate/Holdout + kiem chung
    cheo tren nhieu bo du lieu doc lap (bt117-122 trong scratchpad) tai
    block config M13_* dau file. CHI can H4 (khong can M15/M5 nhu M11/M12).
    CA Long va Short. Dieu kien (TAT CA phai dung):
      1) Dong cua H4 vuot dinh (LONG) hoac day (SHORT) cua M13_ENTRY_
         LOOKBACK nen H4 TRUOC do (KHONG tinh nen hien tai - xem
         _donchian_channel()), it nhat M13_BREAKOUT_MARGIN_PCT (loc breakout
         "gia"/sat nut).
      2) Volume nen breakout >= M13_VOL_MULT x TB20 nen H4 (xac nhan breakout
         that co dong luc, khong phai nhieu gia thap).
      3) ATR(14,H4) > 0 (du du lieu tinh bien dong cho SL).
    SL ban dau = entry -/+ M13_ATR_STOP_MULT x ATR14(H4). KHONG co TP co
    dinh - trailing=True, _monitor_cycle() tu dong SIET SL theo kenh
    Donchian HEP hon M13_TRAIL_EXIT_LEN nen H4 moi M13_TRAIL_CHECK_SEC giay
    (_trail_check()) - "de loi chay, cat lo nhanh" dung tinh than trend-
    following, KHONG chot loi som nhu M11/M12."""
    n4 = len(h4_klines)
    warmup = max(M13_ENTRY_LOOKBACK, 30) + 5
    if n4 < warmup:
        return {"direction": None, "reason": f"M13: chua du du lieu H4 (can >={warmup} nen)"}

    highs = [k["high"] for k in h4_klines]
    lows = [k["low"] for k in h4_klines]
    closes = [k["close"] for k in h4_klines]
    vols = [k.get("volume", 0.0) for k in h4_klines]

    i = n4 - 1
    close = closes[i]
    entry_high = max(highs[i - M13_ENTRY_LOOKBACK:i])
    entry_low = min(lows[i - M13_ENTRY_LOOKBACK:i])

    direction = None
    if close > entry_high * (1 + M13_BREAKOUT_MARGIN_PCT):
        direction = "LONG"
    elif close < entry_low * (1 - M13_BREAKOUT_MARGIN_PCT):
        direction = "SHORT"
    if direction is None:
        return {"direction": None, "reason": "M13: gia chua breakout kenh Donchian"}

    atr_s = _atr_series(h4_klines, ATR_PERIOD)
    atr = atr_s[i]
    if atr is None or atr <= 0:
        return {"direction": None, "reason": "M13: ATR khong hop le"}

    vol_window = vols[max(0, i - 19):i + 1]
    vol_avg20 = sum(vol_window) / len(vol_window) if vol_window else 0.0
    if vol_avg20 <= 0 or vols[i] < M13_VOL_MULT * vol_avg20:
        return {"direction": None, "reason": "M13: volume nen breakout chua du manh"}

    if direction == "LONG":
        sl = close - M13_ATR_STOP_MULT * atr
        risk = close - sl
    else:
        sl = close + M13_ATR_STOP_MULT * atr
        risk = sl - close
    if risk <= 0:
        return {"direction": None, "reason": "M13: risk khong hop le"}

    # 19/08/2026 (split-entry 2 chan - xem giai thich day du tai block config
    # M13_SPLIT_ENTRY_RATIO dau file): Chan A (target_risk_usd, dung boi
    # run_cycle() nhu binh thuong) CHI mang M13_SPLIT_ENTRY_RATIO phan rui
    # ro - phan con lai (m13_leg_b_risk_usd) danh cho Chan B, khop SAU (neu
    # co) qua co che retest trong _monitor_cycle(), KHONG qua run_cycle().
    retest_level_raw = entry_high if direction == "LONG" else entry_low
    # 20/08/2026 (SUA LOI theo phat hien thuc te tren Demo - HYPEUSDT: bien
    # Donchian cu (retest_level) nam THAP HON CA SL, vi breakout la 1 cu
    # NHAY VOT manh (gia dong cua da vuot xa dinh kenh 90 nen truoc khi
    # nen dong, khac breakout "vua du" thong thuong) - Vol=7.28x TB20 xac
    # nhan day la nen bung no manh. Neu Chan B dat o muc THAP HON SL (cho
    # LONG) hay CAO HON SL (cho SHORT), no vo nghia va nguy hiem: gia chi co
    # the cham toi do SAU KHI da xuyen qua SL, tuc la lenh Chan B se mua/ban
    # THEM vao 1 vi the ma ve ban chat da bi "dung" (invalidated) tu truoc,
    # KHONG con SL nao bao ve phan mua them do. CHI cho phep Chan B khi bien
    # cu nam giua entry va SL (mot pullback THAT SU, chua vuot qua diem huy
    # bo giao dich) - neu khong, bo Chan B, Chan A nhan TRON rui ro
    # M13_TARGET_RISK_USD (giong tin hieu KHONG split truoc day).
    if direction == "LONG":
        retest_valid = sl < retest_level_raw < close
    else:
        retest_valid = close < retest_level_raw < sl

    if retest_valid:
        target_risk_usd_a = M13_TARGET_RISK_USD * M13_SPLIT_ENTRY_RATIO
        leg_b_risk_usd = M13_TARGET_RISK_USD * (1 - M13_SPLIT_ENTRY_RATIO)
        retest_level = retest_level_raw
        entry_desc = (f"Chan A ${target_risk_usd_a:.2f} vao ngay + Chan B ${leg_b_risk_usd:.2f} cho hoi ve "
                      f"{retest_level:.6g} (toi da {M13_RETEST_WINDOW_BARS} nen)")
    else:
        target_risk_usd_a = M13_TARGET_RISK_USD
        leg_b_risk_usd = 0.0
        retest_level = None
        entry_desc = (f"vao FULL ${target_risk_usd_a:.2f} ngay (KHONG split - bien Donchian cu "
                      f"{retest_level_raw:.6g} nam qua xa/sai phia so voi SL, breakout la 1 cu nhay vot manh)")

    result = {
        "direction": "Buy" if direction == "LONG" else "Sell", "pattern": "M13_TrendDonchian",
        "entry": close, "sl": sl, "atr": risk, "risk_per_unit": risk,
        "target_risk_usd": target_risk_usd_a, "trailing": True,
        "max_hold_sec": M13_MAX_HOLD_HOURS * 3600.0,
        "is_fomo": False, "is_m1_pattern": False,
        "reason": f"Donchian breakout {direction} (vuot kenh {M13_ENTRY_LOOKBACK} nen H4 "
                  f">= {M13_BREAKOUT_MARGIN_PCT*100:.1f}%) + Vol={vols[i]/vol_avg20:.2f}x TB20 + "
                  f"SL={M13_ATR_STOP_MULT:g}xATR + trailing (kenh {M13_TRAIL_EXIT_LEN} nen) + {entry_desc}",
    }
    if retest_level is not None:
        result["m13_retest_level"] = retest_level
        result["m13_leg_b_risk_usd"] = leg_b_risk_usd
    return result


def evaluate_m14_momentum_breakout(m15_klines: List[Dict]) -> Dict:
    """M14 - Momentum Breakout (20/08/2026, THAY THE M13 theo yeu cau nguoi
    dung) - xem giai thich day du tai block config M14_* dau file. CHI danh
    gia cho coin DA NAM TRONG top M14_TOP_N_MOMENTUM theo % bien dong 24h
    (loc o _make_scan_fn_m14(), ham nay KHONG tu loc lai). CHI LONG. Dieu
    kien: dong cua M15 vuot dinh M14_ENTRY_LOOKBACK nen M15 truoc do (KHONG
    tinh nen hien tai). SL = entry - M14_ATR_STOP_MULT x ATR14(M15). TP =
    entry + M14_RR x risk (RR co dinh, KHONG trailing). Dung LAI he thong
    TP/SL don gian co san (max_risk_usd + tp1_r_mult, close_frac=1.0) -
    _qty_for_risk() trong run_cycle() TU DONG tru phi giao dich 2 chieu vao
    max_risk_usd, dam bao SL cham thi LO THUC TE (ca gia + phi) KHONG VUOT
    qua M14_TARGET_RISK_USD."""
    n15 = len(m15_klines)
    warmup = max(M14_ENTRY_LOOKBACK, 20) + 5
    if n15 < warmup:
        return {"direction": None, "reason": f"M14: chua du du lieu M15 (can >={warmup} nen)"}

    highs = [k["high"] for k in m15_klines]
    closes = [k["close"] for k in m15_klines]

    i = n15 - 1
    close = closes[i]
    entry_high = max(highs[i - M14_ENTRY_LOOKBACK:i])
    if close <= entry_high:
        return {"direction": None, "reason": "M14: gia chua breakout kenh Donchian M15"}

    atr_s = _atr_series(m15_klines, ATR_PERIOD)
    atr = atr_s[i]
    if atr is None or atr <= 0:
        return {"direction": None, "reason": "M14: ATR khong hop le"}

    sl = close - M14_ATR_STOP_MULT * atr
    risk = close - sl
    if risk <= 0:
        return {"direction": None, "reason": "M14: risk khong hop le"}

    return {
        "direction": "Buy", "pattern": "M14_MomentumBreakout",
        "entry": close, "sl": sl, "atr": risk, "atr_raw": atr, "risk_per_unit": risk,
        "max_risk_usd": M14_TARGET_RISK_USD, "tp1_r_mult": M14_RR, "tp2_r_mult": M14_RR,
        "close_frac": 1.0, "max_hold_sec": M14_MAX_HOLD_HOURS * 3600.0,
        "is_fomo": False, "is_m1_pattern": False,
        "reason": f"Momentum breakout LONG (vuot kenh {M14_ENTRY_LOOKBACK} nen M15) + "
                  f"SL={M14_ATR_STOP_MULT:g}xATR + TP={M14_RR:g}R co dinh + "
                  f"rui ro toi da ${M14_TARGET_RISK_USD:g} (da tinh phi)",
    }


def evaluate_m14_top3_no_breakout(m15_klines: List[Dict]) -> Dict:
    """M14-TOP3 (20/08/2026, CO CHE PHU - xem giai thich day du tai block
    config M14_TOP3_N dau file): GIONG evaluate_m14_momentum_breakout()
    NHUNG BO QUA hoan toan dieu kien breakout Donchian M15 - CHI can ATR
    hop le. Entry tra ve la gia dong cua M15 hien tai (chi dung de tinh ATR/
    SL, KHONG dung truc tiep lam gia vao lenh - gia vao lenh THAT la muc ho
    tro M5 dong DUOC TINH RIENG + DOI theo thoi gian, xem run_cycle_m14_
    top3_moving())."""
    n15 = len(m15_klines)
    warmup = 20 + 5
    if n15 < warmup:
        return {"direction": None, "reason": f"M14-TOP3: chua du du lieu M15 (can >={warmup} nen)"}

    closes = [k["close"] for k in m15_klines]
    i = n15 - 1
    close = closes[i]

    atr_s = _atr_series(m15_klines, ATR_PERIOD)
    atr = atr_s[i]
    if atr is None or atr <= 0:
        return {"direction": None, "reason": "M14-TOP3: ATR khong hop le"}

    sl = close - M14_TOP3_ATR_STOP_MULT * atr
    risk = close - sl
    if risk <= 0:
        return {"direction": None, "reason": "M14-TOP3: risk khong hop le"}

    return {
        "direction": "Buy", "pattern": "M14_Top3NoBreakout",
        "entry": close, "sl": sl, "atr": risk, "atr_raw": atr, "risk_per_unit": risk,
        "max_risk_usd": M14_TOP3_TARGET_RISK_USD, "tp1_r_mult": M14_TOP3_RR, "tp2_r_mult": M14_TOP3_RR,
        "close_frac": 1.0, "max_hold_sec": M14_MAX_HOLD_HOURS * 3600.0,
        "is_fomo": False, "is_m1_pattern": False,
        "reason": f"Top3-24h KHONG can breakout, doi entry moi {M14_TOP3_MOVE_EVERY_SEC:g}s + "
                  f"SL={M14_TOP3_ATR_STOP_MULT:g}xATR + TP={M14_TOP3_RR:g}R co dinh + "
                  f"rui ro toi da ${M14_TOP3_TARGET_RISK_USD:g} (da tinh phi)",
    }


def evaluate_m15_short_resistance_retest(m15_klines: List[Dict]) -> Dict:
    """M15 - Short Downtrend Resistance Retest (20/08/2026, xem giai thich
    day du tai block config M15_* dau file). CHI danh gia cho coin DA NAM
    TRONG top M15_BOTTOM_N coin GIAM MANH NHAT theo % 24h (loc o _make_scan_
    fn_m15(), ham nay KHONG tu loc lai). CHI SHORT. Dieu kien: gia CAO NHAT
    cua nen M15 hien tai (i) cham/vuot dinh khang cu = gia CAO NHAT cua
    M15_RESISTANCE_LOOKBACK nen M15 TRUOC do (KHONG tinh nen i) - "quay lai
    test dinh" trong 1 xu huong giam, VAO Short NGAY (entry xap xi gia dong
    cua nen hien tai, IOC qua run_cycle() nhu M12). SL = dinh + M15_ATR_
    STOP_MULT x ATR14(M15) (neo tai dinh, KHONG phai tai entry - risk THUC
    TE co the khac risk ly thuyet trong backtest neu entry lech xa dinh, sizing
    van tu dong tinh dung tu khoang cach entry-SL THAT qua _qty_for_risk())."""
    n15 = len(m15_klines)
    warmup = M15_RESISTANCE_LOOKBACK + 20
    if n15 < warmup:
        return {"direction": None, "reason": f"M15: chua du du lieu M15 (can >={warmup} nen)"}

    highs = [k["high"] for k in m15_klines]
    closes = [k["close"] for k in m15_klines]
    i = n15 - 1
    close = closes[i]
    resistance = max(highs[i - M15_RESISTANCE_LOOKBACK:i])
    if highs[i] < resistance:
        return {"direction": None, "reason": "M15: gia chua quay lai test dinh khang cu"}

    atr_s = _atr_series(m15_klines, ATR_PERIOD)
    atr = atr_s[i]
    if atr is None or atr <= 0:
        return {"direction": None, "reason": "M15: ATR khong hop le"}

    sl = resistance + M15_ATR_STOP_MULT * atr
    risk = sl - close
    if risk <= 0:
        return {"direction": None, "reason": "M15: risk khong hop le (gia da vuot xa muc SL du kien)"}
    tp = close - M15_RR * risk

    return {
        "direction": "Sell", "pattern": "M15_ShortResistanceRetest",
        "entry": close, "sl": sl, "atr": risk, "atr_raw": atr, "risk_per_unit": risk,
        "max_risk_usd": M15_TARGET_RISK_USD, "tp1_r_mult": M15_RR, "tp2_r_mult": M15_RR,
        "close_frac": 1.0, "max_hold_sec": M15_MAX_HOLD_HOURS * 3600.0,
        "is_fomo": False, "is_m1_pattern": False,
        "reason": f"Short quay lai test dinh khang cu ({M15_RESISTANCE_LOOKBACK} nen M15) + "
                  f"SL={M15_ATR_STOP_MULT:g}xATR + TP={M15_RR:g}R co dinh + "
                  f"rui ro toi da ${M15_TARGET_RISK_USD:g} (da tinh phi)",
    }


def opposite(side: str) -> str:
    return "Sell" if side == "Buy" else "Buy"


def position_idx_for(side: str) -> int:
    return 1 if side == "Buy" else 2


def _reject_if_existing_position(ex: "Exchange", symbol: str, idx: int, tier_name: str) -> bool:
    """21/08/2026 (THEM theo yeu cau truc tiep nguoi dung sau khi phat hien
    BOMEUSDT/ONTUSDT bi mat SL/TP cua PHAN VI THE MO COI: goi TRUOC khi vao
    lenh MOI tren 1 symbol - neu da co vi the THAT tren san (idx nay) MA
    CHUA co cycle nao dang theo doi (vd con sot tu 1 chu ky truoc bi mat
    lien ket do bot restart giua chung), TU CHOI vao lenh moi. Ly do: neu
    cu vao chong len, _monitor_cycle() sau do se goi ex.cancel_all_open_
    orders(symbol) DE DAT SL/TP MOI - lenh nay huy TOAN BO order tren
    symbol (khong phan biet duoc order nao thuoc chu ky nao), XOA LUON ca
    SL/TP dang bao ve phan vi the cu, de lai phan do KHONG CON BAO VE nao
    (da xay ra that: BOMEUSDT/ONTUSDT 21/08/2026). Tra ve True neu AN TOAN
    de vao lenh (khong co vi the la), False neu da phat hien + bao Telegram
    (goi noi goi ham nen tra ve ENTRY_FAILED ngay, KHONG vao lenh)."""
    try:
        real_sizes = ex.get_open_position_sizes(symbol)
        real_qty = real_sizes.get(idx, 0.0)
    except Exception as e:
        log.warning("[%s] Khong kiem tra duoc vi the cu truoc khi vao lenh moi tren %s: %s - VAN TIEP TUC "
                    "(khong chan vi loi mang tam thoi).", tier_name, symbol, e)
        return True
    if real_qty > 0:
        log.error("[%s][%s] DA CO vi the THAT tren san (size=%.8g) TRUOC KHI kip vao lenh moi - co the la "
                  "vi the mo coi tu chu ky truoc con sot. TU CHOI vao lenh moi de tranh chong len roi vo "
                  "tinh xoa mat SL/TP dang bao ve phan cu (xem _monitor_cycle).", tier_name, symbol, real_qty)
        send_discord(
            f"⚠️ [{symbol}][{tier_name}] TU CHOI vao lenh moi: da co vi the THAT {real_qty:g} tren san "
            f"(co the la lenh mo coi con sot) - vao chong len se rui ro xoa mat SL/TP dang bao ve phan cu. "
            f"Vao Bybit KIEM TRA."
        )
        return False
    return True


# ================= SCALPING CYCLE ENGINE (Entry + bac thang chot loi/doi SL) =================

def _qty_for_risk(entry: float, sl: float, max_risk_usd: float) -> float:
    """Khoi luong (SO LUONG COIN) sao cho NEU gia cham SL, TONG lo (bien dong
    gia + PHI round-trip) khong vuot MAX_RISK_USD - "lo 2$ CA PHI" theo yeu
    cau nguoi dung (truoc day cong thuc chi tinh bien dong gia, phi la CONG
    THEM ngoai MAX_RISK_USD, gay lo thuc te > $2 ro ret tren coin gia thap/R
    nho vi phi ty le voi NOTIONAL=qty*entry con R chi ty le voi risk_per_unit
    - vd PUMPFUNUSDT R~$0 -> qty khong lo -> phi ~$2.1 rieng, tong lo $3.6).
    Uoc luong phi round-trip ~ qty * entry * (2 x FEE_TAKER) (ca 2 chieu vao/
    ra deu la lenh Limit-IOC "marketable", khop nhu taker) roi giai qty tu:
        qty * risk_per_unit + qty * entry * 2*FEE_TAKER = max_risk_usd
    => qty = max_risk_usd / (risk_per_unit + entry * 2*FEE_TAKER)."""
    risk_per_unit = abs(entry - sl)
    if risk_per_unit <= 0:
        return 0.0
    fee_per_unit = entry * 2 * FEE_TAKER
    return max_risk_usd / (risk_per_unit + fee_per_unit)


def _compute_dynamic_leverage(entry: float, sl: float, mmr: float, max_leverage: float,
                               liq_buffer_r: float = 0.5, safety_factor: float = 0.9) -> float:
    """30/08/2026 (theo yeu cau truc tiep nguoi dung "Tôi muốn bot sử dụng
    bẩy cao hơn nhưng bot phải tính được mức thanh lý lệnh luôn cách sl bằng
    nửa khoảng cách từ sl tới entry. Vì tôi sẽ rút bớt vốn" - xem OB_DYNAMIC_
    LEVERAGE_ENABLE dau file): tinh don bay SAO CHO gia thanh ly (Bybit
    Isolated Margin USDT Perpetual) nam CACH SL mot khoang = liq_buffer_r x
    risk (risk = |entry-sl|), VE PHIA XA entry hon SL (an toan hon, khong
    bao gio gan entry hon SL).

    Cong thuc thanh ly (Isolated Margin, bo qua funding/phi nho):
        Long:  LiqPrice = Entry x (1 - 1/Lev + MMR)
        Short: LiqPrice = Entry x (1 + 1/Lev - MMR)
    Muc tieu (doi xung ca 2 chieu, dat rieng cho tung phia):
        Long:  LiqPrice = SL - liq_buffer_r x risk = Entry - (1+liq_buffer_r) x risk
        Short: LiqPrice = SL + liq_buffer_r x risk = Entry + (1+liq_buffer_r) x risk
    Giai ra CUNG 1 cong thuc cho ca 2 chieu:
        Leverage = 1 / (MMR + (1+liq_buffer_r) x risk/Entry)

    Da KIEM CHUNG cong thuc thanh ly co ban tren 1 vi the THAT dang mo tren
    LIVE (NIULAIUSDT): sai lech ~0.5% so voi liqPrice Bybit tra ve (do funding/
    phi nho khong tinh vao) - AP DUNG safety_factor (mac dinh 0.9, tuc GIAM
    10% don bay tinh duoc) de bu tru, dam bao buffer THUC TE >= muc tieu
    (KHONG BAO GIO nho hon, chi co the RONG hon).

    KET QUA gioi han trong [1, max_leverage] (san san co) - neu cong thuc
    doi hoi cao hon muc san cho phep, dung max_leverage (buffer thuc te se
    RONG HON muc tieu, AN TOAN HON chu khong kem hon)."""
    risk = abs(entry - sl)
    if risk <= 0 or entry <= 0 or mmr is None or mmr <= 0:
        return 1.0
    denom = mmr + (1.0 + liq_buffer_r) * risk / entry
    if denom <= 0:
        return max_leverage
    leverage = safety_factor / denom
    leverage = max(1.0, min(leverage, max_leverage))
    return round(leverage, 2)


def _qty_for_target_risk_from_sl(entry: float, sl: float, target_risk_usd: float) -> float:
    """Khoi luong (SO LUONG COIN) tinh tu KHOANG CACH GIA toi SL, KHONG tru
    phi truoc (khac _qty_for_risk() o tren, von tru phi truoc de RUI RO
    THUC TE luon <= max_risk_usd). Ham nay danh RIENG cho M12 (16/08/2026,
    theo yeu cau nguoi dung ve SL/TP tinh bang tien) - ly do KHONG tru phi
    truoc: da chung minh bang toan hoc voi 1 qty co dinh, phi giao dich LUON
    lam SL lo NHIEU HON va TP lai IT HON so voi gross (net_SL = net_TP + 2 x
    phi, dung voi MOI qty). Neu tru phi truoc de ep dung target_risk_usd o
    SL (nhu _qty_for_risk), TP se lech ra XA HON $target_risk_usd (giong
    y het van de cu cua _qty_for_target_profit ben duoi, chi doi chieu). Cong
    thuc "thuan khoang cach" nay (khong tru phi) cho KET QUA CAN BANG NHAT
    co the giua 2 phia (da kiem chung qua backtest bt91/bt93 trong scratchpad
    - vd SL=1%/TP=1.2%: avgWin=$2.18, avgLoss=-$2.22, lech chua toi 2% moi
    ben, so voi cach tru-phi-truoc se lech ro ret hon):
        qty = target_risk_usd / |entry - sl|."""
    risk_per_unit = abs(entry - sl)
    if risk_per_unit <= 0:
        return 0.0
    return target_risk_usd / risk_per_unit


def _qty_for_target_profit(entry: float, tp: float, target_profit_usd: float) -> float:
    """Khoi luong (SO LUONG COIN) sao cho NEU gia dat TP, LOI NHUAN RONG (da
    tru phi round-trip ca 2 chieu vao/ra) DUNG BANG target_profit_usd - NGUOC
    voi _qty_for_risk() (co dinh RUI RO neu SL, LOI bien doi neu TP): ham nay
    co dinh LOI neu TP, RUI RO bien doi (NHO HON, ty le voi 1/RR) neu SL -
    theo yeu cau nguoi dung "TP1 luon co dinh la 3, xac dinh Entry/TP TRUOC
    roi tinh khoi luong SAU" (hien CHI M12 dung, xem evaluate_m12_short_
    approach_support()). Giai qty tu:
        qty*|entry-tp| - qty*(entry+tp)*FEE_TAKER = target_profit_usd
    => qty = target_profit_usd / (|entry-tp| - (entry+tp)*FEE_TAKER).
    KIEM CHUNG qua backtest (xem bt47 trong scratchpad): LOI thang = DUNG
    $3.000 moi lenh, LO thua ~-$1.0 den -$1.12 (bien doi nho, ~1/RR nhu ky
    vong ve mat toan hoc)."""
    tp_distance = abs(entry - tp)
    fee_per_unit = (entry + tp) * FEE_TAKER
    denom = tp_distance - fee_per_unit
    if denom <= 0:
        return 0.0
    return target_profit_usd / denom


def _tp_r_mult_for_level(level: int, tp1_r_mult: float = TP1_R_MULT, tp2_r_mult: float = TP2_R_MULT) -> float:
    """R-multiple cho muc chot loi thu `level` (1-indexed, TOI DA 2 muc - he
    thong 2 tang don gian theo yeu cau nguoi dung). Muc 1 = tp1_r_mult (mac
    dinh TP1_R_MULT=1.5R cho chien luoc chinh; FOMO MOMENTUM dung FOMO_
    TP1_R_MULT=1.0R rieng - xem run_cycle()) - chot close_frac khoi luong,
    doi SL ve hoa von+phi. Muc 2 = tp2_r_mult (mac dinh TP2_R_MULT=3R toan
    cuc cho hau het chien luoc - CHI M9 truyen tp2_r_mult RIENG theo tung
    tin hieu, vi TP2 cua M9 la 1 gia cu the (bien Bollinger doi dien) chu
    khong phai boi so R co dinh) - chot HET phan con lai (KHONG con muc 3
    tro di, khong con bac thang lap lai)."""
    return tp1_r_mult if level <= 1 else tp2_r_mult


def _tp_price_for_level(entry: float, risk_per_unit: float, d_sign: int, level: int,
                         tp1_r_mult: float = TP1_R_MULT, tp2_r_mult: float = TP2_R_MULT) -> float:
    return entry + _tp_r_mult_for_level(level, tp1_r_mult, tp2_r_mult) * risk_per_unit * d_sign


def _trail_check(direction1: str, current_sl: float, exit_upper: float, exit_lower: float,
                  last_close: float, entry_price: Optional[float] = None,
                  risk_per_unit: Optional[float] = None,
                  breakeven_r_mult: Optional[float] = None):
    """Logic THUAN (khong goi API) cho trailing-stop (M13) - tach rieng de
    co the test doc lap khong can san that. Tra ve (should_exit_now,
    new_sl_neu_can_siet):
      - should_exit_now=True: gia DA DONG CUA vuot qua kenh thoat -> dong
        lenh NGAY (khop dung ban goc: kiem tra tren MOI nen M15 dong cua,
        khong doi SL tren san kip kich hoat qua tri gia lech).
      - new_sl (khi should_exit_now=False): kenh thoat da SIET CHAT hon SL
        hien tai -> doi SL sang muc moi. CHI SIET, khong bao gio noi rong
        (giong nguyen tac breakeven-move da co san trong engine).

    19/08/2026 (THEM breakeven-stop theo yeu cau nguoi dung ve cai thien M13
    "ve mat trading"): neu truyen entry_price/risk_per_unit/breakeven_r_mult
    VA gia da di duoc >= breakeven_r_mult lan R theo huong co loi, ung vien
    SL se KHONG BAO GIO te hon entry_price nua - lay diem CHAT hon giua kenh
    Donchian trailing va muc hoa von (van chi SIET, khong noi rong, giu
    nguyen bat bien cua ham). Neu KHONG truyen du 3 tham so nay, hanh vi
    giong HET ban cu (backward-compatible voi cac unit test/goi cu)."""
    has_breakeven = entry_price is not None and risk_per_unit and breakeven_r_mult is not None
    if direction1 == "Buy":
        if last_close < exit_lower:
            return True, None
        new_sl = exit_lower
        if has_breakeven and last_close >= entry_price + breakeven_r_mult * risk_per_unit:
            new_sl = max(new_sl, entry_price)
        if new_sl > current_sl:
            return False, new_sl
    else:
        if last_close > exit_upper:
            return True, None
        new_sl = exit_upper
        if has_breakeven and last_close <= entry_price - breakeven_r_mult * risk_per_unit:
            new_sl = min(new_sl, entry_price)
        if new_sl < current_sl:
            return False, new_sl
    return False, None


def run_cycle(ex: Exchange, symbol: str, direction1: str, entry_signal: Dict,
              pcnt: Optional[float] = None, tier_name: str = "tier1") -> Dict:
    """Mo 1 lenh DUY NHAT (khong hedge/martingale) roi ban giao cho
    _monitor_cycle() de dat SL + TP (hoac trailing-stop, xem duoi) that tren
    san va theo doi toi khi dong. direction1: 'Buy'/'Sell'. entry_signal:
    dict tra ve tu 1 trong 10 ham evaluate_mN_*() - cung hinh dang dict
    co ban (direction/entry/sl/atr/risk_per_unit/max_risk_usd), CONG THEM:
      - tp1_r_mult/close_frac: 8/10 chien luoc dung close_frac=1.0 (1 muc
        TP duy nhat, chot het); CHI M9 dung close_frac<1.0 THAT (2 muc that,
        kem tp2_r_mult RIENG - TP2 khong phai boi so R co dinh toan cuc).
      - trailing=True (CHI M13): KHONG dat TP co dinh, thoat bang trailing-
        stop tinh lai dinh ky - xem _monitor_cycle()/_trail_check().
    tier_name dung de luu trang thai RIENG cho tang/luong do (nhieu luong
    chay DOC LAP, moi luong toi da 1 lenh mo cung luc - xem main()). Dung
    sl/atr - gia TP thuc te tinh lai trong _monitor_cycle theo entry THAT
    vua khop, xem _tp_price_for_level."""
    if not _reject_if_existing_position(ex, symbol, position_idx_for(direction1), tier_name):
        return {"symbol": symbol, "result": "ENTRY_FAILED", "tier_name": tier_name}
    last_price = ex.get_last_price(symbol)
    sl_price = entry_signal["sl"]

    # 20/08/2026 (THEM sau su co ACEUSDT THAT tren LIVE - vi the Short mo ra
    # nhung KHONG dat duoc SL, phai xu ly thu cong): mot so chien luoc (vd
    # M15 - SL neo tai muc khang cu CO DINH, khong phai tinh lai tu gia hien
    # tai) co the co sl_price da bi gia hien tai VUOT QUA truoc khi kip vao
    # lenh (thi truong bien dong qua nhanh giua luc phat tin hieu va luc dat
    # lenh THAT). Neu cu vao lenh, SL se KHONG THE dat duoc (Bybit tu choi
    # trigger sai chieu, ErrCode 110092) -> vi the mo TRAN, khong ai bao ve.
    # Kiem tra AN TOAN truoc khi lam bat cu gi khac - HUY NGAY neu phat hien,
    # tranh hoan toan truong hop nay thay vi xu ly hau qua sau do.
    if direction1 == "Buy" and last_price <= sl_price:
        log.error("[%s] Gia hien tai (%.6g) da <= SL du kien (%.6g) truoc khi kip vao lenh - "
                  "HUY vong nay de tranh mo vi the khong dat duoc SL.", symbol, last_price, sl_price)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}
    if direction1 == "Sell" and last_price >= sl_price:
        log.error("[%s] Gia hien tai (%.6g) da >= SL du kien (%.6g) truoc khi kip vao lenh - "
                  "HUY vong nay de tranh mo vi the khong dat duoc SL.", symbol, last_price, sl_price)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    atr = entry_signal.get("atr") or last_price * 0.005
    max_risk_usd = entry_signal.get("max_risk_usd", MAX_RISK_USD)
    target_risk_usd = entry_signal.get("target_risk_usd")
    target_profit_usd = entry_signal.get("target_profit_usd")
    tp1_r_mult = entry_signal.get("tp1_r_mult", TP1_R_MULT)
    tp2_r_mult = entry_signal.get("tp2_r_mult", TP2_R_MULT)
    close_frac = entry_signal.get("close_frac", 0.5)
    is_fomo = entry_signal.get("is_fomo", False)
    is_m1_pattern = entry_signal.get("is_m1_pattern", False)
    trailing = entry_signal.get("trailing", False)
    trail_style = entry_signal.get("trail_style", "m13_h4donchian")
    max_hold_sec = entry_signal.get("max_hold_sec")

    # 30/08/2026 (SUA LOI NGHIEM TRONG phat hien thuc te tren LIVE qua 4USDT
    # - xem giai thich day du tai OB_ENTRY_FRESHNESS_TOLERANCE_PCT dau file):
    # ban dau (29/08) dung gia dong cua nen TIN HIEU (co the da CU toi 15
    # phut do OB_CACHE_REFRESH_SEC) lam ca gia muc tieu LAN co so tinh khoi
    # luong, roi CHO khop tren BAT KY nen tuong lai nao cham gia do - gay 2
    # loi THAT: (1) khoi luong tinh tu risk GOC (gia cu) trong khi gia khop
    # THAT o 1 nen sau rat gan SL, rui ro thuc te chi con ~$0.5 thay vi $3
    # thiet ke; (2) kiem tra thanh khoan quanh gia CU khong con lien quan gia
    # hien tai, gay tu choi lenh sai lien tuc ("THANH KHOAN SO LENH QUA
    # MONG"). SUA: BO HOAN TOAN co che "cho nhieu nen tuong lai" - kiem tra
    # gia hien tai (last_price, DA fetch tuoi o dau ham) co con GAN gia tin
    # hieu hay khong (drift <= OB_ENTRY_FRESHNESS_TOLERANCE_PCT); neu CON
    # GAN (tin hieu con tuoi), vao NGAY qua Limit-IOC tai gia hien tai (buffer
    # nho OB_ENTRY_LIMIT_OFFSET_PCT, khong phai gia dong cua nen tin hieu cu)
    # - dung DUNG last_price lam co so tinh khoi luong (xem qty_basis_price
    # ben duoi, GIONG HET cac chien luoc khac). Neu gia da troi QUA XA (tin
    # hieu CU, thi truong da doi huong ke tu luc phat hien trong cache) - BO
    # QUA HOAN TOAN, KHONG duoi theo bat ky muc gia nao (dung dieu nguoi dung
    # canh bao "quet thanh khoan", chi la qua 1 co che khac).
    is_ob_entry = trail_style == "orderblock_m5"
    if is_ob_entry:
        signal_price = entry_signal.get("entry", last_price)
        drift_pct = abs(last_price - signal_price) / signal_price if signal_price > 0 else 1.0
        if drift_pct > OB_ENTRY_FRESHNESS_TOLERANCE_PCT:
            log.warning("[%s] Tin hieu OrderBlockReaction da CU (gia hien tai %.6g lech %.2f%% so voi "
                        "gia tin hieu %.6g, vuot nguong %.2f%%) - BO QUA, khong duoi theo.",
                        symbol, last_price, drift_pct * 100, signal_price,
                        OB_ENTRY_FRESHNESS_TOLERANCE_PCT * 100)
            return {"symbol": symbol, "result": "ENTRY_FAILED"}
        # 31/08/2026 (SUA theo yeu cau truc tiep nguoi dung "đổi công thức
        # limit-Buy của OB sang mua cao hơn giá hiện tại... thay vì thấp hơn
        # như hiện tại" - sau khi dieu tra nguyen nhan LIVE hay bi "THANH
        # KHOAN SO LENH QUA MONG": gia limit Buy TRUOC DAY dat THAP HON gia
        # hien tai (1-OFFSET) - vung gia nay hau nhu KHONG co ask nao trong
        # so lenh (ask luon nam TREN gia thi truong), khien kiem tra thanh
        # khoan (orderbook_liquidity_within_bound) gan nhu luon thay "0 kha
        # dung" bat ke risk lon hay nho. Doi sang (1+OFFSET) - CHAP NHAN mua
        # cao hon mot chut, giong DUNG huong cac chien luoc khac (dong 3543)
        # - de quet dung phan so lenh ban THAT SU ton tai, tang dang ke kha
        # nang khop lenh tren coin thanh khoan nho. Danh doi: gia vao xau
        # hon mot chut (truot gia nhieu hon).
        entry_price_limit = last_price * (1 + OB_ENTRY_LIMIT_OFFSET_PCT) if direction1 == "Buy" \
            else last_price * (1 - OB_ENTRY_LIMIT_OFFSET_PCT)
    else:
        entry_price_limit = last_price * (1 + LIMIT_SLIPPAGE_BUFFER_PCT) if direction1 == "Buy" \
            else last_price * (1 - LIMIT_SLIPPAGE_BUFFER_PCT)
    entry_price_limit = ex.round_price(symbol, entry_price_limit)

    # 30/08/2026 (THEM don bay DONG theo yeu cau truc tiep nguoi dung "Tôi
    # muốn bot sử dụng bẩy cao hơn nhưng bot phải tính được mức thanh lý lệnh
    # luôn cách sl bằng nửa khoảng cách từ sl tới entry. Vì tôi sẽ rút bớt
    # vốn" - xem giai thich cong thuc day du tai OB_DYNAMIC_LEVERAGE_ENABLE
    # dau file. CHUYEN goi ensure_hedge_mode_and_leverage() xuong DAY (sau
    # khi sl_price/last_price da biet) - CAN 2 gia tri nay de tinh don bay,
    # khac voi truoc day goi NGAY dau ham (chi can symbol).
    if is_ob_entry and OB_DYNAMIC_LEVERAGE_ENABLE:
        effective_leverage = ex.ensure_hedge_mode_and_dynamic_leverage(
            symbol, entry_price_limit, sl_price, OB_DYNAMIC_LEVERAGE_BUFFER_R,
            OB_DYNAMIC_LEVERAGE_SAFETY_FACTOR)
    else:
        effective_leverage = ex.ensure_hedge_mode_and_leverage(symbol)

    risk_per_unit_pre = abs(last_price - sl_price)
    tick_size = float(ex.get_instrument_info(symbol)["tick_size"])
    if tick_size > 0 and risk_per_unit_pre < tick_size * MIN_RISK_TICKS:
        log.error("[%s] SL qua sat gia (khoang cach %.8g = %.1f buoc gia toi thieu, can >= %d) - "
                  "chi la nhieu gia, KHONG phai bien dong that, huy vong nay.",
                  symbol, risk_per_unit_pre, risk_per_unit_pre / tick_size, MIN_RISK_TICKS)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    if target_risk_usd is not None:
        # M12 (16/08/2026, theo yeu cau nguoi dung ve SL/TP tinh bang tien):
        # qty tinh tu KHOANG CACH gia toi SL - xem _qty_for_target_risk_
        # from_sl() + giai thich chi tiet o block config M12_TARGET_RISK_USD
        # dau file. Dung sl_price THAT (khong can uoc tinh qua tp1_r_mult
        # nhu nhanh target_profit_usd cu, vi cong thuc nay chi can SL).
        qty_total = ex.round_qty(symbol, _qty_for_target_risk_from_sl(last_price, sl_price, target_risk_usd))
    elif target_profit_usd is not None:
        # M13 (legacy, hien dang TAT qua DISABLED_STRATEGIES - giu nguyen
        # nhanh nay neu sau nay bat lai): qty tinh NGUOC LAI tu TP muc tieu -
        # LOI CO DINH neu thang, LO BIEN DOI (nho hon, ~1/RR) neu SL - xem
        # _qty_for_target_profit(). TP UOC TINH tu last_price/sl_price/
        # tp1_r_mult (entry THAT se hoi lech chut do truot gia luc khop -
        # han che von co giong _qty_for_risk() dung last_price lam proxy cho
        # entry, KHONG the biet truoc gia khop that).
        d_sign_pre = 1 if direction1 == "Buy" else -1
        tp_price_pre = last_price + tp1_r_mult * risk_per_unit_pre * d_sign_pre
        qty_total = ex.round_qty(symbol, _qty_for_target_profit(last_price, tp_price_pre, target_profit_usd))
    else:
        # qty = max_risk_usd / |Entry-SL| - LUON DUNG, KHONG co san notional
        # toi thieu nao khac de vuot qua muc nay (theo yeu cau nguoi dung:
        # "moi R luon la 2$" - da bo MIN_NOTIONAL_USD vi mau thuan truc tiep
        # voi dieu nay: ep notional toi thieu ma giu nguyen risk_per_unit
        # chac chan lam rui ro thuc te VUOT max_risk_usd).
        # 30/08/2026 (SUA LOI - xem giai thich day du tai is_ob_entry o tren):
        # LUON dung last_price (gia HIEN TAI, vua fetch tuoi) cho MOI chien
        # luoc ke ca tierorderblock - KHONG con dung entry_price_limit rieng
        # cho OB (truoc day co the la gia tin hieu CU, gay lech khoi luong so
        # voi risk THAT tai gia khop).
        qty_total = ex.round_qty(symbol, _qty_for_risk(last_price, sl_price, max_risk_usd))
    if qty_total <= 0:
        log.error("[%s] Khoi luong tinh duoc = 0 (SL qua gan gia hien tai) - huy vong nay.", symbol)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    # 18/08/2026 (THEM theo yeu cau nguoi dung "một số coin sẽ chỉ có x10
    # nên cẩn thận khi tính toán"): KIEM TRA MARGIN AN TOAN THAT SU truoc
    # khi mo vi the moi - dung effective_leverage THAT (co the < LEVERAGE
    # mong muon tuy coin, xem ensure_hedge_mode_and_leverage()) thay vi gia
    # dinh LEVERAGE co dinh, tranh tinh sai margin kha dung khi cac coin co
    # gioi han khac nhau (dac biet quan trong khi chay nhieu slot dong thoi
    # tren tai khoan von nho). Neu khong kiem tra duoc so du (loi mang), BO
    # QUA kiem tra nay (an toan hon: khong chan giao dich chi vi loi tam
    # thoi - sanx that van co co che tu choi lenh neu thuc su thieu margin).
    notional = qty_total * last_price
    required_margin = notional / effective_leverage if effective_leverage > 0 else notional
    try:
        available_margin = ex.get_available_balance_usdt()
    except Exception as e:
        log.warning("[%s] Khong kiem tra duoc so du kha dung, BO QUA kiem tra margin an toan: %s", symbol, e)
        available_margin = None
    if available_margin is not None:
        free_after = available_margin - required_margin
        min_buffer_required = available_margin * MIN_FREE_MARGIN_BUFFER_PCT
        if free_after < min_buffer_required:
            log.error("[%s] KHONG DU MARGIN AN TOAN: can %.2f USDT (don bay %.0fx thuc te) nhung chi con "
                      "%.2f USDT kha dung (can giu dem toi thieu %.0f%% = %.2f USDT) - HUY vong nay.",
                      symbol, required_margin, effective_leverage, available_margin,
                      MIN_FREE_MARGIN_BUFFER_PCT * 100, min_buffer_required)
            return {"symbol": symbol, "result": "ENTRY_FAILED"}

    # 18/08/2026 (THEM sau su co REUSDT - xem orderbook_liquidity_within_
    # bound()): kiem tra so lenh co du thanh khoan de khop GAN NHU TRON VEN
    # khoi luong du dinh trong khoang gia chap nhan hay khong, TRUOC khi dat
    # lenh IOC. Neu khong, HUY vong nay thay vi de IOC tu khop mot phan nho
    # roi bot coi la thanh cong - tranh vong lap vao-ra lien tuc gay lo phi
    # (coin REUSDT 18/08/2026: 13 lan khop tung phan trong ~3.5 phut, lo $4.17
    # chu yeu do phi lap lai, khong phai lo thi truong that). VAN AP DUNG cho
    # tierorderblock (30/08/2026: da don gian hoa ve lai Limit-IOC tai gia
    # HIEN TAI, xem is_ob_entry o tren - gia entry_price_limit LUON tuoi nen
    # kiem tra thanh khoan nay van chinh xac).
    try:
        available_liquidity = ex.orderbook_liquidity_within_bound(symbol, direction1, entry_price_limit)
    except Exception as e:
        log.warning("[%s] Khong kiem tra duoc thanh khoan so lenh, BO QUA kiem tra nay: %s", symbol, e)
        available_liquidity = None
    if available_liquidity is not None and available_liquidity < qty_total * MIN_LIQUIDITY_FILL_RATIO:
        log.error("[%s] THANH KHOAN SO LENH QUA MONG: can %.6g nhung so lenh chi co %.6g trong khoang gia "
                  "chap nhan (can >= %.0f%% = %.6g) - HUY vong nay de tranh khop 1 phan roi vao-ra lien tuc.",
                  symbol, qty_total, available_liquidity, MIN_LIQUIDITY_FILL_RATIO * 100,
                  qty_total * MIN_LIQUIDITY_FILL_RATIO)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    t0 = Tier(tier_num=1, side=direction1, qty=qty_total)
    t0.order_id = ex.place_limit_entry(symbol, t0.side, t0.qty, entry_price_limit, position_idx_for(t0.side))
    fill = _wait_fill(ex, symbol, t0.order_id)
    if fill is None:
        log.error("Entry khong khop duoc lenh cho %s - huy vong nay.", symbol)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}
    t0.entry_price, t0.entry_fee, t0.filled, t0.filled_at = fill["price"], fill["fee"], True, time.time()
    # 18/08/2026 (THEM sau su co REUSDT): get_fill_price_and_fee() tra ve CA
    # khoi luong THUC TE da khop (fill["qty"], tu cumExecQty/execQty that) -
    # truoc day KHONG doc truong nay, van giu t0.qty = khoi luong DU DINH ban
    # dau du IOC co the chi khop MOT PHAN (bo loc thanh khoan moi giam manh
    # kha nang nay nhung khong loai tru 100% do do tre/race condition giua
    # luc kiem tra va luc dat lenh that). Neu khong dieu chinh, SL/TP dat o
    # _monitor_cycle() se sai khoi luong so voi vi the THAT tren san.
    actual_filled_qty = fill.get("qty", t0.qty)
    if actual_filled_qty > 0 and actual_filled_qty < t0.qty:
        log.warning("[%s] Lenh entry CHI KHOP MOT PHAN: du dinh %s nhung chi khop %.8g (%.1f%%) - "
                     "dieu chinh khoi luong theo DUNG THUC TE tren san.",
                     symbol, t0.qty, actual_filled_qty, actual_filled_qty / t0.qty * 100)
        t0.qty = ex.round_qty(symbol, actual_filled_qty)
    risk_per_unit = abs(t0.entry_price - sl_price)
    d_sign = 1 if direction1 == "Buy" else -1
    tag = " [FOMO]" if is_fomo else (" [M1-PATTERN]" if is_m1_pattern else "")
    if trailing:
        trail_check_sec_display = (M14_TOP3_TRAIL_CHECK_SEC if trail_style == "top3_chandelier"
                                    else CORYS_TRAIL_CHECK_SEC if trail_style == "corys_supertrend"
                                    else TOP5GAIN_TRAIL_CHECK_SEC if trail_style == "top5gain_m5"
                                    else OB_TRAIL_CHECK_SEC if trail_style == "orderblock_m5"
                                    else M13_TRAIL_CHECK_SEC)
        log.info("[%s]%s ENTRY %s qty=%s @ %.6f | SL ban dau=%.6f (R=%.6f, 1R=$%.2f) | "
                 "TRAILING STOP (%s, khong TP co dinh, siet SL moi %.0fs) | pattern=%s",
                 symbol, tag, t0.side, t0.qty, t0.entry_price, sl_price, risk_per_unit,
                 max_risk_usd, trail_style, trail_check_sec_display, entry_signal.get("pattern"))
    else:
        tp1_price = _tp_price_for_level(t0.entry_price, risk_per_unit, d_sign, 1, tp1_r_mult, tp2_r_mult)
        tp2_price = _tp_price_for_level(t0.entry_price, risk_per_unit, d_sign, 2, tp1_r_mult, tp2_r_mult)
        log.info("[%s]%s ENTRY %s qty=%s @ %.6f | SL=%.6f (R=%.6f, 1R=$%.2f) | TP1=%.6f(%sR,chot %.0f%%)+hoa von "
                 "| TP2=%.6f(%sR,chot het) | pattern=%s",
                 symbol, tag, t0.side, t0.qty, t0.entry_price, sl_price, risk_per_unit,
                 max_risk_usd, tp1_price, tp1_r_mult, close_frac * 100, tp2_price, tp2_r_mult,
                 entry_signal.get("pattern"))
    log_csv({"time": _now(), "symbol": symbol, "event": "OPEN_TIER", "tier": 1,
             "side": t0.side, "qty": t0.qty, "price": t0.entry_price, "pnl": "",
             "tier_name": tier_name, "pattern": entry_signal.get("pattern")})
    # 04/09/2026: ghi moc thoi gian OB-Long mo lenh cho tung coin (cooldown re-entry)
    if tier_name and tier_name.startswith("tierorderblock"):
        _ob_long_last_entry[symbol] = time.time()

    state = {
        "symbol": symbol, "direction1": direction1, "atr": atr,
        "entry": t0.entry_price, "entry_fee": t0.entry_fee, "entry_filled_at": t0.filled_at,
        "qty_total": t0.qty, "remaining_qty": t0.qty, "risk_per_unit": risk_per_unit,
        "sl": sl_price, "level": 1, "realized_pnl": 0.0, "pcnt": pcnt,
        "tp1_r_mult": tp1_r_mult, "tp2_r_mult": tp2_r_mult, "close_frac": close_frac, "is_fomo": is_fomo,
        "is_m1_pattern": is_m1_pattern, "tier_name": tier_name, "trailing": trailing,
        "pattern": entry_signal.get("pattern"), "max_hold_sec": max_hold_sec,
        "trail_style": entry_signal.get("trail_style", "m13_h4donchian"), "trail_peak": t0.entry_price,
    }
    # 19/08/2026 (split-entry M13 Chan B - xem giai thich day du tai block
    # config M13_SPLIT_ENTRY_RATIO dau file): CHI ap dung neu tin hieu co
    # mang thong tin Chan B (hien tai CHI M13). m13_leg_b_deadline: thoi
    # diem het han cho hoi (M13_RETEST_WINDOW_BARS nen H4, tinh TU LUC Chan
    # A khop), qua moc nay Chan B khong bao gio khop nua (bo lo co hoi, giu
    # nguyen vi the Chan A).
    if entry_signal.get("m13_retest_level") is not None:
        # 20/08/2026 (SUA LOI: KHONG dat lenh Chan B o day nua - xem giai
        # thich day du tai _monitor_cycle()). run_cycle() CHI tinh toan +
        # luu thong tin Chan B vao state; viec DAT lenh GTC that su chuyen
        # sang dau _monitor_cycle() (SAU khi ham do da chay xong
        # cancel_all_open_orders() cua no) - truoc day dat o day bi CHINH
        # cancel_all_open_orders() dau _monitor_cycle() huy mat ngay lap tuc
        # (phat hien thuc te tren Demo: lenh Chan B HYPEUSDT bi huy voi
        # rejectReason=EC_PerCancelRequest chi 0.3s sau khi dat thanh cong).
        retest_level = ex.round_price(symbol, entry_signal["m13_retest_level"])
        leg_b_risk_usd = entry_signal.get("m13_leg_b_risk_usd", 0.0)
        qty_b = ex.round_qty(symbol, _qty_for_target_risk_from_sl(retest_level, sl_price, leg_b_risk_usd))
        state.update({
            "m13_retest_level": retest_level,
            "m13_leg_b_risk_usd": leg_b_risk_usd,
            "m13_leg_b_qty": qty_b,
            "m13_leg_b_order_id": None,
            "m13_leg_b_filled": False,
            "m13_leg_b_deadline": t0.filled_at + M13_RETEST_WINDOW_BARS * 4 * 3600.0,
        })
    _save_cycle_state(state, tier_name)
    return _monitor_cycle(ex, state)


def run_cycle_m14_retest(ex: Exchange, symbol: str, entry_signal: Dict, pcnt: Optional[float] = None,
                          tier_name: str = "tier14",
                          m14_open_positions: Optional[Dict[str, str]] = None,
                          misc_lock: Optional[threading.Lock] = None) -> Dict:
    """M14 - CHO gia hoi ve muc ho tro M5 (entry_signal["m14_retest_level"])
    thay vi vao Long NGAY khi breakout (xem giai thich day du + ket qua
    kiem chung bt178 tai block config M14_M5_SUPPORT_LOOKBACK dau file).
    Dat lenh Limit GTC (KHONG phai IOC) tai muc ho tro, CHO toi da
    entry_signal["m14_retest_deadline_sec"] giay (toi da 4h mac dinh); neu
    khop, ban giao cho _monitor_cycle() nhu run_cycle() binh thuong; neu qua
    han ma chua khop, HUY lenh (tra ve nhu ENTRY_FAILED, KHONG tinh la lenh
    that de khong lam sai lech thong ke).

    20/08/2026 (LUU State TRUOC khi cho, xem _wait_m14_retest_and_monitor()):
    vi cho hoi ve co the keo dai toi 4h, PHAI luu lai trang thai "dang cho"
    NGAY sau khi dat lenh (khac voi run_cycle() thuong - vao/ra gan nhu tuc
    thi nen khong can) - neu bot restart giua luc dang cho, resume_cycle_
    after_restart() se doc lai duoc trang thai nay va TIEP TUC cho dung han,
    tranh de lenh GTC "mo coi" tren san (khong ai theo doi, co the khop bat
    ngo thanh vi the KHONG CO SL neu khong xu ly).

    20/08/2026 (SHOTGUN - xem giai thich day du tai block config M14_SLOTS/
    M14_MAX_OPEN_POSITIONS dau file): KIEM TRA CAP truoc khi dat lenh moi -
    neu da du M14_MAX_OPEN_POSITIONS vi the M14 dang mo (dem qua
    m14_open_positions, dung chung 20 luong), KHONG dat lenh moi nua (tranh
    dat-roi-huy lang phi khi cap da day san), tra ve ENTRY_FAILED de luong
    nay quet lai coin khac/cho slot trong."""
    if m14_open_positions is not None and misc_lock is not None:
        with misc_lock:
            currently_open = len(m14_open_positions)
        if currently_open >= M14_MAX_OPEN_POSITIONS:
            log.info("[%s] Da du %d/%d vi the M14 dang mo (M14_MAX_OPEN_POSITIONS) - KHONG dat lenh cho "
                      "hoi moi, nhuong cho vi the khac dong bot.", symbol, currently_open, M14_MAX_OPEN_POSITIONS)
            return {"symbol": symbol, "result": "ENTRY_FAILED", "m14_cap_reached": True}
    if not _reject_if_existing_position(ex, symbol, position_idx_for("Buy"), tier_name):
        return {"symbol": symbol, "result": "ENTRY_FAILED", "tier_name": tier_name}
    effective_leverage = ex.ensure_hedge_mode_and_leverage(symbol)
    retest_level = entry_signal["m14_retest_level"]
    sl_price = entry_signal["sl"]
    max_risk_usd = entry_signal.get("max_risk_usd", MAX_RISK_USD)
    deadline_sec = entry_signal.get("m14_retest_deadline_sec", 3600.0)
    tp1_r_mult = entry_signal.get("tp1_r_mult", TP1_R_MULT)
    tp2_r_mult = entry_signal.get("tp2_r_mult", TP2_R_MULT)
    close_frac = entry_signal.get("close_frac", 1.0)
    max_hold_sec = entry_signal.get("max_hold_sec")
    atr_raw = entry_signal.get("atr_raw")
    pattern = entry_signal.get("pattern")

    risk_per_unit_pre = abs(retest_level - sl_price)
    tick_size = float(ex.get_instrument_info(symbol)["tick_size"])
    if tick_size > 0 and risk_per_unit_pre < tick_size * MIN_RISK_TICKS:
        log.error("[%s] SL qua sat muc ho tro (khoang cach %.8g = %.1f buoc gia toi thieu, can >= %d) - "
                  "huy vong nay.", symbol, risk_per_unit_pre, risk_per_unit_pre / tick_size, MIN_RISK_TICKS)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    qty_total = ex.round_qty(symbol, _qty_for_risk(retest_level, sl_price, max_risk_usd))
    if qty_total <= 0:
        log.error("[%s] Khoi luong tinh duoc = 0 (SL qua gan muc ho tro) - huy vong nay.", symbol)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    notional = qty_total * retest_level
    required_margin = notional / effective_leverage if effective_leverage > 0 else notional
    try:
        available_margin = ex.get_available_balance_usdt()
    except Exception as e:
        log.warning("[%s] Khong kiem tra duoc so du kha dung, BO QUA kiem tra margin an toan: %s", symbol, e)
        available_margin = None
    if available_margin is not None:
        free_after = available_margin - required_margin
        min_buffer_required = available_margin * MIN_FREE_MARGIN_BUFFER_PCT
        if free_after < min_buffer_required:
            log.error("[%s] KHONG DU MARGIN AN TOAN cho lenh cho hoi: can %.2f USDT nhung chi con %.2f USDT "
                      "kha dung - HUY vong nay.", symbol, required_margin, available_margin)
            return {"symbol": symbol, "result": "ENTRY_FAILED"}

    retest_price = ex.round_price(symbol, retest_level)
    idx = position_idx_for("Buy")
    try:
        order_id = ex.place_limit_entry_gtc(symbol, "Buy", qty_total, retest_price, idx)
    except Exception as e:
        log.error("[%s] Khong dat duoc lenh cho hoi ve ho tro: %s", symbol, e)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}
    log.info("[%s] Da dat lenh CHO gia hoi ve ho tro M5 tai %.6g (qty=%s, SL=%.6g, rui ro toi da $%.2f) - "
              "cho toi da %.1f phut.", symbol, retest_price, qty_total, sl_price, max_risk_usd, deadline_sec / 60)

    pending_state = {
        "m14_pending": True, "symbol": symbol, "order_id": order_id, "qty_total": qty_total,
        "sl": sl_price, "atr_raw": atr_raw, "max_risk_usd": max_risk_usd, "pcnt": pcnt,
        "tp1_r_mult": tp1_r_mult, "tp2_r_mult": tp2_r_mult, "close_frac": close_frac,
        "max_hold_sec": max_hold_sec, "pattern": pattern, "tier_name": tier_name,
        "deadline_ts": time.time() + deadline_sec,
    }
    _save_cycle_state(pending_state, tier_name)
    return _wait_m14_retest_and_monitor(ex, pending_state, m14_open_positions, misc_lock)


def _wait_m14_retest_and_monitor(ex: Exchange, pending_state: Dict,
                                  m14_open_positions: Optional[Dict[str, str]] = None,
                                  misc_lock: Optional[threading.Lock] = None) -> Dict:
    """Cho lenh Limit GTC (dat boi run_cycle_m14_retest()) khop toi han da
    luu (pending_state["deadline_ts"]) - TACH RIENG de resume_cycle_after_
    restart() co the goi lai HAM NAY (khong phai run_cycle_m14_retest(), vi
    khong can dat lenh moi) neu bot restart giua luc dang cho, tiep tuc cho
    DUNG han cu thay vi mat dau vet lenh GTC da dat."""
    symbol = pending_state["symbol"]
    order_id = pending_state["order_id"]
    qty_total = pending_state["qty_total"]
    sl_price = pending_state["sl"]
    tier_name = pending_state.get("tier_name", "tier14")

    deadline = pending_state["deadline_ts"]
    fill = None
    while time.time() < deadline:
        time.sleep(POLL_INTERVAL_SEC)
        # 20/08/2026 (SHOTGUN - xem giai thich day du tai block config
        # M14_SLOTS/M14_MAX_OPEN_POSITIONS dau file): neu trong luc lenh nay
        # dang treo, cac luong KHAC da khop du M14_MAX_OPEN_POSITIONS vi the
        # roi, CHU DONG HUY lenh cho hoi nay ("nhuong cho") thay vi tiep tuc
        # cho toi 4h - nhuong slot cho vi the khac dong bot ra som hon.
        if m14_open_positions is not None and misc_lock is not None:
            with misc_lock:
                currently_open = len(m14_open_positions)
            if currently_open >= M14_MAX_OPEN_POSITIONS:
                try:
                    ex.cancel_order(symbol, order_id)
                except Exception:
                    pass
                # Race hiem: gia co the vua khop DUNG luc truoc khi kip huy -
                # kiem tra lai, neu da khop THAT thi van nhan (chap nhan
                # vuot cap 1 vi the tam thoi thay vi bo roi 1 vi the mo coi
                # khong SL).
                status = ex.get_order_status(symbol, order_id)
                if status == "Filled":
                    fill = ex.get_fill_price_and_fee(symbol, order_id)
                    break
                log.info("[%s] Da du %d/%d vi the M14 dang mo - HUY lenh cho hoi con dang treo de "
                          "nhuong cho, se quet coin khac.", symbol, currently_open, M14_MAX_OPEN_POSITIONS)
                _clear_cycle_state(tier_name)
                return {"symbol": symbol, "result": "ENTRY_FAILED", "m14_cap_reached": True}
        status = ex.get_order_status(symbol, order_id)
        if status == "Filled":
            fill = ex.get_fill_price_and_fee(symbol, order_id)
            break
        if status in ("Cancelled", "Rejected"):
            log.warning("[%s] Lenh cho hoi ve ho tro bi %s ngoai y muon - huy vong nay.", symbol, status)
            _clear_cycle_state(tier_name)
            return {"symbol": symbol, "result": "ENTRY_FAILED"}

    if fill is None:
        try:
            ex.cancel_order(symbol, order_id)
        except Exception:
            pass
        log.info("[%s] Gia KHONG hoi ve ho tro dung han - HUY lenh cho, bo qua tin hieu nay "
                  "(khong tinh la lenh that).", symbol)
        _clear_cycle_state(tier_name)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    # SHOTGUN: lenh vua KHOP THAT - dang ky ngay vao dem chung de cac luong
    # khac (dang cho hoi rieng cua ho) thay dung so vi the M14 dang mo hien
    # tai khi kiem tra cap o tren.
    if m14_open_positions is not None and misc_lock is not None:
        with misc_lock:
            m14_open_positions[tier_name] = symbol

    t0 = Tier(tier_num=1, side="Buy", qty=qty_total)
    t0.entry_price, t0.entry_fee, t0.filled, t0.filled_at = fill["price"], fill["fee"], True, time.time()
    actual_filled_qty = fill.get("qty", t0.qty)
    if actual_filled_qty > 0 and actual_filled_qty < t0.qty:
        log.warning("[%s] Lenh cho hoi ve CHI KHOP MOT PHAN: du dinh %s nhung chi khop %.8g (%.1f%%) - "
                    "dieu chinh khoi luong theo DUNG THUC TE tren san.",
                    symbol, t0.qty, actual_filled_qty, actual_filled_qty / t0.qty * 100)
        t0.qty = ex.round_qty(symbol, actual_filled_qty)
    risk_per_unit = abs(t0.entry_price - sl_price)
    tp1_r_mult = pending_state.get("tp1_r_mult", TP1_R_MULT)
    log.info("[%s] Da KHOP lenh cho hoi ve ho tro: qty=%s @ %.6f | SL=%.6f (R=%.6f, rui ro toi da $%.2f) | "
              "TP=%.6f(%sR,chot 100%%) | pattern=%s", symbol, t0.qty, t0.entry_price, sl_price, risk_per_unit,
              pending_state.get("max_risk_usd", MAX_RISK_USD), t0.entry_price + tp1_r_mult * risk_per_unit,
              tp1_r_mult, pending_state.get("pattern"))
    log_csv({"time": _now(), "symbol": symbol, "event": "OPEN_TIER", "tier": 1,
             "side": "Buy", "qty": t0.qty, "price": t0.entry_price, "pnl": "",
             "tier_name": tier_name, "pattern": pending_state.get("pattern")})

    state = {
        "symbol": symbol, "direction1": "Buy", "atr": pending_state.get("atr_raw"),
        "entry": t0.entry_price, "entry_fee": t0.entry_fee, "entry_filled_at": t0.filled_at,
        "qty_total": t0.qty, "remaining_qty": t0.qty, "risk_per_unit": risk_per_unit,
        "sl": sl_price, "level": 1, "realized_pnl": 0.0, "pcnt": pending_state.get("pcnt"),
        "tp1_r_mult": tp1_r_mult, "tp2_r_mult": pending_state.get("tp2_r_mult", TP2_R_MULT),
        "close_frac": pending_state.get("close_frac", 1.0), "is_fomo": False,
        "is_m1_pattern": False, "tier_name": tier_name, "trailing": False,
        "pattern": pending_state.get("pattern"), "max_hold_sec": pending_state.get("max_hold_sec"),
    }
    _save_cycle_state(state, tier_name)
    try:
        return _monitor_cycle(ex, state)
    finally:
        # SHOTGUN: vi the da dong (TP/SL/max-hold/loi...) - go dang ky de
        # nhuong cho cho cac luong khac dang cho hoi.
        if m14_open_positions is not None and misc_lock is not None:
            with misc_lock:
                m14_open_positions.pop(tier_name, None)


_BTC_M15_TREND_CACHE = {"ts": 0.0, "value": None}
BTC_TREND_CACHE_TTL_SEC = 60.0


def _get_btc_m15_trend(ex: Exchange) -> Optional[bool]:
    """23/08/2026 (DOI khung tu M15 -> M5 theo yeu cau truc tiep nguoi dung
    "sửa lại bot theo cấu hình chỉ báo hiện tại" - khop voi ban Pine dang
    dung, xem M14_TOP3_BTC_M15_EMA_PERIOD dau file. Ten ham/bien GIU
    NGUYEN "m15"/"M15" du thuc te gio la M5, tranh doi ten hang loat noi
    goi - chi doi interval fetch ben duoi). Xu huong BTC tren M5 (dong cua
    nen M5 da dong gan nhat > EMA15) - bo loc THI TRUONG CHUNG cho M14-
    TOP3. Cache TTL ngan (60s) vi ham nay duoc goi rieng tu MOI slot M14-
    TOP3 (toi da 10 slot/chu ky) - tranh nhan 10x so goi API can thiet.
    Loi/chua du du lieu -> tra ve gia tri cache cu (hoac None neu chua co)
    thay vi chan hoan toan bot, tranh 1 loi API tam thoi lam dung toan bo
    co che vao lenh."""
    now = time.time()
    if _BTC_M15_TREND_CACHE["value"] is not None and now - _BTC_M15_TREND_CACHE["ts"] < BTC_TREND_CACHE_TTL_SEC:
        return _BTC_M15_TREND_CACHE["value"]
    try:
        fetch_limit = min(200, M14_TOP3_BTC_M15_EMA_PERIOD * 3 + 10)
        klines = ex.get_klines("BTCUSDT", "5", limit=fetch_limit)
        closed = klines[:-1]
        if len(closed) < M14_TOP3_BTC_M15_EMA_PERIOD:
            return _BTC_M15_TREND_CACHE["value"]
        closes = [k["close"] for k in closed]
        ema_last = _ema_series(closes, M14_TOP3_BTC_M15_EMA_PERIOD)[-1]
        value = closes[-1] > ema_last
        _BTC_M15_TREND_CACHE["ts"] = now
        _BTC_M15_TREND_CACHE["value"] = value
        return value
    except Exception as e:
        log.warning("Khong tinh duoc xu huong BTC M5: %s", e)
        return _BTC_M15_TREND_CACHE["value"]


_H4_RED_CACHE: Dict[str, Tuple[float, Optional[bool]]] = {}
H4_RED_CACHE_TTL_SEC = 60.0


def _get_h4_current_red(ex: Exchange, symbol: str) -> Optional[bool]:
    """23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "thêm điều kiện
    không vào khi h4 hiện tại đang đỏ" - khop voi ban Pine dang dung): tra
    ve True neu nen H4 dang HINH THANH (CHUA dong, dung gia THOI DIEM HIEN
    TAI - khong lui nen nhu cac bo loc M15/BTC khac vi day la kiem tra
    trang thai "dang do" real-time) co dong cua < mo cua (do). Cache TTL
    ngan (60s) vi goi rieng tu moi slot."""
    now = time.time()
    cached = _H4_RED_CACHE.get(symbol)
    if cached is not None and now - cached[0] < H4_RED_CACHE_TTL_SEC:
        return cached[1]
    try:
        klines = ex.get_klines(symbol, "240", limit=2)
        if not klines:
            return cached[1] if cached else None
        forming = klines[-1]
        value = forming["close"] < forming["open"]
        _H4_RED_CACHE[symbol] = (now, value)
        return value
    except Exception as e:
        log.warning("[%s] Khong tinh duoc trang thai nen H4 hien tai: %s", symbol, e)
        return cached[1] if cached else None


_H1_CANDLE_GREEN_CACHE: Dict[str, Tuple[float, Optional[bool]]] = {}
H1_CANDLE_GREEN_CACHE_TTL_SEC = 30.0


def _get_symbol_h1_current_green(ex: Exchange, symbol: str) -> Optional[bool]:
    """24/08/2026 (THEM theo yeu cau truc tiep nguoi dung "h1 đang xanh" -
    xem giai thich day du tai M14_TOP3_REQUIRE_H1_CANDLE_GREEN dau file).
    Tra ve True neu nen H1 CUA CHINH coin dang HINH THANH (chua dong, gia
    THOI DIEM HIEN TAI - khong lui nen) co dong cua > mo cua. Cache ngan
    (30s) vi goi tu nhieu luong cung luc."""
    now = time.time()
    cached = _H1_CANDLE_GREEN_CACHE.get(symbol)
    if cached is not None and now - cached[0] < H1_CANDLE_GREEN_CACHE_TTL_SEC:
        return cached[1]
    try:
        klines = ex.get_klines(symbol, "60", limit=2)
        if not klines:
            return cached[1] if cached else None
        forming = klines[-1]
        value = forming["close"] > forming["open"]
        _H1_CANDLE_GREEN_CACHE[symbol] = (now, value)
        return value
    except Exception as e:
        log.warning("[%s] Khong tinh duoc mau nen H1 hien tai: %s", symbol, e)
        return cached[1] if cached else None


_CORYS_LIQUIDITY_CACHE: Dict[str, Tuple[float, set]] = {"value": (0.0, set())}


def _get_corys_dynamic_liquidity_symbols(ex: Exchange) -> set:
    """26/08/2026 (THEM theo yeu cau truc tiep nguoi dung "20 coin top thanh
    khoản... sẽ không cố định" - xem block config CORYS_LIQUIDITY_TOP_N dau
    file). Tra ve TAP HOP top-N symbol USDT-Perp CRYPTO (da loai co phieu/
    hang hoa token hoa) co turnover24h CAO NHAT tren Bybit TAI THOI DIEM GOI
    - tinh THAT tu ex.session.get_tickers(), KHONG phai danh sach co dinh.
    Cache TTL rieng (mac dinh 300s) vi goi tu nhieu luong tiercorys_* cung
    luc, tranh goi API qua day."""
    now = time.time()
    cached = _CORYS_LIQUIDITY_CACHE["value"]
    if now - cached[0] < CORYS_LIQUIDITY_CACHE_TTL_SEC:
        return cached[1]
    try:
        non_crypto = ex.get_non_crypto_symbols()
        resp = ex.session.get_tickers(category="linear")
        rows = resp["result"]["list"]
        usdt_rows = [r for r in rows if r["symbol"].endswith("USDT") and r["symbol"] not in non_crypto]
        usdt_rows.sort(key=lambda r: -float(r.get("turnover24h", 0) or 0))
        top_symbols = {r["symbol"] for r in usdt_rows[:CORYS_LIQUIDITY_TOP_N]}
        _CORYS_LIQUIDITY_CACHE["value"] = (now, top_symbols)
        return top_symbols
    except Exception as e:
        log.warning("Khong lam moi duoc danh sach top thanh khoan dong cho Corys: %s", e)
        return cached[1]


_CORYS_BALANCE_CACHE: Dict[str, Tuple[float, float]] = {"value": (0.0, float("inf"))}


def _get_corys_balance_ok(ex: Exchange) -> bool:
    """26/08/2026 (THEM theo yeu cau truc tiep nguoi dung "DỪNG KHI VỐN
    CÒN 390$" - xem block config CORYS_MIN_BALANCE_USD dau file). Tra ve
    True neu duoc phep mo lenh MOI (so du > CORYS_MIN_BALANCE_USD, hoac
    tinh nang dang TAT). Cache ngan (mac dinh 30s) vi goi tu nhieu luong
    tiercorys_* cung luc."""
    if CORYS_MIN_BALANCE_USD <= 0:
        return True
    now = time.time()
    cached_ts, cached_balance = _CORYS_BALANCE_CACHE["value"]
    if now - cached_ts < CORYS_BALANCE_CHECK_CACHE_TTL_SEC:
        return cached_balance > CORYS_MIN_BALANCE_USD
    try:
        balance = ex.get_wallet_balance_usdt()
        _CORYS_BALANCE_CACHE["value"] = (now, balance)
        if balance <= CORYS_MIN_BALANCE_USD:
            log.warning("[Corys] So du hien tai $%.2f <= nguong dung $%.2f - TAM DUNG mo lenh MOI "
                        "(lenh dang mo van duoc theo doi binh thuong).", balance, CORYS_MIN_BALANCE_USD)
        return balance > CORYS_MIN_BALANCE_USD
    except Exception as e:
        log.warning("[Corys] Khong kiem tra duoc so du de so sanh nguong dung: %s - CHO PHEP "
                    "(an toan hon la vo tinh khoa het lenh vi loi mang tam thoi).", e)
        return True


_BTC_H1_GREEN_CACHE: Dict[str, Tuple[float, Optional[bool]]] = {"value": (0.0, None)}
BTC_H1_GREEN_CACHE_TTL_SEC = 60.0


def _get_btc_h1_current_green(ex: Exchange) -> Optional[bool]:
    """24/08/2026 (DOI tu H4 sang H1 theo yeu cau truc tiep nguoi dung "đổi
    lại lọc 1h btc xanh thay vì h4" - xem giai thich day du tai M14_TOP3_
    REQUIRE_BTC_H1_GREEN dau file). Tra ve True neu nen H1 CUA BTCUSDT dang
    HINH THANH (chua dong, gia THOI DIEM HIEN TAI) co dong cua > mo cua.
    Cache TTL dai hon (60s) vi CHUNG cho toan bot (khong rieng tung coin)."""
    now = time.time()
    cached = _BTC_H1_GREEN_CACHE["value"]
    if cached[1] is not None and now - cached[0] < BTC_H1_GREEN_CACHE_TTL_SEC:
        return cached[1]
    try:
        klines = ex.get_klines("BTCUSDT", "60", limit=2)
        if not klines:
            return cached[1]
        forming = klines[-1]
        value = forming["close"] > forming["open"]
        _BTC_H1_GREEN_CACHE["value"] = (now, value)
        return value
    except Exception as e:
        log.warning("Khong tinh duoc mau nen H1 hien tai cua BTC: %s", e)
        return cached[1]


_UPPER_WICK_CACHE: Dict[Tuple[str, str], Tuple[float, Optional[bool]]] = {}
UPPER_WICK_CACHE_TTL_SEC = 60.0


def _get_upper_wick_dominant(ex: Exchange, symbol: str, interval: str, interval_min: int) -> Optional[bool]:
    """23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "không vào lệnh
    nếu h1 hoặc h4 trước đó đóng nến có râu trên dài hơn thân nến" - "lọc
    thô", KHONG co ngoai le - da backtest ca tren 420 lenh THAT cua bot lan
    tren 1458 tin hieu doc lap 30 coin/45 ngay TRUOC khi trien khai, ket qua
    2 nguon mau thuan nhau (log that: loc lam WORSE; doc lap: loc cai thien
    R trung binh 0.161->0.224) - nguoi dung CHU DONG chon trien khai du da
    duoc canh bao ro). Tra ve True neu nen (H1 hoac H4) DA DONG gan nhat co
    rau TREN (high - max(open,close)) DAI HON than nen (|close-open|)."""
    cache_key = (symbol, interval)
    now = time.time()
    cached = _UPPER_WICK_CACHE.get(cache_key)
    if cached is not None and now - cached[0] < UPPER_WICK_CACHE_TTL_SEC:
        return cached[1]
    try:
        klines = ex.get_klines(symbol, interval, limit=3)
        closed = klines[:-1]
        if not closed:
            return cached[1] if cached else None
        c = closed[-1]
        body = abs(c["close"] - c["open"])
        upper_wick = c["high"] - max(c["open"], c["close"])
        value = upper_wick > body
        _UPPER_WICK_CACHE[cache_key] = (now, value)
        return value
    except Exception as e:
        log.warning("[%s] Khong tinh duoc rau nen %s: %s", symbol, interval, e)
        return cached[1] if cached else None


_M15_MA_ALIGNMENT_CACHE: Dict[str, Tuple[float, Optional[bool]]] = {}
M15_MA_ALIGNMENT_CACHE_TTL_SEC = 60.0


def _get_m15_ma_alignment(ex: Exchange, symbol: str) -> Optional[bool]:
    """Bo loc CHAT LUONG rieng tung coin (22/08/2026, xem giai thich day du
    tai M14_TOP3_REQUIRE_M15_MA_ALIGNMENT dau file). Tren khung M15 CUA
    CHINH coin dang xet, EMA34 phai > EMA89.
    23/08/2026 (NOI LONG theo yeu cau truc tiep nguoi dung "sửa lại bot
    theo cấu hình chỉ báo hiện tại" - ban Pine da bo dieu kien "gia dong >
    EMA34" theo yeu cau truoc do): BO dieu kien gia dong > EMA34, CHI CON
    can EMA34 > EMA89.
    23/08/2026 (SUA tiep - nguoi dung xac nhan "Ema34 k phải sma34"): DOI
    tu SMA34 sang EMA34 (bien M14_TOP3_M15_SMA_PERIOD GIU NGUYEN TEN du
    thuc te gio la chu ky EMA, tranh doi ten .env). Cache TTL ngan (60s)
    vi ham nay co the duoc goi lap lai nhieu lan cho CUNG 1 coin trong 1
    chu ky kiem tra."""
    now = time.time()
    cached = _M15_MA_ALIGNMENT_CACHE.get(symbol)
    if cached is not None and now - cached[0] < M15_MA_ALIGNMENT_CACHE_TTL_SEC:
        return cached[1]
    try:
        fetch_limit = min(200, M14_TOP3_M15_EMA_PERIOD + 15)
        klines = ex.get_klines(symbol, "15", limit=fetch_limit)
        closed = klines[:-1]
        if len(closed) < M14_TOP3_M15_EMA_PERIOD:
            return cached[1] if cached else None
        closes = [k["close"] for k in closed]
        ema34 = _ema_series(closes, M14_TOP3_M15_SMA_PERIOD)[-1]
        ema89 = _ema_series(closes, M14_TOP3_M15_EMA_PERIOD)[-1]
        value = ema34 > ema89
        _M15_MA_ALIGNMENT_CACHE[symbol] = (now, value)
        return value
    except Exception as e:
        log.warning("[%s] Khong tinh duoc M15 EMA34/EMA89: %s", symbol, e)
        return cached[1] if cached else None


_DYNAMIC_RISK_CACHE: Dict[str, Tuple[float, float]] = {}
DYNAMIC_RISK_CACHE_TTL_SEC = 30.0


def _get_dynamic_m14_top3_risk_usd(ex: Exchange) -> float:
    """23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "Vốn dưới 435 thì
    1r 0.5$ vốn trên 435 thì 1r 1$" - xem giai thich day du tai block config
    M14_TOP3_BALANCE_STOP_USD dau file). Tra ve M14_TOP3_RISK_LOW_USD neu so
    du kha dung < M14_TOP3_RISK_BALANCE_THRESHOLD, nguoc lai tra ve M14_
    TOP3_RISK_HIGH_USD. Cache 30s vi co the goi tu nhieu luong cung luc."""
    if not M14_TOP3_ENABLE_DYNAMIC_RISK_STOP:
        return M14_TOP3_TARGET_RISK_USD
    now = time.time()
    cached = _DYNAMIC_RISK_CACHE.get("value")
    if cached is not None and now - cached[0] < DYNAMIC_RISK_CACHE_TTL_SEC:
        return cached[1]
    try:
        balance = ex.get_available_balance_usdt()
        if balance is None:
            raise ValueError("so du None")
        value = M14_TOP3_RISK_LOW_USD if balance < M14_TOP3_RISK_BALANCE_THRESHOLD else M14_TOP3_RISK_HIGH_USD
        _DYNAMIC_RISK_CACHE["value"] = (now, value)
        return value
    except Exception as e:
        log.warning("Khong lay duoc so du de tinh rui ro dong (M14-TOP3), dung gia tri cache/fallback cu: %s", e)
        return cached[1] if cached else M14_TOP3_TARGET_RISK_USD


def _compute_m5_support_and_trend(ex: Exchange, symbol: str, current_price: Optional[float] = None
                                   ) -> Tuple[Optional[float], Optional[bool], Optional[bool]]:
    """21/08/2026 (THEM bo loc xu huong M5 phuong an B - xem giai thich day
    du tai block config M14_TOP3_TREND_EMA_PERIOD dau file): GIONG _compute_
    m5_support() (muc ho tro = day thap nhat M14_M5_SUPPORT_LOOKBACK nen M5
    da dong gan nhat) NHUNG THEM tinh trang thai xu huong (gia dong cua nen
    M5 da dong gan nhat > EMA(M14_TOP3_TREND_EMA_PERIOD) tren M5 = True/
    duoc phep vao lenh). Dung RIENG cho M14-TOP3/TOP5 (goi lai NHIEU LAN de
    "doi" entry + kiem tra lai xu huong moi lan). Tra ve (None, None) neu
    chua du du lieu/loi API.

    21/08/2026 (THEM co che "nen tang" theo yeu cau truc tiep nguoi dung
    "áp dụng cơ chế nến tăng cho bot" - kiem chung bt206/bt208: chong len
    bo loc xu huong B, TOP8/TOP15 deu cho win rate cao hon + MaxDD thap hon
    ro ret tren ca 2 tap du lieu, danh doi ~40% so lenh): CHO vao lenh khi
    nen M5 DA DONG gan nhat LA nen TANG (dong cua > mo cua) - xac nhan co
    luc mua THAT tai muc ho tro thay vi gia van dang giam.

    21/08/2026 (SUA theo yeu cau truc tiep nguoi dung "nếu áp dụng cơ chế
    nến tăng nên xem xét phương pháp vào lệnh có thể vào ngay không, hạn
    chế miss lệnh"): THEM kiem tra CA nen dang hinh thanh (chua dong) -
    neu gia HIEN TAI da tang so voi gia mo cua cua nen dang chay (chua can
    doi nen dong het 5 phut), CHO PHEP vao NGAY luon (OR voi dieu kien nen
    da dong o tren) - tranh truong hop gia da tao luc mua ro ret trong nen
    hien tai nhung bot van cho toi khi nen do dong (toi da them 5 phut) moi
    kiem tra, co the da lo mat gia tot/tin hieu da qua.

    22/08/2026 (THEM kiem tra PULLBACK - xem giai thich day du tai block
    config M14_TOP3_MIN_PULLBACK_PCT dau file): tra ve THEM pullback_ok =
    gia current_price (hoac gia nen dang hinh thanh neu khong truyen vao)
    co da giam >= M14_TOP3_MIN_PULLBACK_PCT% so voi dinh cao nhat trong
    M14_TOP3_PULLBACK_LOOKBACK nen M5 GAN NHAT DA DONG hay chua - tranh mua
    ngay tai/gan dinh con nong (win rate do tren du lieu that CHI 20-27%)."""
    try:
        fetch_limit = max(M14_M5_SUPPORT_LOOKBACK, M14_TOP3_TREND_EMA_PERIOD * 3,
                           M14_TOP3_PULLBACK_LOOKBACK) + 5
        m5_raw = ex.get_klines(symbol, "5", limit=fetch_limit)
        m5_closed = m5_raw[:-1]
        if len(m5_closed) < max(M14_M5_SUPPORT_LOOKBACK, M14_TOP3_TREND_EMA_PERIOD,
                                 M14_TOP3_PULLBACK_LOOKBACK):
            return None, None, None
        support = min(k["low"] for k in m5_closed[-M14_M5_SUPPORT_LOOKBACK:])
        closes = [k["close"] for k in m5_closed]
        ema_last = _ema_series(closes, M14_TOP3_TREND_EMA_PERIOD)[-1]
        is_bullish_closed = m5_closed[-1]["close"] > m5_closed[-1]["open"]
        forming = m5_raw[-1]  # nen dang hinh thanh (chua dong), "close" = gia gan nhat
        is_bullish_forming = forming["close"] > forming["open"]
        is_bullish_candle = is_bullish_closed or is_bullish_forming
        btc_trend_ok = True
        if M14_TOP3_REQUIRE_BTC_M15_TREND:
            btc_trend = _get_btc_m15_trend(ex)
            btc_trend_ok = btc_trend is not False  # None (loi/chua ro) -> khong chan
        m15_ma_ok = True
        if M14_TOP3_REQUIRE_M15_MA_ALIGNMENT:
            ma_align = _get_m15_ma_alignment(ex, symbol)
            m15_ma_ok = ma_align is not False  # None (loi/chua ro) -> khong chan
        h4_ok = True
        if M14_TOP3_REQUIRE_H4_NOT_RED:
            h4_red = _get_h4_current_red(ex, symbol)
            h4_ok = h4_red is not True  # None (loi/chua ro) -> khong chan
        wick_ok = True
        if M14_TOP3_REQUIRE_NO_UPPER_WICK:
            h1_wick = _get_upper_wick_dominant(ex, symbol, "60", 60)
            h4_wick = _get_upper_wick_dominant(ex, symbol, "240", 240)
            wick_ok = (h1_wick is not True) and (h4_wick is not True)  # loi/chua ro -> khong chan
        h1_green_ok = True
        if M14_TOP3_REQUIRE_H1_CANDLE_GREEN:
            h1_green = _get_symbol_h1_current_green(ex, symbol)
            h1_green_ok = h1_green is not False  # loi/chua ro -> khong chan
        btc_h1_green_ok = True
        if M14_TOP3_REQUIRE_BTC_H1_GREEN:
            btc_h1_green = _get_btc_h1_current_green(ex)
            btc_h1_green_ok = btc_h1_green is not False  # loi/chua ro -> khong chan
        trend_allow = (closes[-1] > ema_last) and is_bullish_candle and btc_trend_ok and m15_ma_ok and h4_ok and wick_ok and h1_green_ok and btc_h1_green_ok
        price_for_pullback = current_price if current_price is not None else forming["close"]
        peak_high = max(k["high"] for k in m5_closed[-M14_TOP3_PULLBACK_LOOKBACK:])
        pullback_ok = (peak_high > 0 and
                        (peak_high - price_for_pullback) / peak_high * 100 >= M14_TOP3_MIN_PULLBACK_PCT)
        return support, trend_allow, pullback_ok
    except Exception as e:
        log.warning("[%s] Khong tinh duoc muc ho tro/xu huong M5 (M14-TOP3): %s", symbol, e)
        return None, None, None


def run_cycle_m14_top3_moving(ex: Exchange, symbol: str, entry_signal: Dict,
                               pcnt: Optional[float] = None, tier_name: str = "tier14top3") -> Dict:
    """M14-TOP3 (20/08/2026, CO CHE PHU - xem giai thich day du tai block
    config M14_TOP3_N dau file): dat lenh Limit GTC tai muc ho tro M5 HIEN
    TAI (KHONG can breakout M15 truoc), sau do CHU DONG DOI (huy + dat lai)
    lenh moi M14_TOP3_MOVE_EVERY_SEC giay neu muc ho tro thay doi, toi da
    het M14_M5_RETEST_WINDOW_BARS*5*60 giay (dung window voi co che chinh).
    Day la 1 trong M14_TOP3_SLOTS luong RIENG (moi luong tu nhien = 1 slot,
    KHONG dung chung cap M14_MAX_OPEN_POSITIONS voi co che chinh)."""
    sl_price = entry_signal["sl"]
    max_risk_usd = entry_signal.get("max_risk_usd", MAX_RISK_USD)
    atr_raw = entry_signal.get("atr_raw")
    pattern = entry_signal.get("pattern")
    tp1_r_mult = entry_signal.get("tp1_r_mult", TP1_R_MULT)
    tp2_r_mult = entry_signal.get("tp2_r_mult", TP2_R_MULT)
    close_frac = entry_signal.get("close_frac", 1.0)
    max_hold_sec = entry_signal.get("max_hold_sec")

    support, trend_allow, _ = _compute_m5_support_and_trend(ex, symbol)
    if support is None or atr_raw is None or atr_raw <= 0:
        return {"symbol": symbol, "result": "ENTRY_FAILED"}
    if not trend_allow:
        log.info("[%s] [M14-TOP3] M5 dang trong xu huong giam (gia dong cua < EMA%d) - "
                  "BO QUA, cho co dao chieu moi vao lai.", symbol, M14_TOP3_TREND_EMA_PERIOD)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}
    sl_price = support - M14_TOP3_ATR_STOP_MULT * atr_raw

    effective_leverage = ex.ensure_hedge_mode_and_leverage(symbol)
    risk_per_unit_pre = abs(support - sl_price)
    tick_size = float(ex.get_instrument_info(symbol)["tick_size"])
    if tick_size > 0 and risk_per_unit_pre < tick_size * MIN_RISK_TICKS:
        log.error("[%s] SL qua sat muc ho tro (M14-TOP3) - huy vong nay.", symbol)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    qty_total = ex.round_qty(symbol, _qty_for_risk(support, sl_price, max_risk_usd))
    if qty_total <= 0:
        log.error("[%s] Khoi luong tinh duoc = 0 (M14-TOP3) - huy vong nay.", symbol)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    # 20/08/2026 (kiem tra margin an toan - GIONG run_cycle_m14_retest(),
    # bi thieu sot ban dau, bo sung ngay de dam bao an toan tren LIVE).
    notional = qty_total * support
    required_margin = notional / effective_leverage if effective_leverage > 0 else notional
    try:
        available_margin = ex.get_available_balance_usdt()
    except Exception as e:
        log.warning("[%s] Khong kiem tra duoc so du kha dung (M14-TOP3), BO QUA kiem tra margin an toan: %s",
                    symbol, e)
        available_margin = None
    if available_margin is not None:
        free_after = available_margin - required_margin
        min_buffer_required = available_margin * MIN_FREE_MARGIN_BUFFER_PCT
        if free_after < min_buffer_required:
            log.error("[%s] KHONG DU MARGIN AN TOAN cho lenh M14-TOP3: can %.2f USDT nhung chi con %.2f "
                      "USDT kha dung - HUY vong nay.", symbol, required_margin, available_margin)
            return {"symbol": symbol, "result": "ENTRY_FAILED"}

    retest_price = ex.round_price(symbol, support)
    idx = position_idx_for("Buy")
    try:
        order_id = ex.place_limit_entry_gtc(symbol, "Buy", qty_total, retest_price, idx)
    except Exception as e:
        log.error("[%s] Khong dat duoc lenh M14-TOP3: %s", symbol, e)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}
    log.info("[%s] [M14-TOP3] Da dat lenh KHONG can breakout tai ho tro M5 %.6g (qty=%s, SL=%.6g, "
              "rui ro toi da $%.2f) - se DOI moi %.0fs, cho toi da %.0fs.", symbol, retest_price,
              qty_total, sl_price, max_risk_usd, M14_TOP3_MOVE_EVERY_SEC, M14_TOP3_WINDOW_SEC)

    pending_state = {
        "m14_top3_pending": True, "symbol": symbol, "order_id": order_id, "qty_total": qty_total,
        "current_price": retest_price, "sl": sl_price, "atr_raw": atr_raw, "max_risk_usd": max_risk_usd,
        "pcnt": pcnt, "tp1_r_mult": tp1_r_mult, "tp2_r_mult": tp2_r_mult, "close_frac": close_frac,
        "max_hold_sec": max_hold_sec, "pattern": pattern, "tier_name": tier_name,
        "next_reprice_ts": time.time() + M14_TOP3_MOVE_EVERY_SEC,
        "deadline_ts": time.time() + M14_TOP3_WINDOW_SEC,
    }
    _save_cycle_state(pending_state, tier_name)
    return _wait_m14_top3_moving_and_monitor(ex, pending_state)


def _wait_m14_top3_moving_and_monitor(ex: Exchange, pending_state: Dict) -> Dict:
    """Cho lenh M14-TOP3 khop, CHU DONG DOI gia moi M14_TOP3_MOVE_EVERY_SEC
    giay - TACH RIENG de resume_cycle_after_restart() goi lai duoc neu bot
    restart giua luc dang cho/dang doi (giong _wait_m14_retest_and_monitor())."""
    symbol = pending_state["symbol"]
    order_id = pending_state["order_id"]
    qty_total = pending_state["qty_total"]
    sl_price = pending_state["sl"]
    atr_raw = pending_state.get("atr_raw")
    current_price = pending_state["current_price"]
    tier_name = pending_state.get("tier_name", "tier14top3")
    next_reprice_ts = pending_state["next_reprice_ts"]
    deadline = pending_state["deadline_ts"]

    fill = None
    while time.time() < deadline:
        time.sleep(POLL_INTERVAL_SEC)
        status = ex.get_order_status(symbol, order_id)
        if status == "Filled":
            fill = ex.get_fill_price_and_fee(symbol, order_id)
            break
        if status in ("Cancelled", "Rejected"):
            log.warning("[%s] [M14-TOP3] Lenh bi %s ngoai y muon - huy vong nay.", symbol, status)
            _clear_cycle_state(tier_name)
            return {"symbol": symbol, "result": "ENTRY_FAILED"}

        if time.time() >= next_reprice_ts:
            new_support, trend_allow, _ = _compute_m5_support_and_trend(ex, symbol)
            if not trend_allow:
                try:
                    ex.cancel_order(symbol, order_id)
                except Exception:
                    pass
                status2 = ex.get_order_status(symbol, order_id)
                if status2 == "Filled":
                    fill = ex.get_fill_price_and_fee(symbol, order_id)
                    break
                log.info("[%s] [M14-TOP3] M5 chuyen sang xu huong giam khi dang doi lenh - "
                          "HUY lenh cho, cho co dao chieu moi vao lai.", symbol)
                _clear_cycle_state(tier_name)
                return {"symbol": symbol, "result": "ENTRY_FAILED"}
            if new_support is not None:
                new_price = ex.round_price(symbol, new_support)
                if new_price != current_price:
                    try:
                        ex.cancel_order(symbol, order_id)
                    except Exception:
                        pass
                    status2 = ex.get_order_status(symbol, order_id)
                    if status2 == "Filled":
                        fill = ex.get_fill_price_and_fee(symbol, order_id)
                        break
                    new_sl = new_support - M14_TOP3_ATR_STOP_MULT * atr_raw
                    qty_new = ex.round_qty(symbol, _qty_for_risk(
                        new_support, new_sl, pending_state.get("max_risk_usd", MAX_RISK_USD)))
                    if qty_new > 0:
                        try:
                            idx = position_idx_for("Buy")
                            order_id = ex.place_limit_entry_gtc(symbol, "Buy", qty_new, new_price, idx)
                            qty_total = qty_new
                            sl_price = new_sl
                            current_price = new_price
                            log.info("[%s] [M14-TOP3] Da DOI lenh sang ho tro moi %.6g (SL moi=%.6g).",
                                      symbol, new_price, new_sl)
                        except Exception as e:
                            log.warning("[%s] [M14-TOP3] Loi dat lai lenh sau khi doi gia: %s - "
                                        "giu nguyen lenh cu neu con.", symbol, e)
            next_reprice_ts = time.time() + M14_TOP3_MOVE_EVERY_SEC
            pending_state.update({"order_id": order_id, "qty_total": qty_total, "sl": sl_price,
                                   "current_price": current_price, "next_reprice_ts": next_reprice_ts})
            _save_cycle_state(pending_state, tier_name)

    if fill is None:
        try:
            ex.cancel_order(symbol, order_id)
        except Exception:
            pass
        log.info("[%s] [M14-TOP3] Qua han ma khong khop - HUY lenh cho, bo qua tin hieu nay.", symbol)
        _clear_cycle_state(tier_name)
        return {"symbol": symbol, "result": "ENTRY_FAILED"}

    t0 = Tier(tier_num=1, side="Buy", qty=qty_total)
    t0.entry_price, t0.entry_fee, t0.filled, t0.filled_at = fill["price"], fill["fee"], True, time.time()
    actual_filled_qty = fill.get("qty", t0.qty)
    if actual_filled_qty > 0 and actual_filled_qty < t0.qty:
        t0.qty = ex.round_qty(symbol, actual_filled_qty)
    risk_per_unit = abs(t0.entry_price - sl_price)
    tp1_r_mult = pending_state.get("tp1_r_mult", TP1_R_MULT)
    log.info("[%s] [M14-TOP3] Da KHOP: qty=%s @ %.6f | SL=%.6f (R=%.6f, rui ro toi da $%.2f) | "
              "TP=%.6f(%sR,chot 100%%) | pattern=%s", symbol, t0.qty, t0.entry_price, sl_price, risk_per_unit,
              pending_state.get("max_risk_usd", MAX_RISK_USD), t0.entry_price + tp1_r_mult * risk_per_unit,
              tp1_r_mult, pending_state.get("pattern"))
    log_csv({"time": _now(), "symbol": symbol, "event": "OPEN_TIER", "tier": 1,
             "side": "Buy", "qty": t0.qty, "price": t0.entry_price, "pnl": "",
             "tier_name": tier_name, "pattern": pending_state.get("pattern")})

    state = {
        "symbol": symbol, "direction1": "Buy", "atr": pending_state.get("atr_raw"),
        "entry": t0.entry_price, "entry_fee": t0.entry_fee, "entry_filled_at": t0.filled_at,
        "qty_total": t0.qty, "remaining_qty": t0.qty, "risk_per_unit": risk_per_unit,
        "sl": sl_price, "level": 1, "realized_pnl": 0.0, "pcnt": pending_state.get("pcnt"),
        "tp1_r_mult": tp1_r_mult, "tp2_r_mult": pending_state.get("tp2_r_mult", TP2_R_MULT),
        "close_frac": pending_state.get("close_frac", 1.0), "is_fomo": False,
        "is_m1_pattern": False, "tier_name": tier_name, "trailing": False,
        "pattern": pending_state.get("pattern"), "max_hold_sec": pending_state.get("max_hold_sec"),
    }
    _save_cycle_state(state, tier_name)
    return _monitor_cycle(ex, state)


def run_cycle_m14_top3_instant(ex: Exchange, symbol: str, entry_signal: Dict,
                                pcnt: Optional[float] = None, tier_name: str = "tier14top3") -> Dict:
    """21/08/2026 (THAY THE run_cycle_m14_top3_moving() lam duong vao MOI cho
    TOP3/TOP5, theo yeu cau truc tiep nguoi dung "5 lệnh top đầu nếu đủ điều
    kiện thì vào ngay" - DA canh bao ro qua AskUserQuestion la bt197 tung
    test dung y tuong nay (vao ngay thay vi cho hoi ve ho tro) va cho ket
    qua TE HON: MaxDD cao hon 60-70%, PnL thap hon - nguoi dung van chon
    "Van doi sang vao NGAY" sau khi duoc nhac lai). KHONG con dat lenh
    Limit GTC cho hoi ve ho tro + chu dong doi gia nua - kiem tra lai xu
    huong M5 (dong cua > EMA(M14_TOP3_TREND_EMA_PERIOD), TUOI NHAT ngay
    truoc khi vao) roi giao thang cho run_cycle() (IOC tai gia thi truong
    hien tai, da co san day du kiem tra an toan margin/thanh khoan/SL con
    hop le - xem run_cycle()). SL van tinh tu ATR_MULT=M14_TOP3_ATR_STOP_
    MULT nhu cu, chi khac la neo vao GIA HIEN TAI thay vi muc ho tro cho
    hoi. run_cycle_m14_top3_moving()/_wait_m14_top3_moving_and_monitor() O
    TREN giu nguyen (KHONG xoa) - van can cho resume_cycle_after_restart()
    hoan tat AN TOAN bat ky lenh cho hoi kieu CU nao con dang treo tu truoc
    khi doi code (xem co "m14_top3_pending")."""
    atr_raw = entry_signal.get("atr_raw")
    if atr_raw is None or atr_raw <= 0:
        return {"symbol": symbol, "result": "ENTRY_FAILED", "tier_name": tier_name}
    # 22/08/2026 (fetch last_price TRUOC khi goi _compute_m5_support_and_
    # trend() - xem giai thich day du tai block config M14_TOP3_MIN_PULLBACK_
    # PCT dau file): can DUNG GIA NAY (khong phai gia nen dang hinh thanh co
    # the hoi lech) de kiem tra dieu kien pullback cho CHINH XAC gia se dung
    # de vao lenh ben duoi, tranh 2 lan fetch gia lech nhau.
    last_price = ex.get_last_price(symbol)
    support, trend_allow, pullback_ok = _compute_m5_support_and_trend(ex, symbol, last_price)
    if not trend_allow:
        log.info("[%s] [M14-TOP3] M5 dang trong xu huong giam (gia dong cua < EMA%d) luc dinh vao ngay - "
                  "BO QUA, cho co dao chieu moi vao lai.", symbol, M14_TOP3_TREND_EMA_PERIOD)
        return {"symbol": symbol, "result": "ENTRY_FAILED", "tier_name": tier_name}
    if not pullback_ok:
        log.info("[%s] [M14-TOP3] Gia CHUA pullback du >= %.1f%% tu dinh gan nhat (%d nen M5) luc dinh vao "
                  "ngay - BO QUA de tranh mua sat dinh (du lieu that: win rate lenh mua sat dinh chi 20-27%%).",
                  symbol, M14_TOP3_MIN_PULLBACK_PCT, M14_TOP3_PULLBACK_LOOKBACK)
        return {"symbol": symbol, "result": "ENTRY_FAILED", "tier_name": tier_name}

    # 21/08/2026 (THEM nhanh SHORT DAO NGUOC - xem giai thich day du tai
    # block config M14_TOP3_REVERSE_SHORT dau file - CHI la thu nghiem
    # theo yeu cau truc tiep nguoi dung, DA canh bao ro rui ro): giu DUNG
    # dieu kien vao lenh hien tai (xu huong M5 tang + nen tang xac nhan),
    # CHI dao nguoc huong giao dich + SL/TP doi xung qua entry.
    if M14_TOP3_REVERSE_SHORT:
        direction = "Sell"
        sl_price = last_price + M14_TOP3_ATR_STOP_MULT * atr_raw
    else:
        direction = "Buy"
        # 22/08/2026 (SUA SL tu ATR-based sang SUPPORT-BASED, theo yeu cau
        # truc tiep nguoi dung "kết hợp các yếu tố vừa bàn luận... chọn
        # phương án phù hợp nhất" - backtest bt226/227/228 (ca mo phong
        # full-pipeline 105 coin LAN replay 328 lenh that) cho thay SL dat
        # sat muc HO TRO M5 (support = day thap nhat 5 nen, cung la muc
        # gia vua duoc retest/pullback qua) - buffer nho ben duoi - TOT
        # HON RO RET so voi SL theo ATR: wr 98.0% vs 83.8% (mo phong), PnL
        # $3648.53 vs $1326.47 tren CHINH 328 lenh that (+175%). Neu
        # support khong hop le (None hoac >= gia hien tai, hiem khi xay ra
        # vi da qua bo loc trend+pullback o tren), FALLBACK ve ATR-based
        # de tranh loi.
        if support is not None and support < last_price:
            sl_price = support * (1 - M14_TOP3_SL_SUPPORT_BUFFER_PCT / 100)
        else:
            sl_price = last_price - M14_TOP3_ATR_STOP_MULT * atr_raw

    sig = dict(entry_signal)
    sig["direction"] = direction
    sig["entry"] = last_price
    sig["sl"] = sl_price
    sig["atr"] = abs(last_price - sl_price)
    # 23/08/2026 (rui ro dong theo so du - xem giai thich day du tai block
    # config M14_TOP3_BALANCE_STOP_USD dau file): GHI DE max_risk_usd tinh
    # tu evaluate_m14_top3_no_breakout() (dung M14_TOP3_TARGET_RISK_USD
    # tinh) bang gia tri TINH THEO SO DU HIEN TAI.
    sig["max_risk_usd"] = _get_dynamic_m14_top3_risk_usd(ex)
    # 22/08/2026 (TRAILING-TP thay TP co dinh - xem giai thich day du tai
    # block config M14_TOP3_USE_TRAILING dau file): khi bat, KHONG dat TP co
    # dinh (giong co che M13 co san) - _monitor_cycle() se tu SIET SL theo
    # dinh gia moi (trail_style="top3_chandelier", xem xu ly rieng trong
    # _monitor_cycle(), KHAC voi kenh Donchian H4 cua M13).
    if M14_TOP3_USE_TRAILING:
        sig["trailing"] = True
        sig["trail_style"] = "top3_chandelier"
    return run_cycle(ex, symbol, direction, sig, pcnt=pcnt, tier_name=tier_name)


def _monitor_cycle(ex: Exchange, state: Dict) -> Dict:
    """Dat SL + 1 muc chot loi (TP) THAT tren san (Limit, reduceOnly) va theo
    doi trang thai lenh cho 1 cycle DANG MO - he thong 2 TANG DON GIAN: muc1
    (TP1)=1.5R chot close_frac (mac dinh 50%), doi SL PHAN CON LAI ve hoa
    von+phi; muc2(TP2)=3R chot HET phan con lai, KET THUC vong (khong con
    muc 3, khong bac thang lap lai). Neu gia dao chieu dinh SL truoc: LOSS
    (con o muc 1) hoac BREAKEVEN_EXIT (da chot TP1).
    NGOAI LE - state["trailing"]=True (CHI M13): KHONG dat TP co dinh nao ca
    (tp_order_id luon None) - thay vao do, MOI M13_TRAIL_CHECK_SEC giay se
    tinh lai kenh thoat Donchian hep (_trail_check()) va SIET SL (khong bao
    gio noi rong), hoac dong lenh NGAY neu gia da dong cua vuot kenh thoat.
    Tach rieng khoi run_cycle() de co the goi lai tu resume_cycle_after_
    restart() khi bot vua khoi dong lai giua chung 1 cycle - HUY het lenh cu
    (co the da mat lien ket order_id) va DAT LAI tu trang thai da luu, dam
    bao luon co SL (+ TP neu khong trailing) dang nghi tren san (yeu cau
    chay 24/7 + "luon cai san TP/SL")."""
    symbol = state["symbol"]
    direction1 = state["direction1"]
    hedge_side = opposite(direction1)
    idx = position_idx_for(direction1)
    d_sign = 1 if direction1 == "Buy" else -1
    entry_price = state["entry"]
    entry_fee = state["entry_fee"]
    risk_per_unit = state["risk_per_unit"]
    remaining_qty = state["remaining_qty"]
    level = state["level"]
    sl_price = state["sl"]
    realized_pnl = state.get("realized_pnl", 0.0)
    entry_fee_charged = level > 1  # >1 nghia la muc 1 da tung khop truoc do (sau resume)
    min_qty = float(ex.get_instrument_info(symbol)["min_qty"])
    tp1_r_mult = state.get("tp1_r_mult", TP1_R_MULT)
    tp2_r_mult = state.get("tp2_r_mult", TP2_R_MULT)
    close_frac = state.get("close_frac", 0.5)
    is_fomo = state.get("is_fomo", False)
    is_m1_pattern = state.get("is_m1_pattern", False)
    tier_name = state.get("tier_name", "tier1")
    pattern = state.get("pattern", "")
    trailing = state.get("trailing", False)
    trail_style = state.get("trail_style", "m13_h4donchian")
    trail_peak = state.get("trail_peak", entry_price)
    max_hold_sec = state.get("max_hold_sec")
    entry_filled_at = state.get("entry_filled_at")
    # 19/08/2026 (M13 split-entry Chan B - xem giai thich day du tai block
    # config M13_SPLIT_ENTRY_RATIO dau file): CHI khac None/False neu tin
    # hieu ban dau co mang thong tin Chan B (hien tai CHI M13).
    m13_leg_b_order_id = state.get("m13_leg_b_order_id")
    m13_leg_b_filled = state.get("m13_leg_b_filled", False)
    m13_leg_b_deadline = state.get("m13_leg_b_deadline")
    m13_leg_b_qty = state.get("m13_leg_b_qty", 0.0)
    m13_retest_level = state.get("m13_retest_level")

    def _place_sl(qty: float, sl_price_: float) -> Optional[str]:
        trigger_dir = 2 if direction1 == "Buy" else 1  # Buy: SL kich hoat khi gia GIAM; Sell: khi gia TANG
        # 20/08/2026 (SUA sau su co TREEUSDT - xem giai thich day du tai
        # place_conditional_market_reduce_only()): SL gio dat kieu MARKET khi
        # kich hoat (khong con Limit) - dam bao LUON dong duoc vi the du gia
        # gap qua xa trigger trong nen bien dong manh, khong con the bi "ket"
        # nhu truoc.
        try:
            return ex.place_conditional_market_reduce_only(
                symbol, hedge_side, qty, ex.round_price(symbol, sl_price_), trigger_dir, idx)
        except Exception as e:
            log.error("[%s] Loi dat lenh SL: %s", symbol, e)
            return None

    def _ensure_sl(qty: float, sl_price_: float, max_attempts: int = 3):
        """Dat SL that VOI RETRY - neu that bai (vd TRUOT GIA giua luc co tin
        hieu va luc entry THAT khop khien SL roi vao SAI PHIA so voi gia hien
        tai - de xay ra nhat voi R rat nho nhu tang 3 M1-pattern), TU DONG
        dieu chinh SL ve phia dung (giu nguyen khoang cach R ban dau tinh tu
        gia thi truong hien tai) roi thu lai. Tra ve (order_id, sl_price_thuc
        te_da_dat) - order_id=None neu that bai het so lan thu (goi noi phai
        DONG KHAN CAP vi the, TUYET DOI khong duoc tiep tuc khi khong co SL
        bao ve tren san)."""
        for _ in range(max_attempts):
            oid = _place_sl(qty, sl_price_)
            if oid:
                return oid, sl_price_
            try:
                last = ex.get_last_price(symbol)
            except Exception:
                last = entry_price
            if direction1 == "Buy" and sl_price_ >= last:
                sl_price_ = last - risk_per_unit
            elif direction1 == "Sell" and sl_price_ <= last:
                sl_price_ = last + risk_per_unit
            time.sleep(0.5)
        return None, sl_price_

    def _place_tp(qty: float, tp_price: float) -> Optional[str]:
        # TP la Limit thuong (KHONG can trigger) - gia da nam ngoai thi
        # truong hien tai nen chi nghi cho trong so lenh toi khi khop.
        try:
            resp = ex.session.place_order(
                category="linear", symbol=symbol, side=hedge_side, orderType="Limit",
                qty=str(qty), price=str(ex.round_price(symbol, tp_price)),
                positionIdx=idx, timeInForce="GTC", reduceOnly=True,
            )
            return resp["result"]["orderId"]
        except Exception as e:
            log.error("[%s] Loi dat lenh TP: %s", symbol, e)
            return None

    def _close_qty_for_level(remaining: float, lvl: int) -> float:
        """Muc 1: close_frac khoi luong CON LAI (0.5 mac dinh cho chien luoc
        chinh, 0.65 cho FOMO - muc 2.1 spec FOMO), lam tron theo buoc san -
        neu phan con lai SAU KHI chot se duoi min_qty (san khong cho dat lenh
        nho hon), dong LUON toan bo. Muc 2 tro di: LUON dong HET (he thong 2
        tang don gian, khong con muc 3)."""
        if lvl >= 2:
            return remaining
        portion = ex.round_qty(symbol, remaining * close_frac)
        if portion <= 0 or (remaining - portion) < min_qty:
            return remaining
        return portion

    def _finish(reason: str, exit_fill: Optional[Dict], close_qty: float,
                pnl_override: Optional[float] = None) -> Dict:
        ex.cancel_all_open_orders(symbol)
        # 01/09/2026 (SUA LOI THAT: phat hien qua bao cao nguoi dung "thống
        # kê pnl đang sai" sau khi TU CHOT TAY 1 lenh USELESSUSDT tren san
        # THAT +$161.32 - nhung CSV log lai ghi -$0.53/POSITION_VANISHED. Goc
        # re: nhanh POSITION_VANISHED goi _finish(..., None, ...) -> roi vao
        # nhanh "khong co fill cu the" o duoi, goi close_all_positions_limit()
        # de DAT LENH DONG - nhung vi the DA KHONG CON (da tu dong tay truoc
        # do) nen khong co gi de dong, tra ve fill=None, PnL cuoi cung chi
        # con la -entry_fee (~$0-1) thay vi PnL THAT SU cua lenh dong tay.
        # FIX: cho phep truyen thang pnl_override (lay tu Bybit closed-pnl
        # history THAT - xem nhanh POSITION_VANISHED ben duoi) de BO QUA
        # hoan toan buoc uoc luong sai nay khi co san.
        if pnl_override is not None:
            pnl = pnl_override
        else:
            pnl = realized_pnl
            if close_qty > 0:
                if exit_fill:
                    # 20/08/2026 (SUA sau su co ACEUSDT THAT tren LIVE - lenh SL
                    # kieu Market/IOC kich hoat tren coin thanh khoan mong CHI
                    # khop MOT PHAN, nhung code cu van tinh PnL + coi nhu DA DONG
                    # HET dua tren close_qty (khoi luong DU DINH), khong phai
                    # khoi luong THAT SU khop - de lai vi the con sot KHONG BAO
                    # VE ma bot tuong da xong): dung DUNG exit_fill["qty"] (khoi
                    # luong THAT SU khop, tu get_fill_price_and_fee) de tinh PnL,
                    # KHONG dung close_qty mu quang.
                    filled_qty = exit_fill.get("qty", close_qty)
                    pnl += filled_qty * (exit_fill["price"] - entry_price) * d_sign - exit_fill["fee"]
                else:
                    # Khong co fill cu the (vd SL_PLACEMENT_FAILED dong khan cap) -
                    # dong het vi the con lai bang co che co san, tinh PnL tu gia khop that.
                    exit_fills = ex.close_all_positions_limit(symbol)
                    fill = exit_fills.get(idx)
                    if fill:
                        filled_qty = fill.get("qty", close_qty)
                        pnl += filled_qty * (fill["price"] - entry_price) * d_sign - fill["fee"]
            if not entry_fee_charged:
                pnl -= entry_fee  # phi entry chua duoc "tru" o muc nao (muc 1 chua tung khop)

        # 20/08/2026 (THEM cung su co ACEUSDT o tren): SAU khi dong, kiem tra
        # LAI vi the THAT tren san - neu khop MOT PHAN de lai du sot dang ke,
        # KHONG duoc coi nhu xong (tranh lap lai chinh xac su co ACEUSDT: bot
        # tuong da dong het, xoa state, roi vao lenh MOI tren cung coin, bo
        # roi phan con sot khong SL). Co gang dong tiep NGAY, canh bao khan
        # cap qua Telegram neu van khong dong het duoc.
        try:
            real_sizes_after = ex.get_open_position_sizes(symbol)
            real_qty_after = real_sizes_after.get(idx, 0.0)
        except Exception as e:
            real_qty_after = None
            log.warning("[%s] Khong kiem tra duoc vi the sau khi dong vong: %s", symbol, e)
        if real_qty_after and real_qty_after > 0:
            log.error("[%s] SAU KHI DONG (%s) VAN CON SOT %.8g vi the tren san (khop MOT PHAN) - "
                      "CO GANG dong khan cap phan con lai NGAY.", symbol, reason, real_qty_after)
            try:
                extra_fills = ex.close_all_positions_limit(symbol)
                extra_fill = extra_fills.get(idx)
                if extra_fill:
                    extra_qty = extra_fill.get("qty", real_qty_after)
                    pnl += extra_qty * (extra_fill["price"] - entry_price) * d_sign - extra_fill["fee"]
            except Exception as e:
                log.exception("[%s] LOI KHAN CAP: khong dong duoc phan vi the con sot: %s", symbol, e)
            try:
                real_qty_final = ex.get_open_position_sizes(symbol).get(idx, 0.0)
            except Exception:
                real_qty_final = None
            if real_qty_final and real_qty_final > 0:
                log.critical("[%s] CANH BAO KHAN CAP: VAN CON %.8g vi the KHONG CO SL/TP tren san sau "
                             "khi da co gang dong khan cap - CAN KIEM TRA THU CONG NGAY LAP TUC.",
                             symbol, real_qty_final)
                send_discord(f"🚨 [{symbol}] KHAN CAP: con {real_qty_final} vi the KHONG SL/TP bao ve "
                              f"sau khi bot co gang dong tu dong - kiem tra + xu ly THU CONG NGAY!")

        log.info("[%s] DONG VONG - ly do=%s, muc dang do=%d, PnL that su=%.4f USDT",
                 symbol, reason, level, pnl)
        log_csv({"time": _now(), "symbol": symbol, "event": "CLOSE_CYCLE", "tier": 1,
                 "side": "", "qty": "", "price": "", "pnl": round(pnl, 4), "reason": reason,
                 "tier_name": tier_name, "pattern": pattern})
        _clear_cycle_state(tier_name)
        return {"symbol": symbol, "result": reason, "pnl": pnl, "max_tier": 1, "pcnt": state.get("pcnt"),
                "is_fomo": is_fomo, "is_m1_pattern": is_m1_pattern, "tier_name": tier_name}

    # Don sach lenh cu (phong khi resume sau crash - order_id cu co the da
    # mat lien ket) roi dat lai TU DAU theo dung trang thai da luu.
    ex.cancel_all_open_orders(symbol)
    close_qty_now = _close_qty_for_level(remaining_qty, level)
    sl_order_id, sl_price = _ensure_sl(remaining_qty, sl_price)
    if not sl_order_id:
        log.error("[%s] KHONG THE dat SL bao ve sau nhieu lan thu - DONG KHAN CAP vi the "
                  "(tuyet doi khong giu vi the khong co SL tren san).", symbol)
        state["sl"] = sl_price
        return _finish("SL_PLACEMENT_FAILED", None, remaining_qty)
    locked_lev_maxed = False   # da nang don bay len max sau khi SL khoa loi chua
    if trailing:
        tp_price, tp_order_id = None, None  # M13: KHONG dat TP co dinh - thoat bang trailing-stop
    else:
        tp_price = _tp_price_for_level(entry_price, risk_per_unit, d_sign, level, tp1_r_mult, tp2_r_mult)
        tp_order_id = _place_tp(close_qty_now, tp_price)

    # 20/08/2026 (M13 split-entry Chan B - DAT LENH O DAY, KHONG PHAI trong
    # run_cycle(), vi cancel_all_open_orders() vua chay O TREN se huy mat
    # bat ky lenh Chan B nao da dat truoc do - xem giai thich day du tai
    # run_cycle()). Chay MOI LAN _monitor_cycle() duoc goi (ca lan dau tien
    # LAN sau khi resume) - luon dat MOI (order_id cu, neu co, da bi cancel_
    # all_open_orders() huy nen KHONG con hop le nua du); CHI dat neu chua
    # khop VA chua qua han cho hoi.
    # 20/08/2026 (kiem tra AN TOAN LAN 2 - defense in depth, xem giai thich
    # day du tai evaluate_m13_trend_donchian(): du da loc tu luc phat tin
    # hieu, kiem tra LAI o day bang sl_price HIEN TAI (co the da SIET chat
    # hon qua trailing tu luc do) truoc khi dat lenh - phong truong hop
    # trang thai cu/resume tu ban code truoc khi co loc nay.
    m13_retest_side_valid = (m13_retest_level is not None and (
        (direction1 == "Buy" and sl_price < m13_retest_level < entry_price) or
        (direction1 == "Sell" and entry_price < m13_retest_level < sl_price)))
    if not m13_retest_side_valid and m13_retest_level is not None and not m13_leg_b_filled:
        log.warning("[%s] Chan B (M13 split-entry) bi HUY BO - bien cho hoi %.6g nam sai phia/qua SL hien "
                    "tai (%.6g) so voi entry (%.6g), khong con la pullback an toan.",
                    symbol, m13_retest_level, sl_price, entry_price)
        m13_retest_level = None
        state.update({"m13_retest_level": None, "m13_leg_b_order_id": None})
        _save_cycle_state(state, tier_name)
    if m13_retest_side_valid and not m13_leg_b_filled and time.time() < (m13_leg_b_deadline or 0):
        m13_leg_b_order_id = None
        if m13_leg_b_qty > 0:
            try:
                m13_leg_b_order_id = ex.place_limit_entry_gtc(symbol, direction1, m13_leg_b_qty,
                                                               m13_retest_level, idx)
                log.info("[%s] Da dat Chan B (GTC) cho $%.2f rui ro, qty=%s @ %.6f (bien Donchian cu) - "
                          "cho hoi toi han %s.", symbol, state.get("m13_leg_b_risk_usd", 0.0), m13_leg_b_qty,
                          m13_retest_level, datetime.fromtimestamp(m13_leg_b_deadline, tz=timezone.utc))
            except Exception as e:
                log.error("[%s] Khong dat duoc Chan B - CHI giu Chan A (rui ro nho hon du dinh): %s", symbol, e)
        state.update({"m13_leg_b_order_id": m13_leg_b_order_id})
        _save_cycle_state(state, tier_name)
    next_trail_check = 0.0  # M13: kiem tra kenh trailing NGAY o vong lap dau tien
    next_position_check = time.time() + POSITION_SANITY_CHECK_SEC

    while True:
        time.sleep(POLL_INTERVAL_SEC)

        if max_hold_sec is not None and entry_filled_at is not None and \
                time.time() - entry_filled_at >= max_hold_sec:
            # OUT_TIME (CHI M12, xem bt55 trong scratchpad): giu lenh qua lau
            # ma chua cham SL/TP - dong tai gia thi truong (dung lai co che
            # dong khan cap co san cua _finish() khi exit_fill=None: goi
            # ex.close_all_positions_limit() va tinh PnL tu gia khop that).
            log.info("[%s] Giu lenh qua %.1fh (gioi han %.1fh) ma chua cham SL/TP - dong tai gia thi truong (OUT_TIME).",
                      symbol, (time.time() - entry_filled_at) / 3600, max_hold_sec / 3600)
            return _finish("OUT_TIME", None, remaining_qty)

        if sl_order_id and ex.get_order_status(symbol, sl_order_id) == "Filled":
            # 19/08/2026 (M13 split-entry - thu HEP khoang ho): huy NGAY lenh
            # Chan B con cho (neu co) TRUOC khi ket thuc vong - _finish() cung
            # se cancel_all_open_orders() nhung huy som hon o day giam thoi
            # gian Chan B co the vo tinh khop THANH VI THE MO KHONG SL BAO VE
            # (Chan B KHONG phai reduceOnly, khac SL) trong khoang ho giua lan
            # poll nay va luc _finish() chay xong.
            if m13_leg_b_order_id and not m13_leg_b_filled:
                ex.cancel_order(symbol, m13_leg_b_order_id)
            fill = ex.get_fill_price_and_fee(symbol, sl_order_id)
            reason = "TRAIL_EXIT" if trailing else ("LOSS" if level == 1 else "BREAKEVEN_EXIT")
            return _finish(reason, fill, remaining_qty)

        # 21/08/2026 (SUA LOI THAT: chuyen kiem tra TP khop LEN TRUOC kiem tra
        # "vi the bien mat" o duoi - truoc day TP nam SAU, nen neu TP khop
        # dung luc next_position_check cung den han trong CUNG 1 vong poll,
        # nhanh "vi the bien mat" se return TRUOC ca khi kip thay tp_order_id
        # da Filled, ghi NHAM 1 lenh THANG THAT (vd ENAUSDT +$1.05) thanh
        # POSITION_VANISHED voi PnL uoc luong sai (phat hien qua bao Telegram
        # "PnL=-0.0396" trong khi Bybit cho thay TP khop lai +$1.0469). Kiem
        # tra TP truoc luon dam bao 1 lenh THAT SU khop TP se duoc ghi nhan
        # DUNG, bat ke next_position_check co trung luc hay khong.
        if tp_order_id and ex.get_order_status(symbol, tp_order_id) == "Filled":
            fill = ex.get_fill_price_and_fee(symbol, tp_order_id)
            fill_price = fill["price"] if fill else tp_price
            fee_this = fill["fee"] if fill else 0.0
            realized_pnl += close_qty_now * (fill_price - entry_price) * d_sign - fee_this - \
                (0.0 if entry_fee_charged else entry_fee)
            entry_fee_charged = True
            new_remaining = round(remaining_qty - close_qty_now, 12)
            log.info("[%s] Muc %d khop (chot %.8g, con lai %.8g) @ %.6f - PnL da khoa=%.4f",
                     symbol, level, close_qty_now, new_remaining, fill_price, realized_pnl)
            log_csv({"time": _now(), "symbol": symbol, "event": f"TP{level}_FILLED", "tier": 1,
                     "side": hedge_side, "qty": close_qty_now, "price": fill_price,
                     "pnl": round(realized_pnl, 4), "tier_name": tier_name, "pattern": pattern})

            if new_remaining < min_qty:
                # Muc 2 (TP2=3R) LUON dong HET -> luon roi vao day = WIN. Muc 1
                # cung co the roi vao day trong truong hop hiem (con lai sau
                # khi chot close_frac da duoi min_qty do lam tron).
                log.info("[%s] Da dong het vi the (muc %d) - WIN.", symbol, level)
                return _finish("WIN", None, 0.0)

            # Chi con truong hop: vua khop muc 1, con du du lieu de mo muc 2.
            if sl_order_id:
                ex.cancel_order(symbol, sl_order_id)
            be_buffer = BREAKEVEN_BUFFER_ATR * state["atr"]
            new_sl_price = entry_price + be_buffer if direction1 == "Buy" else entry_price - be_buffer
            level += 1
            remaining_qty = new_remaining
            sl_price = new_sl_price
            close_qty_now = _close_qty_for_level(remaining_qty, level)
            tp_price = _tp_price_for_level(entry_price, risk_per_unit, d_sign, level, tp1_r_mult, tp2_r_mult)
            sl_order_id, sl_price = _ensure_sl(remaining_qty, sl_price)
            if not sl_order_id:
                log.error("[%s] KHONG THE dat lai SL bao ve sau nhieu lan thu (muc %d) - DONG KHAN CAP "
                          "vi the (tuyet doi khong giu vi the khong co SL tren san).", symbol, level)
                state.update({"remaining_qty": remaining_qty, "level": level, "sl": sl_price,
                              "realized_pnl": realized_pnl})
                return _finish("SL_PLACEMENT_FAILED", None, remaining_qty)
            tp_order_id = _place_tp(close_qty_now, tp_price)
            state.update({"remaining_qty": remaining_qty, "level": level, "sl": sl_price,
                          "realized_pnl": realized_pnl})
            _save_cycle_state(state, tier_name)
            continue

        if time.time() >= next_position_check:
            next_position_check = time.time() + POSITION_SANITY_CHECK_SEC
            try:
                real_sizes = ex.get_open_position_sizes(symbol)
                real_qty = real_sizes.get(idx, 0.0)
                if real_qty < remaining_qty * 0.01:
                    # 21/08/2026 (SUA sau khi phat hien truong hop ENAUSDT
                    # 14:36: TP THAT SU da khop tren san (+$1.07) nhung luc
                    # poll kiem tra vi the lai bao "bien mat" - nghi do do
                    # tre/eventual-consistency giua 2 API khac nhau (vi the
                    # vs trang thai lenh). KIEM TRA LAI 1 LAN NUA ngay truoc
                    # khi ket luan "bien mat that su": neu tp_order_id/
                    # sl_order_id GIO da bao Filled, de vong lap tu xu ly o
                    # nhanh binh thuong (phia tren) lan sau thay vi bao nham
                    # POSITION_VANISHED voi PnL uoc luong SAI (gan bang 0,
                    # thay vi PnL that su co the la +/-1R).
                    if (tp_order_id and ex.get_order_status(symbol, tp_order_id) == "Filled") or \
                            (sl_order_id and ex.get_order_status(symbol, sl_order_id) == "Filled"):
                        log.warning("[%s] Vi the bao 'bien mat' luc kiem tra dinh ky nhung SL/TP thuc ra "
                                    "VUA khop (do tre API) - de vong lap tu xu ly khop binh thuong.", symbol)
                        continue
                    # Vi the THAT tren san da BIEN MAT (khong qua SL/TP Filled
                    # binh thuong - vd bi thanh ly margin, bi dong tay ngoai
                    # bot, loi he thong san) - KHONG duoc treo cho mai mai, dong
                    # vong NGAY voi PnL uoc tinh tu gia hien tai (khong co fill
                    # cu the de biet gia dong that su).
                    log.error("[%s] Vi the THAT tren san da BIEN MAT (con %.8g, ky vong %.8g) - "
                              "KHONG qua SL/TP binh thuong (co the bi thanh ly/dong tay ngoai bot). "
                              "Dong vong NGAY, don dep lenh con sot.", symbol, real_qty, remaining_qty)
                    # 01/09/2026 (SUA LOI THAT - xem giai thich day du tai
                    # get_recent_closed_pnl_sum()/_finish() pnl_override): TRUOC
                    # khi dong voi PnL uoc luong (co the SAI rat xa neu vi the
                    # bi dong tay/thanh ly), thu lay PnL THAT tu lich su
                    # closed-pnl cua Bybit (gan day, 20 phut do lai) - dung
                    # neu tim thay, chinh xac tuyet doi vi la so lieu THAT
                    # Bybit da tinh (gom ca phi), khong phai uoc luong.
                    since_ms = int(time.time() * 1000) - 20 * 60 * 1000
                    real_pnl = ex.get_recent_closed_pnl_sum(symbol, since_ms)
                    if real_pnl is not None:
                        log.warning("[%s] Da lay duoc PnL THAT tu lich su Bybit cho vi the bien mat: "
                                    "%.4f (thay vi uoc luong co the sai).", symbol, real_pnl)
                        return _finish("POSITION_VANISHED", None, remaining_qty, pnl_override=real_pnl)
                    return _finish("POSITION_VANISHED", None, remaining_qty)
            except Exception as e:
                log.warning("[%s] Loi kiem tra vi the dinh ky: %s", symbol, e)

        if trailing and trail_style == "m13_h4donchian" and time.time() >= next_trail_check:
            next_trail_check = time.time() + M13_TRAIL_CHECK_SEC
            try:
                h4_raw = ex.get_klines(symbol, M13_H4_INTERVAL, limit=M13_TRAIL_EXIT_LEN + 5)
                h4_closed = h4_raw[:-1]
                exit_up, exit_lo, _ = _donchian_channel(h4_closed, M13_TRAIL_EXIT_LEN)
                j = len(h4_closed) - 1
                if j >= 0 and exit_up[j] > 0 and exit_lo[j] > 0:
                    last_close = h4_closed[j]["close"]
                    should_exit_now, new_trail_sl = _trail_check(
                        direction1, sl_price, exit_up[j], exit_lo[j], last_close,
                        entry_price=entry_price, risk_per_unit=risk_per_unit,
                        breakeven_r_mult=M13_BREAKEVEN_R_MULT)
                    if should_exit_now:
                        log.info("[%s] Gia da dong cua VUOT kenh thoat trailing (M13) - dong lenh ngay.", symbol)
                        if m13_leg_b_order_id and not m13_leg_b_filled:
                            ex.cancel_order(symbol, m13_leg_b_order_id)
                        return _finish("TRAIL_EXIT", None, remaining_qty)
                    if new_trail_sl is not None:
                        # DAT SL MOI TRUOC, CHI HUY SL CU SAU KHI da xac nhan dat
                        # thanh cong - tranh khoang ho KHONG CO SL nao bao ve vi
                        # the neu lenh dat moi that bai giua chung (an toan hon
                        # thu tu "huy truoc, dat sau"). An toan voi 2 lenh SL
                        # reduceOnly ton tai thoang qua cung luc vi reduceOnly
                        # khong the lam vi the "am" - lenh khop truoc se dua vi
                        # the ve 0, lenh con lai tu dong khong con gi de giam.
                        new_sl_id, new_sl_price = _ensure_sl(remaining_qty, new_trail_sl)
                        if new_sl_id:
                            old_sl_order_id = sl_order_id
                            sl_order_id, sl_price = new_sl_id, new_sl_price
                            if old_sl_order_id:
                                ex.cancel_order(symbol, old_sl_order_id)
                            state.update({"sl": sl_price})
                            _save_cycle_state(state, tier_name)
                            log.info("[%s] Da SIET trailing-stop (M13) ve %.6f", symbol, sl_price)
                        else:
                            log.error("[%s] Khong siet duoc trailing-stop (M13) - GIU SL cu (%.6f), "
                                      "thu lai vong sau.", symbol, sl_price)
            except Exception as e:
                log.warning("[%s] Loi kiem tra trailing exit (M13): %s", symbol, e)

            # 19/08/2026 (M13 split-entry Chan B - xem block config
            # M13_SPLIT_ENTRY_RATIO dau file): kiem tra lenh GTC cho hoi ve
            # bien Donchian cu co khop chua, hoac da qua han cho hoi chua.
            if m13_leg_b_order_id and not m13_leg_b_filled:
                try:
                    if time.time() >= m13_leg_b_deadline:
                        ex.cancel_order(symbol, m13_leg_b_order_id)
                        log.info("[%s] Chan B (M13 split-entry) HET HAN cho hoi ve %.6g sau %d nen H4 - "
                                  "huy lenh cho, giu nguyen vi the Chan A.", symbol, m13_retest_level,
                                  M13_RETEST_WINDOW_BARS)
                        m13_leg_b_order_id = None
                        state.update({"m13_leg_b_order_id": None})
                        _save_cycle_state(state, tier_name)
                    else:
                        leg_b_status = ex.get_order_status(symbol, m13_leg_b_order_id)
                        if leg_b_status == "Filled":
                            leg_b_fill = ex.get_fill_price_and_fee(symbol, m13_leg_b_order_id)
                            if leg_b_fill:
                                fill_qty = leg_b_fill.get("qty", m13_leg_b_qty)
                                fill_price = leg_b_fill["price"]
                                new_qty_total = remaining_qty + fill_qty
                                # Gia vao lenh BINH QUAN GIA QUYEN theo khoi
                                # luong - _finish() van chi dung 1 entry_price
                                # DUY NHAT cho toan bo remaining_qty, khong can
                                # sua gi them o do.
                                entry_price = (entry_price * remaining_qty + fill_price * fill_qty) / new_qty_total
                                entry_fee += leg_b_fill["fee"]
                                remaining_qty = new_qty_total
                                m13_leg_b_filled = True
                                state.update({
                                    "entry": entry_price, "entry_fee": entry_fee,
                                    "remaining_qty": remaining_qty, "qty_total": remaining_qty,
                                    "m13_leg_b_filled": True,
                                })
                                _save_cycle_state(state, tier_name)
                                log.info("[%s] Chan B (M13 split-entry) DA KHOP %.8g @ %.6f - gia vao lenh binh "
                                          "quan MOI=%.6f, tong khoi luong=%.8g.", symbol, fill_qty, fill_price,
                                          entry_price, remaining_qty)
                                # SIET LAI SL de bao ve DUNG tong khoi luong moi
                                # (SL truoc do chi dat cho remaining_qty CU,
                                # truoc khi Chan B khop) - cung nguyen tac "dat
                                # moi truoc, huy cu sau" nhu siet trailing o tren.
                                new_sl_id, new_sl_price = _ensure_sl(remaining_qty, sl_price)
                                if new_sl_id:
                                    old_sl_order_id = sl_order_id
                                    sl_order_id, sl_price = new_sl_id, new_sl_price
                                    if old_sl_order_id:
                                        ex.cancel_order(symbol, old_sl_order_id)
                                    state.update({"sl": sl_price})
                                    _save_cycle_state(state, tier_name)
                                else:
                                    # 20/08/2026 (SUA LOI: truoc day CHI log loi
                                    # roi tiep tuc chay VOI SL CU (chi bao ve
                                    # Chan A) - "thu lai vong sau" la SAI vi
                                    # m13_leg_b_filled da = True nen nhanh nay
                                    # KHONG BAO GIO chay lai, phan Chan B se
                                    # CHAY MAI MAI KHONG CO SL BAO VE. Dong
                                    # KHAN CAP toan bo vi the ngay, dung tinh
                                    # than bat bien "TUYET DOI khong giu vi the
                                    # khong co SL du bao ve" da ap dung cho
                                    # truong hop SL_PLACEMENT_FAILED ban dau.
                                    log.error("[%s] KHONG siet lai duoc SL sau khi Chan B khop - SL cu CHI bao "
                                              "ve Chan A, phan Chan B khong co bao ve nao. DONG KHAN CAP toan bo "
                                              "vi the ngay (khong the giu vi the thieu SL).", symbol)
                                    return _finish("SL_PLACEMENT_FAILED", None, remaining_qty)
                except Exception as e:
                    log.warning("[%s] Loi kiem tra Chan B (M13 split-entry): %s", symbol, e)
            continue

        # 22/08/2026 (TRAILING-TP rieng cho TOP5 - xem giai thich day du tai
        # block config M14_TOP3_USE_TRAILING dau file): KHAC voi M13 (kenh
        # Donchian H4, kiem tra moi 5 phut), TOP5 giao dich nhanh hon nen
        # dung "chandelier" don gian tren GIA THI TRUONG THAT (khong can
        # fetch klines) + kiem tra moi M14_TOP3_TRAIL_CHECK_SEC giay (mac
        # dinh 20s): theo doi dinh gia THUAN LOI NHAT tu luc vao lenh
        # (trail_peak), khi loi nhuan dat >= M14_TOP3_TRAIL_TRIGGER_R x R
        # thi KHOA SL ve toi thieu entry+M14_TOP3_TRAIL_LOCK_R x R, sau do
        # SL LUON bam theo trail_peak (giu lai M14_TOP3_TRAIL_FRAC ty le
        # loi nhuan dinh dat duoc) - CHI SIET, khong bao gio noi long.
        if trailing and trail_style == "top3_chandelier" and time.time() >= next_trail_check:
            next_trail_check = time.time() + M14_TOP3_TRAIL_CHECK_SEC
            try:
                last_px = ex.get_last_price(symbol)
                peak_changed = False
                if d_sign > 0 and last_px > trail_peak:
                    trail_peak = last_px
                    peak_changed = True
                elif d_sign < 0 and last_px < trail_peak:
                    trail_peak = last_px
                    peak_changed = True
                # 23/08/2026 (THAY THE co che BAC THANG (trigger/lock theo R)
                # bang TRAILING THEO %GIA tu DINH, theo yeu cau truc tiep
                # nguoi dung "Thay đổi bot trailing giá 0.5%" - SAU KHI do
                # tham so 50 phuong an tren 420 lenh that (giu nguyen entry/
                # SL goc, chi doi cach quan ly SL): trailing %gia 0.5% xep
                # #3/50 (TongR +198.25 vs baseline bac thang +144.00, +37.7%)
                # VA co win rate CAO NHAT (60.0% vs 47.9%) - danh doi it R/
                # lenh thang hon nhung it lenh thua lon hon nhieu. Cong thuc:
                # SL = dinh gia thuan loi nhat (trail_peak) x (1 -/+
                # M14_TOP3_TRAIL_PCT%) - SIET NGAY tu luc vao lenh (KHONG
                # cho profit_r >= 1 nhu truoc), CHI SIET khong bao gio noi
                # long (giu bang max/min voi sl_price hien tai).
                if d_sign > 0:
                    trail_sl_candidate = trail_peak * (1 - M14_TOP3_TRAIL_PCT / 100.0)
                    new_trail_sl = max(sl_price, trail_sl_candidate)
                else:
                    trail_sl_candidate = trail_peak * (1 + M14_TOP3_TRAIL_PCT / 100.0)
                    new_trail_sl = min(sl_price, trail_sl_candidate)
                profit_r = d_sign * (trail_peak - entry_price) / risk_per_unit if risk_per_unit > 0 else 0.0
                if new_trail_sl != sl_price:
                    new_sl_id, new_sl_price = _ensure_sl(remaining_qty, new_trail_sl)
                    if new_sl_id:
                        old_sl_order_id = sl_order_id
                        sl_order_id, sl_price = new_sl_id, new_sl_price
                        if old_sl_order_id:
                            ex.cancel_order(symbol, old_sl_order_id)
                        state.update({"sl": sl_price, "trail_peak": trail_peak})
                        _save_cycle_state(state, tier_name)
                        log.info("[%s] Da SIET trailing-stop %.2f%% (TOP5) ve %.6f (dinh=%.6f, loi nhuan dinh=%.2fR).",
                                  symbol, M14_TOP3_TRAIL_PCT, sl_price, trail_peak, profit_r)
                    else:
                        log.error("[%s] Khong siet duoc trailing-stop (TOP5) - GIU SL cu (%.6f), "
                                  "thu lai vong sau.", symbol, sl_price)
                elif peak_changed:
                    state.update({"trail_peak": trail_peak})
                    _save_cycle_state(state, tier_name)
            except Exception as e:
                log.warning("[%s] Loi kiem tra trailing-stop (TOP5): %s", symbol, e)
            continue

        # 25/08/2026 (M_CorysSupertrend - xem block config CORYS_* +
        # evaluate_corys_supertrend() dau file): trailing SL BAM THANG duong
        # Supertrend (khong qua trung gian %gia/dinh gia nhu top3_chandelier)
        # - day la kieu thoat da CHUNG MINH manh nhat qua backtest (avgR cao
        # hon han fixed-TP/trailing%). Tinh lai Supertrend tren du lieu M5
        # TUOI moi CORYS_TRAIL_CHECK_SEC giay, CHI SIET (khong bao gio noi
        # long SL, giong het logic trail_exit_st() da dung xuyen suot
        # backtest).
        if trailing and trail_style == "corys_supertrend" and time.time() >= next_trail_check:
            next_trail_check = time.time() + CORYS_TRAIL_CHECK_SEC
            try:
                m5_raw = ex.get_klines(symbol, CORYS_INTERVAL, limit=100)
                m5_closed = m5_raw[:-1]
                if len(m5_closed) >= 40:
                    cur_price = m5_closed[-1]["close"]
                    profit_r = (d_sign * (cur_price - entry_price) / risk_per_unit
                                if risk_per_unit > 0 else 0.0)
                    if profit_r < CORYS_TRAIL_TRIGGER_R:
                        log.info("[%s] Loi nhuan hien tai %.2fR < nguong kich hoat trailing %.1fR "
                                  "(Corys) - GIU NGUYEN SL ban dau, chua siet.",
                                  symbol, profit_r, CORYS_TRAIL_TRIGGER_R)
                    else:
                        st_series = _compute_supertrend_series(m5_closed, CORYS_SENSITIVITY)
                        st_val = st_series[-1]
                        if d_sign > 0:
                            new_trail_sl = max(sl_price, st_val)
                        else:
                            new_trail_sl = min(sl_price, st_val)
                        if new_trail_sl != sl_price:
                            new_sl_id, new_sl_price = _ensure_sl(remaining_qty, new_trail_sl)
                            if new_sl_id:
                                old_sl_order_id = sl_order_id
                                sl_order_id, sl_price = new_sl_id, new_sl_price
                                if old_sl_order_id:
                                    ex.cancel_order(symbol, old_sl_order_id)
                                state.update({"sl": sl_price})
                                _save_cycle_state(state, tier_name)
                                log.info("[%s] Da SIET trailing-stop bam duong Supertrend ve %.6f (Corys).",
                                          symbol, sl_price)
                            else:
                                log.error("[%s] Khong siet duoc trailing-stop Supertrend - GIU SL cu (%.6f), "
                                          "thu lai vong sau.", symbol, sl_price)
            except Exception as e:
                log.warning("[%s] Loi kiem tra trailing-stop Supertrend (Corys): %s", symbol, e)

        # 27/08/2026 (M_Top5GainerM5 - xem block config TOP5GAIN_* dau file):
        # trailing giong het co che "corys_supertrend" o tren nhung dung
        # RIENG hang so TOP5GAIN_* (interval M5 co dinh, sensitivity rieng)
        # de KHONG xung dot voi tiercorys dang co the chay khung khac
        # (CORYS_INTERVAL co the la M1).
        if trailing and trail_style == "top5gain_m5" and time.time() >= next_trail_check:
            next_trail_check = time.time() + TOP5GAIN_TRAIL_CHECK_SEC
            try:
                m5_raw = ex.get_klines(symbol, "5", limit=100)
                m5_closed = m5_raw[:-1]
                if len(m5_closed) >= 40:
                    cur_price = m5_closed[-1]["close"]
                    profit_r = (d_sign * (cur_price - entry_price) / risk_per_unit
                                if risk_per_unit > 0 else 0.0)
                    if profit_r < TOP5GAIN_TRAIL_TRIGGER_R:
                        log.info("[%s] Loi nhuan hien tai %.2fR < nguong kich hoat trailing %.1fR "
                                  "(Top5Gain) - GIU NGUYEN SL ban dau, chua siet.",
                                  symbol, profit_r, TOP5GAIN_TRAIL_TRIGGER_R)
                    else:
                        st_series = _compute_supertrend_series(m5_closed, TOP5GAIN_M5_SENSITIVITY)
                        st_val = st_series[-1]
                        new_trail_sl = max(sl_price, st_val) if d_sign > 0 else min(sl_price, st_val)
                        if new_trail_sl != sl_price:
                            new_sl_id, new_sl_price = _ensure_sl(remaining_qty, new_trail_sl)
                            if new_sl_id:
                                old_sl_order_id = sl_order_id
                                sl_order_id, sl_price = new_sl_id, new_sl_price
                                if old_sl_order_id:
                                    ex.cancel_order(symbol, old_sl_order_id)
                                state.update({"sl": sl_price})
                                _save_cycle_state(state, tier_name)
                                log.info("[%s] Da SIET trailing-stop bam duong Supertrend ve %.6f (Top5Gain).",
                                          symbol, sl_price)
                            else:
                                log.error("[%s] Khong siet duoc trailing-stop Supertrend - GIU SL cu (%.6f), "
                                          "thu lai vong sau.", symbol, sl_price)
            except Exception as e:
                log.warning("[%s] Loi kiem tra trailing-stop Supertrend (Top5Gain): %s", symbol, e)

        # 28/08/2026 (M_OrderBlockReaction - xem block config OB_* dau file):
        # trailing giong het co che "top5gain_m5" o tren, dung RIENG hang so
        # OB_* (M5 co dinh) - "TP trailing nhu back test dau tien theo M5"
        # dung theo yeu cau nguoi dung, KHONG phai TP:SL 1:1 co dinh cua chi
        # bao Pine rieng (OrderBlock_Reaction_Long.pine) sinh ra sau nay.
        # 28/08/2026 (THEM co che KHOA LOI THEO BAC THANG - xem OB_STEP*_*
        # dau file: "set bot live theo cơ chế tp sau: 1R thì cài sl 0.25r.
        # 2r thì cài 1r. 3 r thì cài 2r và 4r mới bắt đầu trailing"): truoc
        # khi Supertrend M5 trailing kich hoat (OB_TRAIL_TRIGGER_R), SL duoc
        # SIET dan theo tung bac loi nhuan dat duoc (CHI SIET, khong bao gio
        # noi long) - uu tien bac CAO NHAT da dat duoc trong 1 lan kiem tra.
        if trailing and trail_style == "orderblock_m5" and time.time() >= next_trail_check:
            next_trail_check = time.time() + OB_TRAIL_CHECK_SEC
            try:
                m5_raw = ex.get_klines(symbol, "5", limit=100)
                m5_closed = m5_raw[:-1]
                if len(m5_closed) >= 40:
                    cur_price = m5_closed[-1]["close"]
                    profit_r = (d_sign * (cur_price - entry_price) / risk_per_unit
                                if risk_per_unit > 0 else 0.0)
                    new_trail_sl = sl_price
                    step_label = None
                    if profit_r >= OB_STEP3_TRIGGER_R:
                        step_sl = entry_price + d_sign * OB_STEP3_LOCK_R * risk_per_unit
                        step_label = f"buoc3 (>={OB_STEP3_TRIGGER_R:.2f}R -> khoa {OB_STEP3_LOCK_R:.2f}R)"
                    elif profit_r >= OB_STEP2_TRIGGER_R:
                        step_sl = entry_price + d_sign * OB_STEP2_LOCK_R * risk_per_unit
                        step_label = f"buoc2 (>={OB_STEP2_TRIGGER_R:.2f}R -> khoa {OB_STEP2_LOCK_R:.2f}R)"
                    elif profit_r >= OB_STEP1_TRIGGER_R:
                        step_sl = entry_price + d_sign * OB_STEP1_LOCK_R * risk_per_unit
                        step_label = f"buoc1 (>={OB_STEP1_TRIGGER_R:.2f}R -> khoa {OB_STEP1_LOCK_R:.2f}R)"
                    else:
                        step_sl = None
                    if step_sl is not None:
                        new_trail_sl = max(new_trail_sl, step_sl) if d_sign > 0 else min(new_trail_sl, step_sl)

                    if profit_r < OB_TRAIL_TRIGGER_R:
                        if new_trail_sl == sl_price:
                            log.info("[%s] Loi nhuan hien tai %.2fR < nguong kich hoat trailing %.1fR "
                                      "(OrderBlock) - GIU NGUYEN SL, chua dat bac khoa loi nao.",
                                      symbol, profit_r, OB_TRAIL_TRIGGER_R)
                    else:
                        st_series = _compute_supertrend_series(m5_closed, OB_M5_SENSITIVITY)
                        st_val = st_series[-1]
                        new_trail_sl = max(new_trail_sl, st_val) if d_sign > 0 else min(new_trail_sl, st_val)

                    if new_trail_sl != sl_price:
                        new_sl_id, new_sl_price = _ensure_sl(remaining_qty, new_trail_sl)
                        if new_sl_id:
                            old_sl_order_id = sl_order_id
                            sl_order_id, sl_price = new_sl_id, new_sl_price
                            if old_sl_order_id:
                                ex.cancel_order(symbol, old_sl_order_id)
                            state.update({"sl": sl_price})
                            _save_cycle_state(state, tier_name)
                            # 07/09/2026: SL da khoa loi DUONG -> nang don bay len max
                            # de nha margin cho lenh sau (xem OB_RELEASE_MARGIN_ON_LOCKED_PROFIT).
                            if OB_RELEASE_MARGIN_ON_LOCKED_PROFIT and not locked_lev_maxed:
                                locked_r_now = (d_sign * (sl_price - entry_price) / risk_per_unit
                                                if risk_per_unit > 0 else 0.0)
                                if locked_r_now > 0:
                                    try:
                                        mx = ex.get_instrument_info(symbol).get("max_leverage") or 0.0
                                        cap = OB_RELEASE_MARGIN_MAX_LEVERAGE
                                        target = mx if cap <= 0 else (min(mx, cap) if mx else cap)
                                        if target and target > 0:
                                            ex.session.set_leverage(category="linear", symbol=symbol,
                                                                    buyLeverage=str(target), sellLeverage=str(target))
                                            locked_lev_maxed = True
                                            log.info("[%s] SL da khoa +%.2fR -> nang don bay len %.0fx, "
                                                      "nha bot margin cho lenh sau.", symbol, locked_r_now, target)
                                    except Exception as e:
                                        log.warning("[%s] Khong nang duoc don bay sau khi khoa loi: %s", symbol, e)
                            if profit_r >= OB_TRAIL_TRIGGER_R:
                                log.info("[%s] Da SIET trailing-stop bam duong Supertrend ve %.6f (OrderBlock).",
                                          symbol, sl_price)
                            else:
                                log.info("[%s] Da SIET SL len %.6f theo %s (OrderBlock, loi nhuan hien tai %.2fR).",
                                          symbol, sl_price, step_label, profit_r)
                        else:
                            log.error("[%s] Khong siet duoc SL - GIU SL cu (%.6f), thu lai vong sau.",
                                      symbol, sl_price)
            except Exception as e:
                log.warning("[%s] Loi kiem tra trailing-stop/khoa loi theo bac (OrderBlock): %s", symbol, e)
            continue


def resume_cycle_after_restart(ex: Exchange, tier_name: str,
                                m14_open_positions: Optional[Dict[str, str]] = None,
                                misc_lock: Optional[threading.Lock] = None) -> Optional[Dict]:
    """Goi 1 lan luc bot khoi dong CHO TUNG TANG (TRUOC khi tang do bat dau
    vong lap quet): neu tim thay file trang thai cycle DANG DO cua tang nay
    va vi the that tren san KHOP voi trang thai do, TIEP TUC theo doi cycle
    do (khong dong vi the nham) - de bot 24/7 khong mat/huy oan lenh dang mo
    khi bi crash/kill giua chung. Neu khong khop (vi the da bi dong/thanh ly
    trong luc bot tat, hoac file hong/khong co), xoa state cu va tra ve None
    de cleanup_orphaned_positions() xu ly nhu binh thuong (vi the mo coi
    that su)."""
    state = _load_cycle_state(tier_name)
    if state is None:
        return None

    # 20/08/2026 (M14 retest-entry - xem giai thich day du tai run_cycle_m14_
    # retest()/_wait_m14_retest_and_monitor()): truong hop DAC BIET - CHUA co
    # vi the nao ca, chi co 1 lenh Limit GTC dang cho tren so lenh (co the
    # bot restart giua luc dang cho toi 4h). Xu ly RIENG truoc khi vao nhanh
    # kiem tra vi the that o duoi (nhanh do gia dinh DA co vi the, khong dung
    # cho truong hop nay).
    if state.get("m14_pending"):
        log.warning("[%s][%s] Phat hien lenh cho hoi ve ho tro M14 dang treo tu lan chay truoc - "
                    "tiep tuc cho dung han cu.", tier_name, state["symbol"])
        return _wait_m14_retest_and_monitor(ex, state, m14_open_positions, misc_lock)

    # 20/08/2026 (M14-TOP3 - xem giai thich day du tai block config
    # M14_TOP3_N dau file): tuong tu m14_pending o tren, nhung cho lenh CHU
    # DONG DOI gia (_wait_m14_top3_moving_and_monitor()).
    if state.get("m14_top3_pending"):
        log.warning("[%s][%s] Phat hien lenh M14-TOP3 dang treo tu lan chay truoc - tiep tuc "
                    "cho/doi gia dung han cu.", tier_name, state["symbol"])
        return _wait_m14_top3_moving_and_monitor(ex, state)

    symbol = state["symbol"]
    try:
        real_sizes = ex.get_open_position_sizes(symbol)
    except Exception as e:
        log.warning("[%s] Khong kiem tra duoc vi the %s de resume cycle: %s", tier_name, symbol, e)
        _clear_cycle_state(tier_name)
        return None
    if not real_sizes:
        log.warning("[%s][%s] Tim thay cycle state cu nhung KHONG con vi the that tren san (co the da "
                    "bi dong/thanh ly luc bot tat) - xoa state cu VA don sach lenh SL/TP cu con sot "
                    "(neu co) tren symbol nay.", tier_name, symbol)
        _clear_cycle_state(tier_name)
        try:
            ex.cancel_all_open_orders(symbol)
        except Exception as e:
            log.warning("[%s][%s] Khong don duoc lenh cu con sot: %s", tier_name, symbol, e)
        return None

    idx = position_idx_for(state["direction1"])
    expected_qty = state["remaining_qty"]
    real_qty = real_sizes.get(idx, 0.0)
    qty_matches = abs(real_qty - expected_qty) <= expected_qty * 0.01 + 1e-9

    # 20/08/2026 (M13 split-entry - SUA LOI: Chan B co the da khop TREN SAN
    # trong luc bot dung/dang khoi dong lai, TRUOC KHI kip ghi nhan vao state
    # da luu (bot chi kiem tra Chan B moi M13_TRAIL_CHECK_SEC=300s/lan) - neu
    # khong xu ly, khoi luong that (Chan A+B) se KHONG khop voi state cu
    # (chi co Chan A), bi hieu nham la "vi the la" va XOA OAN state, khien
    # tang do MAT THEO DOI vi the that (van con SL bao ve nhung khong con
    # duoc bot quan ly/siet trailing nua). Kiem tra truong hop nay TRUOC khi
    # ket luan khong khop.
    if not qty_matches:
        leg_b_order_id = state.get("m13_leg_b_order_id")
        leg_b_qty = state.get("m13_leg_b_qty", 0.0)
        leg_b_filled_state = state.get("m13_leg_b_filled", False)
        if leg_b_order_id and not leg_b_filled_state and leg_b_qty > 0:
            combined_expected = expected_qty + leg_b_qty
            if abs(real_qty - combined_expected) <= combined_expected * 0.01 + 1e-9:
                try:
                    leg_b_fill = ex.get_fill_price_and_fee(symbol, leg_b_order_id)
                except Exception as e:
                    leg_b_fill = None
                    log.warning("[%s][%s] Loi kiem tra fill Chan B luc resume: %s", tier_name, symbol, e)
                if leg_b_fill:
                    fill_qty = leg_b_fill.get("qty", leg_b_qty)
                    fill_price = leg_b_fill["price"]
                    old_entry = state["entry"]
                    new_qty_total = expected_qty + fill_qty
                    state["entry"] = (old_entry * expected_qty + fill_price * fill_qty) / new_qty_total
                    state["entry_fee"] = state.get("entry_fee", 0.0) + leg_b_fill["fee"]
                    state["remaining_qty"] = new_qty_total
                    state["qty_total"] = new_qty_total
                    state["m13_leg_b_filled"] = True
                    expected_qty = new_qty_total
                    qty_matches = abs(real_qty - expected_qty) <= expected_qty * 0.01 + 1e-9
                    log.warning("[%s][%s] Phat hien Chan B (M13 split-entry) DA KHOP trong luc bot dung - "
                                "cap nhat lai state (entry binh quan moi=%.6g, tong qty=%.8g) truoc khi resume.",
                                tier_name, symbol, state["entry"], expected_qty)

    if not qty_matches:
        log.warning("[%s][%s] Vi the that tren san (idx=%s size=%s) KHONG khop voi cycle state da luu "
                    "(can %.6f) - xoa state cu, KHONG tu dong dong (theo yeu cau nguoi dung), chi bao "
                    "Telegram de nguoi dung tu kiem tra/dong thu cong.",
                    tier_name, symbol, idx, real_qty, expected_qty)
        # 21/08/2026 (THEM theo yeu cau truc tiep nguoi dung "KHÔNG ĐƯỢC ĐÓNG
        # LỆNH MỒ CÔI, CHỈ THÔNG BÁO ĐỂ TÔI TỰ ĐÓNG" - sau su co PEOPLEUSDT
        # mat -$11.35 do vi the mo coi kieu nay bi lenh SL cua 1 cycle KHAC
        # vo tinh dong luon): CHI gui canh bao, TUYET DOI KHONG tu dong dong
        # vi the (giu dung hanh vi cu - bot van BO QUA, khong quan ly nua) -
        # nguoi dung se tu vao Bybit kiem tra va quyet dinh dong hay giu.
        send_discord(
            f"⚠️ [{symbol}][{tier_name}] LENH MO COI: vi the that tren san = {real_qty:g} nhung khong "
            f"khop voi du lieu bot dang luu (can {expected_qty:g}) - BOT SE KHONG CON QUAN LY/DONG vi the "
            f"nay nua. Vao Bybit KIEM TRA va TU DONG neu can."
        )
        _clear_cycle_state(tier_name)
        return None

    state["tier_name"] = tier_name
    log.warning("[%s][%s] KHOI PHUC cycle dang mo sau khi bot khoi dong lai (dang o muc %s) - DAT LAI "
                "SL/TP va TIEP TUC THEO DOI, khong dong vi the.", tier_name, symbol, state.get("level"))
    # 21/08/2026 (BO theo yeu cau truc tiep nguoi dung "bỏ luôn thông báo
    # phát hiện lệnh gì còn. tôi sẽ tự check khi có thông báo bot tắt"):
    # KHONG con gui Telegram rieng cho tung vi the duoc khoi phuc nua (van
    # con log.warning o tren de xem trong file log neu can) - nguoi dung
    # chi can canh bao khi bot NGUNG HOAT DONG THAT SU (>30s, xem run_
    # forever.ps1), tu kiem tra thu cong tu do.
    is_m14_resume = tier_name.split("_")[0] == "tier14"
    if is_m14_resume and m14_open_positions is not None and misc_lock is not None:
        with misc_lock:
            m14_open_positions[tier_name] = symbol
    try:
        return _monitor_cycle(ex, state)
    finally:
        if is_m14_resume and m14_open_positions is not None and misc_lock is not None:
            with misc_lock:
                m14_open_positions.pop(tier_name, None)


def _wait_fill(ex: Exchange, symbol: str, order_id: str, timeout_sec: float = 30) -> Optional[Dict]:
    """03/09/2026 (SUA LOI NGHIEM TRONG phat hien THAT tren LIVE qua BTRUSDT -
    lenh Sell tierobshort_1 KHOP THAT 69/~685 don vi tren so lenh mong tren
    coin thanh khoan mong (pcnt24h=-49%), phan con lai tu huy do IOC - Bybit
    tra ve orderStatus="PartiallyFilledCanceled" (KHONG phai "Filled" cung
    KHONG phai "Cancelled"/"Rejected"). Ham GOC chi kiem tra 2 nhanh do, nen
    roi vao nhanh timeout/vong lap, CUOI CUNG tra ve None - VUT BO hoan toan
    phan da khop THAT, de lai vi the that tren san khong ai theo doi/dat SL
    (phat hien qua doi chieu truc tiep lich su khop lenh that tren san, KHONG
    thay trong log bot). SUA: moi lan gap trang thai KET THUC (khong phai
    "Filled") HOAC het timeout, PHAI kiem tra cumExecQty qua get_fill_price_
    and_fee() truoc khi ket luan that bai - neu co khop mot phan (fill["qty"]
    > 0), tra ve fill do (code goi ham nay o run_cycle() da san co logic dieu
    chinh qty theo dung khoi luong THUC TE khi khop mot phan, xem
    actual_filled_qty)."""
    def _partial_fill_or_none():
        fill = ex.get_fill_price_and_fee(symbol, order_id)
        if fill and fill.get("qty", 0) > 0:
            return fill
        return None

    start = time.time()
    while time.time() - start < timeout_sec:
        status = ex.get_order_status(symbol, order_id)
        if status == "Filled":
            # Du lieu executions co the mat vai giay de duoc index sau khi
            # orderStatus da chuyen thanh Filled (do tren Demo Trading) - thu
            # lai vai lan truoc khi ket luan that bai.
            for _ in range(5):
                fill = ex.get_fill_price_and_fee(symbol, order_id)
                if fill:
                    return fill
                time.sleep(1)
            return _partial_fill_or_none()
        if status in ("Cancelled", "Rejected", "PartiallyFilledCanceled"):
            return _partial_fill_or_none()
        time.sleep(1)
    return _partial_fill_or_none()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ================= CIRCUIT BREAKER NGAY =================

class DailyRiskGuard:
    """Circuit breaker lo rong ngay + gioi han so lenh thua lien tiep trong
    ngay: dung ngay trong ngay sau MAX_CONSECUTIVE_LOSSES lenh thua LIEN
    TIEP - AP DUNG CHUNG cho ca 7 tang. KHONG GIOI HAN so lenh/ngay (da bo
    MAX_TRADES_PER_DAY theo yeu cau nguoi dung - bot do lien tuc). THREAD-
    SAFE (self._lock) - 7 tang chay trong 7 thread doc lap co the goi
    record()/trading_allowed() cung luc."""
    def __init__(self, ex: Exchange):
        self.ex = ex
        self._lock = threading.Lock()
        self.day = None
        self.start_balance = 0.0
        self.realized_pnl_today = 0.0
        self.trades_today = 0
        self.consecutive_losses = 0
        self._balance_check_ts = 0.0
        self._balance_stop_triggered = False
        self._roll_day_if_needed()

    def _roll_day_if_needed(self):
        """LUU Y: goi ham nay PHAI dang giu self._lock (khong tu khoa ben
        trong) - tranh deadlock vi cac ham cong khai (record/trading_allowed)
        da khoa truoc khi goi ham nay."""
        today = datetime.now(timezone.utc).date()
        if today != self.day:
            self.day = today
            self.start_balance = self.ex.get_wallet_balance_usdt()
            self.realized_pnl_today = 0.0
            self.trades_today = 0
            self.consecutive_losses = 0
            # 31/08/2026 (SUA LOI phat hien khi dieu tra "live khong co lenh tu
            # toi qua" - xem hoi thoai): comment/thiet ke goc tai trading_
            # allowed() ghi ro "GIU NGUYEN trang thai dung cho toi khi sang
            # ngay moi (_roll_day_if_needed reset)" nhung ham nay truoc day
            # KHONG HE reset _balance_stop_triggered - khien bot bi chan mo
            # lenh MOI VINH VIEN sau 1 lan cham nguong M14_TOP3_BALANCE_STOP_
            # USD, du sang ngay moi/von da hoi phuc, cho toi khi restart thu
            # cong. THEM dong reset con thieu de dung y thiet ke ban dau.
            if self._balance_stop_triggered:
                log.info("Da sang ngay moi - RESET co dung bot theo nguong so du (M14_TOP3_BALANCE_STOP_USD), "
                          "cho phep mo lenh MOI tro lai neu von hien tai > nguong.")
            self._balance_stop_triggered = False
            log.info("== Ngay moi (UTC) %s, so du dau ngay: %.2f USDT ==", today, self.start_balance)

    def record(self, pnl: float, symbol: Optional[str] = None, is_fomo: bool = False):
        with self._lock:
            self._roll_day_if_needed()
            self.realized_pnl_today += pnl
            self.trades_today += 1
            if pnl < 0:
                self.consecutive_losses += 1
            else:
                self.consecutive_losses = 0

    def trading_allowed(self) -> bool:
        with self._lock:
            self._roll_day_if_needed()
            if self.consecutive_losses >= MAX_CONSECUTIVE_LOSSES:
                log.warning("Da thua %d lenh LIEN TIEP (gioi han MAX_CONSECUTIVE_LOSSES) - dung mo vong moi den het ngay.",
                            self.consecutive_losses)
                return False
            if self.start_balance <= 0:
                return True
            loss_pct = -self.realized_pnl_today / self.start_balance
            if loss_pct > DAILY_LOSS_LIMIT_PCT:
                log.warning("CIRCUIT BREAKER: lo rong ngay %.2f%% > gioi han %.0f%% - dung mo vong moi.",
                            loss_pct * 100, DAILY_LOSS_LIMIT_PCT * 100)
                return False
            # 23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "nếu vốn
            # 410$ thì dừng" - xem giai thich day du tai block config M14_
            # TOP3_BALANCE_STOP_USD dau file): DUNG HAN mo lenh MOI (KHONG
            # dong lenh dang mo - van tu bao ve qua SL/TP that) khi so du kha
            # dung <= nguong. Cache 30s, tranh goi API qua nhieu tu nhieu
            # luong. Mot khi da trigger, GIU NGUYEN trang thai dung cho toi
            # khi sang ngay moi (_roll_day_if_needed reset) - tranh tinh
            # trang bat/tat lien tuc quanh nguong do bien dong so du nho.
            if not M14_TOP3_ENABLE_DYNAMIC_RISK_STOP:
                return True
            now = time.time()
            if self._balance_stop_triggered:
                return False
            if now - self._balance_check_ts >= 30.0:
                self._balance_check_ts = now
                try:
                    balance = self.ex.get_available_balance_usdt()
                    if balance is not None and balance <= M14_TOP3_BALANCE_STOP_USD:
                        self._balance_stop_triggered = True
                        log.warning("DUNG BOT: so du kha dung %.2f USDT <= nguong an toan %.2f USDT "
                                    "(M14_TOP3_BALANCE_STOP_USD) - KHONG mo lenh moi nua. Lenh dang mo "
                                    "van duoc tiep tuc theo doi/dong tu nhien qua SL/TP that.",
                                    balance, M14_TOP3_BALANCE_STOP_USD)
                        return False
                except Exception as e:
                    log.warning("Khong kiem tra duoc so du cho nguong dung bot: %s", e)
            return True


# ================= LICH SU VAO LENH (bo loc theo thoi diem / bien dong) =================

class TradeHistory:
    """Ghi lai ket qua tung vong lenh (thang/thua theo pnl rong) gan voi 'thoi
    diem vao lenh' (khoi gio UTC) va 'muc bien dong 24h' cua coin luc chon -
    CHI de thong ke/theo doi, KHONG con dung de loc/tranh vao lenh (da bo
    theo yeu cau nguoi dung). Du lieu luu ra file JSON, ton tai qua cac lan
    restart bot."""

    VOL_THRESHOLDS = [30, 50, 70]  # % nguong chia nhom |pcnt_move * 100| (thang do bien dong 24h)

    def __init__(self, path: str):
        self.path = path
        self.buckets: Dict[str, Dict[str, int]] = {}
        self._lock = threading.Lock()  # 7 tang co the goi record() cung luc
        self._load()

    def _load(self):
        if os.path.isfile(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self.buckets = json.load(f)
            except Exception as e:
                log.warning("Khong doc duoc %s: %s - bat dau lich su moi.", self.path, e)
                self.buckets = {}

    def _save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.buckets, f, indent=2, ensure_ascii=False)
        except Exception as e:
            log.warning("Khong ghi duoc %s: %s", self.path, e)

    @staticmethod
    def _hour_bucket(hour_utc: int) -> str:
        block = (hour_utc // 4) * 4
        return f"hour_{block:02d}-{block+3:02d}h_UTC"

    @classmethod
    def _vol_bucket(cls, pcnt_move: float) -> str:
        pct = abs(pcnt_move) * 100
        th = cls.VOL_THRESHOLDS
        if pct < th[0]:
            return f"vol_<{th[0]}%"
        for i in range(len(th) - 1):
            if pct < th[i + 1]:
                return f"vol_{th[i]}-{th[i+1]}%"
        return f"vol_>={th[-1]}%"

    def _bump(self, key: str, win: bool):
        b = self.buckets.setdefault(key, {"wins": 0, "losses": 0})
        b["wins" if win else "losses"] += 1

    def record(self, pcnt_move: float, hour_utc: int, pnl: float):
        with self._lock:
            win = pnl > 0
            self._bump(self._hour_bucket(hour_utc), win)
            self._bump(self._vol_bucket(pcnt_move), win)
            self._save()



# ================= MAIN LOOP =================

def _handle_cycle_result(result: Dict, guard: "DailyRiskGuard", history: "TradeHistory",
                          cooldown_until: Dict[str, float], telegram_batch: List[str],
                          misc_lock: threading.Lock):
    """Xu ly chung sau khi 1 cycle dong (moi hoac khoi phuc sau restart): ghi
    nhan PnL vao DailyRiskGuard/TradeHistory, dat cooldown, gom Telegram.
    guard/history tu khoa noi bo (an toan da luong); cooldown_until/
    telegram_batch la dict/list thuong nen dung misc_lock CHUNG (7 tang co
    the goi ham nay cung luc)."""
    symbol = result.get("symbol")
    pnl = result.get("pnl", 0.0)
    is_fomo = result.get("is_fomo", False)
    is_m1_pattern = result.get("is_m1_pattern", False)
    tier_name = result.get("tier_name", "?")
    guard.record(pnl, symbol=symbol, is_fomo=is_fomo)
    log.info("[%s] Vong ket thuc: %s", tier_name, result)
    with misc_lock:
        if symbol:
            cooldown_until[symbol] = time.time() + COOLDOWN_MIN * 60
        if result.get("result") != "ENTRY_FAILED":
            pcnt = result.get("pcnt")
            if pcnt is not None:
                history.record(pcnt, datetime.now(timezone.utc).hour, pnl)
            tag = f" [{tier_name}]" + (" [FOMO]" if is_fomo else (" [M1-PATTERN]" if is_m1_pattern else ""))
            pnl_icon = "✅" if pnl > 0 else ("❌" if pnl < 0 else "➖")
            # 17/08/2026 (theo yeu cau nguoi dung "THÔNG BÁO TELEGRAM MỖI LỆNH"):
            # gui NGAY tung lenh dong thay vi gom theo lo TELEGRAM_BATCH_SIZE
            # nhu truoc - telegram_batch giu lai CHI de _log_trade_event() dung
            # chung khoa (khong con dung de gom tin nhan nua).
            # 21/08/2026 (BO "Toi tang X" theo yeu cau truc tiep nguoi dung
            # "bỏ thông báo tầng vì giờ chỉ còn 1 tầng" - tat ca chien luoc
            # dang hoat dong deu dung close_frac=1.0 (chot 100% ngay tai 1
            # muc TP duy nhat, khong con DCA/nhieu tang nhu he thong cu), nen
            # max_tier LUON = 1, hien thi ra chi la nhieu, khong con thong tin).
            send_discord(
                f"{pnl_icon} [{symbol}]{tag} {result.get('result')} | PnL={pnl:.4f}"
            )
            _log_trade_event(tier_name, symbol, pnl, result.get("result"))


# 25/08/2026 (M_CorysSupertrend - THEM theo yeu cau truc tiep nguoi dung
# "hãy code phương pháp này vào demo và cho nó chạy 20 slot", sau "lưu ý
# chỉ long k short" - xem giai thich day du + CANH BAO DO TIN CAY tai
# evaluate_corys_supertrend()). CHI Long, KHONG Short. Rui ro $0.5/lenh
# (khop M14_TOP3_TARGET_RISK_USD dang dung tren DEMO/LIVE hien tai).
# Sensitivity=2.8 la factor mac dinh cua chinh chi bao Pine goc "Corys Buy
# and Sell". CORYS_SLOTS=20 theo dung yeu cau "chạy 20 slot" - da kiem
# chung qua mo phong slot-cap 15 truoc do (tin hieu ra kha day, ~1300+
# tin hieu/7 ngay/105 coin khong loc, nen can nhieu slot moi tan dung
# duoc phan lon co hoi thay vi bo lo do het cho).
CORYS_SLOTS = int(os.environ.get("CORYS_SLOTS", "20"))
CORYS_TARGET_RISK_USD = float(os.environ.get("CORYS_TARGET_RISK_USD", "0.5"))
CORYS_SENSITIVITY = float(os.environ.get("CORYS_SENSITIVITY", "2.8"))
# Nen M5 = 300s/nen - kiem tra lai Supertrend moi 60s la du thuong xuyen de
# bat kip thay doi ma khong goi API qua day (20 slot x 1 lan/60s).
CORYS_TRAIL_CHECK_SEC = float(os.environ.get("CORYS_TRAIL_CHECK_SEC", "60"))
# 25/08/2026 (THEM theo yeu cau truc tiep nguoi dung "hiện tại trailing
# quá sớm nên để giá chạy 1.5r mới bắt đầu trailing" - LUU Y: khac voi
# logic da backtest (trail_exit_st() trong bt_corys_supertrend.py trail
# NGAY tu bar dau tien, khong co nguong kich hoat) - day la DIEU CHINH
# THEO YEU CAU truc tiep, CHUA qua backtest lai voi nguong nay. Truoc khi
# dat >= CORYS_TRAIL_TRIGGER_R loi nhuan (theo gia dong cua M5 gan nhat
# luc kiem tra), SL GIU NGUYEN tai muc ban dau (KHONG siet theo Supertrend).
CORYS_TRAIL_TRIGGER_R = float(os.environ.get("CORYS_TRAIL_TRIGGER_R", "1.5"))
# 25/08/2026 (THEM theo yeu cau truc tiep nguoi dung "Chỉ giới hạn giao
# dịch 15 coin đó" - sau backtest xep hang TOP 15 coin von hoa lon +
# XAUTUSDT tren M3/M5, xem lich su backtest). Rong (mac dinh) = KHONG loc
# gi (quet toan bo candidates nhu truoc). Neu co gia tri, CHI vao lenh
# tren cac symbol trong danh sach nay.
CORYS_SYMBOL_WHITELIST = set(
    s.strip().upper() for s in os.environ.get("CORYS_SYMBOL_WHITELIST", "").split(",") if s.strip()
)
# 26/08/2026 (THEM theo yeu cau truc tiep nguoi dung "mở rộng bộ lọc cho
# demo bao gồm 20 coin top vốn hóa và 20 coin top thanh khoản (sẽ không
# cố định)" - phan "top von hoa" van dung CORYS_SYMBOL_WHITELIST tinh (Bybit
# khong co san du lieu von hoa, phai dung danh sach tham chieu cap nhat thu
# cong); phan "top thanh khoan" MOI - tinh DONG THAT SU tu turnover24h that
# cua Bybit moi lan lam moi cache (KHONG co dinh, tu dong xoay theo thanh
# khoan thuc te). CORYS_LIQUIDITY_TOP_N=0 nghia la TAT tinh nang nay (chi
# dung whitelist tinh nhu cu).
CORYS_LIQUIDITY_TOP_N = int(os.environ.get("CORYS_LIQUIDITY_TOP_N", "0"))
CORYS_LIQUIDITY_CACHE_TTL_SEC = float(os.environ.get("CORYS_LIQUIDITY_CACHE_TTL_SEC", "300"))
# 26/08/2026 (THEM SHORT theo yeu cau truc tiep nguoi dung "HÃY THÊM CHIẾN
# LƯỢC NÀY VÀO CHO BOT DEMO" - sau backtest so sanh nhieu kieu thoat cho
# Short tren TOP50 von hoa/M1: trailing avgR+0.142/totalR+64.47, TP co dinh
# 1.3R/1.5R deu KEM hon trailing, nhung 2R/3R LAI VUOT trailing (2R:
# avgR+0.156/totalR+70.66; 3R: avgR+0.234/totalR+105.99 - MANH NHAT). Long
# NGUOC LAI: TP co dinh 2R/3R cho ket qua AM nang (-$87 den -$110), trailing
# van la lua chon dung cho Long - xem lich su backtest. Vi vay: Long GIU
# NGUYEN trailing (corys_supertrend), Short MOI dung TP CO DINH rieng
# (khong trailing) - 2 co che thoat khac nhau cho 2 huong, dung ket qua da
# kiem chung rieng cho tung huong.
CORYS_SHORT_ENABLED = os.environ.get("CORYS_SHORT_ENABLED", "true").lower() == "true"
CORYS_SHORT_FIXED_RR = float(os.environ.get("CORYS_SHORT_FIXED_RR", "3.0"))
# 26/08/2026 (THEM Short dung TRAILING thay vi TP co dinh - xem block
# config CORYS_SHORT_USE_TRAILING. Backtest 20 coin/3 thang (ca uptrend va
# downtrend that 2022) cho thay Short-trailing on dinh hon qua CA HAI che
# do (uptrend avgR phan tich gop chung +0.282, downtrend +0.511) so voi
# TP co dinh 3R (manh hon RIENG trong uptrend ngan han nhung yeu hon trong
# mau 3-coin/3-thang). Mac dinh TRUE = dung trailing cho Short.
CORYS_SHORT_USE_TRAILING = os.environ.get("CORYS_SHORT_USE_TRAILING", "true").lower() == "true"
# 26/08/2026 (THEM theo yeu cau truc tiep nguoi dung "DỪNG KHI VỐN CÒN
# 390$" - luc mo lai LIVE that. 0 = tat (khong gioi han). Neu > 0, KHONG
# mo lenh MOI khi so du vi (wallet) <= muc nay - lenh dang mo van duoc
# theo doi/dong tu nhien qua SL/TP, KHONG bi dong ep.
CORYS_MIN_BALANCE_USD = float(os.environ.get("CORYS_MIN_BALANCE_USD", "0"))
CORYS_BALANCE_CHECK_CACHE_TTL_SEC = float(os.environ.get("CORYS_BALANCE_CHECK_CACHE_TTL_SEC", "30"))

# =====================================================================
# M_Top5GainerM5 (tiertop5gain, THEM 27/08/2026 theo yeu cau truc tiep
# nguoi dung "TEST 5 COIN TOP TĂNG TRƯỞNG CỦA TỪNG NGÀY... CHỈ LONG THEO
# XU HƯỚNG H1 HOẶC H4... NẾU DÙNG DẢI POWERTREND M15... CHẠY 100 THAM SỐ...
# TEST LẠI KẾT QUẢ 6 THÁNG QUA CÓ THÊM LỌC BTC 15M NẾU TÍCH CỰC HÃY CODE").
# Qua trinh backtest (xem lich su): xuat phat tu quet 100 to hop tham so
# tren du lieu top-5-gainer-24h/ngay (30 ngay) tim ra to hop thang (M5
# sensitivity=2.8, loc M15 CUA CHINH COIN sensitivity=1.5, trailing trigger
# =1.5R) -> KIEM CHUNG NGOAI MAU tren 6 THANG (180 ngay, 97 coin, n=376):
# WR=39.1%, avgR+0.599, totalR+225.11, PnL$+406.75 (risk$3), VUOT qua bai
# test "loai coin dong gop nhieu nhat" (van +$246 sau khi bo AGIUSDT) ->
# THEM loc BTC-M15 (BTC cung phai dang Supertrend TANG), test lai 6 thang
# VOI risk=$5: n=235, WR=37.4%, avgR+0.576, totalR+135.36, PnL$+461.53 (van
# +$310 sau khi bo coin tot nhat) - KET QUA TICH CUC, TRIEN KHAI.
# Chien luoc: universe la TOP N coin tang gia manh nhat 24h (dung LUON
# ex.get_top_movers() da co san, lam moi dinh ky - CHINH XAC HON ban backtest
# vi cap nhat LIEN TUC thay vi chi 1 lan/ngay). Entry M5: gia dong cua CAT
# LEN duong Supertrend (factor=TOP5GAIN_M5_SENSITIVITY). Loc THEM 2 dieu
# kien (CA HAI phai dat): (1) Supertrend M15 CUA CHINH COIN dang huong TANG
# (factor=TOP5GAIN_HTF_SENSITIVITY, y het bo loc coin da kiem chung), (2)
# Supertrend M15 CUA BTC cung dang huong TANG (cung factor). CHI Long (dung
# yeu cau "chỉ Long"). Thoat: TRAILING BAM Supertrend M5 (trail_style=
# "top5gain_m5"), kich hoat tu TOP5GAIN_TRAIL_TRIGGER_R = 1.5R (kieu thoat
# da CHUNG MINH manh hon TP co dinh RAT nhieu qua backtest so sanh truc
# tiep - trailing $106.72 vs TP co dinh 6R chi $58.11 tren cung bo tin
# hieu). SL ban dau = gia tri Supertrend M5 tai nen tin hieu.
TOP5GAIN_SLOTS = int(os.environ.get("TOP5GAIN_SLOTS", "5"))
TOP5GAIN_TOP_N = int(os.environ.get("TOP5GAIN_TOP_N", "5"))
TOP5GAIN_M5_SENSITIVITY = float(os.environ.get("TOP5GAIN_M5_SENSITIVITY", "2.8"))
TOP5GAIN_HTF_SENSITIVITY = float(os.environ.get("TOP5GAIN_HTF_SENSITIVITY", "1.5"))
# 01/09/2026 (THEM theo yeu cau truc tiep nguoi dung "top 5 coin tăng trưởng
# bỏ lọc btc"): cho phep tat dieu kien BTC-M15 Bullish trong _evaluate_top5
# gain_candidate() - LUU Y: tiertop5gain hien dang trong DISABLED_STRATEGIES
# (khong mo lenh moi tren LIVE), nen thay doi nay CHUA co tac dong tuc thi.
# Mac dinh TRUE (giu nguyen hanh vi cu - CO loc BTC) tru khi tat qua .env.
TOP5GAIN_REQUIRE_BTC_BULLISH = os.environ.get("TOP5GAIN_REQUIRE_BTC_BULLISH", "true").lower() == "true"
TOP5GAIN_TRAIL_TRIGGER_R = float(os.environ.get("TOP5GAIN_TRAIL_TRIGGER_R", "1.5"))
TOP5GAIN_TRAIL_CHECK_SEC = float(os.environ.get("TOP5GAIN_TRAIL_CHECK_SEC", "60"))
TOP5GAIN_TARGET_RISK_USD = float(os.environ.get("TOP5GAIN_TARGET_RISK_USD", "5.0"))
# Lam moi danh sach top-gainer + tinh lai tin hieu moi 15 phut (900s) - can
# bang giua "tuoi moi" va tai API (dung 1 luong DUY NHAT dung chung cho ca
# TOP5GAIN_SLOTS luong, giong het kien truc _m14_scan_cache_worker()).
TOP5GAIN_CACHE_REFRESH_SEC = float(os.environ.get("TOP5GAIN_CACHE_REFRESH_SEC", "900"))

# =====================================================================
# M_OrderBlockReaction (tierorderblock, THEM 28/08/2026 theo yeu cau truc
# tiep nguoi dung: dan chi bao "FVG Order Blocks [BigBeluga]" + mo ta 2
# kieu phan ung "CHỈ LONG KHI GIÁ VỀ VÙNG ORDERBLOCK VÀ CÓ PHẢN ỨNG..." ->
# backtest 30 ngay (n=446, PnL$+892.71) -> kiem chung NGOAI MAU 6 thang
# (n=2942, WR=36.2%, avgR+0.515, totalR+1515.93, PnL$+3858.14 tren
# top-10-gainer/ngay, van +$3327 sau khi bo coin tot nhat REDUSDT - KET QUA
# MANH NHAT TOAN PHIEN, vuot xa Top5GainerM5) -> "HÃY CODE CHO BOT DEMO
# CHẠY MỖI PHƯƠNG PHÁP NÀY VỚI BỘ LỌC 30 COIN TOP TĂNG TRƯỞNG TRONG NGÀY.
# 30 SLOT SONG SONG, SL 5$. TP TRAILING NHƯ BACK TEST ĐẦU TIÊN THEO M5".
# Vung Order Block (dung DUNG cong thuc BigBeluga): tu 1 khoang trong gia
# (imbalance) TANG - high[i-2] < low[i] VA high[i-2] < high[i-1] VA
# low[i-2] < low[i] VA filt_up=(low[i]-high[i-2])/low[i]*100 > OB_GAP_
# FILTER_PCT - vung OB = [ob_top-ATR(OB_ATR_PERIOD), ob_top] voi ob_top=
# high[i-2]. Vo hieu (broken) neu 1 nen co HIGH < ob_bottom.
# 2 kieu phan ung vao LONG (dung yeu cau nguoi dung):
#   A) Cham OB roi rut rau LIEN: low<=ob_top VA close>ob_top (dong cua bat
#      lai TREN vung) VA ty le rau duoi >= OB_WICK_RATIO_MIN. SL=ob_bottom.
#   B) Dam xuyen QUA OB nhung dong cua LAI TRONG vung: low<ob_bottom VA
#      ob_bottom<=close<=ob_top. SL = day rau (neu rau dai >= ATR(OB_ATR_
#      WICK_PERIOD)) hoac day rau - 0.5xATR (neu rau ngan).
# Universe: top-OB_TOP_N-gainer 24h (dung ex.get_top_movers() lam moi lien
# tuc, KHONG can xep hang lai thu cong moi ngay - chinh xac hon ban backtest
# vi cap nhat LIEN TUC). Thoat: TRAILING Supertrend M5 (trail_style=
# "orderblock_m5", trigger=OB_TRAIL_TRIGGER_R=1.5R) - dung DUNG ban backtest
# "dau tien theo M5" (KHONG phai ban TP:SL 1:1 co dinh cua chi bao Pine sau
# nay) theo dung yeu cau truc tiep nguoi dung.
OB_SLOTS = int(os.environ.get("OB_SLOTS", "30"))
OB_TOP_N = int(os.environ.get("OB_TOP_N", "30"))
# 29/08/2026 (THEM pool 1h theo yeu cau truc tiep nguoi dung "Hãy cho bot
# demo chạy giống cấu hình live chỉ khác bộ lọc coin là 20 top coin tăng
# trưởng và top 10 coin tăng trưởng trong 1h" - dung DUNG mo hinh HOP NHAT
# 2 bang da dung cho M14_TOP3 (top OB_TOP_N theo %24h + top OB_TOP_N_1H
# theo %1h, khu trung). Mac dinh OB_TOP_N_1H=0 -> TAT (giu nguyen hanh vi
# cu CHI xep theo %24h, dung tren LIVE). Bat len >0 (vd tren DEMO) se hop
# nhat them bang %1h - xem _orderblock_scan_cache_worker().
OB_TOP_N_1H = int(os.environ.get("OB_TOP_N_1H", "0"))
# 29/08/2026 (THEM bo loc "bien dong manh nhat 1h" theo yeu cau truc tiep
# nguoi dung "thêm bộ lọc top5 biến động mạnh nhất 1h nữa" - HOP NHAT them
# top OB_TOP_N_1H_VOLATILE coin co |pcnt_1h| (tri tuyet doi, CA tang LAN
# giam manh) lon nhat vao universe (khu trung voi top_by_24h/top_by_1h da
# co) - xem _orderblock_scan_cache_worker(). Khac OB_TOP_N_1H (chi xet coin
# dang TANG manh trong 1h): bo loc nay xet CA 2 chieu bien dong. Mac dinh 0
# -> TAT (giu nguyen hanh vi cu).
OB_TOP_N_1H_VOLATILE = int(os.environ.get("OB_TOP_N_1H_VOLATILE", "0"))
# 29/08/2026 (THEM che do universe DECLINER theo yeu cau truc tiep nguoi
# dung "Hãy code vào bot demo, lọc 20 coin giảm với phương pháp đó" - sau
# khi kiem chung tren universe CO DINH top-20-SUT-GIAM-MANH-NHAT (chon 1
# lan tai 1h sang UTC 21/08, forward ~194h): n=28, WR=53.6%, avgR=+1.005,
# PnL$+118.09 - KET QUA TICH CUC, giai dap lo ngai "chi test tren coin dang
# tang thi khong cong bang". Khi bat (True), _orderblock_scan_cache_worker()
# chon top OB_TOP_N coin GIAM MANH NHAT 24h (thay vi TANG manh nhat mac
# dinh) - dung DUNG mo hinh sort da dung cho M15_BOTTOM_N (SHORT). Van CHI
# Long (mua khi gia phan ung bat lai tu vung cau, KHONG doi huong sang
# Short) - dong nghia "bat day" tren coin dang giam thay vi "mua tiep da
# tang" tren coin dang tang. Mac dinh TAT (False) - GIU NGUYEN hanh vi cu
# (top-gainer) tren LIVE.
OB_USE_DECLINERS = os.environ.get("OB_USE_DECLINERS", "false").lower() == "true"
OB_GAP_FILTER_PCT = float(os.environ.get("OB_GAP_FILTER_PCT", "0.5"))
OB_ATR_PERIOD = int(os.environ.get("OB_ATR_PERIOD", "200"))
OB_ATR_WICK_PERIOD = int(os.environ.get("OB_ATR_WICK_PERIOD", "14"))
OB_WICK_RATIO_MIN = float(os.environ.get("OB_WICK_RATIO_MIN", "0.3"))
OB_M5_SENSITIVITY = float(os.environ.get("OB_M5_SENSITIVITY", "2.8"))
OB_TRAIL_TRIGGER_R = float(os.environ.get("OB_TRAIL_TRIGGER_R", "1.5"))
OB_TRAIL_CHECK_SEC = float(os.environ.get("OB_TRAIL_CHECK_SEC", "60"))
OB_TARGET_RISK_USD = float(os.environ.get("OB_TARGET_RISK_USD", "5.0"))
# 04/09/2026 (backtest LONG 6 thang: cooldown re-entry cung 1 coin giup PF
# 1.38 -> 1.51 o 6h, 1.64 o 24h - tru viec bot LONG lien tuc 1 coin roi dinh
# SL, vd PONS x10 / MARSCOIN x13 tren demo). 0 = tat. Xem bt_ob_long_6mo.py.
OB_LONG_REENTRY_COOLDOWN_SEC = float(os.environ.get("OB_LONG_REENTRY_COOLDOWN_SEC", "0"))
_ob_long_last_entry: Dict[str, float] = {}   # symbol -> time.time() luc OB-Long mo lenh
OB_CACHE_REFRESH_SEC = float(os.environ.get("OB_CACHE_REFRESH_SEC", "900"))
# 28/08/2026 (THEM loc BTC-H1 theo yeu cau truc tiep nguoi dung "thêm bộ lọc
# btc h1 vào bot demo" - sau khi so sanh 4 to hop Classic-ATR/Corys-Keltner x
# M15/H1 tren BTCUSDT 180 ngay (xem hoi thoai): Corys/Keltner factor=2.8 tren
# H1 la to hop TOT NHAT de xac dinh xu huong BTC (totalR+48.41, PnL$+169.50,
# it whipsaw nhat). Backtest lai chinh xac bo OrderBlockReaction VOI loc nay
# (+ dieu kien rau>40% than nen): PnL 6 thang GIAM NHE (+$3641.51 khong loc
# -> +$3534.02 co loc, n giam 2903->2377) NHUNG chat luong lenh TANG (WR
# 35.7%->37.3%, avgR +0.505->+0.555, it lenh hon ~18% - dung mau hinh loc
# BTC da thay xuyen suot phien: tang chat luong/on dinh, giam nhe tong $).
# Trien khai theo dung yeu cau truc tiep, KHONG phai vi backtest chung minh
# tang loi nhuan tuyet doi. CHI Long Order Block khi BTC H1 dang Bullish
# (close_H1 > Supertrend_H1 dung _compute_supertrend_series(), factor=
# OB_BTC_H1_FACTOR) - dung DUNG cong thuc/khung da kiem chung, tinh 1 LAN
# MOI OB_CACHE_REFRESH_SEC giay trong _orderblock_scan_cache_worker() (dung
# chung cho ca 30 slot, khong ton phi API rieng tung coin).
OB_BTC_H1_FACTOR = float(os.environ.get("OB_BTC_H1_FACTOR", "2.8"))
# 28/08/2026 (THEM loc do rong vung Order Block theo yeu cau truc tiep nguoi
# dung, sau khi phan tich dac diem 2412 lenh 6 thang: bucket zone_size_pct
# >=0.5% cho WR 37-39% (so voi 32-35% cua zone <0.5%) va PnL/lenh gap ~2.7
# lan ($2.40 vs $0.88) - kiem chung lai tren 2 universe CO DINH doc lap
# (chon 1 lan tai 1h sang UTC, KHONG tai xep hang, tranh nhin truoc): ca 2
# lan loc >=0.5% deu loai dung cac lenh THUA, tang WR va PnL. Mac dinh 0.0
# (KHONG loc, giu nguyen hanh vi cu) - CHI ap dung khi dat > 0 qua .env.
OB_ZONE_SIZE_MIN_PCT = float(os.environ.get("OB_ZONE_SIZE_MIN_PCT", "0.0"))
# 01/09/2026 (THEM loc "quet thanh khoan day rong" theo yeu cau truc tiep
# nguoi dung "thống kê lại tất cả lệnh... để tìm đặc điểm riêng của lệnh
# win/loss... nếu kết quả tích cực thì thêm vào bot" - quy trinh: (1) phan
# tich 139 lenh THAT da dong (LIVE+BYBIT3): nhom "nen tin hieu quet xuyen qua
# day thap nhat cua 15 nen M5 TRUOC do roi dong lai tren muc do" co WR 18.8%
# (n=16) vs 38.2% (n=123) neu KHONG quet; (2) backtest xac nhan tren 3208 tin
# hieu/70 coin/45 ngay: nhom "co quet" avgR=-0.069 (am) vs "khong quet"
# avgR=+0.069 (duong), loai bo nhom nay giup totalR TANG tu +138.81 len
# +180.29 - CAI THIEN THAT (khong chi tranh lo ma con tranh dung nhom co ky
# vong am). Xem giai thich chi tiet trong evaluate_orderblock_reaction().
# Mac dinh BAT (true) - co the tat qua .env neu can so sanh lai.
OB_FILTER_LIQUIDITY_SWEEP = os.environ.get("OB_FILTER_LIQUIDITY_SWEEP", "true").lower() == "true"
OB_SWEEP_LOOKBACK = int(os.environ.get("OB_SWEEP_LOOKBACK", "15"))
# 01/09/2026 (THEM loc "rau tren dai hon than nen" - xem giai thich day du
# tai evaluate_orderblock_reaction(). Mac dinh BAT (true).
OB_FILTER_WICK_REJECT = os.environ.get("OB_FILTER_WICK_REJECT", "true").lower() == "true"
# 01/09/2026 (THEM loc "cho cooldown sau da xa" - xem giai thich day du tai
# evaluate_orderblock_reaction(). So nen M5 toi thieu phai troi qua tu luc
# vung OB hinh thanh toi luc vao lenh. Mac dinh 10 (~50 phut) - nguong cho
# totalR cao nhat trong backtest.
OB_MIN_CANDLES_SINCE_FORMATION = int(os.environ.get("OB_MIN_CANDLES_SINCE_FORMATION", "10"))
# 28/08/2026 (THEM co che "slot bonus" theo yeu cau truc tiep nguoi dung
# "nếu có lệnh nào quá 3r mới được phép mở lệnh thứ 6 (được lặp lại để mở
# thêm lệnh)" cho LIVE: slot 1..OB_SLOTS la slot GOC (luon san sang mo lenh
# moi). Slot OB_SLOTS+1..OB_SLOTS+OB_SLOTS_BONUS_MAX la slot BONUS - slot
# bonus thu k (k=1..OB_SLOTS_BONUS_MAX) CHI duoc mo lenh MOI khi dang co >=k
# lenh OB dang mo voi loi nhuan noi (chua chot) >= OB_BONUS_TRIGGER_R (xem
# _count_orderblock_positions_with_profit_r() + _make_scan_fn_orderblock()).
# Xac nhan qua AskUserQuestion nguoi dung: gioi han TRAN 10 slot tong (5 goc
# + toi da 5 bonus) de an toan margin tren tien that - KHONG mo rong vo han
# du co the co nhieu lenh cung dat 3R. Mac dinh OB_SLOTS_BONUS_MAX=0 (KHONG
# co slot bonus, giu nguyen hanh vi cu cho DEMO/cac cau hinh khac khong dat
# bien nay qua .env).
OB_SLOTS_BONUS_MAX = int(os.environ.get("OB_SLOTS_BONUS_MAX", "0"))
OB_BONUS_TRIGGER_R = float(os.environ.get("OB_BONUS_TRIGGER_R", "3.0"))
OB_BONUS_CHECK_REFRESH_SEC = float(os.environ.get("OB_BONUS_CHECK_REFRESH_SEC", "20"))
# 28/08/2026 (THEM co che KHOA LOI THEO BAC THANG theo yeu cau truc tiep
# nguoi dung cho LIVE "set bot live theo cơ chế tp sau: 1R thì cài sl 0.25r.
# 2r thì cài 1r. 3 r thì cài 2r và 4r mới bắt đầu trailing" - CHI SIET SL
# len theo tung bac (KHONG BAO GIO noi long), truoc khi Supertrend M5
# trailing (OB_TRAIL_TRIGGER_R) bat dau kich hoat. Mac dinh nguong CA 3 bac
# = 999999 (thuc te KHONG BAO GIO kich hoat - GIU NGUYEN hanh vi cu neu
# khong dat qua .env, vd tren DEMO). OB_TRAIL_TRIGGER_R van la mac dinh 1.5
# (chua doi) tru khi LIVE .env dat rieng 4.0 theo yeu cau nay.
OB_STEP1_TRIGGER_R = float(os.environ.get("OB_STEP1_TRIGGER_R", "999999"))
OB_STEP1_LOCK_R = float(os.environ.get("OB_STEP1_LOCK_R", "0"))
OB_STEP2_TRIGGER_R = float(os.environ.get("OB_STEP2_TRIGGER_R", "999999"))
OB_STEP2_LOCK_R = float(os.environ.get("OB_STEP2_LOCK_R", "0"))
OB_STEP3_TRIGGER_R = float(os.environ.get("OB_STEP3_TRIGGER_R", "999999"))
OB_STEP3_LOCK_R = float(os.environ.get("OB_STEP3_LOCK_R", "0"))
# 28/08/2026 (THEM loc xu huong M15/H1 CUA CHINH COIN theo yeu cau truc
# tiep nguoi dung "back test lại không vào khi m15 hoặc h1 của coin đó
# đang trong xu hướng giảm" - kiem chung tren 6 thang top-10-gainer/ngay
# (dung cung Pattern A/B + zone>=0.5% + loc BTC-H1 nhu bot dang chay):
# BASELINE n=1044 PnL$+1681.58 tong_lo=-$3286.06 -> THEM loc nay n=853
# PnL$+1889.62 (+12%) tong_lo=-$2736.37 (giam ~17%) - CAI THIEN CA PnL VA
# rui ro cung luc (hiem gap trong cac filter da test phien nay). Dung DUNG
# cong thuc Corys/Keltner (_compute_supertrend_series) factor=
# OB_COIN_TREND_FACTOR cho CA M15 va H1 cua coin - CHI Long khi CA 2 khung
# deu dang Bullish. Mac dinh TAT (False) - GIU NGUYEN hanh vi cu tren DEMO
# tru khi bat rieng qua .env.
OB_REQUIRE_COIN_TREND_NOT_DOWN = os.environ.get("OB_REQUIRE_COIN_TREND_NOT_DOWN", "false").lower() == "true"
OB_COIN_TREND_FACTOR = float(os.environ.get("OB_COIN_TREND_FACTOR", "2.8"))
# 29/08/2026 (THEM dieu kien mau nen M5 theo yeu cau truc tiep nguoi dung
# "Thêm điều kiện cho bot chỉ vào lệnh khi m5 là nến xanh, nếu là nến đỏ
# thì râu phải dài hơn 2/3 thân" - xem logic tai evaluate_orderblock_
# reaction(). LUU Y: day la bien the KHAC voi "nen xanh rut rau HOAC full
# body" da backtest va TU CHOI truoc do (PnL giam ~46%) - dieu kien lan nay
# it khat khe hon voi nen xanh (KHONG doi hoi rau) nhung van cho phep nen
# do neu co rau du dai, CHUA duoc backtest rieng - trien khai theo dung
# yeu cau truc tiep. Mac dinh TAT (False, giu nguyen hanh vi cu tren DEMO).
OB_REQUIRE_GREEN_OR_LONG_WICK = os.environ.get("OB_REQUIRE_GREEN_OR_LONG_WICK", "false").lower() == "true"
OB_RED_WICK_BODY_RATIO = float(os.environ.get("OB_RED_WICK_BODY_RATIO", str(2.0 / 3.0)))
# 29/08/2026 (THEM loc TUONG QUAN VOI BTC theo yeu cau truc tiep nguoi dung
# "Có cách nào để xác định coin đang không chạy theo btc hoặc chạy ngược
# không... Thêm bộ lọc này vào bot để tránh miss lệnh khi btc giảm mà vẫn
# quản lý được rủi ro" - kiem chung 6 thang/103 coin (dung cung toan bo bo
# loc khac dang chay live): BASELINE (chan het khi BTC-H1 giam) n=851
# PnL$+1497.84 -> THEM "cuu" lenh khi BTC giam NEU he so tuong quan Pearson
# (tren % thay doi H1, cua so OB_CORR_LOOKBACK nen) giua coin va BTC <
# OB_CORR_RESCUE_THRESHOLD: n=984 PnL$+2633.13 (+76%), tong lo chi tang 11%
# - CAI THIEN RO RET. Rieng 292 lenh duoc "cuu" tu no da lai +$791.42, WR
# 33.2% (gan tuong duong chat luong lenh binh thuong). Mac dinh TAT (False)
# - GIU NGUYEN hanh vi cu (chan hoan toan khi BTC giam) tren DEMO tru khi
# bat rieng qua .env.
OB_ENABLE_CORR_RESCUE = os.environ.get("OB_ENABLE_CORR_RESCUE", "false").lower() == "true"
OB_CORR_LOOKBACK = int(os.environ.get("OB_CORR_LOOKBACK", "24"))
OB_CORR_RESCUE_THRESHOLD = float(os.environ.get("OB_CORR_RESCUE_THRESHOLD", "0.3"))
# 29/08/2026 (THEM co che quan ly vi the MO COI theo yeu cau truc tiep nguoi
# dung, sau su co HNTUSDT thuc te tren LIVE - lenh mo coi (con sot tu 1 chu
# ky bi mat lien ket, vd do bot bi restart giua chung) truoc day hoan toan
# khong duoc quan ly (theo quyet dinh 19/08 "bỏ luôn cơ chế dọn lệnh mồ côi
# đi"), chi dua vao SL tinh cu - khien loi nhuan lon (~5R) khong duoc khoa
# lai. Luong _orphan_position_manager_worker() moi (xem ham do) quet dinh ky
# TOAN BO vi the THAT tren san, so voi tap symbol dang duoc BAT KY tier nao
# quan ly (doc tu file cycle_state_*.json) - vi the KHONG nam trong tap nay:
# (1) dam bao LUON CO SL (dat khan cap neu chua co), (2) ap dung DUNG cong
# thuc bac thang/trailing OB_STEP1/2/3_*/OB_TRAIL_TRIGGER_R (CHI SIET, khong
# noi long). Risk_per_unit tai tao tu OB_TARGET_RISK_USD/qty (hop ly vi
# tierorderblock hien la CHIEN LUOC DUY NHAT dang mo lenh moi tren LIVE, xem
# DISABLED_STRATEGIES).
OB_ORPHAN_CHECK_REFRESH_SEC = float(os.environ.get("OB_ORPHAN_CHECK_REFRESH_SEC", "60"))
# 29/08/2026 (SUA co che chot loi bac thang theo yeu cau truc tiep nguoi dung
# "khi tới 1r thì dời sl về 0.25r, khi tới 1,6r thì dời sl về 1,2r. từ 2,5 r
# trở đi bắt đầu trailing" - THAY THE hoan toan bo 2 (1.5R->1.0R) va nguong
# trailing (2.0R) cu. Bac 1 (1R->0.25R) GIU NGUYEN. Gia tri THUC AP DUNG doc
# tu .env (xem OB_STEP2_TRIGGER_R/OB_STEP2_LOCK_R/OB_TRAIL_TRIGGER_R dau
# file) - comment nay chi de lai lich su thay doi, KHONG doi default o day
# (van la 999999/0/1.5 backward-compatible, .env moi de LIVE/DEMO ghi de).
# 29/08/2026 (THEM lenh vao LIMIT theo yeu cau truc tiep nguoi dung "thay vì
# vào ngay market để phí cao thì hãy đặt limit để giảm phí... sau 15 phút
# không khớp thì hủy" - CHI ap dung cho tierorderblock, xem run_cycle()).
# 29/08/2026 (SUA LAI theo yeu cau truc tiep nguoi dung "khi giá tiến vào
# vùng order block thì không vào lệnh liền mà chờ phản ứng của nó ở đó
# trước rồi mới limit lệnh vào... không vào khi nến vẫn chưa đóng để tránh
# bị quét thanh khoản" - lan 1: dung GTC "treo" san (co the bi 1 cai rau nen
# CHUA DONG quet trung); lan 2: THAY BANG _wait_candle_close_then_fill() -
# cho khop tren nen M5 MOI BAT KY cham gia tin hieu.
# 30/08/2026 (SUA LOI NGHIEM TRONG lan 3, phat hien thuc te tren LIVE qua
# 4USDT - xem giai thich day du tai is_ob_entry trong run_cycle()): ca 2 ban
# truoc deu co the "cho" toi OB_CACHE_REFRESH_SEC (~15 phut, nhieu nen M5) -
# neu khop o 1 nen SAU, khoi luong (tinh tu gia tin hieu CU) LECH so voi
# risk THAT tai gia khop (co truong hop rui ro thuc te chi con ~$0.5 thay vi
# $3 thiet ke), VA kiem tra thanh khoan quanh gia CU sai lien tuc. DON GIAN
# HOA HOAN TOAN: BO co che cho nhieu nen - kiem tra tin hieu con TUOI hay
# khong (gia hien tai lech <= OB_ENTRY_FRESHNESS_TOLERANCE_PCT so voi gia
# tin hieu), neu tuoi thi vao NGAY Limit-IOC tai gia HIEN TAI (buffer nho
# OB_ENTRY_LIMIT_OFFSET_PCT), khoi luong tinh tu last_price (GIONG cac chien
# luoc khac) - neu da CU (troi qua nguong), BO QUA HOAN TOAN, khong duoi
# theo bat ky muc gia nao.
OB_ENTRY_LIMIT_OFFSET_PCT = float(os.environ.get("OB_ENTRY_LIMIT_OFFSET_PCT", "0.0015"))
OB_ENTRY_FRESHNESS_TOLERANCE_PCT = float(os.environ.get("OB_ENTRY_FRESHNESS_TOLERANCE_PCT", "0.005"))
# 30/08/2026 (THEM don bay DONG theo yeu cau truc tiep nguoi dung "Tôi muốn
# bot sử dụng bẩy cao hơn nhưng bot phải tính được mức thanh lý lệnh luôn
# cách sl bằng nửa khoảng cách từ sl tới entry. Vì tôi sẽ rút bớt vốn" - xem
# _compute_dynamic_leverage()/ensure_hedge_mode_and_dynamic_leverage() cho
# cong thuc day du. Thay vi don bay CO DINH (LEVERAGE, mac dinh 10x), tinh
# RIENG cho tung lenh sao cho gia thanh ly nam CACH SL mot khoang bang
# OB_DYNAMIC_LEVERAGE_BUFFER_R (mac dinh 0.5 = nua khoang cach entry->SL) x
# risk, VE PHIA XA entry hon - cho phep don bay CAO HON khi SL gan (giai
# phong margin, dung cho muc dich "rut bot von" cua nguoi dung) VA don bay
# THAP HON tu dong khi SL rong (giu nguyen buffer an toan). Da kiem chung
# cong thuc thanh ly co ban tren 1 vi the THAT (NIULAIUSDT, sai lech ~0.5%)
# - OB_DYNAMIC_LEVERAGE_SAFETY_FACTOR (mac dinh 0.9) GIAM 10% don bay tinh
# duoc de bu tru sai so, dam bao buffer THUC TE luon >= muc tieu. Mac dinh
# TAT (False) - GIU NGUYEN don bay co dinh LEVERAGE tru khi bat rieng qua
# .env. CHI ap dung cho tierorderblock (xem run_cycle()).
OB_DYNAMIC_LEVERAGE_ENABLE = os.environ.get("OB_DYNAMIC_LEVERAGE_ENABLE", "false").lower() == "true"
OB_DYNAMIC_LEVERAGE_BUFFER_R = float(os.environ.get("OB_DYNAMIC_LEVERAGE_BUFFER_R", "0.5"))
OB_DYNAMIC_LEVERAGE_SAFETY_FACTOR = float(os.environ.get("OB_DYNAMIC_LEVERAGE_SAFETY_FACTOR", "0.9"))
# 07/09/2026 (yeu cau nguoi dung): khi SL da duoc doi ve muc KHOA LOI DUONG
# (SL nam phia co loi so voi entry -> vi the khong the lo nua), NANG don bay
# symbol len max de GIAM ky quy ban dau -> nha margin cho lenh sau. An toan vi
# gia thanh ly luon o phia BEN KIA entry so voi SL -> SL luon kich hoat truoc
# thanh ly. Mac dinh TAT. OB_RELEASE_MARGIN_MAX_LEVERAGE=0 -> dung max cua coin.
OB_RELEASE_MARGIN_ON_LOCKED_PROFIT = os.environ.get("OB_RELEASE_MARGIN_ON_LOCKED_PROFIT", "false").lower() == "true"
OB_RELEASE_MARGIN_MAX_LEVERAGE = float(os.environ.get("OB_RELEASE_MARGIN_MAX_LEVERAGE", "0"))

# 02/09/2026 (M_OrderBlockShort - THEM theo yeu cau truc tiep nguoi dung "chạy
# back test bot hiện tại nhưng đảo ngược short với top những coin giảm mạnh
# nhất trong ngày... rồi hãy viết vào bot, sl mỗi lệnh 3$ tối đa 5 lệnh nếu có
# 1 lệnh lãi hơn 3r thì được mở thêm lệnh thứ 6. max 10 lệnh"): DAO NGUOC HOAN
# TOAN chien luoc OrderBlockReaction (Long) - vung Order Block KHANG CU (thay
# vi CAU), Short khi gia phan ung tai vung do. Da backtest ky (xem lich su
# session): pool CU (chung voi Long, 150 coin theo turnover) cho KET QUA AM o
# MOI to hop tham so (tot nhat -$14/14 ngay) - vi universe khong cong bang cho
# chien luoc short (coin dang giam manh khong nam trong top-turnover-theo-
# gainer). Sau khi tai lai pool RIENG (200 coin, top OB_SHORT_TOP_N GIAM MANH
# NHAT moi ngay, qua API rieng BYBIT3) va sweep lai: 18/20 to hop DUONG, tot
# nhat n=397/45 ngay, WR=55.2%, PnL=+$379 (kiem chung ca 14 ngay LAN 45 ngay,
# khong thang nao am). Cong thuc THANG (khac Long o 3 diem):
#   (1) Universe = top OB_SHORT_TOP_N coin GIAM MANH NHAT 24h (nguoc voi Long
#       la top gainer) - xem _orderblock_short_scan_cache_worker().
#   (2) BAT BUOC BTC-H1 dang BEARISH, KHONG co co che "cuu" bang tuong quan
#       (khac Long co OB_ENABLE_CORR_RESCUE) - backtest xac nhan co che cuu
#       LAM HAI ben short (them nhieu lenh thua).
#   (3) KHONG loc "coin da gay xu huong tang/giam" (khac Long co
#       OB_REQUIRE_COIN_TREND_NOT_DOWN) - backtest xac nhan loc nay cung LAM
#       HAI ben short (vao lenh muon, da xuong).
#   (4) Vung OB phai đủ RONG: OB_SHORT_ZONE_MIN_PCT=1.2% (khac
#       OB_ZONE_SIZE_MIN_PCT=0.5% cua Long) - backtest xac nhan zone rong hon
#       cho WR/PnL tot hon ben short (nhung >=2.0% thi lai am - qua it lenh).
# CAC tham so CON LAI (OB_GAP_FILTER_PCT, OB_WICK_RATIO_MIN, OB_ATR_PERIOD,
# OB_ATR_WICK_PERIOD, OB_FILTER_LIQUIDITY_SWEEP, OB_SWEEP_LOOKBACK,
# OB_FILTER_WICK_REJECT, OB_REQUIRE_GREEN_OR_LONG_WICK/OB_RED_WICK_BODY_RATIO,
# OB_STEP1/2/3_TRIGGER_R/LOCK_R, OB_TRAIL_TRIGGER_R, OB_M5_SENSITIVITY,
# OB_BTC_H1_FACTOR, OB_CACHE_REFRESH_SEC, OB_BONUS_CHECK_REFRESH_SEC,
# OB_TRAIL_CHECK_SEC) DUNG CHUNG voi Long - dung DUNG gia tri da backtest (xem
# evaluate_orderblock_reaction_short()). Dung trail_style="orderblock_m5"
# GIONG HET Long (khong tao style rieng) de tan dung DUNG co che thoat bac
# thang/trailing Supertrend da co san tai _monitor_cycle() - co che do da
# DUOC VIET TONG QUAT (dung d_sign theo direction, KHONG hardcode Buy) nen ap
# dung dung cho ca Short khong can sua gi them.
OB_SHORT_TOP_N = int(os.environ.get("OB_SHORT_TOP_N", "10"))
# 04/09/2026 (walk-forward 6 thang: rank 1-9 giam manh nhat SHORT KHONG co edge
# - lo ~-27R/6thang; edge nam o rank ~10-25. Xem bt_ob_short_6mo_rank.py +
# bt_ob_short_wf.py). Chi short coin xep hang [RANK_LO..RANK_HI] theo % giam 24h
# (1 = giam manh nhat). Mac dinh giu nguyen hanh vi cu (1..OB_SHORT_TOP_N).
OB_SHORT_RANK_LO = int(os.environ.get("OB_SHORT_RANK_LO", "1"))
OB_SHORT_RANK_HI = int(os.environ.get("OB_SHORT_RANK_HI", str(OB_SHORT_TOP_N)))
OB_SHORT_ZONE_MIN_PCT = float(os.environ.get("OB_SHORT_ZONE_MIN_PCT", "1.2"))
OB_SHORT_TARGET_RISK_USD = float(os.environ.get("OB_SHORT_TARGET_RISK_USD", "3.0"))
# 03/09/2026 (yeu cau truc tiep nguoi dung "tat loc btc cho short"): khi = false
# thi KHONG bat buoc BTC-H1 dang Bearish moi cho danh gia/vao lenh Short. LUU Y:
# backtest truoc do ket luan yeu cau BTC-H1 Bearish CO LOI cho Short (muc 7b
# HANDOVER) - dang chay demo de kiem chung lai bang du lieu thuc.
OB_SHORT_REQUIRE_BTC_BEARISH = os.environ.get("OB_SHORT_REQUIRE_BTC_BEARISH", "true").strip().lower() in ("1", "true", "yes")
# co che slot bonus GIONG HET Long (xem OB_SLOTS_BONUS_MAX o tren): 5 slot
# GOC luon san sang + toi da 5 slot BONUS, slot bonus thu k CHI mo khi dang co
# >=k lenh Short dang mo dat >=OB_SHORT_BONUS_TRIGGER_R loi nhuan noi - theo
# DUNG yeu cau nguoi dung "tối đa 5 lệnh nếu có 1 lệnh lãi hơn 3r thì được mở
# thêm lệnh thứ 6. max 10 lệnh".
OB_SHORT_SLOTS = int(os.environ.get("OB_SHORT_SLOTS", "5"))
OB_SHORT_SLOTS_BONUS_MAX = int(os.environ.get("OB_SHORT_SLOTS_BONUS_MAX", "5"))
OB_SHORT_BONUS_TRIGGER_R = float(os.environ.get("OB_SHORT_BONUS_TRIGGER_R", "3.0"))
# 07/09/2026 (yeu cau nguoi dung): khi = true, slot BONUS mo khoa dua theo so
# lenh Short da doi SL ve KHOA LOI DUONG (sl<entry, vi the khong the lo nua),
# THAY VI so lenh dat >=OB_SHORT_BONUS_TRIGGER_R loi noi. Nhe tay hon (mo bonus
# tu ~0.7R thay vi 3R). Doc tu state file, khong ton API.
OB_SHORT_BONUS_ON_LOCKED_SL = os.environ.get("OB_SHORT_BONUS_ON_LOCKED_SL", "false").lower() == "true"
# 07/09/2026 (yeu cau nguoi dung "thay doi bot theo nhung phuong phap tot nhat
# vua loc duoc"): bo loc CAU TRUC H1 = GAY TRENDLINE DAY. Chi cho phep vao
# SHORT khi gia H1 da PHA XUONG duong noi 2 swing-low gan nhat (support di
# ngang/di len bi thung) trong <= OB_SHORT_TL_BREAK_MAX_AGE_H gio.
# Kiem chung: walk-forward 24 thang (bt_short_24mo_smc.py + bt_smc_wf.py):
#   - la BO LOC CAU TRUC DUY NHAT qua walk-forward (thang "khong loc" 4/4 fold
#     tren zone 1.2, giu train->test ca 2 zone). CHoCH/BOS/require-downtrend
#     KHONG giu OOS.
#   - phai DUNG KEM rank band (OB_SHORT_RANK_LO/HI) - tlb mot minh tren toan bo
#     coin = -$4600/24thang. Hai thu BO SUNG nhau (xem bt_short_24mo_norank.py).
#   - zone 1.2 + rank10-30 + tlb<=24h: +$1083..1308 / 24 thang (capped), 17/25
#     thang duong (nhat quan nhat).
OB_SHORT_REQUIRE_TL_BREAK = os.environ.get("OB_SHORT_REQUIRE_TL_BREAK", "false").strip().lower() in ("1", "true", "yes")
OB_SHORT_TL_BREAK_MAX_AGE_H = int(os.environ.get("OB_SHORT_TL_BREAK_MAX_AGE_H", "24"))
OB_SHORT_TL_SWING_L = int(os.environ.get("OB_SHORT_TL_SWING_L", "3"))
OB_SHORT_TL_H1_BARS = int(os.environ.get("OB_SHORT_TL_H1_BARS", "300"))
# 08/09/2026 (yeu cau nguoi dung "them bo loc coin pha vo cau truc giam de
# tranh thua lo nhu ngay 5"): TU CHOI vao SHORT neu H1 VUA PHA VO CAU TRUC
# GIAM len tren (close vuot swing-high dang giu = bull BOS/CHoCH) trong
# <= OB_SHORT_BULL_BREAK_MAX_AGE_H gio. Bat ke coin da dao chieu/squeeze.
# Kiem chung walk-forward 24 thang (bt_short_antisqueeze.py + bt_antisqueeze_wf.py):
#   - KHONG toi da hoa tong loi nhuan (tong -11..30%, fol dau regime nhieu bi hai)
#   - NHUNG dat DUNG muc tieu: nua sau/OOS -> PF 1.24->1.42, avgR +0.12->+0.20,
#     max DD $477->$216 (giam nua), thang xau nhat -$112->-$75, ngay <-$50: 4->2,
#     3 ngay te nhat [-93,-68,-51] -> [-52,-51,-42] (dung kieu ngay 05/09).
#   - CHi co y nghia KHI DUNG KEM rank band; tren no-rank van net am.
OB_SHORT_REJECT_BULL_BREAK = os.environ.get("OB_SHORT_REJECT_BULL_BREAK", "false").strip().lower() in ("1", "true", "yes")
OB_SHORT_BULL_BREAK_MAX_AGE_H = int(os.environ.get("OB_SHORT_BULL_BREAK_MAX_AGE_H", "24"))

# 08/09/2026 (yeu cau nguoi dung "chay song song 2 cau hinh"): NHANH SHORT THU 2
# (tierobshort2_1..) - HOAN TOAN DOC LAP voi tierobshort: cache/lock/slot/bonus
# rieng, bo tham so OB_SHORT2_* rieng. Ca 2 cung dat lenh that tren CUNG vi demo,
# PnL tach theo tier_name. Muc dich A/B: config1 (tierobshort) = "giong ngay 6-9"
# (rank 7-30, zone 0.8, KHONG loc cau truc); config2 (tierobshort2) = moi (khong
# gioi han rank, zone 1.2, + loc trendline day + loc pha vo cau truc giam).
OB_SHORT2_ENABLE = os.environ.get("OB_SHORT2_ENABLE", "false").strip().lower() in ("1", "true", "yes")
OB_SHORT2_ZONE_MIN_PCT = float(os.environ.get("OB_SHORT2_ZONE_MIN_PCT", "1.2"))
OB_SHORT2_RANK_LO = int(os.environ.get("OB_SHORT2_RANK_LO", "1"))
OB_SHORT2_RANK_HI = int(os.environ.get("OB_SHORT2_RANK_HI", "99999"))
OB_SHORT2_TARGET_RISK_USD = float(os.environ.get("OB_SHORT2_TARGET_RISK_USD", "5.0"))
OB_SHORT2_SLOTS = int(os.environ.get("OB_SHORT2_SLOTS", "5"))
OB_SHORT2_SLOTS_BONUS_MAX = int(os.environ.get("OB_SHORT2_SLOTS_BONUS_MAX", "5"))
OB_SHORT2_BONUS_TRIGGER_R = float(os.environ.get("OB_SHORT2_BONUS_TRIGGER_R", "3.0"))
OB_SHORT2_BONUS_ON_LOCKED_SL = os.environ.get("OB_SHORT2_BONUS_ON_LOCKED_SL", "true").strip().lower() == "true"
OB_SHORT2_REQUIRE_BTC_BEARISH = os.environ.get("OB_SHORT2_REQUIRE_BTC_BEARISH", "false").strip().lower() in ("1", "true", "yes")
OB_SHORT2_REQUIRE_TL_BREAK = os.environ.get("OB_SHORT2_REQUIRE_TL_BREAK", "true").strip().lower() in ("1", "true", "yes")
OB_SHORT2_TL_BREAK_MAX_AGE_H = int(os.environ.get("OB_SHORT2_TL_BREAK_MAX_AGE_H", "24"))
OB_SHORT2_REJECT_BULL_BREAK = os.environ.get("OB_SHORT2_REJECT_BULL_BREAK", "true").strip().lower() in ("1", "true", "yes")
OB_SHORT2_BULL_BREAK_MAX_AGE_H = int(os.environ.get("OB_SHORT2_BULL_BREAK_MAX_AGE_H", "24"))

# 12/09/2026 (THEM theo yeu cau truc tiep nguoi dung "SUA BOT DE CO WIN RATE DO" sau
# khi backtest 380 lenh SHORT/LONG that cua bot (9 ngay/94 coin, R:R 1:1 tren DUNG
# entry/SL that): quet boi so do rong SL (k x khoang cach SL goc, TP=k x khoang cach
# doi xung, giu R:R 1:1) - SHORT rieng WR cao nhat 58.0% (n=188) tai k=2.5, 57.8%
# (n=187) tai k=3.0; CA HAI (LONG+SHORT) cao nhat 55.7% tai k=3.0 - KHONG cau hinh
# nao dat 60% nhu muc tieu. CANH BAO ro cho nguoi dung: mau 9 ngay la NHO/NHIEU, moi
# lan tim duoc "edge" tuong tu tren mau ngan phien nay deu KHONG tru vung khi kiem
# chung lai tren du lieu dai hon/walk-forward. Nguoi dung DA duoc canh bao ro (ca WR
# khong dat 60%, ca rui ro mau nho, ca viec phai bo HOAN TOAN co che bac thang khoa
# loi + trailing Supertrend dang chay) va CHU DONG chon "Thay han co che thoat lenh
# SHORT bang bracket 1:1 (k=2.5)" qua AskUserQuestion. CHI ap dung SHORT (tierobshort
# + tierobshort2 - ca 2 dung CHUNG 1 cong tac vi du lieu test gop chung 2 nhanh nay
# lam 1 nhom "SHORT"), LONG (tierorderblock) GIU NGUYEN ladder/trailing cu vi rieng
# LONG khong vuot 54% o bat ky k nao. Xem _apply_short_fixed_rr() +
# _evaluate_orderblock_short_candidate()/_evaluate_orderblock_short2_candidate().
OB_SHORT_FIXED_RR_ENABLE = os.environ.get("OB_SHORT_FIXED_RR_ENABLE", "false").strip().lower() in ("1", "true", "yes")
OB_SHORT_FIXED_RR_SL_MULT = float(os.environ.get("OB_SHORT_FIXED_RR_SL_MULT", "2.5"))


def _apply_short_fixed_rr(sig: Dict) -> Dict:
    """Ghi de sig (tu evaluate_orderblock_reaction_short) sang bracket TP:SL CO DINH
    1:1: noi rong SL ra OB_SHORT_FIXED_RR_SL_MULT lan khoang cach SL goc (entry giu
    nguyen), TP = khoang cach doi xung phia con lai, dong HET 100% tai 1 trong 2 muc
    (KHONG con bac thang khoa loi/trailing Supertrend - xem canh bao lich su o tren).
    qty van tinh tu max_risk_usd/khoang_cach_SL nhu cu nen $ rui ro moi lenh KHONG doi,
    chi khoang cach gia toi SL/TP rong hon va khoi luong nho hon tuong ung."""
    dist = sig["sl"] - sig["entry"]
    sig["sl"] = sig["entry"] + OB_SHORT_FIXED_RR_SL_MULT * dist
    sig["atr"] = sig["sl"] - sig["entry"]
    sig["trailing"] = False
    sig["tp1_r_mult"] = 1.0
    sig["tp2_r_mult"] = 1.0
    sig["close_frac"] = 1.0
    return sig

# 25/08/2026 (THEM theo yeu cau truc tiep nguoi dung "Giao dịch m3" - sau
# backtest so sanh M3 vs M5 tren TOP 15 coin: M3 manh hon (tong R +526 vs
# +307, avgR +0.87 vs +0.70/lenh) - xem lich su backtest). Doi khung tin
# hieu/trailing tu M5 sang M3.
CORYS_INTERVAL = os.environ.get("CORYS_INTERVAL", "5")


# 4 chien luoc M5/H1 cu (11/08/2026: da XOA M1/M2/M5/M7/M9/M10 khoi codebase
# theo yeu cau nguoi dung "CHI GIU LAI 4 PHUONG PHAP CO TI LE THANG CAO NHAT" -
# xep hang theo 149 lenh da dong tinh den thoi diem do: M4=52.9%, M8=50.0%,
# M6=43.1%, M3=42.9%, xem .env). GIU NGUYEN so tier goc (tier3/4/6/8, KHONG
# danh so lai) de cac file cycle_state_tier3_*/tier4_*/tier6_*/tier8_*.json
# (co the dang giu lenh mo) tiep tuc resume dung sau restart. tier3/4/6 dung
# chung 1 FACTORY quet M5 (_make_scan_fn); tier8 (H1+M15) can ham quet RIENG
# (_make_scan_fn_m8, xem _scan_fn_for()) vi evaluate_m8_impulse_macd nhan
# them h1_klines (khac 3 chien luoc kia chi nhan m5_klines).
# tier11 (them 11/08/2026, xem evaluate_m11_hammer_support): setup MOI tim ra
# qua backtest tham so + kiem chung out-of-sample (Hammer tai ho tro H4 +
# dong thuan RSI/Vol/MACD/EMA, chi 9 coin co dinh, KHONG TUTUSDT). Theo yeu
# cau nguoi dung "chay Bot 1 voi MOI setup moi nay thoi" - tier3/4/6/8 da
# duoc TAM TAT qua DISABLED_STRATEGIES trong .env (van giu code + tiep tuc
# theo doi lenh cu dang mo, KHONG xoa vi setup M11 chua qua kiem chung SONG,
# giu duong lui neu can). signal_fn=None cho tier11 vi dung ham quet RIENG
# _make_scan_fn_m11() (quet 1 danh sach coin CO DINH, khac 4 chien luoc kia
# quet dong theo get_top_movers()) - xem _scan_fn_for().
_BASE_STRATEGIES = [
    ("tier3", evaluate_m3_bb_regime, "M3_BollingerRegime"),
    ("tier4", evaluate_m4_meanrev_atr, "M4_MeanReversionATR"),
    ("tier6", evaluate_m6_ema_pullback, "M6_EMAPullback3Step"),
    ("tier8", evaluate_m8_impulse_macd, "M8_ImpulseMACD"),
    ("tier11", None, "M11_HammerSupportMTF"),
]

# Nhan ban MOI chien luoc thanh SLOTS_PER_STRATEGY luong doc lap (vd 3 luong
# tier1_1/tier1_2/tier1_3 deu chay evaluate_m1_triplema, nhung moi luong tu
# quet + giu 1 lenh RIENG tren 1 coin KHAC nhau) - theo yeu cau nguoi dung
# "3 lenh cung 1 chien luoc chay o 3 coin khac nhau". tier_name moi luong la
# duy nhat (vd "tier1_1") nen tu dong co file trang thai + slot tracked_
# symbols rieng, khong can sua _tier_worker()/main() con lai.
_TIER_STRATEGIES = [
    (f"{base_tier}_{slot}", signal_fn, label)
    for base_tier, signal_fn, label in _BASE_STRATEGIES
    for slot in range(1, SLOTS_PER_STRATEGY + 1)
] + [
    # tier12 (M12_ShortApproachSupport) dung so slot RIENG (M12_SLOTS=3
    # mac dinh, da kiem chung Train/Validate/Holdout - xem block config
    # M12_* dau file), KHONG dung chung SLOTS_PER_STRATEGY voi 5 chien luoc
    # con lai (vd SLOTS_PER_STRATEGY=6 hien tai cho tier11).
    (f"tier12_{slot}", None, "M12_ShortApproachSupport")
    for slot in range(1, M12_SLOTS + 1)
] + [
    # tier13 (M13_TrendDonchian - Trend-Following Donchian breakout, xem
    # block config M13_* dau file), dung so slot RIENG M13_SLOTS.
    (f"tier13_{slot}", None, "M13_TrendDonchian")
    for slot in range(1, M13_SLOTS + 1)
] + [
    # tier14 (M14_MomentumBreakout - THAY THE M13 theo yeu cau nguoi dung
    # 20/08/2026, xem block config M14_* dau file), dung so slot RIENG
    # M14_SLOTS.
    (f"tier14_{slot}", None, "M14_MomentumBreakout")
    for slot in range(1, M14_SLOTS + 1)
] + [
    # tier14top3 (M14-TOP3, CO CHE PHU them 20/08/2026, xem block config
    # M14_TOP3_N dau file), dung so slot RIENG M14_TOP3_SLOTS (mac dinh 3).
    (f"tier14top3_{slot}", None, "M14_Top3NoBreakout")
    for slot in range(1, M14_TOP3_SLOTS + 1)
] + [
    # tier15 (M15 - Short Downtrend Resistance Retest, THEM 20/08/2026, xem
    # block config M15_* dau file), dung so slot RIENG M15_SLOTS.
    (f"tier15_{slot}", None, "M15_ShortResistanceRetest")
    for slot in range(1, M15_SLOTS + 1)
] + [
    # tiercorys (M_CorysSupertrend, THEM 25/08/2026, xem block config
    # CORYS_* dau file), dung so slot RIENG CORYS_SLOTS (mac dinh 20).
    (f"tiercorys_{slot}", None, "M_CorysSupertrend")
    for slot in range(1, CORYS_SLOTS + 1)
] + [
    # tiertop5gain (M_Top5GainerM5, THEM 27/08/2026, xem block config
    # TOP5GAIN_* dau file), dung so slot RIENG TOP5GAIN_SLOTS.
    (f"tiertop5gain_{slot}", None, "M_Top5GainerM5")
    for slot in range(1, TOP5GAIN_SLOTS + 1)
] + [
    # tierorderblock (M_OrderBlockReaction, THEM 28/08/2026, xem block config
    # OB_* dau file). Slot 1..OB_SLOTS la slot GOC (luon san sang). Slot
    # OB_SLOTS+1..OB_SLOTS+OB_SLOTS_BONUS_MAX la slot BONUS (mac dinh
    # OB_SLOTS_BONUS_MAX=0 -> khong co, giong het truoc day) - CHI duoc mo
    # lenh MOI khi du so lenh OB dang mo dat >=OB_BONUS_TRIGGER_R (xem
    # _make_scan_fn_orderblock()).
    (f"tierorderblock_{slot}", None, "M_OrderBlockReaction")
    for slot in range(1, OB_SLOTS + OB_SLOTS_BONUS_MAX + 1)
] + [
    # tierobshort (M_OrderBlockShort, THEM 02/09/2026, xem block config
    # OB_SHORT_* dau file). Slot 1..OB_SHORT_SLOTS la slot GOC (luon san
    # sang). Slot OB_SHORT_SLOTS+1..OB_SHORT_SLOTS+OB_SHORT_SLOTS_BONUS_MAX
    # la slot BONUS - CHI duoc mo lenh MOI khi du so lenh Short dang mo dat
    # >=OB_SHORT_BONUS_TRIGGER_R (xem _make_scan_fn_ob_short()).
    (f"tierobshort_{slot}", None, "M_OrderBlockShort")
    for slot in range(1, OB_SHORT_SLOTS + OB_SHORT_SLOTS_BONUS_MAX + 1)
] + ([
    # tierobshort2 (nhanh SHORT thu 2 chay song song - xem block config
    # OB_SHORT2_* dau file). Chi tao khi OB_SHORT2_ENABLE=true.
    (f"tierobshort2_{slot}", None, "M_OrderBlockShort2")
    for slot in range(1, OB_SHORT2_SLOTS + OB_SHORT2_SLOTS_BONUS_MAX + 1)
] if OB_SHORT2_ENABLE else [])


def _apply_uniform_tp(sig: Dict) -> Dict:
    """Ghi de TP cua 1 tin hieu ve DUNG UNIFORM_TP_R_MULT (mac dinh 1.5R),
    chot HET (close_frac=1.0) - theo yeu cau nguoi dung "tp o 1.5r het". Ap
    dung cho 4 chien luoc con lai M3/M4/M6/M8 (goi tai 2 diem quet:
    _make_scan_fn/_make_scan_fn_m8). Bo qua (tra nguyen sig) neu khong co
    tin hieu hoac risk_per_unit khong hop le."""
    if not sig.get("direction"):
        return sig
    entry = sig.get("entry")
    risk = sig.get("risk_per_unit")
    if (not risk or risk <= 0) and entry is not None and sig.get("sl") is not None:
        risk = abs(entry - sig["sl"])
    if not risk or risk <= 0 or entry is None:
        return sig
    d_sign = 1 if sig["direction"] == "Buy" else -1
    tp_price = entry + UNIFORM_TP_R_MULT * risk * d_sign
    sig["tp1_r_mult"] = UNIFORM_TP_R_MULT
    sig["tp2_r_mult"] = UNIFORM_TP_R_MULT
    sig["close_frac"] = 1.0
    sig["tp1"] = tp_price
    sig["tp2"] = tp_price
    return sig


def _make_scan_fn(signal_fn, tier_name: str, label: str):
    """Tra ve 1 ham scan(ex, candidates, guard) -> (candidate, signal) danh
    cho 1 chien luoc M5 cu the - CHI can du lieu M5 (khong H1/M1 nhu he
    thong truoc), quet toan bo candidates, tra ve tin hieu DAU TIEN tim
    duoc (hoac (None, None) neu khong coin nao dat)."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        for c in candidates:
            try:
                m5_raw = ex.get_klines_m5(c["symbol"], limit=M5_LOOKBACK + 1)
                m5_closed = m5_raw[:-1]  # bo nen dang hinh thanh - tranh look-ahead/repaint
            except Exception as e:
                log.warning("[%s] Khong lay duoc nen M5 cho %s: %s", tier_name, c["symbol"], e)
                continue
            try:
                sig = signal_fn(m5_closed)
            except Exception as e:
                log.warning("[%s] Loi danh gia tin hieu %s cho %s: %s", tier_name, label, c["symbol"], e)
                continue
            if not sig.get("direction"):
                continue
            sig = _apply_uniform_tp(sig)
            log.info("[%s][%s] %s -> %s: %s", tier_name, label, c["symbol"], sig["direction"], sig.get("reason"))
            return c, sig
        return None, None
    return scan_fn


def _make_scan_fn_m8(tier_name: str):
    """Tra ve 1 ham scan(ex, candidates, guard) -> (candidate, signal) RIENG
    cho M8 (Impulse MACD) - khac _make_scan_fn() vi can fetch CA H1 (loc xu
    huong) LAN M15 (tin hieu vao lenh) cho tung coin, roi goi
    evaluate_m8_impulse_macd(m15_klines, h1_klines) (2 tham so, khac 7 ham
    evaluate_mN_* con lai chi nhan 1 tham so m5_klines)."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        for c in candidates:
            symbol = c["symbol"]
            try:
                h1_raw = ex.get_klines(symbol, M8_TREND_INTERVAL, limit=M8_TREND_LOOKBACK + 1)
                h1_closed = h1_raw[:-1]
                m15_raw = ex.get_klines(symbol, M8_ENTRY_INTERVAL, limit=M8_ENTRY_LOOKBACK + 1)
                m15_closed = m15_raw[:-1]
            except Exception as e:
                log.warning("[%s] Khong lay duoc nen H1/M15 cho %s: %s", tier_name, symbol, e)
                continue
            try:
                sig = evaluate_m8_impulse_macd(m15_closed, h1_closed)
            except Exception as e:
                log.warning("[%s] Loi danh gia tin hieu M8_ImpulseMACD cho %s: %s", tier_name, symbol, e)
                continue
            if not sig.get("direction"):
                continue
            sig = _apply_uniform_tp(sig)
            log.info("[%s][M8_ImpulseMACD] %s -> %s: %s", tier_name, symbol, sig["direction"], sig.get("reason"))
            return c, sig
        return None, None
    return scan_fn


def _make_scan_fn_m11(tier_name: str):
    """Tra ve 1 ham scan RIENG cho M11 - can fetch CA H4 (xac dinh ho tro)
    LAN M15 (tin hieu vao lenh) cho tung coin, giong cau truc _make_scan_fn_
    m8()/_make_scan_fn_m10() cu. Dung CHUNG `candidates` (danh sach DONG tu
    get_top_movers(), giong 4 chien luoc con lai) - KHONG con danh sach coin
    co dinh. Van giu loai M11_EXCLUDED_SYMBOLS (TUTUSDT - backtest cho thay
    rat kem, 13.6% thang) khoi moi coin quet duoc.

    11/08/2026: R:R + co can loc BTC hay khong gio PHAN LOAI DONG theo BIEN
    DONG TRUNG BINH cua CHINH coin do (_m11_coin_volatility_pct(), tinh tu
    CHINH H4 vua fetch - khong ton them request nao) THAY VI tra cuu 1 danh
    sach coin co dinh (da CHUNG MINH khong dang tin cay khi mo rong tu 20 len
    50 coin - xem ghi chu day du tai M11_VOLATILITY_THRESHOLD_PCT):
      - Bien dong TB < M11_VOLATILITY_THRESHOLD_PCT (coin "yen tinh"): CHI
        xet khi BTC dang tang ca M15 lan M5, dung R:R=M11_LARGECAP_RR (1.5).
      - Bien dong TB >= nguong: KHONG can loc BTC, dung R:R=M11_RR (3.0)."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        btc_uptrend_cache = None  # lazy + cache TRONG 1 vong quet (chi tinh 1 lan neu can, dung lai cho moi candidate "yen tinh")
        for c in candidates:
            symbol = c["symbol"]
            if symbol in M11_EXCLUDED_SYMBOLS:
                continue
            try:
                h4_raw = ex.get_klines(symbol, M11_H4_INTERVAL, limit=M11_H4_LOOKBACK + 1)
                h4_closed = h4_raw[:-1]
            except Exception as e:
                log.warning("[%s] Khong lay duoc nen H4 cho %s: %s", tier_name, symbol, e)
                continue
            vol_pct = _m11_coin_volatility_pct(h4_closed)
            if vol_pct is None:
                continue  # chua du du lieu H4 de tinh bien dong - bo qua, an toan hon la doan
            if vol_pct < M11_VOLATILITY_THRESHOLD_PCT:
                if btc_uptrend_cache is None:
                    btc_uptrend_cache = _m11_btc_uptrend(ex)
                if not btc_uptrend_cache:
                    continue  # coin "yen tinh": CHI xet khi BTC dang tang ca M15 lan M5
                rr = M11_LARGECAP_RR
            else:
                rr = M11_RR
            try:
                m15_raw = ex.get_klines(symbol, M11_M15_INTERVAL, limit=M11_M15_LOOKBACK + 1)
                m15_closed = m15_raw[:-1]
            except Exception as e:
                log.warning("[%s] Khong lay duoc nen M15 cho %s: %s", tier_name, symbol, e)
                continue
            try:
                sig = evaluate_m11_hammer_support(m15_closed, h4_closed, rr=rr)
            except Exception as e:
                log.warning("[%s] Loi danh gia tin hieu M11_HammerSupportMTF cho %s: %s", tier_name, symbol, e)
                continue
            if not sig.get("direction"):
                continue
            log.info("[%s][M11_HammerSupportMTF] %s -> %s: %s (bien_dong=%.2f%%, R:R=1:%.1f)",
                      tier_name, symbol, sig["direction"], sig.get("reason"), vol_pct * 100, rr)
            return c, sig
        return None, None
    return scan_fn


def _make_scan_fn_m12(tier_name: str):
    """Quet RIENG cho M12 (Short "dang tien gan ho tro") - can fetch CA H4
    (xac dinh ho tro/dinh gan nhat/xu huong CUA CHINH COIN) LAN M15 (tin
    hieu vao lenh) cho tung coin, giong cau truc _make_scan_fn_m11()/
    _make_scan_fn_m8() - dung CHUNG candidates (danh sach DONG tu get_top_
    movers() - FULL coin dat nguong thanh khoan, KHONG gioi han danh sach).
    Dung evaluate_m12_short_approach_support().

    17/08/2026 (theo yeu cau nguoi dung "bo co che loc, quet het 2-7% uu
    tien % lon truoc"): KHONG dung lai o coin dau tien qua duoc nua - danh
    gia HET moi coin trong candidates roi CHON coin co dist_from_high CAO
    NHAT trong so tat ca coin qua duoc (uu tien coin da lui xa dinh hon =
    "chat luong" hon, theo dung tinh than nguong M12_DIST_FROM_HIGH_TH cu
    nhung khong con cho/ha nguong theo thoi gian - xem block config M12_*
    dau file + evaluate_m12_short_approach_support())."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        # 18/08/2026 (THEM cho bo loc "suc manh tuong doi vs BTC" - xem dieu
        # kien 11 cua evaluate_m12_short_approach_support()): fetch H4 cua
        # BTC 1 LAN DUY NHAT cho CA vong quet (dung chung cho moi candidate),
        # tranh goi API BTC lap lai hang tram lan/vong khong can thiet. Loi
        # mang -> btc_h4_closed=None, ham evaluate se TU BO QUA dieu kien
        # nay (an toan hon: khong chan tin hieu chi vi loi mang tam thoi).
        try:
            btc_h4_raw = ex.get_klines(M11_BTC_SYMBOL, M11_H4_INTERVAL, limit=M12_REL_STRENGTH_LOOKBACK + 5)
            btc_h4_closed = btc_h4_raw[:-1]
        except Exception as e:
            log.warning("[%s] Khong lay duoc nen H4 %s de so sanh suc manh tuong doi: %s",
                        tier_name, M11_BTC_SYMBOL, e)
            btc_h4_closed = None
        best_c, best_sig = None, None
        for c in candidates:
            symbol = c["symbol"]
            if symbol in M11_EXCLUDED_SYMBOLS:
                continue
            try:
                h4_raw = ex.get_klines(symbol, M11_H4_INTERVAL,
                                        limit=max(M11_H4_LOOKBACK, M12_HIGH_LOOKBACK + 5) + 1)
                h4_closed = h4_raw[:-1]
                m15_raw = ex.get_klines(symbol, M11_M15_INTERVAL,
                                         limit=max(M11_M15_LOOKBACK, M12_M15_SUPPORT_LOOKBACK + 5) + 1)
                m15_closed = m15_raw[:-1]
            except Exception as e:
                log.warning("[%s] Khong lay duoc nen H4/M15 cho %s: %s", tier_name, symbol, e)
                continue
            try:
                sig = evaluate_m12_short_approach_support(m15_closed, h4_closed, btc_h4_closed)
            except Exception as e:
                log.warning("[%s] Loi danh gia tin hieu M12_ShortApproachSupport cho %s: %s", tier_name, symbol, e)
                continue
            if not sig.get("direction"):
                continue
            if best_sig is None or sig.get("dist_from_high", 0) > best_sig.get("dist_from_high", 0):
                best_c, best_sig = c, sig
        if best_c is not None:
            log.info("[%s][M12_ShortApproachSupport] Chon %s (dist_from_high cao nhat trong vong quet) -> %s: %s",
                      tier_name, best_c["symbol"], best_sig["direction"], best_sig.get("reason"))
        return best_c, best_sig
    return scan_fn


def _make_scan_fn_m13(tier_name: str):
    """Quet RIENG cho M13 (Trend-Following Donchian breakout, xem giai
    thich day du tai block config M13_* dau file) - CHI can fetch H4 (khong
    can M15/M5 nhu M11/M12/M13 cu, vi tin hieu THUAN H4). Dung coin dau
    tien qua duoc (candidates da sap xep san theo % bien dong 24h giam
    dan), giong cau truc goc cua _make_scan_fn_m11()."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        for c in candidates:
            symbol = c["symbol"]
            if symbol in M11_EXCLUDED_SYMBOLS:
                continue
            # 19/08/2026 (loc coin qua MOI cho M13 - xem giai thich day du tai
            # block config M13_MIN_LISTING_DAYS dau file): backtest M13 chi
            # kiem chung tren coin CO LICH SU DAI (d24m_/top20_), coin moi
            # list bien dong bat thuong khong duoc dai dien trong mau do.
            try:
                listing_days = ex.get_listing_days(symbol)
            except Exception as e:
                log.warning("[%s] Khong kiem tra duoc tuoi niem yet cho %s, BO QUA coin nay de an toan: %s",
                            tier_name, symbol, e)
                continue
            if listing_days < M13_MIN_LISTING_DAYS:
                continue
            try:
                h4_raw = ex.get_klines(symbol, M13_H4_INTERVAL, limit=M13_ENTRY_LOOKBACK + 40)
                h4_closed = h4_raw[:-1]
            except Exception as e:
                log.warning("[%s] Khong lay duoc nen H4 cho %s: %s", tier_name, symbol, e)
                continue
            try:
                sig = evaluate_m13_trend_donchian(h4_closed)
            except Exception as e:
                log.warning("[%s] Loi danh gia tin hieu M13_TrendDonchian cho %s: %s", tier_name, symbol, e)
                continue
            if not sig.get("direction"):
                continue
            log.info("[%s][M13_TrendDonchian] %s -> %s: %s",
                      tier_name, symbol, sig["direction"], sig.get("reason"))
            return c, sig
        return None, None
    return scan_fn


def _make_scan_fn_corys(tier_name: str):
    """Quet RIENG cho M_CorysSupertrend (25/08/2026, xem block config
    CORYS_* + canh bao do tin cay tai evaluate_corys_supertrend() dau
    file) - CHI can fetch M5 (tin hieu THUAN M5), cung cau truc voi
    _make_scan_fn_m13() nhung khong loc listing_days (universe rong hon,
    dung y dinh backtest goc: khong loc gi ca cho tin hieu vao lenh)."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        # 26/08/2026 (THEM top-thanh-khoan DONG - xem _get_corys_dynamic_
        # liquidity_symbols() dau file): universe hieu luc = HOP CUA whitelist
        # tinh (top von hoa, CORYS_SYMBOL_WHITELIST) VA top thanh khoan dong
        # (tinh lai moi CORYS_LIQUIDITY_CACHE_TTL_SEC giay tu turnover24h
        # THAT). Neu CA HAI deu rong, khong loc gi (quet toan bo candidates).
        dynamic_liquidity = (_get_corys_dynamic_liquidity_symbols(ex)
                              if CORYS_LIQUIDITY_TOP_N > 0 else set())
        effective_whitelist = CORYS_SYMBOL_WHITELIST | dynamic_liquidity
        if not _get_corys_balance_ok(ex):
            return None, None
        for c in candidates:
            symbol = c["symbol"]
            if symbol in M11_EXCLUDED_SYMBOLS:
                continue
            if effective_whitelist and symbol not in effective_whitelist:
                continue
            try:
                m5_raw = ex.get_klines(symbol, CORYS_INTERVAL, limit=100)
                m5_closed = m5_raw[:-1]
            except Exception as e:
                log.warning("[%s] Khong lay duoc nen (interval=%s) cho %s: %s",
                            tier_name, CORYS_INTERVAL, symbol, e)
                continue
            try:
                sig = evaluate_corys_supertrend(m5_closed)
            except Exception as e:
                log.warning("[%s] Loi danh gia tin hieu Corys Supertrend cho %s: %s", tier_name, symbol, e)
                continue
            if not sig.get("direction"):
                continue
            log.info("[%s][CorysSupertrend] %s -> %s: gia %.6g cat len duong Supertrend, SL=%.6g",
                      tier_name, symbol, sig["direction"], sig["entry"], sig["sl"])
            return c, sig
        return None, None
    return scan_fn


def _evaluate_m14_candidate(ex: Exchange, c: Dict, log_prefix: str = "M14_CACHE") -> Optional[Dict]:
    """Fetch M15 + (neu breakout) M5, tra ve tin hieu M14 HOAN CHINH (da gan
    m14_retest_level/sl/risk_per_unit) cho 1 coin, hoac None neu khong dat.
    TACH RIENG tu _make_scan_fn_m14() cu (20/08/2026, CACHE QUET DUNG CHUNG -
    xem block config M14_CACHE_REFRESH_SEC dau file) de _m14_scan_cache_
    worker() goi 1 LAN DUY NHAT moi chu ky lam moi, thay vi moi luong tier14_*
    tu goi rieng (nguyen nhan chinh gay Rate Limit khi nhieu luong)."""
    symbol = c["symbol"]
    if symbol in M11_EXCLUDED_SYMBOLS:
        return None
    try:
        m15_raw = ex.get_klines(symbol, M14_ENTRY_INTERVAL, limit=M14_ENTRY_LOOKBACK + 40)
        m15_closed = m15_raw[:-1]
    except Exception as e:
        log.warning("[%s] Khong lay duoc nen M15 cho %s: %s", log_prefix, symbol, e)
        return None
    try:
        sig = evaluate_m14_momentum_breakout(m15_closed)
    except Exception as e:
        log.warning("[%s] Loi danh gia tin hieu M14_MomentumBreakout cho %s: %s", log_prefix, symbol, e)
        return None
    if not sig.get("direction"):
        return None

    try:
        m5_raw = ex.get_klines(symbol, "5", limit=M14_M5_SUPPORT_LOOKBACK + 5)
        m5_closed = m5_raw[:-1]
        if len(m5_closed) < M14_M5_SUPPORT_LOOKBACK:
            log.warning("[%s] Chua du nen M5 de tinh ho tro cho %s, bo qua.", log_prefix, symbol)
            return None
        support = min(k["low"] for k in m5_closed[-M14_M5_SUPPORT_LOOKBACK:])
    except Exception as e:
        log.warning("[%s] Khong tinh duoc muc ho tro M5 cho %s: %s", log_prefix, symbol, e)
        return None
    atr_raw = sig.get("atr_raw")
    if not atr_raw or atr_raw <= 0 or support >= sig["entry"]:
        # muc ho tro phai THAP HON gia breakout (dung huong "cho hoi ve") -
        # neu khong, du lieu bat thuong, bo qua an toan.
        return None
    new_sl = support - M14_ATR_STOP_MULT * atr_raw
    new_risk = support - new_sl
    if new_risk <= 0:
        return None
    sig["m14_retest_level"] = support
    sig["m14_retest_deadline_sec"] = M14_M5_RETEST_WINDOW_BARS * 5 * 60.0
    sig["sl"] = new_sl
    sig["risk_per_unit"] = new_risk

    log.info("[%s] %s (pcnt24h=%.1f%%) -> %s: breakout M15 xac nhan, CHO gia hoi ve ho tro M5 %.6g "
              "(toi da %d nen M5 / %.1fh) roi moi vao Long, SL moi=%.6g", log_prefix, symbol,
              c.get("pcnt", 0) * 100, sig["direction"], support, M14_M5_RETEST_WINDOW_BARS,
              M14_M5_RETEST_WINDOW_BARS * 5 / 60, new_sl)
    return sig


def _evaluate_m14_top3_candidate(ex: Exchange, c: Dict) -> Optional[Dict]:
    """M14-TOP3 (xem block config M14_TOP3_N dau file): CHI fetch M15 de
    tinh ATR/SL so bo (evaluate_m14_top3_no_breakout(), BO QUA breakout) -
    KHONG fetch M5 o day (muc ho tro M5 THAT duoc tinh RIENG, tuoi moi, ngay
    luc dat/doi lenh trong run_cycle_m14_top3_moving())."""
    symbol = c["symbol"]
    if symbol in M11_EXCLUDED_SYMBOLS:
        return None
    try:
        m15_raw = ex.get_klines(symbol, M14_ENTRY_INTERVAL, limit=60)
        m15_closed = m15_raw[:-1]
    except Exception as e:
        log.warning("[M14_CACHE_TOP3] Khong lay duoc nen M15 cho %s: %s", symbol, e)
        return None
    try:
        sig = evaluate_m14_top3_no_breakout(m15_closed)
    except Exception as e:
        log.warning("[M14_CACHE_TOP3] Loi danh gia tin hieu cho %s: %s", symbol, e)
        return None
    if not sig.get("direction"):
        return None
    return sig


def _m14_scan_cache_worker(ex: Exchange, m14_scan_cache: Dict, m14_cache_lock: threading.Lock):
    """20/08/2026 (CACHE QUET DUNG CHUNG cho M14 - xem block config
    M14_CACHE_REFRESH_SEC dau file): 1 luong DUY NHAT, DOC LAP voi so luong
    tier14_* dang chay, lam moi danh sach ung vien M14 hop le (da qua breakout
    M15 + tinh xong ho tro M5) moi M14_CACHE_REFRESH_SEC giay, luu vao
    m14_scan_cache["items"] (dung chung, bao ve boi m14_cache_lock). Cac
    luong tier14_* (xem _make_scan_fn_m14()) CHI DOC cache nay, KHONG tu
    fetch klines rieng nua - giu API load ON DINH bat ke M14_SLOTS bao nhieu
    (12, 20 hay hon nua).

    20/08/2026 (BO LOC 15+15 - xem block config M14_TOP_N_24H/M14_TOP_N_1H
    dau file): pool ung vien gio la HOP NHAT top M14_TOP_N_24H coin theo %
    24h VA top M14_TOP_N_1H coin theo % 1h (khu trung neu 1 coin lot ca 2
    bang), thay vi CHI 1 bang % 24h duy nhat nhu truoc.

    20/08/2026 (THEM dieu kien 24h > 0 cho bang 1h - xem giai thich day du
    tai block config M14_TOP_N_1H dau file): bang "top theo 1h" CHI xet
    trong so cac coin CON DUONG % 24h (pcnt > 0), tranh "bat dao" coin dang
    trong xu huong giam ca ngay.

    20/08/2026 (M14-TOP3 - xem block config M14_TOP3_N dau file): THEM tinh
    m14_scan_cache["top3_items"] - CHI M14_TOP3_N coin dau bang % 24h, BO
    QUA breakout (evaluate_m14_top3_no_breakout()) - danh cho co che PHU
    (run_cycle_m14_top3_moving()), doc lap voi "items" cua co che chinh."""
    while True:
        try:
            candidates = ex.get_top_movers(MIN_24H_TURNOVER_USDT)
            top_24h = candidates[:M14_TOP_N_24H]
            candidates_24h_positive = [c for c in candidates if c.get("pcnt", 0) > 0]
            top_1h = sorted(candidates_24h_positive, key=lambda x: x.get("pcnt_1h", 0),
                             reverse=True)[:M14_TOP_N_1H]
            seen_symbols = set()
            pool = []
            for c in top_24h + top_1h:
                if c["symbol"] in seen_symbols:
                    continue
                seen_symbols.add(c["symbol"])
                pool.append(c)
            items = []
            for c in pool:
                sig = _evaluate_m14_candidate(ex, c)
                if sig is not None:
                    items.append({"candidate": c, "signal": sig})

            # 20/08/2026 (SUA theo yeu cau truc tiep nguoi dung "Nếu 5 coin
            # thì phải là top 5"): PHAI la DUNG top M14_TOP3_N coin HOP LE
            # (qua duoc _evaluate_m14_top3_candidate - vd ATR hop le) - neu
            # 1 coin trong top N bi loai, tu dong xet tiep coin HANG THAP
            # HON (top N+1, N+2...) de BU DU so luong, thay vi chi dung
            # cung candidates[:N] roi chap nhan thieu. Gioi han kiem tra toi
            # da M14_TOP3_N x 4 coin de tranh vet vo han neu du lieu xau
            # dien rong.
            # 21/08/2026 (SUA sang xep hang theo % 1H thay vi % 24H theo yeu
            # cau truc tiep nguoi dung "CÓ HÃY TRIỂN KHAI 1H" - sau khi
            # backtest bt210 cho thay xep hang theo 1H tang PnL tong ro ret
            # (+50% ca 2 tap du lieu) danh doi win rate thap hon nhe (~2
            # diem %) va MaxDD cao hon. Dung lai candidates_24h_positive da
            # tinh o tren (chi xet coin con dang tang 24h, tranh "bat dao"
            # coin dang giam ca ngay chi vi bien dong 1h ngan han).
            #
            # 21/08/2026 (THU xep hang theo %15 PHUT (bt216 cho ket qua
            # backtest tot nhat) nhung LIVE THAT sau ~25 phut cho ty le
            # thang RAT XAU (4W/11L = 26.7%, bao gom chuoi 7 lenh thua lien
            # tiep) - nguoi dung yeu cau REVERT NGAY "Đổi bot qua lại quét
            # 1h". QUAY LAI xep hang theo %1H + dung som ngay khi du
            # M14_TOP3_N coin hop le (dung nhu truoc 18:46).
            # 23/08/2026 (SUA pool theo yeu cau truc tiep nguoi dung "sử
            # dụng bộ lọc mới 5 coin top 1 24h và 2 coin top 1 1h ve xu
            # huong tang"): HOP NHAT 2 bang - top M14_TOP3_N_24H theo %24h
            # (candidates da sap xep san tu get_top_movers()) + top
            # M14_TOP3_N_1H theo %1h (chi trong so con dang tang 24h,
            # giong candidates_24h_positive dung o bang chinh) - khu trung.
            top3_by_24h = candidates[:M14_TOP3_N_24H]
            top3_by_1h = sorted(candidates_24h_positive, key=lambda x: x.get("pcnt_1h", 0),
                                 reverse=True)[:M14_TOP3_N_1H]
            # 23/08/2026 (THEM theo yeu cau truc tiep nguoi dung "thêm log
            # ghi rõ coin đến từ pool 24h hay 1h"): danh dau nguon pool tren
            # chinh dict candidate (dung chung object voi candidates/
            # candidates_24h_positive) de log "Chon coin" phia duoi doc
            # duoc, phuc vu thong ke win rate theo tung bo loc sau nay.
            top3_24h_symbols = {c["symbol"] for c in top3_by_24h}
            top3_1h_symbols = {c["symbol"] for c in top3_by_1h}
            top3_seen = set()
            top3_pool = []
            for c in top3_by_24h + top3_by_1h:
                if c["symbol"] in top3_seen:
                    continue
                top3_seen.add(c["symbol"])
                in_24h = c["symbol"] in top3_24h_symbols
                in_1h = c["symbol"] in top3_1h_symbols
                c["m14_pool_src"] = "24h+1h" if (in_24h and in_1h) else ("24h" if in_24h else "1h")
                top3_pool.append(c)
            top3_items = []
            for c in top3_pool:
                sig = _evaluate_m14_top3_candidate(ex, c)
                if sig is not None:
                    top3_items.append({"candidate": c, "signal": sig})

            with m14_cache_lock:
                m14_scan_cache["items"] = items
                m14_scan_cache["top3_items"] = top3_items
                m14_scan_cache["ts"] = time.time()
            if items:
                log.info("[M14_CACHE] Da lam moi: %d/%d coin dang co tin hieu breakout+ho tro hop le "
                          "(pool = top%d theo 24h + top%d theo 1h, khu trung con %d coin).",
                          len(items), len(pool), M14_TOP_N_24H, M14_TOP_N_1H, len(pool))
            if top3_items:
                log.info("[M14_CACHE_TOP3] Da lam moi: %d/%d coin hop le (pool = top%d theo 24h + "
                          "top%d theo 1h, khu trung con %d coin, khong can breakout).",
                          len(top3_items), len(top3_pool), M14_TOP3_N_24H, M14_TOP3_N_1H, len(top3_pool))
        except Exception as e:
            log.exception("[M14_CACHE] Loi khi lam moi cache quet M14 - thu lai sau %.0fs: %s",
                          M14_CACHE_REFRESH_SEC, e)
        time.sleep(M14_CACHE_REFRESH_SEC)


def _make_scan_fn_m14(tier_name: str, m14_scan_cache: Dict, m14_cache_lock: threading.Lock):
    """Quet RIENG cho M14 (Momentum Breakout, xem giai thich day du tai
    block config M14_* dau file) - 20/08/2026 (CACHE QUET DUNG CHUNG): CHI
    DOC ket qua da tinh san trong m14_scan_cache (lam moi boi _m14_scan_
    cache_worker(), 1 luong DUY NHAT cho ca bot) thay vi tu fetch klines -
    tranh N luong tier14_* trung lap goi API cho CUNG mot nhom top coin."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        # `candidates` da duoc _tier_worker loc san theo cooldown_until/
        # tracked_symbols (xem vong lap chinh) - o day chi can doi chieu
        # symbol nao trong do CON hop le trong cache dung chung.
        allowed_symbols = {c["symbol"] for c in candidates}
        with m14_cache_lock:
            items = list(m14_scan_cache.get("items", []))
        for item in items:
            c = item["candidate"]
            if c["symbol"] not in allowed_symbols:
                continue
            return c, dict(item["signal"])  # copy rieng, tranh 2 luong cung sua chung 1 dict
        return None, None
    return scan_fn


def _make_scan_fn_m14_top3(tier_name: str, m14_scan_cache: Dict, m14_cache_lock: threading.Lock):
    """M14-TOP3 (xem block config M14_TOP3_N dau file): doc m14_scan_
    cache["top3_items"] (lam moi boi _m14_scan_cache_worker(), CHUNG 1
    luong voi co che chinh) - CHI M14_TOP3_N coin dau bang % 24h, KHONG can
    breakout."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        allowed_symbols = {c["symbol"] for c in candidates}
        with m14_cache_lock:
            items = list(m14_scan_cache.get("top3_items", []))
        for item in items:
            c = item["candidate"]
            if c["symbol"] not in allowed_symbols:
                continue
            return c, dict(item["signal"])
        return None, None
    return scan_fn


def _evaluate_top5gain_candidate(ex: Exchange, c: Dict, btc_bullish: bool) -> Optional[Dict]:
    """M_Top5GainerM5 (xem block config TOP5GAIN_* dau file): fetch M5+M15
    cho 1 coin trong top-N-gainer, tra ve tin hieu neu dat CA 3 dieu kien
    (M5 cat len Supertrend, M15 chinh coin dang tang, BTC-M15 dang tang -
    dieu kien BTC kiem tra TRUOC TIEN vi khong ton phi API rieng cho coin)."""
    if TOP5GAIN_REQUIRE_BTC_BULLISH and not btc_bullish:
        return None
    symbol = c["symbol"]
    if symbol in M11_EXCLUDED_SYMBOLS or symbol == "BTCUSDT":
        return None
    try:
        m5_raw = ex.get_klines(symbol, "5", limit=100)
        m5_closed = m5_raw[:-1]
        m15_raw = ex.get_klines(symbol, "15", limit=100)
        m15_closed = m15_raw[:-1]
    except Exception as e:
        log.warning("[TOP5GAIN_CACHE] Khong lay duoc nen cho %s: %s", symbol, e)
        return None
    try:
        sig = evaluate_top5gain(m5_closed, m15_closed)
    except Exception as e:
        log.warning("[TOP5GAIN_CACHE] Loi danh gia tin hieu Top5GainerM5 cho %s: %s", symbol, e)
        return None
    if not sig.get("direction"):
        return None
    log.info("[TOP5GAIN_CACHE] %s (pcnt24h=%.1f%%) -> %s: gia M5 cat len Supertrend, M15 coin+BTC "
              "deu dang tang, entry=%.6g SL=%.6g", symbol, c.get("pcnt", 0) * 100,
              sig["direction"], sig["entry"], sig["sl"])
    return sig


def _top5gain_scan_cache_worker(ex: Exchange, top5gain_scan_cache: Dict, top5gain_cache_lock: threading.Lock):
    """1 luong DUY NHAT (doc lap voi so luong tiertop5gain_* dang chay,
    giong het kien truc _m14_scan_cache_worker()): moi TOP5GAIN_CACHE_
    REFRESH_SEC giay, (1) tinh lai xu huong Supertrend M15 cua BTC (dung
    chung cho ca chu ky), (2) lay top TOP5GAIN_TOP_N coin tang gia 24h manh
    nhat (dung LUON ex.get_top_movers() da co san, cap nhat LIEN TUC - tot
    hon ban backtest chi xep hang 1 lan/ngay), (3) danh gia tung coin, luu
    ket qua vao top5gain_scan_cache["items"] (bao ve boi lock)."""
    while True:
        try:
            btc_m15_raw = ex.get_klines("BTCUSDT", "15", limit=100)
            btc_m15_closed = btc_m15_raw[:-1]
            btc_st15 = _compute_supertrend_series(btc_m15_closed, TOP5GAIN_HTF_SENSITIVITY)
            btc_closes15 = [c["close"] for c in btc_m15_closed]
            btc_bullish = bool(btc_st15) and btc_closes15[-1] > btc_st15[-1]

            candidates = ex.get_top_movers(MIN_24H_TURNOVER_USDT)
            top_n = candidates[:TOP5GAIN_TOP_N]
            items = []
            for c in top_n:
                sig = _evaluate_top5gain_candidate(ex, c, btc_bullish)
                if sig is not None:
                    items.append({"candidate": c, "signal": sig})

            with top5gain_cache_lock:
                top5gain_scan_cache["items"] = items
                top5gain_scan_cache["ts"] = time.time()
                top5gain_scan_cache["top_n_symbols"] = [c["symbol"] for c in top_n]
                top5gain_scan_cache["btc_bullish"] = btc_bullish
            log.info("[TOP5GAIN_CACHE] Da lam moi: top%d gainer=%s | BTC-M15 dang %s | %d/%d coin co tin hieu hop le.",
                      TOP5GAIN_TOP_N, [c["symbol"] for c in top_n],
                      "TANG" if btc_bullish else "GIAM/khong loc duoc", len(items), len(top_n))
        except Exception as e:
            log.exception("[TOP5GAIN_CACHE] Loi khi lam moi cache quet Top5GainerM5 - thu lai sau %.0fs: %s",
                          TOP5GAIN_CACHE_REFRESH_SEC, e)
        time.sleep(TOP5GAIN_CACHE_REFRESH_SEC)


def _make_scan_fn_top5gain(tier_name: str, top5gain_scan_cache: Dict, top5gain_cache_lock: threading.Lock):
    """M_Top5GainerM5 - doc cache dung chung (xem _top5gain_scan_cache_
    worker()), khong tu fetch klines rieng."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        allowed_symbols = {c["symbol"] for c in candidates}
        with top5gain_cache_lock:
            items = list(top5gain_scan_cache.get("items", []))
        for item in items:
            c = item["candidate"]
            if c["symbol"] not in allowed_symbols:
                continue
            return c, dict(item["signal"])
        return None, None
    return scan_fn


def _orderblock_coin_trend_bullish(ex: Exchange, symbol: str, interval: str, factor: float) -> bool:
    """28/08/2026 (loc xu huong M15/H1 CUA CHINH COIN - xem OB_REQUIRE_COIN_
    TREND_NOT_DOWN dau file): fetch nen khung `interval` cho `symbol`, tra ve
    True neu dang Bullish (close > Supertrend Corys/Keltner factor), False
    neu Bearish HOAC khong du/loi du lieu (an toan hon - tu choi entry khi
    khong chac chan thay vi mac dinh cho qua)."""
    try:
        raw = ex.get_klines(symbol, interval, limit=100)
        closed = raw[:-1]
        if len(closed) < 40:
            return False
        st_series = _compute_supertrend_series(closed, factor)
        closes = [c["close"] for c in closed]
        if not st_series:
            return False
        return closes[-1] > st_series[-1]
    except Exception as e:
        log.warning("[ORDERBLOCK_CACHE] Loi kiem tra xu huong %s cho %s: %s", interval, symbol, e)
        return False


def _pearson_corr(xs: List[float], ys: List[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    cov = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    var_x = sum((x - mean_x) ** 2 for x in xs)
    var_y = sum((y - mean_y) ** 2 for y in ys)
    denom = (var_x * var_y) ** 0.5
    return cov / denom if denom > 0 else 0.0


def _orderblock_btc_correlation(ex: Exchange, symbol: str, btc_h1_returns: List[float], lookback: int) -> Optional[float]:
    """29/08/2026 (loc tuong quan voi BTC - xem OB_ENABLE_CORR_RESCUE dau
    file): fetch H1 cho `symbol`, tinh % thay doi (return) tung nen, GHEO
    THEO CHI SO voi return BTC (btc_h1_returns - list theo thu tu cu->moi,
    tinh 1 LAN moi chu ky trong _orderblock_scan_cache_worker(), khong ton
    phi API rieng cho BTC). LUU Y: ex.get_klines() KHONG co truong timestamp
    nen phai canh theo chi so (ca 2 deu fetch GAN NHU CUNG luc, cung
    interval H1, nen cua Bybit deu canh theo moc gio tron - gia dinh hop ly
    la N nen cuoi cung cua ca 2 list trung khop thoi gian). Tra ve he so
    tuong quan Pearson tren `lookback` nen gan nhat. None neu khong du du
    lieu."""
    try:
        raw = ex.get_klines(symbol, "60", limit=lookback + 10)
        closed = raw[:-1]
        if len(closed) < 3:
            return None
        coin_closes = [c["close"] for c in closed]
        coin_rets = [(coin_closes[i] - coin_closes[i - 1]) / coin_closes[i - 1]
                     for i in range(1, len(coin_closes)) if coin_closes[i - 1] > 0]
        n = min(len(coin_rets), len(btc_h1_returns), lookback)
        if n < max(5, int(lookback * 0.7)):
            return None
        return _pearson_corr(coin_rets[-n:], btc_h1_returns[-n:])
    except Exception as e:
        log.warning("[ORDERBLOCK_CACHE] Loi tinh tuong quan BTC cho %s: %s", symbol, e)
        return None


def _evaluate_orderblock_candidate(ex: Exchange, c: Dict, btc_h1_bullish: bool,
                                    btc_h1_returns: Optional[List[float]] = None) -> Optional[Dict]:
    """M_OrderBlockReaction (xem block config OB_* dau file): fetch M5 cho 1
    coin trong top-OB_TOP_N-gainer, tra ve tin hieu neu gia dang phan ung
    (Pattern A hoac B) tai 1 vung Order Block tang con hieu luc. 28/08/2026
    (THEM loc BTC-H1 theo yeu cau truc tiep nguoi dung - xem giai thich day
    du tai OB_BTC_H1_FACTOR dau file): kiem tra BTC H1 TRUOC TIEN (khong ton
    phi API rieng cho coin neu BTC dang bearish). 29/08/2026 (THEM "cuu"
    lenh khi BTC giam - xem OB_ENABLE_CORR_RESCUE dau file): neu BTC dang
    Bearish VA OB_ENABLE_CORR_RESCUE=True, van CHO PHEP tiep tuc NEU coin co
    tuong quan Pearson < OB_CORR_RESCUE_THRESHOLD voi BTC (khong "chay
    theo" BTC giam)."""
    if not btc_h1_bullish:
        if not OB_ENABLE_CORR_RESCUE:
            return None
        symbol_for_corr = c["symbol"]
        corr = _orderblock_btc_correlation(ex, symbol_for_corr, btc_h1_returns or [], OB_CORR_LOOKBACK)
        if corr is None or corr >= OB_CORR_RESCUE_THRESHOLD:
            return None
        log.info("[ORDERBLOCK_CACHE] %s duoc CUU (BTC-H1 giam nhung tuong quan %.2f < nguong %.2f).",
                  symbol_for_corr, corr, OB_CORR_RESCUE_THRESHOLD)
    symbol = c["symbol"]
    if symbol in M11_EXCLUDED_SYMBOLS or symbol == "BTCUSDT":
        return None
    if OB_REQUIRE_COIN_TREND_NOT_DOWN:
        m15_bull = _orderblock_coin_trend_bullish(ex, symbol, "15", OB_COIN_TREND_FACTOR)
        h1_bull = _orderblock_coin_trend_bullish(ex, symbol, "60", OB_COIN_TREND_FACTOR)
        if not m15_bull or not h1_bull:
            return None
    try:
        m5_raw = ex.get_klines(symbol, "5", limit=max(OB_ATR_PERIOD + 50, 300))
        m5_closed = m5_raw[:-1]
    except Exception as e:
        log.warning("[ORDERBLOCK_CACHE] Khong lay duoc nen cho %s: %s", symbol, e)
        return None
    try:
        sig = evaluate_orderblock_reaction(m5_closed)
    except Exception as e:
        log.warning("[ORDERBLOCK_CACHE] Loi danh gia tin hieu OrderBlockReaction cho %s: %s", symbol, e)
        return None
    if not sig.get("direction"):
        return None
    log.info("[ORDERBLOCK_CACHE] %s (pcnt24h=%.1f%%) -> %s: %s, entry=%.6g SL=%.6g",
              symbol, c.get("pcnt", 0) * 100, sig["direction"], sig["pattern"], sig["entry"], sig["sl"])
    return sig


def _orderblock_scan_cache_worker(ex: Exchange, orderblock_scan_cache: Dict, orderblock_cache_lock: threading.Lock):
    """1 luong DUY NHAT (giong het kien truc _top5gain_scan_cache_worker()):
    moi OB_CACHE_REFRESH_SEC giay, (1) tinh xu huong BTC H1 (Corys/Keltner
    factor=OB_BTC_H1_FACTOR - to hop TOT NHAT da kiem chung so voi Classic
    ATR/M15, xem OB_BTC_H1_FACTOR dau file), (2) lay top OB_TOP_N coin tang
    gia 24h manh nhat (ex.get_top_movers(), cap nhat LIEN TUC), (3) danh gia
    tung coin theo M_OrderBlockReaction (CHI khi BTC H1 dang Bullish), luu
    ket qua vao orderblock_scan_cache["items"]."""
    while True:
        try:
            btc_h1_raw = ex.get_klines("BTCUSDT", "60", limit=max(100, OB_CORR_LOOKBACK + 20))
            btc_h1_closed = btc_h1_raw[:-1]
            btc_st_h1 = _compute_supertrend_series(btc_h1_closed, OB_BTC_H1_FACTOR)
            btc_h1_closes = [c["close"] for c in btc_h1_closed]
            btc_h1_bullish = bool(btc_st_h1) and btc_h1_closes[-1] > btc_st_h1[-1]
            # 29/08/2026 (loc tuong quan - xem OB_ENABLE_CORR_RESCUE dau file):
            # tinh % thay doi BTC 1 LAN MOI CHU KY (list theo thu tu cu->moi),
            # dung chung cho toan bo OB_TOP_N coin (tranh ton phi API rieng
            # cho BTC moi coin). ex.get_klines() KHONG co timestamp nen ghep
            # voi coin CHI THEO CHI SO (xem _orderblock_btc_correlation()).
            btc_h1_returns = [(btc_h1_closes[i] - btc_h1_closes[i - 1]) / btc_h1_closes[i - 1]
                               for i in range(1, len(btc_h1_closes)) if btc_h1_closes[i - 1] > 0]

            candidates = ex.get_top_movers(MIN_24H_TURNOVER_USDT)
            if OB_USE_DECLINERS:
                # 29/08/2026 (che do universe DECLINER - xem OB_USE_DECLINERS
                # dau file): lay top OB_TOP_N coin GIAM MANH NHAT 24h, dung
                # DUNG mo hinh sort da dung cho M15_BOTTOM_N (candidates da
                # sap xep giam dan tu get_top_movers(), sort lai TANG DAN
                # roi lay dau bang = giam manh nhat). Van CHI Long (mua khi
                # gia phan ung bat lai tu vung cau).
                top_n = sorted(candidates, key=lambda x: x.get("pcnt", 0))[:OB_TOP_N]
                items = []
                for c in top_n:
                    sig = _evaluate_orderblock_candidate(ex, c, btc_h1_bullish, btc_h1_returns)
                    if sig is not None:
                        items.append({"candidate": c, "signal": sig})
                if OB_LONG_REENTRY_COOLDOWN_SEC > 0:
                    _tnow = time.time()
                    items = [it for it in items
                             if _tnow - _ob_long_last_entry.get(it["candidate"]["symbol"], 0.0)
                             >= OB_LONG_REENTRY_COOLDOWN_SEC]
                with orderblock_cache_lock:
                    orderblock_scan_cache["items"] = items
                    orderblock_scan_cache["ts"] = time.time()
                    orderblock_scan_cache["top_n_symbols"] = [c["symbol"] for c in top_n]
                    orderblock_scan_cache["btc_h1_bullish"] = btc_h1_bullish
                log.info("[ORDERBLOCK_CACHE] Da lam moi: pool=top%d GIAM MANH NHAT 24h gainer=%s | "
                          "BTC-H1 dang %s | %d/%d coin co tin hieu hop le.",
                          OB_TOP_N, [c["symbol"] for c in top_n],
                          "TANG" if btc_h1_bullish else "GIAM/khong loc duoc", len(items), len(top_n))
                time.sleep(OB_CACHE_REFRESH_SEC)
                continue
            top_by_24h = candidates[:OB_TOP_N]
            seen_symbols = {c["symbol"] for c in top_by_24h}
            top_n = list(top_by_24h)
            if OB_TOP_N_1H > 0:
                # 29/08/2026 (HOP NHAT them bang %1h - xem OB_TOP_N_1H dau
                # file, dung DUNG mo hinh M14_TOP3): CHI xet coin VAN dang
                # tang 24h (pcnt>0) khi xep hang theo %1h, tranh chon coin
                # dang giam manh 24h nhung vua nhich len trong 1h gan day.
                candidates_24h_positive = [c for c in candidates if c.get("pcnt", 0) > 0]
                top_by_1h = sorted(candidates_24h_positive, key=lambda x: x.get("pcnt_1h", 0),
                                    reverse=True)[:OB_TOP_N_1H]
                for c in top_by_1h:
                    if c["symbol"] not in seen_symbols:
                        seen_symbols.add(c["symbol"])
                        top_n.append(c)
            if OB_TOP_N_1H_VOLATILE > 0:
                # 29/08/2026 (THEM bo loc "bien dong manh nhat 1h" theo yeu
                # cau truc tiep nguoi dung "thêm bộ lọc top5 biến động mạnh
                # nhất 1h nữa" - xep hang theo |pcnt_1h| (tri tuyet doi, CA
                # tang LAN giam manh, khac OB_TOP_N_1H chi xet TANG), HOP
                # NHAT (khu trung) vao top_n hien co - van CHI Long (mua khi
                # gia phan ung bat lai tu vung cau, ke ca tren coin dang bien
                # dong manh theo chieu giam).
                top_by_volatile_1h = sorted(candidates, key=lambda x: abs(x.get("pcnt_1h", 0)),
                                             reverse=True)[:OB_TOP_N_1H_VOLATILE]
                for c in top_by_volatile_1h:
                    if c["symbol"] not in seen_symbols:
                        seen_symbols.add(c["symbol"])
                        top_n.append(c)
            items = []
            for c in top_n:
                sig = _evaluate_orderblock_candidate(ex, c, btc_h1_bullish, btc_h1_returns)
                if sig is not None:
                    items.append({"candidate": c, "signal": sig})
            n_before_cd = len(items)
            if OB_LONG_REENTRY_COOLDOWN_SEC > 0:
                _tnow = time.time()
                items = [it for it in items
                         if _tnow - _ob_long_last_entry.get(it["candidate"]["symbol"], 0.0)
                         >= OB_LONG_REENTRY_COOLDOWN_SEC]

            with orderblock_cache_lock:
                orderblock_scan_cache["items"] = items
                orderblock_scan_cache["ts"] = time.time()
                orderblock_scan_cache["top_n_symbols"] = [c["symbol"] for c in top_n]
                orderblock_scan_cache["btc_h1_bullish"] = btc_h1_bullish
            if OB_LONG_REENTRY_COOLDOWN_SEC > 0 and n_before_cd != len(items):
                log.info("[ORDERBLOCK_CACHE] cooldown re-entry %.0fh: bo %d/%d tin hieu (coin vua vao lenh).",
                          OB_LONG_REENTRY_COOLDOWN_SEC / 3600, n_before_cd - len(items), n_before_cd)
            pool_desc = f"top{OB_TOP_N} 24h" + (f" + top{OB_TOP_N_1H} 1h (khu trung con {len(top_n)})" if OB_TOP_N_1H > 0 else "")
            log.info("[ORDERBLOCK_CACHE] Da lam moi: pool=%s gainer=%s | BTC-H1 dang %s | %d/%d coin co tin hieu hop le.",
                      pool_desc, [c["symbol"] for c in top_n],
                      "TANG" if btc_h1_bullish else "GIAM/khong loc duoc", len(items), len(top_n))
        except Exception as e:
            log.exception("[ORDERBLOCK_CACHE] Loi khi lam moi cache quet OrderBlockReaction - thu lai sau %.0fs: %s",
                          OB_CACHE_REFRESH_SEC, e)
        time.sleep(OB_CACHE_REFRESH_SEC)


def _count_orderblock_positions_with_profit_r(ex: Exchange, min_r: float) -> int:
    """28/08/2026 (co che slot bonus - xem OB_SLOTS_BONUS_MAX dau file):
    quet TOAN BO file trang thai cycle cua tierorderblock_1..(OB_SLOTS+
    OB_SLOTS_BONUS_MAX), dem so lenh dang mo co loi nhuan noi (chua chot,
    tinh tu gia hien tai qua ex.get_last_price() - nhe hon fetch klines) >=
    min_r. Dung ket qua nay de quyet dinh cac slot BONUS co duoc phep mo
    lenh MOI hay khong."""
    count = 0
    total_slots = OB_SLOTS + OB_SLOTS_BONUS_MAX
    for i in range(1, total_slots + 1):
        st = _load_cycle_state(f"tierorderblock_{i}")
        if not st or st.get("trail_style") != "orderblock_m5":
            continue
        symbol = st.get("symbol")
        entry = st.get("entry")
        risk_per_unit = st.get("risk_per_unit")
        if not symbol or not entry or not risk_per_unit or risk_per_unit <= 0:
            continue
        try:
            last_price = ex.get_last_price(symbol)
        except Exception as e:
            log.warning("[ORDERBLOCK_BONUS] Khong lay duoc gia hien tai cho %s: %s", symbol, e)
            continue
        profit_r = (last_price - entry) / risk_per_unit
        if profit_r >= min_r:
            count += 1
    return count


def _orderblock_bonus_gate_worker(ex: Exchange, orderblock_scan_cache: Dict, orderblock_cache_lock: threading.Lock):
    """28/08/2026 (co che slot bonus - xem OB_SLOTS_BONUS_MAX dau file): 1
    luong DUY NHAT, lam moi so luong lenh OB dang mo dat >=OB_BONUS_TRIGGER_R
    moi OB_BONUS_CHECK_REFRESH_SEC giay (nhanh hon nhieu so voi OB_CACHE_
    REFRESH_SEC 900s - can phan ung kip khi lenh vua dat 3R de mo khoa slot
    moi). CHI chay khi OB_SLOTS_BONUS_MAX>0 (khong ton phi neu khong dung
    tinh nang nay, vd tren DEMO)."""
    if OB_SLOTS_BONUS_MAX <= 0:
        return
    while True:
        try:
            qualifying = _count_orderblock_positions_with_profit_r(ex, OB_BONUS_TRIGGER_R)
            with orderblock_cache_lock:
                orderblock_scan_cache["bonus_qualifying_count"] = qualifying
            log.info("[ORDERBLOCK_BONUS] Da lam moi: %d lenh dang mo dat >=%.1fR -> mo khoa %d/%d slot bonus.",
                      qualifying, OB_BONUS_TRIGGER_R, min(qualifying, OB_SLOTS_BONUS_MAX), OB_SLOTS_BONUS_MAX)
        except Exception as e:
            log.exception("[ORDERBLOCK_BONUS] Loi khi kiem tra slot bonus - thu lai sau %.0fs: %s",
                          OB_BONUS_CHECK_REFRESH_SEC, e)
        time.sleep(OB_BONUS_CHECK_REFRESH_SEC)


def _tracked_symbols_from_cycle_states() -> set:
    """29/08/2026 (co che quan ly vi the mo coi - xem OB_ORPHAN_CHECK_
    REFRESH_SEC dau file): doc TOAN BO file cycle_state_*.json (moi tier,
    moi chien luoc - xem _cycle_state_path()) dang ton tai tren dia, tra ve
    tap hop symbol dang duoc MOT tier BAT KY quan ly. Doc truc tiep tu FILE
    (khong qua bien nho trong tung thread) de dung duoc tu 1 thread DOC LAP
    khong co quyen truy cap tracked_symbols noi bo cua cac _tier_worker()."""
    base, ext = os.path.splitext(CYCLE_STATE_FILE)
    tracked = set()
    for path in glob.glob(f"{base}_*{ext}"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                st = json.load(f)
            sym = st.get("symbol")
            if sym:
                tracked.add(sym)
        except Exception:
            continue
    return tracked


_orphan_alerted_symbols: set = set()


def _manage_orphan_position(ex: Exchange, p: Dict):
    """29/08/2026 (theo yeu cau truc tiep nguoi dung, sau su co HNTUSDT THAT
    tren LIVE): ban dau tu dong dat/siet SL cho vi the mo coi. 01/09/2026 (BO
    HOAN TOAN hanh vi tu dat/siet SL - theo yeu cau truc tiep nguoi dung
    "NẾU KHÔNG PHẢI LỆNH BOT MỞ THÌ BOT KHÔNG ĐƯỢC LIÊN QUAN TỚI LỆNH ĐÓ", sau
    khi phat hien THAT: bo loc "symbol bot tung mo trong 7 ngay" KHONG DU -
    0GUSDT la coin bot giao dich lien tuc nen van bi coi la "co the cua bot",
    dan toi bot tu dat/siet SL 3 LAN len 1 lenh TAY cua nguoi dung, gay LO
    THAT ~$13 do SL bi cham som hon y dinh cua nguoi dung). GIO CHI con canh
    bao Telegram/log 1 LAN cho moi symbol (xem _orphan_alerted_symbols, reset
    khi vi the do khong con la mo coi nua) - TUYET DOI KHONG dat/sua/huy bat
    ky lenh nao tren vi the nay, du la vi the cua chinh bot bi mat theo doi
    do restart/crash hay lenh tay nguoi dung. Nguoi dung tu quyet dinh dong/
    giu/dieu chinh SL thu cong."""
    symbol = p["symbol"]
    qty = float(p.get("size", 0))
    entry = float(p.get("avgPrice", 0))
    if qty <= 0:
        return
    if symbol in _orphan_alerted_symbols:
        return
    _orphan_alerted_symbols.add(symbol)
    upnl = p.get("unrealisedPnl", "?")
    log.warning("[ORPHAN_MANAGER][%s] Vi the MO COI (khong do tier nao quan ly, side=%s qty=%s entry=%s "
                "unrealisedPnl=%s) - CHI canh bao, KHONG tu dong dat/sua SL/dong lenh (theo yeu cau nguoi dung).",
                symbol, p.get("side"), qty, entry, upnl)
    send_discord(f"⚠️ [{symbol}] Phat hien vi the mo coi (side={p.get('side')} qty={qty:g} entry={entry:g} "
                  f"PnL nổi={upnl}) - bot KHONG tu dong can thiep, ban tu kiem tra/dat SL/dong lenh THU CONG neu can.")


def _orphan_position_manager_worker(ex: Exchange):
    """29/08/2026 (theo yeu cau truc tiep nguoi dung "nếu có bất cứ lệnh mồ
    côi nào thì bot cũng tính và áp dụng công thức này vào liền... lệnh luôn
    phải có sl" - sau su co HNTUSDT thuc te tren LIVE: 3 lan bot bi restart
    ngoai y muon lam mat lien ket theo doi 1 vi the dang lai ~5R, khong ai
    tiep tuc siet SL. Xem OB_ORPHAN_CHECK_REFRESH_SEC dau file): 1 luong DUY
    NHAT, moi OB_ORPHAN_CHECK_REFRESH_SEC giay, quet TOAN BO vi the THAT tren
    san (ca 2 chieu Buy/Sell), so voi tap symbol dang duoc quan ly (xem
    _tracked_symbols_from_cycle_states()) - vi the KHONG nam trong tap nay se
    duoc _manage_orphan_position() xu ly. Day la LUOI AN TOAN BO SUNG, KHONG
    thay the co che resume/theo doi binh thuong cua tung tier.
    01/09/2026 (SUA LAN 2 theo yeu cau truc tiep nguoi dung, sau khi phat
    hien THAT bot van tu dat/siet SL 3 lan len 1 lenh TAY nguoi dung tren
    0GUSDT du da co bo loc "symbol tung mo trong 7 ngay" - 0GUSDT la coin bot
    giao dich lien tuc nen bo loc do KHONG DU): BO HOAN TOAN moi hanh dong
    dat/sua lenh trong _manage_orphan_position() - GIO chi con CANH BAO 1 LAN
    cho MOI symbol mo coi (xem _orphan_alerted_symbols), khong phan biet
    "symbol bot tung mo" hay khong nua vi khong con hanh dong nao can loc ca.
    Don _orphan_alerted_symbols cho symbol khong con mo coi (da duoc quan ly
    lai hoac da dong) de lan sau neu lai mo coi se canh bao lai."""
    while True:
        try:
            tracked = _tracked_symbols_from_cycle_states()
            positions = ex.session.get_positions(category="linear", settleCoin="USDT")["result"]["list"]
            open_positions = [p for p in positions if float(p.get("size", 0)) > 0]
            orphan_symbols_now = set()
            for p in open_positions:
                sym = p["symbol"]
                if sym in tracked:
                    continue
                orphan_symbols_now.add(sym)
                _manage_orphan_position(ex, p)
            _orphan_alerted_symbols.intersection_update(orphan_symbols_now)
        except Exception as e:
            log.exception("[ORPHAN_MANAGER] Loi khi quet vi the mo coi - thu lai sau %.0fs: %s",
                          OB_ORPHAN_CHECK_REFRESH_SEC, e)
        time.sleep(OB_ORPHAN_CHECK_REFRESH_SEC)


def _make_scan_fn_orderblock(tier_name: str, orderblock_scan_cache: Dict, orderblock_cache_lock: threading.Lock):
    """M_OrderBlockReaction - doc cache dung chung (xem
    _orderblock_scan_cache_worker()), khong tu fetch klines rieng. 28/08/2026
    (co che slot bonus): neu tier_name la slot BONUS (slot_num > OB_SLOTS),
    CHI cho phep mo lenh MOI khi so lenh OB dang mo dat >=OB_BONUS_TRIGGER_R
    (doc tu orderblock_scan_cache["bonus_qualifying_count"], lam moi boi
    _orderblock_bonus_gate_worker()) >= bonus_index cua chinh slot nay (vd
    slot thu OB_SLOTS+2 can >=2 lenh dang dat 3R moi duoc mo)."""
    slot_num = int(tier_name.split("_")[1])
    bonus_index = slot_num - OB_SLOTS  # <=0 nghia la slot GOC, luon duoc phep

    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        if bonus_index > 0:
            with orderblock_cache_lock:
                qualifying = orderblock_scan_cache.get("bonus_qualifying_count", 0)
            if qualifying < bonus_index:
                return None, None
        allowed_symbols = {c["symbol"] for c in candidates}
        with orderblock_cache_lock:
            items = list(orderblock_scan_cache.get("items", []))
        for item in items:
            c = item["candidate"]
            if c["symbol"] not in allowed_symbols:
                continue
            return c, dict(item["signal"])
        return None, None
    return scan_fn


def _h1_trendline_break_age_hours(h1_bars: List[Dict], swing_l: int = 3) -> int:
    """So gio ke tu lan GAY TRENDLINE DAY gan nhat tren H1.
    Trendline day = duong noi 2 swing-low DA XAC NHAN gan nhat. Chi tinh la
    'gay' khi duong do di ngang/di len (slope >= 0) va nen dong ('close') nam
    DUOI duong keo dai. Tra 9999 neu chua tung gay / khong du du lieu.
    h1_bars: list {high, low, close, ...} theo THU TU TANG DAN, DA DONG.
    (Port tu smc_structure.structure_timeline - da walk-forward 24 thang.)"""
    n = len(h1_bars)
    if n < swing_l * 2 + 6:
        return 9999
    lows_seq: List[tuple] = []          # (idx, price) cac pivot-low, chua loc theo thoi diem xac nhan
    for i in range(swing_l, n - swing_l):
        lo = h1_bars[i]["low"]
        if all(h1_bars[i - k]["low"] > lo for k in range(1, swing_l + 1)) and \
           all(h1_bars[i + k]["low"] > lo for k in range(1, swing_l + 1)):
            lows_seq.append((i, lo))
    if len(lows_seq) < 2:
        return 9999
    last_break = -1
    pj = 0
    confirmed: List[tuple] = []
    for cur in range(n):
        while pj < len(lows_seq) and lows_seq[pj][0] + swing_l <= cur:
            confirmed.append(lows_seq[pj]); pj += 1
        if len(confirmed) >= 2:
            (i1, p1), (i2, p2) = confirmed[-2], confirmed[-1]
            if i2 > i1:
                slope = (p2 - p1) / (i2 - i1)
                proj = p2 + slope * (cur - i2)
                if slope >= 0.0 and cur > i2 and h1_bars[cur]["close"] < proj:
                    last_break = cur
    if last_break < 0:
        return 9999
    return (n - 1) - last_break


def _h1_bull_break_age_hours(h1_bars: List[Dict], swing_l: int = 3) -> int:
    """So gio ke tu lan PHA VO CAU TRUC GIAM gan nhat tren H1 = nen dong ('close')
    VUOT LEN tren swing-high da xac nhan gan nhat dang duoc 'giu' (bull BOS/CHoCH).
    Dung de TRANH short coin vua dao chieu len (ngay squeeze kieu 05/09).
    Tra 9999 neu chua tung / khong du du lieu. h1_bars: TANG DAN, DA DONG.
    (Port tu smc_structure.structure_timeline - da backtest/walk-forward 24 thang.)"""
    n = len(h1_bars)
    if n < swing_l * 2 + 6:
        return 9999
    highs: List[tuple] = []
    for i in range(swing_l, n - swing_l):
        hi = h1_bars[i]["high"]
        if all(h1_bars[i - k]["high"] < hi for k in range(1, swing_l + 1)) and \
           all(h1_bars[i + k]["high"] < hi for k in range(1, swing_l + 1)):
            highs.append((i, hi))
    if not highs:
        return 9999
    last_break = -1
    pj = 0
    ref_h: Optional[float] = None
    for cur in range(n):
        while pj < len(highs) and highs[pj][0] + swing_l <= cur:
            ref_h = highs[pj][1]; pj += 1
        if ref_h is not None and h1_bars[cur]["close"] > ref_h:
            last_break = cur
            ref_h = None
    if last_break < 0:
        return 9999
    return (n - 1) - last_break


def _ob_short_structure_gate(ex: Exchange, symbol: str, tag: str,
                             require_tl: bool, tl_max_age: int,
                             reject_bull: bool, bull_max_age: int) -> bool:
    """Fetch H1 1 LAN va kiem tra bo loc cau truc cho 1 nhanh SHORT.
    Tra True neu DUOC PHEP vao lenh, False neu bi tu choi (da log ly do).
    tag = "ORDERBLOCK_SHORT_CACHE" hoac "ORDERBLOCK_SHORT2_CACHE"."""
    if not (require_tl or reject_bull):
        return True
    try:
        h1_raw = ex.get_klines(symbol, "60", limit=OB_SHORT_TL_H1_BARS)
        h1_closed = h1_raw[:-1]
    except Exception as e:
        log.warning("[%s] %s: khong lay duoc H1 (%s) - BO QUA tin hieu", tag, symbol, e)
        return False
    if require_tl:
        try:
            tl_age = _h1_trendline_break_age_hours(h1_closed, OB_SHORT_TL_SWING_L)
        except Exception as e:
            log.warning("[%s] %s: loi tinh trendline day H1 (%s) - BO QUA", tag, symbol, e)
            return False
        if tl_age > tl_max_age:
            log.info("[%s] %s: bo qua - chua GAY trendline day H1 trong %dh (age=%s)",
                      tag, symbol, tl_max_age, ("9999+" if tl_age >= 9999 else tl_age))
            return False
    if reject_bull:
        try:
            bb_age = _h1_bull_break_age_hours(h1_closed, OB_SHORT_TL_SWING_L)
        except Exception as e:
            log.warning("[%s] %s: loi tinh bull-break H1 (%s) - BO QUA", tag, symbol, e)
            return False
        if bb_age <= bull_max_age:
            log.info("[%s] %s: bo qua - VUA PHA VO cau truc giam H1 (bull break %sh truoc, nguong %dh)",
                      tag, symbol, bb_age, bull_max_age)
            return False
    return True


def _evaluate_orderblock_short_candidate(ex: Exchange, c: Dict, btc_h1_bearish: bool) -> Optional[Dict]:
    """M_OrderBlockShort (xem block config OB_SHORT_* dau file): fetch M5 cho
    1 coin trong top-OB_SHORT_TOP_N-decliner, tra ve tin hieu neu gia dang
    phan ung (Pattern A_short hoac B_short) tai 1 vung Order Block khang cu
    con hieu luc. Mirror _evaluate_orderblock_candidate() nhung KHONG co co
    che "cuu" bang tuong quan (backtest xac nhan co che do LAM HAI ben short -
    xem OB_SHORT_* dau file) - MAC DINH bat buoc BTC-H1 dang Bearish (tat qua
    OB_SHORT_REQUIRE_BTC_BEARISH=false)."""
    if OB_SHORT_REQUIRE_BTC_BEARISH and not btc_h1_bearish:
        return None
    symbol = c["symbol"]
    if symbol in M11_EXCLUDED_SYMBOLS or symbol == "BTCUSDT":
        return None
    try:
        m5_raw = ex.get_klines(symbol, "5", limit=max(OB_ATR_PERIOD + 50, 300))
        m5_closed = m5_raw[:-1]
    except Exception as e:
        log.warning("[ORDERBLOCK_SHORT_CACHE] Khong lay duoc nen cho %s: %s", symbol, e)
        return None
    try:
        sig = evaluate_orderblock_reaction_short(m5_closed)
    except Exception as e:
        log.warning("[ORDERBLOCK_SHORT_CACHE] Loi danh gia tin hieu OrderBlockShort cho %s: %s", symbol, e)
        return None
    if not sig.get("direction"):
        return None
    # Bo loc CAU TRUC H1: (a) phai co GAY TRENDLINE DAY gan day, (b) KHONG vua
    # PHA VO cau truc giam len tren. Fetch H1 1 LAN, chi khi da co tin hieu M5.
    if not _ob_short_structure_gate(ex, symbol, "ORDERBLOCK_SHORT_CACHE",
                                    OB_SHORT_REQUIRE_TL_BREAK, OB_SHORT_TL_BREAK_MAX_AGE_H,
                                    OB_SHORT_REJECT_BULL_BREAK, OB_SHORT_BULL_BREAK_MAX_AGE_H):
        return None
    if OB_SHORT_FIXED_RR_ENABLE:
        sig = _apply_short_fixed_rr(sig)
    log.info("[ORDERBLOCK_SHORT_CACHE] %s (pcnt24h=%.1f%%) -> %s: %s, entry=%.6g SL=%.6g%s",
              symbol, c.get("pcnt", 0) * 100, sig["direction"], sig["pattern"], sig["entry"], sig["sl"],
              " [FIXED_RR_1:1]" if OB_SHORT_FIXED_RR_ENABLE else "")
    return sig


def _evaluate_orderblock_short2_candidate(ex: Exchange, c: Dict, btc_h1_bearish: bool) -> Optional[Dict]:
    """NHANH SHORT THU 2 (tierobshort2) - giong _evaluate_orderblock_short_candidate
    nhung dung tham so OB_SHORT2_* (zone rieng, risk rieng, bo loc cau truc rieng)."""
    if OB_SHORT2_REQUIRE_BTC_BEARISH and not btc_h1_bearish:
        return None
    symbol = c["symbol"]
    if symbol in M11_EXCLUDED_SYMBOLS or symbol == "BTCUSDT":
        return None
    try:
        m5_raw = ex.get_klines(symbol, "5", limit=max(OB_ATR_PERIOD + 50, 300))
        m5_closed = m5_raw[:-1]
    except Exception as e:
        log.warning("[ORDERBLOCK_SHORT2_CACHE] Khong lay duoc nen cho %s: %s", symbol, e)
        return None
    try:
        sig = evaluate_orderblock_reaction_short(m5_closed, OB_SHORT2_ZONE_MIN_PCT)
    except Exception as e:
        log.warning("[ORDERBLOCK_SHORT2_CACHE] Loi danh gia tin hieu cho %s: %s", symbol, e)
        return None
    if not sig.get("direction"):
        return None
    if not _ob_short_structure_gate(ex, symbol, "ORDERBLOCK_SHORT2_CACHE",
                                    OB_SHORT2_REQUIRE_TL_BREAK, OB_SHORT2_TL_BREAK_MAX_AGE_H,
                                    OB_SHORT2_REJECT_BULL_BREAK, OB_SHORT2_BULL_BREAK_MAX_AGE_H):
        return None
    sig["max_risk_usd"] = OB_SHORT2_TARGET_RISK_USD
    if OB_SHORT_FIXED_RR_ENABLE:
        sig = _apply_short_fixed_rr(sig)
    log.info("[ORDERBLOCK_SHORT2_CACHE] %s (pcnt24h=%.1f%%) -> %s: %s, entry=%.6g SL=%.6g%s",
              symbol, c.get("pcnt", 0) * 100, sig["direction"], sig["pattern"], sig["entry"], sig["sl"],
              " [FIXED_RR_1:1]" if OB_SHORT_FIXED_RR_ENABLE else "")
    return sig


def _orderblock_short_scan_cache_worker(ex: Exchange, orderblock_short_scan_cache: Dict,
                                         orderblock_short_cache_lock: threading.Lock):
    """1 luong DUY NHAT (mirror _orderblock_scan_cache_worker()): moi
    OB_CACHE_REFRESH_SEC giay (dung CHUNG nhip voi ban Long - 2 luong nay
    KHONG canh tranh nhau vi moi luong tu fetch klines rieng cho tap coin
    khac nhau), (1) tinh xu huong BTC H1 (factor=OB_BTC_H1_FACTOR, DUNG CHUNG
    voi Long), (2) lay top OB_SHORT_TOP_N coin GIAM MANH NHAT 24h (nguoc
    huong voi ban Long), (3) danh gia tung coin theo M_OrderBlockShort (CHI
    khi BTC H1 dang Bearish, KHONG co rescue), luu ket qua vao
    orderblock_short_scan_cache["items"]."""
    while True:
        try:
            btc_h1_raw = ex.get_klines("BTCUSDT", "60", limit=100)
            btc_h1_closed = btc_h1_raw[:-1]
            btc_st_h1 = _compute_supertrend_series(btc_h1_closed, OB_BTC_H1_FACTOR)
            btc_h1_closes = [c["close"] for c in btc_h1_closed]
            btc_h1_bearish = bool(btc_st_h1) and btc_h1_closes[-1] < btc_st_h1[-1]

            candidates = ex.get_top_movers(MIN_24H_TURNOVER_USDT)
            # sort TANG DAN theo pcnt 24h roi lay dai rank [RANK_LO..RANK_HI]
            # (1 = giam manh nhat). Bo rank 1..RANK_LO-1 vi walk-forward 6 thang
            # cho thay khong co edge o do (xem chu thich OB_SHORT_RANK_LO dau file).
            _decliners = sorted(candidates, key=lambda x: x.get("pcnt", 0))
            top_n = _decliners[OB_SHORT_RANK_LO - 1:OB_SHORT_RANK_HI]
            items = []
            for c in top_n:
                sig = _evaluate_orderblock_short_candidate(ex, c, btc_h1_bearish)
                if sig is not None:
                    items.append({"candidate": c, "signal": sig})

            with orderblock_short_cache_lock:
                orderblock_short_scan_cache["items"] = items
                orderblock_short_scan_cache["ts"] = time.time()
                orderblock_short_scan_cache["top_n_symbols"] = [c["symbol"] for c in top_n]
                orderblock_short_scan_cache["btc_h1_bearish"] = btc_h1_bearish
            log.info("[ORDERBLOCK_SHORT_CACHE] Da lam moi: pool=rank%d-%d GIAM MANH NHAT 24h decliner=%s | "
                      "BTC-H1 dang %s | %d/%d coin co tin hieu hop le.",
                      OB_SHORT_RANK_LO, OB_SHORT_RANK_HI, [c["symbol"] for c in top_n],
                      ("GIAM" if btc_h1_bearish else
                       ("TANG (loc BTC TAT)" if not OB_SHORT_REQUIRE_BTC_BEARISH else "TANG/khong loc duoc")),
                      len(items), len(top_n))
        except Exception as e:
            log.exception("[ORDERBLOCK_SHORT_CACHE] Loi khi lam moi cache quet OrderBlockShort - thu lai sau %.0fs: %s",
                          OB_CACHE_REFRESH_SEC, e)
        time.sleep(OB_CACHE_REFRESH_SEC)


def _count_orderblock_short_positions_with_profit_r(ex: Exchange, min_r: float) -> int:
    """Mirror _count_orderblock_positions_with_profit_r() cho tierobshort_1..
    (OB_SHORT_SLOTS+OB_SHORT_SLOTS_BONUS_MAX): dem so lenh Short dang mo co
    loi nhuan noi (chua chot) >= min_r. Vi Short luon co direction1="Sell",
    loi nhuan = (entry - gia hien tai) - KHONG can d_sign chung nhu ham goc."""
    count = 0
    total_slots = OB_SHORT_SLOTS + OB_SHORT_SLOTS_BONUS_MAX
    for i in range(1, total_slots + 1):
        st = _load_cycle_state(f"tierobshort_{i}")
        if not st or st.get("trail_style") != "orderblock_m5":
            continue
        symbol = st.get("symbol")
        entry = st.get("entry")
        risk_per_unit = st.get("risk_per_unit")
        if not symbol or not entry or not risk_per_unit or risk_per_unit <= 0:
            continue
        try:
            last_price = ex.get_last_price(symbol)
        except Exception as e:
            log.warning("[ORDERBLOCK_SHORT_BONUS] Khong lay duoc gia hien tai cho %s: %s", symbol, e)
            continue
        profit_r = (entry - last_price) / risk_per_unit
        if profit_r >= min_r:
            count += 1
    return count


def _count_orderblock_short_positions_with_locked_profit_sl() -> int:
    """Dem so lenh Short dang mo co SL DA doi ve muc KHOA LOI DUONG
    (sl < entry -> (entry-sl)/risk > 0 -> vi the khong the lo nua).
    Doc tu state file, KHONG goi API."""
    count = 0
    total_slots = OB_SHORT_SLOTS + OB_SHORT_SLOTS_BONUS_MAX
    for i in range(1, total_slots + 1):
        st = _load_cycle_state(f"tierobshort_{i}")
        if not st or st.get("trail_style") != "orderblock_m5":
            continue
        entry = st.get("entry"); sl = st.get("sl"); rpu = st.get("risk_per_unit")
        if not entry or not sl or not rpu or rpu <= 0:
            continue
        if (entry - sl) / rpu > 0.001:      # Short: entry > sl => loi da khoa
            count += 1
    return count


def _orderblock_short_bonus_gate_worker(ex: Exchange, orderblock_short_scan_cache: Dict,
                                         orderblock_short_cache_lock: threading.Lock):
    """Mirror _orderblock_bonus_gate_worker(): lam moi so luong lenh Short
    dang mo dat >=OB_SHORT_BONUS_TRIGGER_R moi OB_BONUS_CHECK_REFRESH_SEC
    giay (dung CHUNG nhip voi ban Long). CHI chay khi OB_SHORT_SLOTS_BONUS_
    MAX>0."""
    if OB_SHORT_SLOTS_BONUS_MAX <= 0:
        return
    while True:
        try:
            if OB_SHORT_BONUS_ON_LOCKED_SL:
                qualifying = _count_orderblock_short_positions_with_locked_profit_sl()
                crit = "SL da khoa loi duong"
            else:
                qualifying = _count_orderblock_short_positions_with_profit_r(ex, OB_SHORT_BONUS_TRIGGER_R)
                crit = f">={OB_SHORT_BONUS_TRIGGER_R:.1f}R loi noi"
            with orderblock_short_cache_lock:
                orderblock_short_scan_cache["bonus_qualifying_count"] = qualifying
            log.info("[ORDERBLOCK_SHORT_BONUS] Da lam moi: %d lenh (%s) -> mo khoa %d/%d slot bonus.",
                      qualifying, crit, min(qualifying, OB_SHORT_SLOTS_BONUS_MAX), OB_SHORT_SLOTS_BONUS_MAX)
        except Exception as e:
            log.exception("[ORDERBLOCK_SHORT_BONUS] Loi khi kiem tra slot bonus - thu lai sau %.0fs: %s",
                          OB_BONUS_CHECK_REFRESH_SEC, e)
        time.sleep(OB_BONUS_CHECK_REFRESH_SEC)


def _make_scan_fn_ob_short(tier_name: str, orderblock_short_scan_cache: Dict,
                            orderblock_short_cache_lock: threading.Lock):
    """Mirror _make_scan_fn_orderblock() cho tierobshort - doc cache dung
    chung, ap dung dung co che slot bonus (slot_num > OB_SHORT_SLOTS can du
    so lenh dang dat OB_SHORT_BONUS_TRIGGER_R)."""
    slot_num = int(tier_name.split("_")[1])
    bonus_index = slot_num - OB_SHORT_SLOTS  # <=0 nghia la slot GOC, luon duoc phep

    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        if bonus_index > 0:
            with orderblock_short_cache_lock:
                qualifying = orderblock_short_scan_cache.get("bonus_qualifying_count", 0)
            if qualifying < bonus_index:
                return None, None
        allowed_symbols = {c["symbol"] for c in candidates}
        with orderblock_short_cache_lock:
            items = list(orderblock_short_scan_cache.get("items", []))
        for item in items:
            c = item["candidate"]
            if c["symbol"] not in allowed_symbols:
                continue
            return c, dict(item["signal"])
        return None, None
    return scan_fn


# ===== NHANH SHORT THU 2 (tierobshort2) - ban song song, tham so OB_SHORT2_* =====
def _orderblock_short2_scan_cache_worker(ex: Exchange, cache: Dict, lock: threading.Lock):
    """Giong _orderblock_short_scan_cache_worker nhung dai rank OB_SHORT2_RANK_LO..HI
    va danh gia bang _evaluate_orderblock_short2_candidate."""
    while True:
        try:
            btc_h1_raw = ex.get_klines("BTCUSDT", "60", limit=100)
            btc_h1_closed = btc_h1_raw[:-1]
            btc_st_h1 = _compute_supertrend_series(btc_h1_closed, OB_BTC_H1_FACTOR)
            btc_h1_closes = [c["close"] for c in btc_h1_closed]
            btc_h1_bearish = bool(btc_st_h1) and btc_h1_closes[-1] < btc_st_h1[-1]

            candidates = ex.get_top_movers(MIN_24H_TURNOVER_USDT)
            _decliners = sorted(candidates, key=lambda x: x.get("pcnt", 0))
            top_n = _decliners[OB_SHORT2_RANK_LO - 1:OB_SHORT2_RANK_HI]
            items = []
            for c in top_n:
                sig = _evaluate_orderblock_short2_candidate(ex, c, btc_h1_bearish)
                if sig is not None:
                    items.append({"candidate": c, "signal": sig})
            with lock:
                cache["items"] = items
                cache["ts"] = time.time()
                cache["top_n_symbols"] = [c["symbol"] for c in top_n]
                cache["btc_h1_bearish"] = btc_h1_bearish
            log.info("[ORDERBLOCK_SHORT2_CACHE] Da lam moi: pool=rank%d-%d (%d coin) | BTC-H1 %s | %d/%d co tin hieu.",
                      OB_SHORT2_RANK_LO, OB_SHORT2_RANK_HI, len(top_n),
                      ("GIAM" if btc_h1_bearish else "TANG (loc BTC TAT)" if not OB_SHORT2_REQUIRE_BTC_BEARISH else "TANG"),
                      len(items), len(top_n))
        except Exception as e:
            log.exception("[ORDERBLOCK_SHORT2_CACHE] Loi lam moi cache - thu lai sau %.0fs: %s", OB_CACHE_REFRESH_SEC, e)
        time.sleep(OB_CACHE_REFRESH_SEC)


def _count_orderblock_short2_positions_with_locked_profit_sl() -> int:
    count = 0
    for i in range(1, OB_SHORT2_SLOTS + OB_SHORT2_SLOTS_BONUS_MAX + 1):
        st = _load_cycle_state(f"tierobshort2_{i}")
        if not st or st.get("trail_style") != "orderblock_m5":
            continue
        entry = st.get("entry"); sl = st.get("sl"); rpu = st.get("risk_per_unit")
        if not entry or not sl or not rpu or rpu <= 0:
            continue
        if (entry - sl) / rpu > 0.001:
            count += 1
    return count


def _count_orderblock_short2_positions_with_profit_r(ex: Exchange, min_r: float) -> int:
    count = 0
    for i in range(1, OB_SHORT2_SLOTS + OB_SHORT2_SLOTS_BONUS_MAX + 1):
        st = _load_cycle_state(f"tierobshort2_{i}")
        if not st or st.get("trail_style") != "orderblock_m5":
            continue
        symbol = st.get("symbol"); entry = st.get("entry"); rpu = st.get("risk_per_unit")
        if not symbol or not entry or not rpu or rpu <= 0:
            continue
        try:
            last_price = ex.get_last_price(symbol)
        except Exception as e:
            log.warning("[ORDERBLOCK_SHORT2_BONUS] Khong lay duoc gia %s: %s", symbol, e)
            continue
        if (entry - last_price) / rpu >= min_r:
            count += 1
    return count


def _orderblock_short2_bonus_gate_worker(ex: Exchange, cache: Dict, lock: threading.Lock):
    if OB_SHORT2_SLOTS_BONUS_MAX <= 0:
        return
    while True:
        try:
            if OB_SHORT2_BONUS_ON_LOCKED_SL:
                qualifying = _count_orderblock_short2_positions_with_locked_profit_sl()
                crit = "SL da khoa loi duong"
            else:
                qualifying = _count_orderblock_short2_positions_with_profit_r(ex, OB_SHORT2_BONUS_TRIGGER_R)
                crit = f">={OB_SHORT2_BONUS_TRIGGER_R:.1f}R loi noi"
            with lock:
                cache["bonus_qualifying_count"] = qualifying
            log.info("[ORDERBLOCK_SHORT2_BONUS] %d lenh (%s) -> mo khoa %d/%d slot bonus.",
                      qualifying, crit, min(qualifying, OB_SHORT2_SLOTS_BONUS_MAX), OB_SHORT2_SLOTS_BONUS_MAX)
        except Exception as e:
            log.exception("[ORDERBLOCK_SHORT2_BONUS] Loi - thu lai sau %.0fs: %s", OB_BONUS_CHECK_REFRESH_SEC, e)
        time.sleep(OB_BONUS_CHECK_REFRESH_SEC)


def _make_scan_fn_ob_short2(tier_name: str, cache: Dict, lock: threading.Lock):
    slot_num = int(tier_name.split("_")[1])
    bonus_index = slot_num - OB_SHORT2_SLOTS

    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        if bonus_index > 0:
            with lock:
                qualifying = cache.get("bonus_qualifying_count", 0)
            if qualifying < bonus_index:
                return None, None
        allowed_symbols = {c["symbol"] for c in candidates}
        with lock:
            items = list(cache.get("items", []))
        for item in items:
            c = item["candidate"]
            if c["symbol"] not in allowed_symbols:
                continue
            return c, dict(item["signal"])
        return None, None
    return scan_fn


def _evaluate_m15_candidate(ex: Exchange, c: Dict) -> Optional[Dict]:
    """M15 (xem block config M15_* dau file): fetch M15 va danh gia tin hieu
    Short quay lai test dinh khang cu cho 1 coin."""
    symbol = c["symbol"]
    if symbol in M11_EXCLUDED_SYMBOLS:
        return None
    try:
        m15_raw = ex.get_klines(symbol, "15", limit=M15_RESISTANCE_LOOKBACK + 40)
        m15_closed = m15_raw[:-1]
    except Exception as e:
        log.warning("[M15_CACHE] Khong lay duoc nen M15 cho %s: %s", symbol, e)
        return None
    try:
        sig = evaluate_m15_short_resistance_retest(m15_closed)
    except Exception as e:
        log.warning("[M15_CACHE] Loi danh gia tin hieu M15 cho %s: %s", symbol, e)
        return None
    if not sig.get("direction"):
        return None
    return sig


def _m15_scan_cache_worker(ex: Exchange, m15_scan_cache: Dict, m15_cache_lock: threading.Lock):
    """20/08/2026 (M15 - Short Downtrend Resistance Retest, xem block config
    M15_* dau file): 1 luong DUY NHAT, DOC LAP voi so luong tier15_* dang
    chay, lam moi danh sach ung vien M15 hop le (top M15_BOTTOM_N coin GIAM
    MANH NHAT theo % 24h, DA cham/vuot dinh khang cu) moi M15_CACHE_REFRESH_
    SEC giay - tranh lap lai loi Rate Limit da gap voi M14 (nhieu luong tu
    fetch rieng cho CUNG 1 nhom coin nho)."""
    while True:
        try:
            candidates = ex.get_top_movers(MIN_24H_TURNOVER_USDT)
            # get_top_movers() da sap xep GIAM DAN theo % 24h - lay CUOI
            # danh sach (nho nhat/am nhat) = "downtrend" manh nhat.
            bottom_n = sorted(candidates, key=lambda x: x.get("pcnt", 0))[:M15_BOTTOM_N]
            items = []
            for c in bottom_n:
                sig = _evaluate_m15_candidate(ex, c)
                if sig is not None:
                    items.append({"candidate": c, "signal": sig})
            with m15_cache_lock:
                m15_scan_cache["items"] = items
                m15_scan_cache["ts"] = time.time()
            # 20/08/2026 (LUON log moi chu ky, khong chi khi co tin hieu -
            # de xac nhan luong nay con song, vi day la chien luoc MOI hiem
            # khop dieu kien nen co the im lang lau neu chi log luc co items).
            bottom_syms = ", ".join(f"{c['symbol']}({c.get('pcnt', 0) * 100:.1f}%)" for c in bottom_n)
            log.info("[M15_CACHE] Da lam moi: %d/%d coin downtrend co tin hieu Short hop le. "
                      "Bottom%d hien tai: %s", len(items), len(bottom_n), M15_BOTTOM_N, bottom_syms)
        except Exception as e:
            log.exception("[M15_CACHE] Loi khi lam moi cache quet M15 - thu lai sau %.0fs: %s",
                          M15_CACHE_REFRESH_SEC, e)
        time.sleep(M15_CACHE_REFRESH_SEC)


def _make_scan_fn_m15(tier_name: str, m15_scan_cache: Dict, m15_cache_lock: threading.Lock):
    """M15 (xem block config M15_* dau file) - CHI DOC ket qua da tinh san
    trong m15_scan_cache (lam moi boi _m15_scan_cache_worker())."""
    def scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
        allowed_symbols = {c["symbol"] for c in candidates}
        with m15_cache_lock:
            items = list(m15_scan_cache.get("items", []))
        for item in items:
            c = item["candidate"]
            if c["symbol"] not in allowed_symbols:
                continue
            return c, dict(item["signal"])
        return None, None
    return scan_fn


def _disabled_scan_fn(ex: Exchange, candidates: List[Dict], guard: "DailyRiskGuard"):
    """Scan_fn cho luong thuoc 1 chien luoc trong DISABLED_STRATEGIES - KHONG
    BAO GIO tim tin hieu moi (luon tra ve (None, None)), nhung thread van
    chay binh thuong (van resume + theo doi lenh dang mo cu tu truoc, neu
    co, cho toi khi tu nhien dong qua SL/TP that - xem _tier_worker())."""
    return None, None


def _tier_worker(tier_name: str, scan_fn, ex: Exchange, guard: "DailyRiskGuard", history: "TradeHistory",
                  cooldown_until: Dict[str, float], telegram_batch: List[str],
                  tracked_symbols: Dict[str, str], misc_lock: threading.Lock,
                  m13_open_directions: Optional[Dict[str, str]] = None,
                  m14_open_positions: Optional[Dict[str, str]] = None):
    """Vong lap DOC LAP cho 1 TANG - chay trong 1 thread rieng (xem main()).
    Tang nay CHI duoc mo lenh khi CHUA co lenh nao dang mo cho chinh no (tu
    nhien dam bao boi viec run_cycle()/_monitor_cycle() BLOCK thread nay cho
    den khi cycle dong). 7 tang KHONG duoc trung symbol cung luc - kiem tra/
    dat tracked_symbols[symbol]=tier_name truoc khi vao lenh, xoa khi dong.
    Tu phuc hoi khi gap loi khong luong truoc (khong lam chet ca tien trinh
    - moi tang doc lap voi 2 tang con lai).

    LUU Y QUAN TRONG ve resume: symbol cua cycle dang resume (neu co) PHAI
    DA duoc dang ky san trong tracked_symbols TRUOC KHI ham nay duoc goi (xem
    main() - dang ky TUAN TU cho ca 7 tang TRUOC khi start() bat ky thread
    nao) - neu khong, tang KHAC co the chay cleanup_orphaned_positions()
    truoc khi tang nay kip dang ky, thay symbol "chua ai nhan" va DONG NHAM
    vi the dang duoc resume hop le (da xay ra thuc te, gay loi 110017).

    m13_open_directions (19/08/2026, THEM cho M13_MAX_SAME_DIRECTION): dict
    dung CHUNG rieng cho cac tang tier13_* (Buy/Sell dang mo, key=tier_name) -
    dung de tranh nhieu tang M13 cung mo lenh CUNG HUONG mot luc (tap trung
    rui ro khi nhieu coin breakout dong loat theo 1 cu bien dong BTC)."""
    is_m13 = tier_name.split("_")[0] == "tier13"
    is_m14 = tier_name.split("_")[0] == "tier14"
    is_m14top3 = tier_name.split("_")[0] == "tier14top3"
    resume_state = _load_cycle_state(tier_name)
    resume_symbol = resume_state["symbol"] if resume_state else None
    resume_direction = resume_state.get("direction1") if resume_state else None
    try:
        resumed = resume_cycle_after_restart(ex, tier_name, m14_open_positions, misc_lock)
        if resumed is not None:
            _handle_cycle_result(resumed, guard, history, cooldown_until, telegram_batch, misc_lock)
    finally:
        if resume_symbol:
            with misc_lock:
                tracked_symbols.pop(resume_symbol, None)
                if is_m13 and m13_open_directions is not None:
                    m13_open_directions.pop(tier_name, None)

    if tier_name.split("_")[0] in DISABLED_STRATEGIES:
        log.warning("[%s] Chien luoc nay dang trong DISABLED_STRATEGIES - se KHONG mo lenh MOI nua "
                    "(da resume/theo doi xong lenh cu neu co o tren). Luong van chay (khong thoat) de san "
                    "sang bat lai neu bo khoi DISABLED_STRATEGIES sau nay.", tier_name)

    # 19/08/2026 (BO HAN theo yeu cau nguoi dung "bỏ luôn cơ chế dọn lệnh mồ
    # côi đi. Sau khi vào lệnh bot đã set sẵn TP SL rồi nên cứ để cho nó tự
    # chạy"): KHONG con goi cleanup_orphaned_positions() nua o bat ky dau -
    # moi vi the (ca bot tu mo lan nguoi dung tu tay mo) deu duoc de yen
    # hoan toan, dua vao SL/TP THAT da dat tren san (reduceOnly) de tu bao
    # ve, khong con co che nao chu dong dong ho tren symbol "la" nua. Ham
    # Exchange.cleanup_orphaned_positions() van giu nguyen trong code (chi
    # khong con noi nao goi toi) neu sau nay can dung lai.

    while True:
        try:
            if not guard.trading_allowed():
                time.sleep(60)
                continue

            candidates = ex.get_top_movers(MIN_24H_TURNOVER_USDT)
            with misc_lock:
                candidates = [c for c in candidates if time.time() >= cooldown_until.get(c["symbol"], 0)
                              and c["symbol"] not in tracked_symbols]

            pick, pick_signal = scan_fn(ex, candidates, guard)
            if not pick:
                time.sleep(15)
                continue

            if is_m13 and m13_open_directions is not None:
                direction = pick_signal["direction"]
                with misc_lock:
                    same_dir_count = sum(1 for tn, d in m13_open_directions.items()
                                          if d == direction and tn != tier_name)
                if same_dir_count >= M13_MAX_SAME_DIRECTION:
                    log.info("[%s] Da co %d lenh M13 cung huong %s dang mo (gioi han M13_MAX_SAME_DIRECTION=%d) - "
                              "bo qua tin hieu %s de tranh tap trung rui ro, quet coin khac.",
                              tier_name, same_dir_count, direction, M13_MAX_SAME_DIRECTION, pick["symbol"])
                    time.sleep(15)
                    continue

            with misc_lock:
                if pick["symbol"] in tracked_symbols:
                    continue  # tang khac vua chiem mat trong luc quet (hiem, race) - bo qua, quet lai
                tracked_symbols[pick["symbol"]] = tier_name
                if is_m13 and m13_open_directions is not None:
                    m13_open_directions[tier_name] = pick_signal["direction"]

            h1_str = f" | H1={pick_signal.get('h1_trend', '-')}(ADX={pick_signal['h1_adx']:.1f})" \
                if pick_signal.get("h1_adx") is not None else ""
            # tp1/tp2 co the la None (vd M10 - trailing stop, khong co TP co
            # dinh) - dinh dang rieng thay vi %.6f de tranh loi format lenh log.
            tp_str = (f"TP1={pick_signal['tp1']:.6f} TP2={pick_signal['tp2']:.6f}"
                      if pick_signal.get("tp1") is not None else "TRAILING (khong TP co dinh)")
            # 23/08/2026: pool_str chi co gia tri voi M14-TOP3 (candidate
            # duoc gan "m14_pool_src" khi build top3_pool) - cac tier khac
            # khong co key nay nen se rong, khong anh huong dinh dang log cu.
            pool_str = f" | pool={pick['m14_pool_src']}" if pick.get("m14_pool_src") else ""
            log.info("[%s] Chon coin: %s -> %s%s | pattern=%s | Entry=%.6f SL=%.6f %s%s | "
                     "turnover=%.0f", tier_name, pick["symbol"], pick_signal["direction"], h1_str,
                     pick_signal.get("pattern"), pick_signal["entry"], pick_signal["sl"], tp_str,
                     pool_str, pick["turnover"])

            try:
                if is_m14top3:
                    result = run_cycle_m14_top3_instant(ex, pick["symbol"], pick_signal,
                                                         pcnt=pick["pcnt"], tier_name=tier_name)
                elif is_m14 and pick_signal.get("m14_retest_level") is not None:
                    result = run_cycle_m14_retest(ex, pick["symbol"], pick_signal,
                                                   pcnt=pick["pcnt"], tier_name=tier_name,
                                                   m14_open_positions=m14_open_positions, misc_lock=misc_lock)
                else:
                    result = run_cycle(ex, pick["symbol"], pick_signal["direction"], pick_signal,
                                        pcnt=pick["pcnt"], tier_name=tier_name)
            except Exception as e:
                log.exception("[%s] Loi khi chay vong tren %s: %s", tier_name, pick["symbol"], e)
                result = {"symbol": pick["symbol"], "result": "ENTRY_FAILED"}
            finally:
                with misc_lock:
                    tracked_symbols.pop(pick["symbol"], None)
                    if is_m13 and m13_open_directions is not None:
                        m13_open_directions.pop(tier_name, None)

            _handle_cycle_result(result, guard, history, cooldown_until, telegram_batch, misc_lock)
            if result.get("result") == "ENTRY_FAILED":
                if result.get("m14_cap_reached"):
                    # 20/08/2026 (SHOTGUN - xem block config M14_MAX_OPEN_
                    # POSITIONS dau file): da du vi the M14 dang mo, luong
                    # nay tam thoi "khong co viec" - nghi LAU HON (30s thay
                    # vi 3s) de tranh goi API quet lien tuc vo ich trong luc
                    # cho vi the khac dong bot ra (co the keo dai toi 12h).
                    time.sleep(30)
                else:
                    # 20/08/2026 (THEM sau khi phat hien tren Demo: nhieu tang
                    # M14 cung nham 1 coin thanh khoan mong "don dap" lien tuc
                    # trong vai giay - moi tang that bai roi LOOP LAI NGAY khong
                    # nghi, nen truoc khi cooldown_until moi dat kip lan toa ra
                    # toi cac tang khac, nhieu tang khac (da fetch candidates
                    # STALE tu truoc) van con thu tren CUNG coin do. Nghi ngan
                    # o day giup cac tang tu nhien lech pha nhau + cooldown kip
                    # phat huy tac dung, giam so lan thu lai vo ich tren coin
                    # vua that bai (KHONG anh huong an toan - lenh van bi tu choi
                    # dung boi kiem tra thanh khoan/margin, chi giam lang phi).
                    time.sleep(3)
        except Exception as e:
            log.exception("[%s] Loi khong luong truoc trong vong lap - tiep tuc sau 10s (khong anh huong "
                          "2 tang con lai): %s", tier_name, e)
            time.sleep(10)


def main():
    n_disabled_slots = sum(1 for tier_name, _, _ in _TIER_STRATEGIES if tier_name.split("_")[0] in DISABLED_STRATEGIES)
    n_active_slots = len(_TIER_STRATEGIES) - n_disabled_slots
    log.info("Khoi dong bot | mode=%s | max_risk=%s USD/lenh (CO DINH, rieng M11 dung R:R 1:%.1f co dinh) | "
              "leverage=x%s | %d LUONG (M3/M4/M6/M8/M11 x %d coin/chien luoc) - %d luong DANG HOAT DONG (toi da "
              "%d lenh mo cung luc), %d luong TAM TAT (DISABLED_STRATEGIES=%s, khong mo lenh moi, chi theo doi "
              "lenh cu cho den khi dong) | KHONG gioi han so lenh/ngay",
              BYBIT_MODE, MAX_RISK_USD, M11_RR, LEVERAGE, len(_TIER_STRATEGIES), SLOTS_PER_STRATEGY, n_active_slots,
              n_active_slots, n_disabled_slots, sorted(DISABLED_STRATEGIES) or "-")
    send_discord(
        f"🟢 BOT KHOI DONG | mode={BYBIT_MODE} | leverage=x{LEVERAGE} | "
        f"{n_active_slots}/{len(_TIER_STRATEGIES)} luong dang hoat dong (toi da {n_active_slots} lenh mo cung luc)"
    )
    ex = Exchange()
    guard = DailyRiskGuard(ex)
    history = TradeHistory(STATS_FILE)
    cooldown_until: Dict[str, float] = {}
    telegram_batch: List[str] = []
    tracked_symbols: Dict[str, str] = {}  # symbol -> tier_name dang quan ly (chong 2 tang trung symbol)
    # 19/08/2026 (THEM cho M13_MAX_SAME_DIRECTION): tier_name -> "Buy"/"Sell"
    # CHI cho cac tang tier13_* dang giu lenh mo - xem _tier_worker().
    m13_open_directions: Dict[str, str] = {}
    # 20/08/2026 (SHOTGUN - THEM cho M14_MAX_OPEN_POSITIONS, xem giai thich
    # day du tai block config M14_SLOTS dau file): tier_name -> symbol, CHI
    # cho cac tang tier14_* co vi the DA THUC SU KHOP (khong tinh lenh dang
    # cho hoi) - dem = so vi the M14 dang mo hien tai, dung de gioi han cap
    # va chu dong huy cac lenh cho hoi con lai khi da du.
    m14_open_positions: Dict[str, str] = {}
    misc_lock = threading.Lock()  # bao ve cooldown_until/telegram_batch/tracked_symbols (dung chung 7 thread)
    # 20/08/2026 (CACHE QUET DUNG CHUNG cho M14 - xem block config M14_CACHE_
    # REFRESH_SEC dau file): dung 1 lock RIENG (khong dung chung misc_lock) -
    # tach biet voi tracked_symbols/cooldown_until cua 6 chien luoc khac, du
    # _m14_scan_cache_worker() chi giu lock trong choc lat luc gan ket qua.
    m14_scan_cache: Dict = {"items": [], "ts": 0.0}
    m14_cache_lock = threading.Lock()
    # 20/08/2026 (M15 - Short Downtrend Resistance Retest, xem block config
    # M15_* dau file): cache + lock RIENG (khong dung chung voi M14).
    m15_scan_cache: Dict = {"items": [], "ts": 0.0}
    m15_cache_lock = threading.Lock()
    # 27/08/2026 (M_Top5GainerM5 - xem block config TOP5GAIN_* dau file):
    # cache + lock RIENG, giong het kien truc M14/M15.
    top5gain_scan_cache: Dict = {"items": [], "ts": 0.0}
    top5gain_cache_lock = threading.Lock()
    # 28/08/2026 (M_OrderBlockReaction - xem block config OB_* dau file):
    # cache + lock RIENG, giong het kien truc M14/M15/Top5GainerM5.
    orderblock_scan_cache: Dict = {"items": [], "ts": 0.0}
    orderblock_cache_lock = threading.Lock()
    # 02/09/2026 (M_OrderBlockShort - xem block config OB_SHORT_* dau file):
    # cache + lock RIENG, doc lap hoan toan voi ban Long (khong dung chung
    # de tranh 2 chien luoc doi huong tranh chap tren cung 1 cache).
    orderblock_short_scan_cache: Dict = {"items": [], "ts": 0.0}
    orderblock_short_cache_lock = threading.Lock()
    orderblock_short2_scan_cache: Dict = {"items": [], "ts": 0.0}
    orderblock_short2_cache_lock = threading.Lock()

    def _scan_fn_for(tier_name: str, signal_fn, label: str):
        base = tier_name.split("_")[0]
        slot_num = int(tier_name.split("_")[1])
        if base == "tier12":
            max_slots = M12_SLOTS
        elif base == "tier13":
            max_slots = M13_SLOTS
        elif base == "tier14":
            max_slots = M14_SLOTS
        elif base == "tier14top3":
            max_slots = M14_TOP3_SLOTS
        elif base == "tier15":
            max_slots = M15_SLOTS
        elif base == "tiercorys":
            max_slots = CORYS_SLOTS
        elif base == "tiertop5gain":
            max_slots = TOP5GAIN_SLOTS
        elif base == "tierorderblock":
            max_slots = OB_SLOTS + OB_SLOTS_BONUS_MAX
        elif base == "tierobshort":
            max_slots = OB_SHORT_SLOTS + OB_SHORT_SLOTS_BONUS_MAX
        elif base == "tierobshort2":
            max_slots = OB_SHORT2_SLOTS + OB_SHORT2_SLOTS_BONUS_MAX
        else:
            max_slots = SLOTS_PER_STRATEGY
        if base in DISABLED_STRATEGIES or slot_num > max_slots:
            return _disabled_scan_fn
        if base == "tier8":  # M8_ImpulseMACD - chien luoc 2 khung (H1+M15), can ham quet rieng
            return _make_scan_fn_m8(tier_name)
        if base == "tier11":  # M11_HammerSupportMTF - can fetch ca H4+M15, dung ham quet rieng
            return _make_scan_fn_m11(tier_name)
        if base == "tier12":  # M12_ShortApproachSupport - can fetch ca H4+M15, dung ham quet rieng
            return _make_scan_fn_m12(tier_name)
        if base == "tier13":  # M13_TrendDonchian - can fetch CHI H4, dung ham quet rieng
            return _make_scan_fn_m13(tier_name)
        if base == "tier14":  # M14_MomentumBreakout - doc cache dung chung (xem _m14_scan_cache_worker())
            return _make_scan_fn_m14(tier_name, m14_scan_cache, m14_cache_lock)
        if base == "tier14top3":  # M14-TOP3 - doc cache dung chung (top3_items)
            return _make_scan_fn_m14_top3(tier_name, m14_scan_cache, m14_cache_lock)
        if base == "tier15":  # M15_ShortResistanceRetest - doc cache dung chung (xem _m15_scan_cache_worker())
            return _make_scan_fn_m15(tier_name, m15_scan_cache, m15_cache_lock)
        if base == "tiercorys":  # M_CorysSupertrend - chi can fetch M5, dung ham quet rieng
            return _make_scan_fn_corys(tier_name)
        if base == "tiertop5gain":  # M_Top5GainerM5 - doc cache dung chung (xem _top5gain_scan_cache_worker())
            return _make_scan_fn_top5gain(tier_name, top5gain_scan_cache, top5gain_cache_lock)
        if base == "tierorderblock":  # M_OrderBlockReaction - doc cache dung chung (xem _orderblock_scan_cache_worker())
            return _make_scan_fn_orderblock(tier_name, orderblock_scan_cache, orderblock_cache_lock)
        if base == "tierobshort":  # M_OrderBlockShort - doc cache dung chung (xem _orderblock_short_scan_cache_worker())
            return _make_scan_fn_ob_short(tier_name, orderblock_short_scan_cache, orderblock_short_cache_lock)
        if base == "tierobshort2":  # nhanh SHORT thu 2 chay song song (OB_SHORT2_*)
            return _make_scan_fn_ob_short2(tier_name, orderblock_short2_scan_cache, orderblock_short2_cache_lock)
        return _make_scan_fn(signal_fn, tier_name, label)

    # Neu SLOTS_PER_STRATEGY vua bi GIAM so voi lan chay truoc (vd 4 -> 2),
    # co the con file cycle_state cho cac slot SO THU TU LON HON (vd
    # tier3_3/tier3_4) dang giu lenh MO TU TRUOC - PHAI van tao thread cho
    # cac slot "du" nay (KHONG duoc bo roi, neu khong luong KHAC se
    # cleanup_orphaned_positions() dong NHAM vi the hop le - xem canh bao
    # trong _tier_worker()). Cac luong nay TU DONG bi coi la disabled
    # (khong mo lenh moi, chi theo doi lenh cu toi khi dong) vi slot_num >
    # SLOTS_PER_STRATEGY, xem _scan_fn_for() o tren.
    effective_tier_strategies = list(_TIER_STRATEGIES)
    for base_tier, signal_fn, label in _BASE_STRATEGIES:
        for extra_slot in _find_extra_slot_numbers(base_tier, SLOTS_PER_STRATEGY + 1):
            tier_name = f"{base_tier}_{extra_slot}"
            effective_tier_strategies.append((tier_name, signal_fn, label))
            log.warning("[%s] SLOTS_PER_STRATEGY vua giam nhung luong nay dang giu lenh mo tu truoc - "
                        "VAN tao thread de resume/theo doi (KHONG mo lenh moi) toi khi dong tu nhien.",
                        tier_name)
    for extra_slot12 in _find_extra_slot_numbers("tier12", M12_SLOTS + 1):
        tier_name = f"tier12_{extra_slot12}"
        effective_tier_strategies.append((tier_name, None, "M12_ShortApproachSupport"))
        log.warning("[%s] M12_SLOTS vua giam nhung luong nay dang giu lenh mo tu truoc - "
                    "VAN tao thread de resume/theo doi (KHONG mo lenh moi) toi khi dong tu nhien.",
                    tier_name)
    for extra_slot13 in _find_extra_slot_numbers("tier13", M13_SLOTS + 1):
        tier_name = f"tier13_{extra_slot13}"
        effective_tier_strategies.append((tier_name, None, "M13_TrendDonchian"))
        log.warning("[%s] M13_SLOTS vua giam nhung luong nay dang giu lenh mo tu truoc - "
                    "VAN tao thread de resume/theo doi (KHONG mo lenh moi) toi khi dong tu nhien.",
                    tier_name)
    for extra_slot14 in _find_extra_slot_numbers("tier14", M14_SLOTS + 1):
        tier_name = f"tier14_{extra_slot14}"
        effective_tier_strategies.append((tier_name, None, "M14_MomentumBreakout"))
        log.warning("[%s] M14_SLOTS vua giam nhung luong nay dang giu lenh mo tu truoc - "
                    "VAN tao thread de resume/theo doi (KHONG mo lenh moi) toi khi dong tu nhien.",
                    tier_name)
    for extra_slot14top3 in _find_extra_slot_numbers("tier14top3", M14_TOP3_SLOTS + 1):
        tier_name = f"tier14top3_{extra_slot14top3}"
        effective_tier_strategies.append((tier_name, None, "M14_Top3NoBreakout"))
        log.warning("[%s] M14_TOP3_SLOTS vua giam nhung luong nay dang giu lenh mo tu truoc - "
                    "VAN tao thread de resume/theo doi (KHONG mo lenh moi) toi khi dong tu nhien.",
                    tier_name)
    for extra_slot15 in _find_extra_slot_numbers("tier15", M15_SLOTS + 1):
        tier_name = f"tier15_{extra_slot15}"
        effective_tier_strategies.append((tier_name, None, "M15_ShortResistanceRetest"))
        log.warning("[%s] M15_SLOTS vua giam nhung luong nay dang giu lenh mo tu truoc - "
                    "VAN tao thread de resume/theo doi (KHONG mo lenh moi) toi khi dong tu nhien.",
                    tier_name)

    tiers = [
        (tier_name, _scan_fn_for(tier_name, signal_fn, label))
        for tier_name, signal_fn, label in effective_tier_strategies
    ]

    # Dang ky TUAN TU (don luong, truoc khi start() bat ky thread nao) symbol
    # cua cycle dang mo (neu co) cho TUNG tang - PHAI lam xong het TRUOC khi
    # cac thread bat dau chay, neu khong 1 tang co the chay cleanup_orphaned_
    # positions() truoc khi tang khac kip dang ky symbol dang resume cua no,
    # dan den dong NHAM vi the hop le (xem canh bao trong _tier_worker()).
    for tier_name, _ in tiers:
        pre_state = _load_cycle_state(tier_name)
        if pre_state and pre_state.get("symbol"):
            tracked_symbols[pre_state["symbol"]] = tier_name
            log.info("[%s] Phat hien cycle dang mo tren %s tu lan chay truoc - da dang ky truoc, "
                      "se resume ngay khi thread bat dau.", tier_name, pre_state["symbol"])
            if tier_name.split("_")[0] == "tier13" and pre_state.get("direction1"):
                m13_open_directions[tier_name] = pre_state["direction1"]
            # SHOTGUN: dang ky truoc vi the M14 DA MO (khong phai dang cho
            # hoi - m14_pending) de cap duoc tinh dung tu vong quet DAU TIEN
            # cua CAC tang khac, giam bot race luc khoi dong (xem giai thich
            # day du tai block config M14_SLOTS dau file).
            if (tier_name.split("_")[0] == "tier14" and not pre_state.get("m14_pending")
                    and pre_state.get("direction1")):
                m14_open_positions[tier_name] = pre_state["symbol"]

    threads = [
        threading.Thread(target=_tier_worker, name=tier_name,
                          args=(tier_name, scan_fn, ex, guard, history, cooldown_until, telegram_batch,
                                tracked_symbols, misc_lock, m13_open_directions, m14_open_positions),
                          daemon=True)
        for tier_name, scan_fn in tiers
    ]
    threads.append(threading.Thread(target=_periodic_report_worker, name="periodic_report", daemon=True))
    # 02/09/2026 (THEM dieu kien BAT/TAT theo yeu cau truc tiep nguoi dung
    # "hãy tắt và xóa tất cả các chiến lược khác chỉ giữ lại OB để nhẹ bot
    # hơn" - xac nhan qua AskUserQuestion chon phuong an AN TOAN: KHONG xoa
    # code/ham dung chung (rui ro gay OB), CHI dung han 3 luong quet cache
    # M14/M15/TOP5GAIN neu TOAN BO chien luoc dung chung cache do dang bi
    # TAT (giam tai rate-limit that su, vi day moi la nguon ton API du
    # chinh chien luoc da o trong DISABLED_STRATEGIES). Tu dong BAT LAI neu
    # sau nay bat lai bat ky chien luoc nao trong nhom - khong can nho sua
    # cho nay.
    if not {"tier14", "tier14top3"}.issubset(DISABLED_STRATEGIES):
        # 20/08/2026 (CACHE QUET DUNG CHUNG cho M14 - xem block config M14_CACHE_
        # REFRESH_SEC dau file): 1 luong DUY NHAT lam moi cache, du M14_SLOTS la
        # bao nhieu - cac luong tier14_* chi doc (_make_scan_fn_m14()).
        threads.append(threading.Thread(target=_m14_scan_cache_worker, name="m14_scan_cache",
                                         args=(ex, m14_scan_cache, m14_cache_lock), daemon=True))
    else:
        log.warning("[m14_scan_cache] TAT HAN luong quet cache (tier14+tier14top3 deu dang trong "
                    "DISABLED_STRATEGIES) - giam tai rate-limit theo yeu cau nguoi dung.")
    if "tier15" not in DISABLED_STRATEGIES:
        # 20/08/2026 (M15 - Short Downtrend Resistance Retest, xem block config
        # M15_* dau file): 1 luong DUY NHAT lam moi cache, tuong tu M14.
        threads.append(threading.Thread(target=_m15_scan_cache_worker, name="m15_scan_cache",
                                         args=(ex, m15_scan_cache, m15_cache_lock), daemon=True))
    else:
        log.warning("[m15_scan_cache] TAT HAN luong quet cache (tier15 dang trong "
                    "DISABLED_STRATEGIES) - giam tai rate-limit theo yeu cau nguoi dung.")
    if "tiertop5gain" not in DISABLED_STRATEGIES:
        # 27/08/2026 (M_Top5GainerM5 - xem block config TOP5GAIN_* dau file):
        # 1 luong DUY NHAT lam moi cache, du TOP5GAIN_SLOTS la bao nhieu.
        threads.append(threading.Thread(target=_top5gain_scan_cache_worker, name="top5gain_scan_cache",
                                         args=(ex, top5gain_scan_cache, top5gain_cache_lock), daemon=True))
    else:
        log.warning("[top5gain_scan_cache] TAT HAN luong quet cache (tiertop5gain dang trong "
                    "DISABLED_STRATEGIES) - giam tai rate-limit theo yeu cau nguoi dung.")
    # 28/08/2026 (M_OrderBlockReaction - xem block config OB_* dau file):
    # 1 luong DUY NHAT lam moi cache, du OB_SLOTS la bao nhieu.
    threads.append(threading.Thread(target=_orderblock_scan_cache_worker, name="orderblock_scan_cache",
                                     args=(ex, orderblock_scan_cache, orderblock_cache_lock), daemon=True))
    # 28/08/2026 (co che slot bonus - xem OB_SLOTS_BONUS_MAX dau file): luong
    # tu thoat ngay neu OB_SLOTS_BONUS_MAX=0 (khong dung tinh nang nay).
    threads.append(threading.Thread(target=_orderblock_bonus_gate_worker, name="orderblock_bonus_gate",
                                     args=(ex, orderblock_scan_cache, orderblock_cache_lock), daemon=True))
    # 02/09/2026 (M_OrderBlockShort - xem block config OB_SHORT_* dau file):
    # 1 luong DUY NHAT lam moi cache, doc lap voi ban Long. Cong dieu kien
    # BAT/TAT giong het cac chien luoc khac (xem giai thich tai khoi
    # "tier14+tier14top3" o tren) - tu dong TAT han neu tierobshort bi dua vao
    # DISABLED_STRATEGIES, tranh ton phi API vo ich.
    if "tierobshort" not in DISABLED_STRATEGIES:
        threads.append(threading.Thread(target=_orderblock_short_scan_cache_worker, name="orderblock_short_scan_cache",
                                         args=(ex, orderblock_short_scan_cache, orderblock_short_cache_lock), daemon=True))
        threads.append(threading.Thread(target=_orderblock_short_bonus_gate_worker, name="orderblock_short_bonus_gate",
                                         args=(ex, orderblock_short_scan_cache, orderblock_short_cache_lock), daemon=True))
    else:
        log.warning("[orderblock_short_scan_cache] TAT HAN luong quet cache (tierobshort dang trong "
                    "DISABLED_STRATEGIES) - giam tai rate-limit.")
    # nhanh SHORT thu 2 (tierobshort2) - chay song song, doc lap
    if OB_SHORT2_ENABLE and "tierobshort2" not in DISABLED_STRATEGIES:
        threads.append(threading.Thread(target=_orderblock_short2_scan_cache_worker, name="orderblock_short2_scan_cache",
                                         args=(ex, orderblock_short2_scan_cache, orderblock_short2_cache_lock), daemon=True))
        threads.append(threading.Thread(target=_orderblock_short2_bonus_gate_worker, name="orderblock_short2_bonus_gate",
                                         args=(ex, orderblock_short2_scan_cache, orderblock_short2_cache_lock), daemon=True))
        log.info("[orderblock_short2] Nhanh SHORT thu 2 BAT (zone=%.1f rank=%d-%d risk=$%.1f TL=%s bull_break=%s).",
                 OB_SHORT2_ZONE_MIN_PCT, OB_SHORT2_RANK_LO, OB_SHORT2_RANK_HI, OB_SHORT2_TARGET_RISK_USD,
                 OB_SHORT2_REQUIRE_TL_BREAK, OB_SHORT2_REJECT_BULL_BREAK)
    # 29/08/2026 (co che quan ly vi the mo coi - xem OB_ORPHAN_CHECK_REFRESH_
    # SEC dau file, sau su co HNTUSDT thuc te tren LIVE): 1 luong DUY NHAT,
    # DOC LAP voi moi chien luoc/tier - luoi an toan bo sung.
    threads.append(threading.Thread(target=_orphan_position_manager_worker, name="orphan_position_manager",
                                     args=(ex,), daemon=True))
    for t in threads:
        t.start()
    for t in threads:
        t.join()  # chay mai mai (moi thread la vong lap vo han) - giu tien trinh chinh song


if __name__ == "__main__":
    # Chay 24/7: neu main() bi loi/thoat vi bat ky ly do gi (exception khong
    # luong truoc, loi mang keo dai...), TU DONG khoi dong lai ngay (khong
    # can can thiep thu cong). Day la lop bao ve o CAP PROCESS (trong tien
    # trinh Python hien tai); ben ngoai con co run_forever.ps1 lam lop bao ve
    # CAP HE DIEU HANH cho truong hop toan bo tien trinh Python bi kill (da
    # tung xay ra thuc te - xem lich su session: "bot bi dung" khong co
    # traceback, tuc bi kill tu ben ngoai, khong phai loi code).
    while True:
        try:
            main()
            break  # main() chi return binh thuong neu co logic dung han (hien khong co) - thoat han
        except KeyboardInterrupt:
            log.info("Nhan Ctrl+C - dung bot theo yeu cau nguoi dung.")
            try:
                send_discord("🔴 BOT DA DUNG (Ctrl+C - theo yeu cau nguoi dung).")
            except Exception:
                pass
            break
        except Exception as e:
            log.exception("main() bi loi khong luong truoc - TU DONG KHOI DONG LAI sau 5s: %s", e)
            try:
                send_discord(f"⚠️ CANH BAO: bot gap loi khong luong truoc va dang tu khoi dong lai: {e}")
            except Exception:
                pass
            time.sleep(5)
