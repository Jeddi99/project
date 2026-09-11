from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Brand, Category, Product, ProductListing, ShopReport


# ปิด AI ในทุกเทสต์ เพื่อไม่ให้ save() ยิง Gemini จริงตอนรันเทสต์
@override_settings(AI_ENABLED=False)
class ShopReportTests(TestCase):
    """ครอบฟีเจอร์ที่ใช้เดโม 11 ก.ย. — Create/Retrieve ของ ShopReport"""

    def setUp(self):
        brand = Brand.objects.create(name="Apple")
        category = Category.objects.create(name="Smartphones")
        self.product = Product.objects.create(
            name="iPhone ทดสอบ",
            product_brand=brand,
            product_category=category,
            official_price=48900,
        )
        self.listing = ProductListing.objects.create(
            product=self.product,
            shop_name="Apple Store (Official)",
            platform="official",
            price=48900,
            url="https://example.com/",
            trust_score=100,
        )

    def test_post_สร้างรายงานและ_redirect_กลับหน้าสินค้า(self):
        """Create: ส่งฟอร์ม → เกิดแถวใหม่ 1 แถว แล้วเด้งกลับหน้าสินค้า"""
        response = self.client.post(
            reverse('report_shop', args=[self.listing.id]),
            {'reason': 'สินค้าปลอม'},
        )

        self.assertRedirects(
            response, reverse('product_detail', args=[self.product.id])
        )
        self.assertEqual(ShopReport.objects.count(), 1)
        report = ShopReport.objects.get()
        self.assertEqual(report.listing, self.listing)
        self.assertEqual(report.reason, 'สินค้าปลอม')

    def test_รายงานใหม่ได้สถานะ_pending_อัตโนมัติ(self):
        """default='pending' ทำให้รายงานเข้าคิวรอตรวจสอบเสมอ"""
        report = ShopReport.objects.create(listing=self.listing, reason='ทดสอบ')

        self.assertEqual(report.status, 'pending')
        self.assertEqual(report.get_status_display(), 'รอตรวจสอบ')
        self.assertIsNotNone(report.created_at)

    def test_get_ตรงๆ_ไม่สร้างแถวและไม่พัง(self):
        """กันบั๊กเดิมที่อ้างตัวแปร listing นอกบล็อก POST แล้วได้ NameError 500"""
        response = self.client.get(reverse('report_shop', args=[self.listing.id]))

        self.assertRedirects(
            response, reverse('product_detail', args=[self.product.id])
        )
        self.assertEqual(ShopReport.objects.count(), 0)

    def test_listing_id_ที่ไม่มีอยู่_ได้_404(self):
        """get_object_or_404 ทำให้ id มั่วกลายเป็น 404 แทน DoesNotExist 500"""
        response = self.client.get(reverse('report_shop', args=[999999]))

        self.assertEqual(response.status_code, 404)

    def test_หน้าสินค้าแสดงฟอร์มรายงานครบทุกร้าน(self):
        """มีร้าน 2 ร้าน ต้องมีฟอร์ม 2 อัน และต้องมี csrf token"""
        ProductListing.objects.create(
            product=self.product,
            shop_name="ร้านที่สอง",
            platform="shopee",
            price=44900,
            url="https://example.com/2",
            trust_score=80,
        )

        html = self.client.get(
            reverse('product_detail', args=[self.product.id])
        ).content.decode()

        self.assertEqual(html.count('action="/report-shop/'), 2)
        self.assertIn('csrfmiddlewaretoken', html)

    def test_ลบ_listing_แล้วรายงานหายตาม_cascade(self):
        """on_delete=CASCADE: รายงานไม่มีความหมายถ้าร้านที่ถูกรายงานหายไป"""
        ShopReport.objects.create(listing=self.listing, reason='ทดสอบ')
        self.assertEqual(ShopReport.objects.count(), 1)

        self.listing.delete()

        self.assertEqual(ShopReport.objects.count(), 0)

    def test_str_ของรายงานอ่านออก(self):
        report = ShopReport.objects.create(listing=self.listing, reason='ทดสอบ')

        self.assertIn('Apple Store (Official)', str(report))
        self.assertIn('รอตรวจสอบ', str(report))


class AIKillSwitchTests(TestCase):
    """สวิตช์ AI_ENABLED — กันหน้าค้างเพราะ Gemini ตอนกด Save ใน admin"""

    @override_settings(AI_ENABLED=False, GEMINI_API_KEY='คีย์ปลอม')
    def test_ปิด_ai_แล้วเติมข้อความสำรองโดยไม่เรียก_api(self):
        """ปิดสวิตช์แล้วฟิลด์ต้องไม่ว่าง — ถ้าปล่อยว่างหน้าสินค้าจะโล่งกลางเดโม"""
        product = Product.objects.create(name="มือถือทดสอบ", official_price=1000)

        self.assertTrue(product.spec_summary)
        self.assertTrue(product.pros_cons)
        self.assertTrue(product.ai_review_summary)
        self.assertIn('มือถือทดสอบ', product.ai_review_summary)

    @override_settings(AI_ENABLED=False, GEMINI_API_KEY='คีย์ปลอม')
    def test_ปิด_ai_แล้ว_listing_ก็ได้ข้อความสำรอง(self):
        product = Product.objects.create(name="มือถือทดสอบ", official_price=1000)

        listing = ProductListing.objects.create(
            product=product,
            shop_name="ร้านทดสอบ",
            platform="shopee",
            price=900,
            url="https://example.com/",
        )

        self.assertTrue(listing.ai_summary)

    @override_settings(AI_ENABLED=False, GEMINI_API_KEY='คีย์ปลอม')
    def test_ไม่ทับข้อความที่กรอกมาเองแล้ว(self):
        """save() ต้องเติมเฉพาะฟิลด์ที่ว่าง — ข้อมูล seed ที่เขียนไว้ห้ามโดนทับ"""
        product = Product.objects.create(
            name="มือถือทดสอบ",
            official_price=1000,
            spec_summary="สเปกที่กรอกเอง",
            pros_cons="ข้อดีข้อเสียที่กรอกเอง",
            ai_review_summary="รีวิวที่กรอกเอง",
        )

        self.assertEqual(product.spec_summary, "สเปกที่กรอกเอง")
        self.assertEqual(product.pros_cons, "ข้อดีข้อเสียที่กรอกเอง")
        self.assertEqual(product.ai_review_summary, "รีวิวที่กรอกเอง")


@override_settings(AI_ENABLED=False)
class PublicReportsPageTests(TestCase):
    """หน้า /reports/ — Retrieve ที่ไม่ต้องล็อกอิน (สำรองของหน้า admin)"""

    def setUp(self):
        self.product = Product.objects.create(name="iPhone ทดสอบ", official_price=48900)
        self.listing = ProductListing.objects.create(
            product=self.product,
            shop_name="ร้านทดสอบ",
            platform="shopee",
            price=44900,
            url="https://example.com/",
        )

    def test_เข้าหน้ารายงานได้โดยไม่ต้องล็อกอิน(self):
        """จุดสำคัญ: ถ้าล็อกอิน admin ไม่ได้ ยังมี Retrieve ให้โชว์"""
        ShopReport.objects.create(listing=self.listing, reason='ของปลอม')

        response = self.client.get(reverse('reports'))

        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn('ร้านทดสอบ', html)
        self.assertIn('ของปลอม', html)
        self.assertIn('รอตรวจสอบ', html)

    def test_ยังไม่มีรายงานแสดงข้อความว่าง(self):
        html = self.client.get(reverse('reports')).content.decode()

        self.assertIn('ยังไม่มีรายงานร้านค้า', html)

    def test_เรียงรายงานใหม่สุดขึ้นก่อน(self):
        ShopReport.objects.create(listing=self.listing, reason='รายงานเก่า')
        ShopReport.objects.create(listing=self.listing, reason='รายงานใหม่')

        reports = list(self.client.get(reverse('reports')).context['reports'])

        self.assertEqual(reports[0].reason, 'รายงานใหม่')

    def test_ป้ายจำนวนรายงานบนการ์ดร้าน(self):
        ShopReport.objects.create(listing=self.listing, reason='ทดสอบ')
        ShopReport.objects.create(listing=self.listing, reason='ทดสอบ 2')

        html = self.client.get(
            reverse('product_detail', args=[self.product.id])
        ).content.decode()

        self.assertIn('ถูกรายงาน 2 ครั้ง', html)


@override_settings(AI_ENABLED=False)
class AddProductPageTests(TestCase):
    """หน้า /product/add/ — Create สินค้าจากฝั่งผู้ใช้ แล้วโผล่บนหน้าแรก"""

    def setUp(self):
        self.brand = Brand.objects.create(name="Apple")
        self.category = Category.objects.create(name="Smartphones")

    def test_หน้าฟอร์มแสดงแบรนด์และหมวดหมู่ให้เลือก(self):
        html = self.client.get(reverse('add_product')).content.decode()

        self.assertIn('Apple', html)
        self.assertIn('Smartphones', html)
        self.assertIn('csrfmiddlewaretoken', html)

    def test_post_สร้างสินค้าแล้วเด้งกลับหน้าแรก(self):
        response = self.client.post(reverse('add_product'), {
            'name': 'iPhone ทดสอบ',
            'official_price': '52900',
            'product_brand': self.brand.id,
            'product_category': self.category.id,
        })

        self.assertRedirects(response, reverse('dashboard'))
        product = Product.objects.get(name='iPhone ทดสอบ')
        self.assertEqual(product.product_brand, self.brand)
        self.assertEqual(product.product_category, self.category)

    def test_สินค้าที่เพิ่งสร้างโผล่บนหน้าแรก(self):
        """หัวใจของสิ่งที่ต้องการ: create แล้วสินค้าโชว์ในหน้า dashboard"""
        self.client.post(reverse('add_product'), {
            'name': 'มือถือรุ่นใหม่ล่าสุด',
            'official_price': '30000',
            'product_category': self.category.id,
        })

        html = self.client.get(reverse('dashboard')).content.decode()

        self.assertIn('มือถือรุ่นใหม่ล่าสุด', html)

    def test_สินค้าใหม่สุดอยู่บนสุดของรายการ(self):
        for name in ['เครื่องเก่า', 'เครื่องใหม่']:
            self.client.post(reverse('add_product'), {
                'name': name, 'official_price': '1000',
                'product_category': self.category.id,
            })

        products = self.client.get(reverse('dashboard')).context['grouped_products']
        first = list(products)[0][1][0]

        self.assertEqual(first.name, 'เครื่องใหม่')

    def test_เว้นแบรนด์กับรูปว่างได้(self):
        """ทั้งสองช่องไม่บังคับ — ส่งค่าว่างต้องไม่พัง"""
        response = self.client.post(reverse('add_product'), {
            'name': 'ไม่ระบุแบรนด์',
            'official_price': '999',
            'product_brand': '',
            'product_category': '',
            'image_url': '',
        })

        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(name='ไม่ระบุแบรนด์')
        self.assertIsNone(product.product_brand)
        self.assertIsNone(product.image_url)

    def test_ปุ่มเพิ่มสินค้าอยู่บนหน้าแรก(self):
        html = self.client.get(reverse('dashboard')).content.decode()

        self.assertIn(reverse('add_product'), html)
