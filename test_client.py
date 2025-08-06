#!/usr/bin/env python3
"""
عميل اختبار لنظام API المتصفح والمتحكم
"""

import requests
import json
import time

# عناوين الـ APIs
BROWSER_API = "http://localhost:5000"
CONTROLLER_API = "http://localhost:8000"

def test_browser_api():
    """اختبار API المتصفح مباشرة"""
    print("=== اختبار API المتصفح ===")
    
    # 1. بدء المتصفح
    print("1. بدء المتصفح...")
    response = requests.post(f"{BROWSER_API}/start", json={"headless": True})
    print(f"النتيجة: {response.json()}")
    
    if response.json().get("status") != "success":
        print("فشل في بدء المتصفح")
        return False
    
    # 2. التنقل إلى موقع
    print("\n2. التنقل إلى example.com...")
    response = requests.post(f"{BROWSER_API}/navigate", json={"url": "https://example.com"})
    print(f"النتيجة: {response.json()}")
    
    if response.json().get("status") != "success":
        print("فشل في التنقل")
        return False
    
    # 3. الحصول على المحتوى
    print("\n3. الحصول على محتوى الصفحة...")
    response = requests.get(f"{BROWSER_API}/content")
    data = response.json()
    
    if data.get("status") == "success":
        elements = data["data"]["elements"]
        print(f"تم العثور على {len(elements)} عنصر")
        print(f"عنوان الصفحة: {data['data']['title']}")
        print(f"رابط الصفحة: {data['data']['url']}")
        
        # عرض أول 5 عناصر
        print("\nأول 5 عناصر:")
        for i, element in enumerate(elements[:5]):
            print(f"  {i+1}. {element['tag_name']} - {element['text_content'][:50]}")
    else:
        print(f"خطأ: {data}")
        return False
    
    # 4. إغلاق المتصفح
    print("\n4. إغلاق المتصفح...")
    response = requests.post(f"{BROWSER_API}/close")
    print(f"النتيجة: {response.json()}")
    
    return True

def test_controller_api():
    """اختبار API المتحكم"""
    print("\n=== اختبار API المتحكم ===")
    
    # 1. بدء جلسة
    print("1. بدء جلسة المتصفح...")
    response = requests.post(f"{CONTROLLER_API}/start", json={"headless": True})
    print(f"النتيجة: {response.json()}")
    
    if response.json().get("status") != "success":
        print("فشل في بدء جلسة المتصفح")
        return False
    
    # 2. التنقل
    print("\n2. التنقل إلى موقع GitHub...")
    response = requests.post(f"{CONTROLLER_API}/navigate", json={"url": "https://github.com"})
    print(f"النتيجة: {response.json()}")
    
    if response.json().get("status") != "success":
        print("فشل في التنقل")
        return False
    
    # 3. فحص الصفحة
    print("\n3. فحص الصفحة...")
    response = requests.get(f"{CONTROLLER_API}/scan")
    data = response.json()
    
    if data.get("status") == "success":
        elements = data["elements_table"]
        page_info = data["page_info"]
        
        print(f"معلومات الصفحة:")
        print(f"  العنوان: {page_info['title']}")
        print(f"  الرابط: {page_info['url']}")
        print(f"  عدد العناصر: {page_info['elements_count']}")
        
        print(f"\nجدول العناصر (أول 10 عناصر):")
        print(f"{'ID':<5} {'النوع':<15} {'العنصر':<10} {'النص':<30} {'قابل للنقر':<10}")
        print("-" * 80)
        
        for element in elements[:10]:
            clickable = "نعم" if element['clickable'] else "لا"
            text = element['text'][:25] + "..." if len(element['text']) > 25 else element['text']
            print(f"{element['id']:<5} {element['type']:<15} {element['tag']:<10} {text:<30} {clickable:<10}")
    else:
        print(f"خطأ: {data}")
        return False
    
    # 4. إغلاق الجلسة
    print("\n4. إغلاق جلسة المتصفح...")
    response = requests.post(f"{CONTROLLER_API}/close")
    print(f"النتيجة: {response.json()}")
    
    return True

def test_full_workflow():
    """اختبار سير العمل الكامل"""
    print("\n=== اختبار سير العمل الكامل ===")
    
    response = requests.post(f"{CONTROLLER_API}/full-workflow", 
                           json={"url": "https://httpbin.org/html", "headless": True})
    data = response.json()
    
    if data.get("status") == "success":
        print("تم تنفيذ سير العمل الكامل بنجاح!")
        
        # عرض معلومات من كل خطوة
        workflow = data["workflow_steps"]
        
        print(f"\n1. بدء المتصفح: {workflow['browser_start']['status']}")
        print(f"2. التنقل: {workflow['navigation']['status']}")
        
        if workflow['page_scan']['status'] == 'success':
            scan_data = workflow['page_scan']
            elements = scan_data['elements_table']
            page_info = scan_data['page_info']
            
            print(f"3. فحص الصفحة: نجح")
            print(f"   العنوان: {page_info['title']}")
            print(f"   عدد العناصر: {page_info['elements_count']}")
            
            # عرض بعض العناصر المهمة
            clickable_elements = [e for e in elements if e['clickable']]
            input_elements = [e for e in elements if e['input']]
            
            print(f"   العناصر القابلة للنقر: {len(clickable_elements)}")
            print(f"   حقول الإدخال: {len(input_elements)}")
        
        return True
    else:
        print(f"فشل سير العمل: {data}")
        return False

def main():
    """الدالة الرئيسية للاختبار"""
    print("بدء اختبار نظام API المتصفح والمتحكم")
    print("=" * 50)
    
    try:
        # اختبار API المتصفح
        if not test_browser_api():
            print("فشل اختبار API المتصفح")
            return
        
        # انتظار قصير
        time.sleep(2)
        
        # اختبار API المتحكم
        if not test_controller_api():
            print("فشل اختبار API المتحكم")
            return
        
        # انتظار قصير
        time.sleep(2)
        
        # اختبار سير العمل الكامل
        if not test_full_workflow():
            print("فشل اختبار سير العمل الكامل")
            return
        
        print("\n" + "=" * 50)
        print("تم إنجاز جميع الاختبارات بنجاح! ✅")
        print("النظام يعمل بشكل صحيح")
        
    except Exception as e:
        print(f"خطأ في الاختبار: {e}")

if __name__ == "__main__":
    main()