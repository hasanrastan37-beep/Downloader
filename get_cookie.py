import json
import browser_cookie3

# کوکی‌های دامنه مورد نظر را از فایرفاکس دریافت کن
# به جای 'example.com'، دامنه سایت خودت را وارد کن
cookies = browser_cookie3.firefox(domain_name='example.com')

# کوکی‌ها را به شکل دیکشنری {نام: مقدار} در بیاور
cookie_dict = {cookie.name: cookie.value for cookie in cookies}

# در فایل cookies.json ذخیره کن
with open('cookies.json', 'w') as f:
    json.dump({ 'example.com': cookie_dict }, f, indent=2)

print("✅ کوکی‌ها با موفقیت در فایل cookies.json ذخیره شدند.")
