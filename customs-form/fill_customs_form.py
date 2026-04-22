#!/usr/bin/env python3
"""
印尼入境海关申报表自动填写脚本
支持: allindonesia.imigrasi.go.id (空运/海运) 及 ecd.beacukai.go.id (陆路BC22)

用法:
  python fill_customs_form.py                    # 使用默认 travel_info.json
  python fill_customs_form.py my_trip.json       # 使用指定数据文件
  python fill_customs_form.py --land             # 陆路入境 (BC22)
  python fill_customs_form.py --headless         # 后台静默模式

依赖安装:
  pip install playwright
  playwright install chromium
"""

import json
import sys
import os
import argparse
from datetime import datetime
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("❌ 缺少 playwright 库，请运行: pip install playwright && playwright install chromium")
    sys.exit(1)

URL_AIR_SEA = "https://allindonesia.imigrasi.go.id"
URL_LAND    = "https://ecd.beacukai.go.id/forms/bc22"

OCCUPATION_MAP = {
    "civil servant": "Civil Servant",
    "公务员": "Civil Servant",
    "private employee": "Private Employee",
    "员工": "Private Employee",
    "打工": "Private Employee",
    "entrepreneur": "Entrepreneur",
    "老板": "Entrepreneur",
    "商人": "Entrepreneur",
    "student": "Student",
    "学生": "Student",
    "pilot": "Pilot",
    "steward": "Steward/Stewardess",
    "diplomat": "Diplomat",
    "others": "Others",
    "其他": "Others",
}

AIRPORT_MAP = {
    "CGK": "Jakarta",
    "DPS": "Bali",
    "SUB": "Surabaya",
    "MES": "Medan",
    "LBJ": "Komodo",
    "jakarta": "Jakarta",
    "bali": "Bali",
    "surabaya": "Surabaya",
    "medan": "Medan",
}


def load_data(filepath: str) -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Strip internal comment keys
    return {k: v for k, v in data.items() if not k.startswith("_")}


def normalize_occupation(raw: str) -> str:
    key = raw.lower().strip()
    return OCCUPATION_MAP.get(key, raw)


def normalize_airport(raw: str) -> str:
    key = raw.upper().strip()
    if key in AIRPORT_MAP:
        return AIRPORT_MAP[key]
    return AIRPORT_MAP.get(raw.lower().strip(), raw)


def safe_fill(page, selector: str, value: str, label: str = ""):
    """Fill a field; skip if not found."""
    try:
        page.wait_for_selector(selector, timeout=5000)
        page.fill(selector, str(value))
        print(f"  ✅ {label or selector}: {value}")
    except PlaywrightTimeout:
        print(f"  ⚠️  找不到字段: {label or selector}")


def safe_select(page, selector: str, value: str, label: str = ""):
    try:
        page.wait_for_selector(selector, timeout=5000)
        page.select_option(selector, label=value)
        print(f"  ✅ {label or selector}: {value}")
    except PlaywrightTimeout:
        print(f"  ⚠️  找不到下拉框: {label or selector}")


def safe_check(page, selector: str, state: bool, label: str = ""):
    try:
        page.wait_for_selector(selector, timeout=5000)
        if state:
            page.check(selector)
        else:
            page.uncheck(selector)
        print(f"  ✅ {label or selector}: {'是' if state else '否'}")
    except PlaywrightTimeout:
        print(f"  ⚠️  找不到复选框: {label or selector}")


def fill_air_sea_form(page, data: dict):
    """填写 All Indonesia 空运/海运表单"""
    p = data.get("personal", {})
    t = data.get("travel", {})
    c = data.get("customs_declaration", {})

    print("\n📋 填写个人信息...")
    safe_fill(page, "input[name='full_name'], input[placeholder*='name' i], input[id*='name' i]",
              p.get("full_name", ""), "姓名")
    safe_fill(page, "input[name='passport_number'], input[placeholder*='passport' i], input[id*='passport' i]",
              p.get("passport_number", ""), "护照号")
    safe_fill(page, "input[name='date_of_birth'], input[placeholder*='birth' i], input[type='date'][id*='birth' i]",
              p.get("date_of_birth", ""), "出生日期")
    safe_fill(page, "input[name='email'], input[type='email']",
              p.get("email", ""), "邮箱")
    safe_fill(page, "input[name='phone'], input[type='tel']",
              p.get("phone", ""), "电话")

    print("\n✈️  填写航班信息...")
    safe_fill(page, "input[name='flight_number'], input[placeholder*='flight' i], input[id*='flight' i]",
              t.get("flight_number", ""), "航班号")
    safe_fill(page, "input[name='arrival_date'], input[type='date']",
              t.get("arrival_date", ""), "到达日期")
    safe_fill(page, "input[name='accommodation_address'], textarea[name*='address' i]",
              t.get("accommodation_address", ""), "住宿地址")

    print("\n🛃 填写海关申报...")
    safe_check(page, "input[name='carrying_cash']",
               c.get("carrying_cash_over_100m_idr", False), "携带大额现金")
    safe_check(page, "input[name='dutiable_goods']",
               c.get("carrying_dutiable_goods", False), "携带应税物品")


def fill_land_bc22_form(page, data: dict):
    """填写陆路 BC22 表单"""
    p = data.get("personal", {})
    t = data.get("travel", {})
    c = data.get("customs_declaration", {})

    print("\n📋 填写个人信息 (BC22)...")
    # BC22 字段选择器（以实际页面为准）
    safe_fill(page, "#nama, input[name='nama']", p.get("full_name", ""), "姓名")
    safe_fill(page, "#no_paspor, input[name='no_paspor']", p.get("passport_number", ""), "护照号")
    safe_fill(page, "#tgl_lahir, input[name='tgl_lahir']", p.get("date_of_birth", ""), "出生日期")
    safe_fill(page, "#email, input[name='email']", p.get("email", ""), "邮箱")
    safe_fill(page, "#tgl_kedatangan, input[name='tgl_kedatangan']", t.get("arrival_date", ""), "到达日期")


def save_qr_screenshot(page, output_dir: str):
    """等待二维码出现并截图保存"""
    print("\n⏳ 等待生成二维码...")
    try:
        page.wait_for_selector(
            "canvas[aria-label*='QR' i], img[alt*='QR' i], img[src*='qr' i], .qr-code, #qrcode",
            timeout=30000
        )
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.join(output_dir, f"customs_qr_{timestamp}.png")
        page.screenshot(path=filename, full_page=True)
        print(f"\n🎉 完成！截图已保存: {filename}")
        return filename
    except PlaywrightTimeout:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.join(output_dir, f"customs_page_{timestamp}.png")
        page.screenshot(path=filename, full_page=True)
        print(f"\n⚠️  未检测到二维码，已截图当前页面: {filename}")
        return filename


def main():
    parser = argparse.ArgumentParser(description="印尼海关申报表自动填写工具")
    parser.add_argument("data_file", nargs="?", default="travel_info.json",
                        help="旅行信息 JSON 文件路径 (默认: travel_info.json)")
    parser.add_argument("--land", action="store_true", help="陆路入境 (使用 BC22 表单)")
    parser.add_argument("--headless", action="store_true", help="后台静默模式（不显示浏览器）")
    parser.add_argument("--output", default="qr_codes", help="二维码截图保存目录")
    args = parser.parse_args()

    # 加载数据
    data_path = Path(args.data_file)
    if not data_path.exists():
        print(f"❌ 找不到数据文件: {data_path}")
        print("   请先编辑 travel_info.json 填入你的旅行信息")
        sys.exit(1)

    print(f"📂 加载数据文件: {data_path}")
    data = load_data(str(data_path))

    url = URL_LAND if args.land else URL_AIR_SEA
    mode = "陆路 BC22" if args.land else "空运/海运 (All Indonesia)"
    print(f"🌐 表单类型: {mode}")
    print(f"🔗 目标地址: {url}")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=args.headless,
            slow_mo=500  # 每步操作间隔 500ms，方便观察
        )
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            locale="zh-CN"
        )
        page = context.new_page()

        print(f"\n🚀 正在打开表单页面...")
        page.goto(url, wait_until="networkidle", timeout=30000)

        if args.land:
            fill_land_bc22_form(page, data)
        else:
            fill_air_sea_form(page, data)

        print("\n⏸️  表单已填写完毕。请在浏览器中检查并手动提交（或按 Enter 自动提交）")
        input("按 Enter 继续截图保存... (Ctrl+C 取消)")

        save_qr_screenshot(page, args.output)
        browser.close()


if __name__ == "__main__":
    main()
