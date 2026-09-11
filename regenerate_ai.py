import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tiap_ai.settings')
django.setup()

from products.models import ProductListing

# Find all listings with failed AI summaries
listings = ProductListing.objects.filter(ai_summary="ระบบ AI ไม่สามารถวิเคราะห์ได้ในขณะนี้")
count = listings.count()
print(f"พบรายการร้านค้าที่มีปัญหาในการสรุปรีวิวด้วย AI ทั้งหมด {count} รายการ")

if count > 0:
    print("กำลังเริ่มสร้างสรุปรีวิวโดย AI ใหม่อีกครั้ง...")
    for idx, listing in enumerate(listings, 1):
        print(f"[{idx}/{count}] กำลังสร้างสรุปสำหรับ {listing.product.name} ({listing.shop_name})...")
        # Reset ai_summary to trigger the save() method to call Gemini API
        listing.ai_summary = None
        listing.save()
    print("เสร็จสิ้นการรันระบบสรุปรีวิวโดย AI แล้วครับ! 🎉")
else:
    print("ไม่พบร้านค้าที่ต้องสรุปรีวิวใหม่")
