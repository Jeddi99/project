import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tiap_ai.settings')
django.setup()

from products.models import Brand, Category, Product, ProductListing

# 1. Clean existing database
print("กำลังล้างข้อมูลเก่าในฐานข้อมูล...")
ProductListing.objects.all().delete()
Product.objects.all().delete()
Brand.objects.all().delete()
Category.objects.all().delete()

# 2. Create Brands
print("กำลังสร้างข้อมูลแบรนด์ (Brands)...")
brands_data = {
    "Apple": "https://upload.wikimedia.org/wikipedia/commons/f/fa/Apple_logo_black.svg",
    "Samsung": "https://upload.wikimedia.org/wikipedia/commons/2/24/Samsung_Logo.svg",
    "Xiaomi": "https://upload.wikimedia.org/wikipedia/commons/2/29/Xiaomi_logo.svg",
    "Google": "https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg"
}
brands = {}
for name, logo in brands_data.items():
    brand, _ = Brand.objects.get_or_create(name=name, defaults={"logo_url": logo})
    brands[name] = brand

# 3. Create Categories
print("กำลังสร้างข้อมูลหมวดหมู่ (Categories)...")
categories_data = {
    "Smartphones": "📱"
}
categories = {}
for name, emoji in categories_data.items():
    cat, _ = Category.objects.get_or_create(name=name, defaults={"icon_emoji": emoji})
    categories[name] = cat

# 4. Create Products & Listings
print("กำลังสร้างข้อมูลสินค้าและร้านค้าเปรียบเทียบราคา...")

# Product 1: iPhone 15 Pro Max
p1 = Product.objects.create(
    name="iPhone 15 Pro Max (256GB)",
    product_brand=brands["Apple"],
    product_category=categories["Smartphones"],
    official_price=48900.00,
    image_url="https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=600&auto=format&fit=crop&q=60",
    spec_summary="- หน้าจอ Super Retina XDR OLED 6.7 นิ้ว ProMotion 120Hz\n- ชิปเซ็ต Apple A17 Pro (3nm) ทรงประสิทธิภาพ\n- กล้องหลัก 48MP ซูม Optical 5x เลนส์ Telephoto คมชัดสูง\n- ดีไซน์วัสดุไทเทเนียม แข็งแกร่ง ทนทาน และน้ำหนักเบาขึ้น\n- พอร์ตเชื่อมต่อ USB-C 3.0 ถ่ายโอนข้อมูลรวดเร็ว\n- แบตเตอรี่ใช้งานได้ยาวนานสูงสุด 29 ชั่วโมงในการเล่นวิดีโอ",
    pros_cons="ข้อดี:\n- วัสดุไทเทเนียมสัมผัสพรีเมียมและเบาลงอย่างเห็นได้ชัดเมื่อเทียบกับรุ่นก่อน\n- ชิป A17 Pro รองรับเกมระดับคอนโซลได้อย่างลื่นไหล\n- เลนส์ซูม 5x ถ่ายระยะไกลได้สวยงามและมีระบบกันสั่นยอดเยี่ยม\n\nข้อเสีย:\n- ราคาเริ่มต้นเครื่องศูนย์ค่อนข้างสูงมาก\n- ไม่แถมหัวชาร์จอะแดปเตอร์มาให้ในกล่อง\n- ความเร็วชาร์จสูงสุดยังอยู่ที่ประมาณ 25W",
    ai_review_summary="ผู้ใช้ส่วนใหญ่ประทับใจความเร็วชิป A17 Pro และน้ำหนักไทเทเนียมที่เบาขึ้นอย่างชัดเจน แต่อุปกรณ์ชาร์จและความเร็วในการชาร์จยังคงเป็นจุดติหลัก"
)
ProductListing.objects.create(
    product=p1,
    shop_name="Apple Store (Official)",
    platform="official",
    price=48900.00,
    url="https://www.apple.com/th/shop/buy-iphone/iphone-15-pro",
    trust_score=100,
    is_scam_warning=False,
    ai_summary="ร้านค้าอย่างเป็นทางการของ Apple รับประกันสินค้าแท้ 100% จัดส่งฟรีและสามารถเคลมกับศูนย์ได้โดยตรง ปลอดภัยที่สุดในการซื้อ"
)
ProductListing.objects.create(
    product=p1,
    shop_name="Banana IT (Lazada Mall)",
    platform="lazada",
    price=46900.00,
    url="https://www.lazada.co.th/catalog/?q=iphone+15+pro+max+banana+it",
    trust_score=97,
    is_scam_warning=False,
    ai_summary="ร้านตัวแทนจำหน่ายอย่างเป็นทางการ มั่นใจได้เรื่องคุณภาพสินค้าแท้ บริการหลังการขายดีมาก มีประกันศูนย์ไทย 1 ปีเต็ม"
)
ProductListing.objects.create(
    product=p1,
    shop_name="ร้านมือถือราคาถูก_MBK (Shopee)",
    platform="shopee",
    price=24900.00,
    url="https://shopee.co.th/search?keyword=iphone%2015%20pro%20max",
    trust_score=35,
    is_scam_warning=True,
    ai_summary="อันตราย! ราคาถูกกว่าศูนย์มากกว่า 50% มีความเสี่ยงสูงมากที่จะเป็นเครื่องรีเฟอร์บิชคุณภาพต่ำ หรือร้านค้าปลอมโกงเงิน ห้ามทำรายการเด็ดขาด"
)

# Product 2: Samsung Galaxy S24 Ultra
p2 = Product.objects.create(
    name="Samsung Galaxy S24 Ultra (512GB)",
    product_brand=brands["Samsung"],
    product_category=categories["Smartphones"],
    official_price=46900.00,
    image_url="https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=600&auto=format&fit=crop&q=60",
    spec_summary="- หน้าจอ Dynamic AMOLED 2X 6.8 นิ้ว 120Hz แบบแบนราบ\n- ชิปเซ็ต Snapdragon 8 Gen 3 for Galaxy (4nm) เร็วแรงที่สุด\n- กล้องหลัง 4 เลนส์ คมชัดสูงสุด 200MP ซูม Optical 5x และ Space Zoom 100x\n- มาพร้อมปากกา S Pen ในตัวเครื่องใช้งานสะดวก\n- ระบบระบายความร้อน Vapor Chamber ใหญ่ขึ้น 1.9 เท่า\n- ขอบเฟรมวัสดุไทเทเนียม แข็งแกร่งทนทานพร้อมกระจกลดแสงสะท้อน Corning Gorilla Armor",
    pros_cons="ข้อดี:\n- กระจกหน้าจอรุ่นใหม่ลดแสงสะท้อนได้ดีมากและช่วยให้อ่านหน้าจอในแดดจ้าได้ง่าย\n- ปากกา S Pen ใช้งานได้ลื่นไหล มีลูกเล่นวาดเขียนและสั่งการระยะไกลดีเยี่ยม\n- ฟีเจอร์ Galaxy AI ช่วยอำนวยความสะดวกในการแปลภาษา ค้นหาข้อมูล และแต่งรูป\n\nข้อเสีย:\n- ตัวเครื่องมีขนาดใหญ่และน้ำหนักค่อนข้างมาก ถือใช้งานมือเดียวลำบาก\n- ระบบชาร์จไว 45W ยังไม่เร็วเท่าแบรนด์คู่แข่งจากจีน\n- ราคาจำหน่ายปรับตัวสูงขึ้นกว่ารุ่น S23 Ultra ตอนเปิดตัว",
    ai_review_summary="ผู้ใช้พึงพอใจกับฟีเจอร์ Galaxy AI และขอบจอแบนราบที่ลดแสงสะท้อนได้อย่างดีเยี่ยม แม้ตัวเครื่องจะหนาและราคาค่อนข้างสูงกว่ารุ่นเดิม"
)
ProductListing.objects.create(
    product=p2,
    shop_name="Samsung Thailand Store",
    platform="official",
    price=46900.00,
    url="https://www.samsung.com/th/smartphones/galaxy-s24-ultra/buy/",
    trust_score=100,
    is_scam_warning=False,
    ai_summary="ซื้อตรงจากแบรนด์การันตีเครื่องศูนย์แท้ รับสิทธิประโยชน์โปรโมชั่นเปิดตัวและประกันเครื่องอย่างเป็นทางการสูงสุด"
)
ProductListing.objects.create(
    product=p2,
    shop_name="Jaymart Official (Shopee Mall)",
    platform="shopee",
    price=44900.00,
    url="https://shopee.co.th/search?keyword=samsung%20galaxy%20s24%20ultra%20jaymart",
    trust_score=98,
    is_scam_warning=False,
    ai_summary="ร้านตัวแทนจำหน่ายที่จดทะเบียนถูกต้อง มีประกันศูนย์ไทย และระบบรับประกันความพึงพอใจของ Shopee Mall ปลอดภัยสูง"
)
ProductListing.objects.create(
    product=p2,
    shop_name="SuperVIP_Mobile (Lazada)",
    platform="lazada",
    price=19900.00,
    url="https://www.lazada.co.th/catalog/?q=samsung+galaxy+s24+ultra",
    trust_score=28,
    is_scam_warning=True,
    ai_summary="แจ้งเตือนกลโกง! ร้านค้าแอบอ้างสัญลักษณ์ทางการ ราคาถูกเกินความจริงอย่างปกติ คาดว่าเป็นเพจมิจฉาชีพหรือการหลอกลวงเก็บเงินปลายทาง"
)


# Product 3: Xiaomi 14 Ultra
p3 = Product.objects.create(
    name="Xiaomi 14 Ultra (512GB)",
    product_brand=brands["Xiaomi"],
    product_category=categories["Smartphones"],
    official_price=42990.00,
    image_url="https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600&auto=format&fit=crop&q=60",
    spec_summary="- หน้าจอ AMOLED 6.73 นิ้ว WQHD+ 120Hz ความสว่างสูงสุด 3000 nits\n- ชิปเซ็ต Snapdragon 8 Gen 3 (4nm) พร้อมแรม LPDDR5X\n- กล้องหลัง 4 เลนส์ 50MP ปรับรูรับแสงได้ f/1.63-f/4.0 จูนสีโดย Leica\n- แบตเตอรี่ 5300mAh ชาร์จไว 90W และชาร์จไร้สาย 80W\n- บอดี้กันน้ำกันฝุ่นมาตรฐาน IP68",
    pros_cons="ข้อดี:\n- ระบบกล้อง Leica ให้โทนสีสวยเป็นเอกลักษณ์และรูรับแสงปรับได้จริง\n- ชาร์จไว 90W เต็มในเวลาไม่ถึงครึ่งชั่วโมง\n- หน้าจอสว่างมาก ใช้กลางแดดจัดได้สบาย\n\nข้อเสีย:\n- ตัวเครื่องหนาและหนักกว่าคู่แข่งในระดับเดียวกัน\n- ระบบ HyperOS ยังมีแอปติดตั้งมาให้เกินจำเป็น\n- ศูนย์บริการในไทยมีน้อยกว่าแบรนด์หลัก",
    ai_review_summary="ผู้ใช้ชื่นชมคุณภาพกล้อง Leica และความเร็วในการชาร์จเป็นอย่างมาก แต่ยังติเรื่องน้ำหนักตัวเครื่องและจำนวนศูนย์บริการในไทย"
)
ProductListing.objects.create(
    product=p3,
    shop_name="Xiaomi Thailand Official Store",
    platform="official",
    price=42990.00,
    url="https://www.mi.com/th/product/xiaomi-14-ultra/",
    trust_score=100,
    is_scam_warning=False,
    ai_summary="ร้านค้าทางการของ Xiaomi ประเทศไทย รับประกันศูนย์ไทย 1 ปี พร้อมบริการหลังการขายเต็มรูปแบบ ปลอดภัยที่สุดสำหรับการซื้อ"
)
ProductListing.objects.create(
    product=p3,
    shop_name="Advice IT (Lazada Mall)",
    platform="lazada",
    price=40990.00,
    url="https://www.lazada.co.th/catalog/?q=xiaomi+14+ultra+advice",
    trust_score=95,
    is_scam_warning=False,
    ai_summary="ตัวแทนจำหน่ายรายใหญ่ที่มีหน้าร้านจริงทั่วประเทศ สินค้าเป็นเครื่องศูนย์ไทยแท้ มีใบกำกับภาษีและเคลมประกันได้ตามปกติ"
)
ProductListing.objects.create(
    product=p3,
    shop_name="mobile_outlet_hotdeal (Shopee)",
    platform="shopee",
    price=18900.00,
    url="https://shopee.co.th/search?keyword=xiaomi%2014%20ultra",
    trust_score=22,
    is_scam_warning=True,
    ai_summary="อันตรายอย่างยิ่ง! ราคาต่ำกว่าราคาทางการเกิน 50% ร้านเพิ่งเปิดใหม่และไม่มีประวัติการขาย มีความเสี่ยงสูงมากว่าเป็นมิจฉาชีพ"
)

# Product 4: Google Pixel 8 Pro
p4 = Product.objects.create(
    name="Google Pixel 8 Pro (256GB)",
    product_brand=brands["Google"],
    product_category=categories["Smartphones"],
    official_price=37900.00,
    image_url="https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=600&auto=format&fit=crop&q=60",
    spec_summary="- หน้าจอ Super Actua LTPO OLED 6.7 นิ้ว 120Hz\n- ชิปเซ็ต Google Tensor G3 ออกแบบมาเพื่องาน AI โดยเฉพาะ\n- กล้องหลัง 3 เลนส์ 50MP พร้อมฟีเจอร์ Magic Editor และ Best Take\n- รับประกันอัปเดต Android และแพตช์ความปลอดภัยยาวนาน 7 ปี\n- เซ็นเซอร์วัดอุณหภูมิในตัวเครื่อง",
    pros_cons="ข้อดี:\n- ซอฟต์แวร์กล้องประมวลผลภาพดีที่สุดในตลาด โดยเฉพาะโหมดกลางคืน\n- ได้รับอัปเดตระบบยาวนานถึง 7 ปี คุ้มค่าในระยะยาว\n- ฟีเจอร์ AI ช่วยลบวัตถุและแก้ไขภาพได้อย่างแนบเนียน\n\nข้อเสีย:\n- ชิป Tensor G3 ประสิทธิภาพเกมสู้ Snapdragon รุ่นท็อปไม่ได้\n- ตัวเครื่องร้อนง่ายเมื่อใช้งานหนักต่อเนื่อง\n- ไม่มีจำหน่ายอย่างเป็นทางการในไทย ต้องซื้อผ่านตัวแทน",
    ai_review_summary="ผู้ใช้ยกให้เป็นมือถือถ่ายภาพที่ดีที่สุดรุ่นหนึ่ง และประทับใจนโยบายอัปเดต 7 ปี แต่ยังติเรื่องความร้อนและประสิทธิภาพเกมของชิป Tensor"
)
ProductListing.objects.create(
    product=p4,
    shop_name="Google Store (US)",
    platform="official",
    price=37900.00,
    url="https://store.google.com/product/pixel_8_pro",
    trust_score=100,
    is_scam_warning=False,
    ai_summary="ร้านค้าทางการของ Google รับประกันเครื่องแท้แน่นอน แต่ไม่มีศูนย์บริการในไทย หากเครื่องมีปัญหาจะเคลมยากกว่าเครื่องศูนย์ไทย"
)
ProductListing.objects.create(
    product=p4,
    shop_name="iStudio by Comseven (Shopee Mall)",
    platform="shopee",
    price=36500.00,
    url="https://shopee.co.th/search?keyword=google%20pixel%208%20pro",
    trust_score=93,
    is_scam_warning=False,
    ai_summary="ร้านตัวแทนจำหน่ายใน Shopee Mall มีระบบคุ้มครองผู้ซื้อและคืนสินค้าได้ 15 วัน ความน่าเชื่อถือสูง แต่เป็นเครื่องหิ้วประกันร้าน"
)
ProductListing.objects.create(
    product=p4,
    shop_name="PixelShop_Direct_TH (Lazada)",
    platform="lazada",
    price=14900.00,
    url="https://www.lazada.co.th/catalog/?q=google+pixel+8+pro",
    trust_score=18,
    is_scam_warning=True,
    ai_summary="สัญญาณหลอกลวงชัดเจน! ราคาต่ำกว่าท้องตลาดกว่า 60% รีวิวในร้านมีลักษณะเป็นบอทปั่น ห้ามโอนเงินหรือทำรายการเด็ดขาด"
)

print("เติมข้อมูลสำเร็จเสร็จสิ้นเรียบร้อยแล้วครับ! 🎉")
