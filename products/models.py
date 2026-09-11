from google import genai
from django.conf import settings
from django.db import models

class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="ชื่อแบรนด์")
    logo_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="ลิงก์รูปภาพโลโก้ (URL)")
    
    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="ชื่อหมวดหมู่")
    icon_emoji = models.CharField(max_length=10, default="🗂️", verbose_name="ไอคอน (Emoji)")

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name="ชื่อสินค้า")
    product_brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="แบรนด์")
    product_category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="หมวดหมู่")
    official_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="ราคาจากเว็บทางการ (อ้างอิง)")
    image_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="ลิงก์รูปภาพสินค้า (URL)")
    spec_summary = models.TextField(blank=True, null=True, verbose_name="สรุปสเปกโดย AI")
    pros_cons = models.TextField(blank=True, null=True, verbose_name="ข้อดีและข้อเสียโดย AI")
    ai_review_summary = models.TextField(blank=True, null=True, verbose_name="สรุปรีวิวภาพรวมโดย AI")

    def _fill_fallback(self):
        """เติมข้อความสำรองภาษาไทยในฟิลด์ที่ยังว่าง (ไม่เรียก API)"""
        if not self.spec_summary:
            self.spec_summary = "- สเปกขั้นสูงสำหรับรุ่นนี้\n- ประสิทธิภาพการใช้งานระดับท็อป\n- ดีไซน์สวยงาม ทันสมัย"
        if not self.pros_cons:
            self.pros_cons = "ข้อดี:\n- ประสิทธิภาพดี\n- ดีไซน์หรูหรา\n\nข้อเสีย:\n- ราคาสูง\n- อุปกรณ์ในกล่องมีจำกัด"
        if not self.ai_review_summary:
            self.ai_review_summary = f"เป็นสินค้าที่ได้รับความนิยมสูง ผู้ใช้ส่วนใหญ่พึงพอใจในคุณภาพและการใช้งานของ {self.name}"

    def save(self, *args, **kwargs):
        # Generate spec summary, pros/cons, and review summary if not already filled and API key exists
        has_blank = not self.spec_summary or not self.pros_cons or not self.ai_review_summary
        ai_on = getattr(settings, 'AI_ENABLED', True) and getattr(settings, 'GEMINI_API_KEY', None)
        if has_blank and not ai_on:
            # ปิด AI ไว้ (หรือไม่มีคีย์) — เติมข้อความสำรองทันที ไม่ต้องรอ API
            self._fill_fallback()
        elif has_blank:
            try:
                client = genai.Client(api_key=settings.GEMINI_API_KEY)
                
                # 1. Spec Summary
                if not self.spec_summary:
                    prompt_spec = f"""
                    คุณคือผู้เชี่ยวชาญด้านอุปกรณ์ไอที สรุปสเปกทางเทคนิคที่สำคัญและเป็นประโยชน์ของสินค้า '{self.name}' 
                    เป็นภาษาไทย เขียนในรูปแบบรายการ Bullet point สั้นๆ กระชับ 4-6 ข้อเท่านั้น และไม่ต้องมีคำนำหรือคำลงท้ายใดๆ
                    """
                    response_spec = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=prompt_spec
                    )
                    self.spec_summary = response_spec.text.strip()
                
                # 2. Pros and Cons
                if not self.pros_cons:
                    prompt_pros_cons = f"""
                    คุณคือผู้เชี่ยวชาญด้านสินค้าไอที สรุปจุดเด่น (ข้อดี) และจุดด้อย (ข้อเสีย) ของสินค้า '{self.name}' เป็นภาษาไทย 
                    เขียนในรูปแบบรายการข้อดีและข้อเสียแยกกันให้ชัดเจน สั้น กระชับ โดยแบ่งเป็น 'ข้อดี:' และ 'ข้อเสีย:' หัวข้อละ 2-3 ข้อ 
                    และไม่ต้องมีคำนำหรือคำลงท้ายใดๆ
                    """
                    response_pc = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=prompt_pros_cons
                    )
                    self.pros_cons = response_pc.text.strip()
                
                # 3. AI Review Summary (Product overall)
                if not self.ai_review_summary:
                    prompt_review = f"""
                    คุณคือผู้ช่วยช้อปปิ้งออนไลน์ สรุปภาพรวมความคิดเห็นและรีวิวของผู้ใช้งานต่อสินค้า '{self.name}' 
                    เป็นภาษาไทยสั้นๆ 1-2 ประโยค กระชับ และตรงประเด็น โดยไม่ต้องมีคำนำหรือคำลงท้ายใดๆ
                    """
                    response_review = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=prompt_review
                    )
                    self.ai_review_summary = response_review.text.strip()
            except Exception as e:
                print("Gemini API Product Save Error:", e)
                # Fallback mock defaults if generation fails
                self._fill_fallback()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class ProductListing(models.Model):
    PLATFORM_CHOICES = [
        ('shopee', 'Shopee'),
        ('lazada', 'Lazada'),
        ('official', 'Official Website')
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='listings', verbose_name="สินค้า")
    shop_name = models.CharField(max_length=255, verbose_name="ชื่อร้านค้า")
    platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES, verbose_name="แพลตฟอร์ม")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="ราคาขาย")
    url = models.URLField(max_length=500, verbose_name="ลิงก์สินค้า")
    trust_score = models.IntegerField(default=0, verbose_name="Trust Score (เต็ม 100)")
    is_scam_warning = models.BooleanField(default=False, verbose_name="ป้ายเตือนมิจฉาชีพ")
    ai_summary = models.TextField(blank=True, null=True, verbose_name="AI สรุปรีวิว")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="อัปเดตล่าสุด")

    def _fill_fallback(self):
        """เติมข้อความสำรองภาษาไทยถ้า ai_summary ยังว่าง (ไม่เรียก API)"""
        if not self.ai_summary:
            self.ai_summary = "ระบบ AI ไม่สามารถวิเคราะห์ได้ในขณะนี้"

    def save(self, *args, **kwargs):
        ai_on = getattr(settings, 'AI_ENABLED', True) and getattr(settings, 'GEMINI_API_KEY', None)
        if not self.ai_summary and not ai_on:
            self._fill_fallback()
        elif not self.ai_summary:
            try:
                client = genai.Client(api_key=settings.GEMINI_API_KEY)
                prompt = f"""
                คุณคือผู้ช่วยช้อปปิ้งออนไลน์ ตอบด้วยภาษาไทยสั้นๆ กระชับ ไม่เกิน 2 ประโยค
                โปรดวิเคราะห์ความน่าเชื่อถือของการซื้อสินค้านี้:
                - สินค้า: {self.product.name}
                - ร้านค้า: {self.shop_name} บนแพลตฟอร์ม {self.get_platform_display()}
                - Trust Score: {self.trust_score} / 100
                - ป้ายเตือนมิจฉาชีพ: {"มี" if self.is_scam_warning else "ไม่มี"}
                คำสั่ง: ถ้าระดับคะแนนสูงให้แนะนำให้ซื้อ ถ้าระดับคะแนนต่ำหรือมีป้ายเตือน ให้เตือนผู้ใช้อย่างเด็ดขาด
                """
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                self.ai_summary = response.text.strip()
            except Exception as e:
                self._fill_fallback()
                print("Gemini API Error:", e)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.shop_name} - {self.product.name}"


class ShopReport(models.Model):
    STATUS_CHOICES = [
        ('pending', 'รอตรวจสอบ'),
        ('reviewed', 'ตรวจสอบแล้ว'),
        ('rejected', 'ไม่พบปัญหา'),
    ]

    listing = models.ForeignKey(ProductListing, on_delete=models.CASCADE, related_name='reports', verbose_name="ร้านค้าที่ถูกรายงาน")
    reason = models.TextField(verbose_name="เหตุผลการรายงาน")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending', verbose_name="สถานะการตรวจสอบ")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="วันเวลาที่รายงาน")

    def __str__(self):
        return f"รายงาน {self.listing.shop_name} ({self.get_status_display()})"
