#!/usr/bin/env python3
"""
مثال شامل على استخدام نظام API المتصفح والمتحكم
"""

import requests
import json
import time

# عناوين الـ APIs
CONTROLLER_API = "http://localhost:8000"

def example_basic_usage():
    """مثال أساسي على الاستخدام"""
    print("=== مثال أساسي على الاستخدام ===")
    
    try:
        # 1. بدء جلسة المتصفح
        print("1. بدء جلسة المتصفح...")
        response = requests.post(f"{CONTROLLER_API}/start", json={"headless": True})
        print(f"   النتيجة: {response.json()['status']}")
        
        # 2. التنقل إلى موقع
        print("2. التنقل إلى موقع GitHub...")
        response = requests.post(f"{CONTROLLER_API}/navigate", 
                               json={"url": "https://httpbin.org/html"})
        print(f"   النتيجة: {response.json()['status']}")
        
        # 3. فحص الصفحة
        print("3. فحص محتوى الصفحة...")
        response = requests.get(f"{CONTROLLER_API}/scan")
        data = response.json()
        
        if data['status'] == 'success':
            elements = data['elements_table']
            page_info = data['page_info']
            
            print(f"   عنوان الصفحة: {page_info['title']}")
            print(f"   عدد العناصر: {page_info['elements_count']}")
            
            # عرض العناصر القابلة للنقر
            clickable = [e for e in elements if e['clickable']]
            print(f"   العناصر القابلة للنقر: {len(clickable)}")
            
            # عرض حقول الإدخال
            inputs = [e for e in elements if e['input']]
            print(f"   حقول الإدخال: {len(inputs)}")
            
            # عرض أول 5 عناصر
            print("\n   أول 5 عناصر:")
            for element in elements[:5]:
                print(f"     - {element['type']}: {element['text'][:40]}")
        
        # 4. إغلاق المتصفح
        print("4. إغلاق المتصفح...")
        response = requests.post(f"{CONTROLLER_API}/close")
        print(f"   النتيجة: {response.json()['status']}")
        
        print("✅ تم إنجاز المثال الأساسي بنجاح!")
        
    except Exception as e:
        print(f"❌ خطأ: {e}")

def example_full_workflow():
    """مثال على سير العمل الكامل"""
    print("\n=== مثال سير العمل الكامل ===")
    
    try:
        # تنفيذ سير العمل الكامل في طلب واحد
        response = requests.post(f"{CONTROLLER_API}/full-workflow", 
                               json={
                                   "url": "https://example.com",
                                   "headless": True
                               })
        
        data = response.json()
        
        if data['status'] == 'success':
            workflow = data['workflow_steps']
            scan_data = workflow['page_scan']
            
            if scan_data['status'] == 'success':
                page_info = scan_data['page_info']
                elements = scan_data['elements_table']
                
                print(f"✅ سير العمل اكتمل بنجاح!")
                print(f"   الموقع: {page_info['url']}")
                print(f"   العنوان: {page_info['title']}")
                print(f"   عدد العناصر: {page_info['elements_count']}")
                
                # تحليل أنواع العناصر
                element_types = {}
                for element in elements:
                    element_type = element['type']
                    element_types[element_type] = element_types.get(element_type, 0) + 1
                
                print("\n   إحصائيات العناصر:")
                for elem_type, count in sorted(element_types.items()):
                    print(f"     {elem_type}: {count}")
            else:
                print(f"❌ فشل فحص الصفحة: {scan_data['message']}")
        else:
            print(f"❌ فشل سير العمل: {data['message']}")
            
    except Exception as e:
        print(f"❌ خطأ: {e}")

def example_detailed_analysis():
    """مثال على التحليل التفصيلي"""
    print("\n=== مثال التحليل التفصيلي ===")
    
    try:
        # بدء جلسة
        requests.post(f"{CONTROLLER_API}/start", json={"headless": True})
        
        # التنقل إلى موقع معقد
        requests.post(f"{CONTROLLER_API}/navigate", 
                     json={"url": "https://httpbin.org/forms/post"})
        
        # فحص الصفحة
        response = requests.get(f"{CONTROLLER_API}/scan")
        data = response.json()
        
        if data['status'] == 'success':
            elements = data['elements_table']
            
            print("📊 تحليل تفصيلي للصفحة:")
            
            # تحليل العناصر التفاعلية
            buttons = [e for e in elements if e['type'] == 'button']
            links = [e for e in elements if e['type'] == 'link']
            inputs = [e for e in elements if e['input']]
            
            print(f"\n🔘 الأزرار ({len(buttons)}):")
            for btn in buttons:
                print(f"   - {btn['text'][:30]} (ID: {btn['id']})")
            
            print(f"\n🔗 الروابط ({len(links)}):")
            for link in links:
                print(f"   - {link['text'][:30]} → {link['href'][:50]}")
            
            print(f"\n📝 حقول الإدخال ({len(inputs)}):")
            for inp in inputs:
                input_info = f"   - {inp['input_type']} "
                if inp['attributes'].get('name'):
                    input_info += f"(name: {inp['attributes']['name']}) "
                if inp['attributes'].get('placeholder'):
                    input_info += f"placeholder: {inp['attributes']['placeholder']}"
                print(input_info)
            
            # تحليل المواقع
            print(f"\n📍 تحليل المواقع:")
            visible_elements = [e for e in elements if e['position']['width'] > 0]
            avg_width = sum(e['position']['width'] for e in visible_elements) / len(visible_elements)
            avg_height = sum(e['position']['height'] for e in visible_elements) / len(visible_elements)
            
            print(f"   متوسط العرض: {avg_width:.1f}px")
            print(f"   متوسط الارتفاع: {avg_height:.1f}px")
            
        # إغلاق المتصفح
        requests.post(f"{CONTROLLER_API}/close")
        
        print("✅ تم إنجاز التحليل التفصيلي!")
        
    except Exception as e:
        print(f"❌ خطأ: {e}")

def main():
    """الدالة الرئيسية"""
    print("🚀 أمثلة شاملة على استخدام نظام API المتصفح والمتحكم")
    print("=" * 60)
    
    # التأكد من أن الـ APIs تعمل
    try:
        response = requests.get(f"{CONTROLLER_API}/", timeout=5)
        if response.status_code != 200:
            print("❌ تأكد من تشغيل API المتحكم على البورت 8000")
            return
    except:
        print("❌ تأكد من تشغيل API المتحكم على البورت 8000")
        return
    
    # تنفيذ الأمثلة
    example_basic_usage()
    time.sleep(2)
    
    example_full_workflow()
    time.sleep(2)
    
    example_detailed_analysis()
    
    print("\n" + "=" * 60)
    print("🎉 تم إنجاز جميع الأمثلة بنجاح!")
    print("يمكنك الآن استخدام النظام في مشاريعك الخاصة")

if __name__ == "__main__":
    main()
