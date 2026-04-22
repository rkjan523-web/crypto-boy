import requests
import time
import json
import os
import threading

BOT_TOKEN = "8309463602:AAHqh_Tv_44"
CHAT_ID = "1145869976"

COINS_FILE = "coins.json"
LANG_FILE = "lang.json"

# ভাষা টেক্সট
TEXTS = {
    "bn": {
        "started": "🤖 <b>ক্রিপ্টো সিগনাল বট চালু হয়েছে!</b>\n/help লিখে কমান্ড দেখো",
        "help": (
            "🤖 <b>ক্রিপ্টো সিগনাল বট</b>\n\n"
            "📌 <b>কমান্ড লিস্ট:</b>\n"
            "/add bitcoin — কয়েন যোগ করো\n"
            "/remove bitcoin — কয়েন বাদ দাও\n"
            "/list — কয়েন লিস্ট দেখো\n"
            "/price — সব কয়েনের দাম দেখো\n"
            "/lang en — ইংরেজিতে বদলাও\n"
            "/lang bn — বাংলায় বদলাও\n\n"
            "💡 যেকোনো কয়েনের নাম ইংরেজিতে লিখো"
        ),
        "searching": "🔍 {} খোঁজা হচ্ছে...",
        "already_exists": "⚠️ {} আগে থেকেই লিস্টে আছে!",
        "added": "✅ {} ({}) সফলভাবে যোগ হয়েছে!",
        "not_found": "❌ '{}' নামে কোনো কয়েন পাওয়া যায়নি।\nসঠিক নাম দিয়ে আবার চেষ্টা করো।",
        "removed": "🗑️ {} লিস্ট থেকে বাদ দেওয়া হয়েছে!",
        "not_in_list": "❌ '{}' লিস্টে পাওয়া যায়নি।",
        "coin_list_title": "📋 <b>তোমার কয়েন লিস্ট:</b>\n",
        "coin_list_empty": "📋 এখনো কোনো কয়েন যোগ করোনি।\n/add bitcoin দিয়ে শুরু করো।",
        "price_title": "💰 <b>বর্তমান দাম:</b>\n",
        "lang_changed": "✅ ভাষা বাংলায় পরিবর্তন হয়েছে!",
        "lang_invalid": "❌ /lang bn অথবা /lang en লিখো",
        "buy_signal": (
            "🟢 <b>{} — এখনই কিনুন!</b>\n"
            "📈 দাম বাড়ার সম্ভাবনা আছে\n"
            "💰 বর্তমান দাম: ${}\n"
            "📊 RSI: {}\n"
            "🕐 ২৪ঘণ্টায় পরিবর্তন: {}%\n"
            "⚠️ এটি শুধু সংকেত, গ্যারান্টি নয়"
        ),
        "sell_signal": (
            "🔴 <b>{} — এখনই বিক্রি করুন!</b>\n"
            "📉 দাম কমার সম্ভাবনা আছে\n"
            "💰 বর্তমান দাম: ${}\n"
            "📊 RSI: {}\n"
            "🕐 ২৪ঘণ্টায় পরিবর্তন: {}%\n"
            "⚠️ এটি শুধু সংকেত, গ্যারান্টি নয়"
        ),
        "price_update": (
            "🔔 <b>{} — ১৫ মিনিটের আপডেট</b>\n"
            "💰 বর্তমান দাম: ${}\n"
            "🕐 ২৪ঘণ্টায় পরিবর্তন: {}%\n"
            "📊 RSI: {}\n"
            "{}"
        ),
        "rsi_buy": "📈 RSI কম — কেনার সুযোগ থাকতে পারে",
        "rsi_sell": "📉 RSI বেশি — বিক্রির সুযোগ থাকতে পারে",
        "rsi_neutral": "😐 বাজার স্বাভাবিক অবস্থায় আছে",
    },
    "en": {
        "started": "🤖 <b>Crypto Signal Bot Started!</b>\nType /help to see commands",
        "help": (
            "🤖 <b>Crypto Signal Bot</b>\n\n"
            "📌 <b>Commands:</b>\n"
            "/add bitcoin — Add a coin\n"
            "/remove bitcoin — Remove a coin\n"
            "/list — View coin list\n"
            "/price — View all prices\n"
            "/lang bn — Switch to Bangla\n"
            "/lang en — Switch to English\n\n"
            "💡 Type coin names in English"
        ),
        "searching": "🔍 Searching for {}...",
        "already_exists": "⚠️ {} is already in your list!",
        "added": "✅ {} ({}) added successfully!",
        "not_found": "❌ No coin found with name '{}'.\nTry again with the correct name.",
        "removed": "🗑️ {} removed from list!",
        "not_in_list": "❌ '{}' not found in list.",
        "coin_list_title": "📋 <b>Your Coin List:</b>\n",
        "coin_list_empty": "📋 No coins added yet.\nStart with /add bitcoin",
        "price_title": "💰 <b>Current Prices:</b>\n",
        "lang_changed": "✅ Language changed to English!",
        "lang_invalid": "❌ Type /lang bn or /lang en",
        "buy_signal": (
            "🟢 <b>{} — BUY NOW!</b>\n"
            "📈 Price likely to go UP\n"
            "💰 Current Price: ${}\n"
            "📊 RSI: {}\n"
            "🕐 24h Change: {}%\n"
            "⚠️ Signal only, not guaranteed"
        ),
        "sell_signal": (
            "🔴 <b>{} — SELL NOW!</b>\n"
            "📉 Price likely to go DOWN\n"
            "💰 Current Price: ${}\n"
            "📊 RSI: {}\n"
            "🕐 24h Change: {}%\n"
            "⚠️ Signal only, not guaranteed"
        ),
        "price_update": (
            "🔔 <b>{} — 15 Min Update</b>\n"
            "💰 Current Price: ${}\n"
            "🕐 24h Change: {}%\n"
            "📊 RSI: {}\n"
            "{}"
        ),
        "rsi_buy": "📈 RSI low — possible buy opportunity",
        "rsi_sell": "📉 RSI high — possible sell opportunity",
        "rsi_neutral": "😐 Market is in neutral zone",
    }
}

def load_lang():
    if os.path.exists(LANG_FILE):
        with open(LANG_FILE, "r") as f:
            return json.load(f).get("lang", "bn")
    return "bn"

def save_lang(lang):
    with open(LANG_FILE, "w") as f:
        json.dump({"lang": lang}, f)

def t(key):
    lang = load_lang()
    return TEXTS[lang][key]

def load_coins():
    if os.path.exists(COINS_FILE):
        with open(COINS_FILE, "r") as f:
            return json.load(f)
    default = {"bitcoin": "BTC", "ethereum": "ETH"}
    save_coins(default)
    return default

def save_c