#!/usr/bin/env python3
"""
旅行信息快速更新工具
用法: python update_travel_info.py
按提示输入信息，自动生成 travel_info.json，然后运行 fill_customs_form.py
"""

import json
from datetime import datetime
from pathlib import Path

OUTPUT_FILE = "travel_info.json"

def ask(prompt: str, default: str = "") -> str:
    display = f"[{default}]" if default else ""
    val = input(f"  {prompt} {display}: ").strip()
    return val if val else default

def ask_bool(prompt: str) -> bool:
    val = input(f"  {prompt} (y/N): ").strip().lower()
    return val in ("y", "yes", "是", "Y")

def main():
    print("=" * 50)
    print("  印尼海关申报表 - 旅行信息填写向导")
    print("=" * 50)

    print("\n【个人信息】(请与护照一致)")
    full_name     = ask("护照姓名 (全名, 大写)")
    dob           = ask("出生日期 (YYYY-MM-DD, 如 1990-05-20)")
    gender        = ask("性别 (Male / Female)", "Male")
    nationality   = ask("国籍 (如 China, Malaysia)")
    passport_no   = ask("护照号码")
    passport_exp  = ask("护照有效期 (YYYY-MM-DD)")
    occupation    = ask("职业 (Entrepreneur/Employee/Student/Others)", "Entrepreneur")
    email         = ask("邮箱")
    phone         = ask("手机号 (含国际区号, 如 +60123456789)")

    print("\n【航班 & 行程信息】")
    flight_no     = ask("航班号 (如 AK123, MH321)")
    arrival_date  = ask("到达日期 (YYYY-MM-DD)")
    arrival_time  = ask("到达时间 (HH:MM, 如 14:30)")
    airport       = ask("到达机场代码 (CGK=雅加达, DPS=巴厘岛, SUB=泗水, MES=棉兰)", "DPS")
    visa_type     = ask("签证类型 (VOA / eVOA / Visa-Exempt)", "VOA")
    stay_days     = ask("预计停留天数", "7")
    num_bags      = ask("托运行李件数", "1")
    hotel_name    = ask("住宿酒店/地址名称")
    hotel_addr    = ask("住宿详细地址")
    hotel_city    = ask("住宿城市")

    print("\n【海关申报】")
    has_cash      = ask_bool("携带现金超过 1亿印尼盾 (~$6,400)?")
    has_dutiable  = ask_bool("携带应税物品 (礼品/电子产品等超出免税额)?")
    has_alcohol   = ask_bool("携带酒类?")
    alcohol_ml    = 0
    if has_alcohol:
        alcohol_ml = int(ask("酒类总量 (毫升, 免税上限 1000ml)", "0"))
    has_tobacco   = ask_bool("携带烟草?")
    tobacco_sticks = 0
    if has_tobacco:
        tobacco_sticks = int(ask("香烟数量 (支, 免税上限 200支)", "0"))
    has_electronics = ask_bool("携带新电子设备 (手机/电脑/平板等)?")
    electronics_desc = ""
    if has_electronics:
        electronics_desc = ask("电子设备描述 (如: iPhone 16, MacBook Pro)")
    goods_desc    = ask("其他物品说明 (没有可留空)", "")

    data = {
        "_comment": "印尼入境海关申报表数据 - 自动生成",
        "_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "personal": {
            "full_name": full_name,
            "date_of_birth": dob,
            "gender": gender,
            "nationality": nationality,
            "passport_number": passport_no,
            "passport_expiry": passport_exp,
            "occupation": occupation,
            "email": email,
            "phone": phone
        },
        "travel": {
            "flight_number": flight_no,
            "arrival_date": arrival_date,
            "arrival_time": arrival_time,
            "arrival_airport": airport,
            "visa_type": visa_type,
            "stay_duration_days": stay_days,
            "num_baggage": num_bags,
            "accommodation_name": hotel_name,
            "accommodation_address": hotel_addr,
            "accommodation_city": hotel_city
        },
        "customs_declaration": {
            "carrying_cash_over_100m_idr": has_cash,
            "carrying_dutiable_goods": has_dutiable,
            "carrying_alcohol": has_alcohol,
            "alcohol_quantity_ml": alcohol_ml,
            "carrying_tobacco": has_tobacco,
            "tobacco_quantity_sticks": tobacco_sticks,
            "carrying_electronics": has_electronics,
            "electronics_description": electronics_desc,
            "carrying_prohibited_items": False,
            "goods_description": goods_desc
        },
        "family_members": []
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 信息已保存到 {OUTPUT_FILE}")
    print("\n下一步 - 运行自动填表脚本:")
    print("  python fill_customs_form.py")
    print("  python fill_customs_form.py --headless   # 静默模式")
    print("  python fill_customs_form.py --land       # 陆路入境")

if __name__ == "__main__":
    main()
