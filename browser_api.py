from flask import Flask, jsonify, request
from flask_cors import CORS
from playwright.sync_api import sync_playwright
import threading
import atexit
import argparse

app = Flask(__name__)
CORS(app)

class BrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None
        self.context = None
        self.is_running = False
        self._lock = threading.Lock()
    
    def start_browser(self, url="about:blank", headless=False):
        """بدء تشغيل المتصفح Chrome وفتح الرابط المحدد"""
        with self._lock:
            try:
                if self.is_running:
                    return {"status": "success", "message": "المتصفح يعمل بالفعل"}
                
                self._cleanup()
                
                self.playwright = sync_playwright().start()
                self.browser = self.playwright.chromium.launch(
                    headless=headless,
                    args=['--no-sandbox', '--disable-setuid-sandbox', '--start-maximized'],
                    executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe"  # غيّر المسار حسب جهازك
                )
                self.context = self.browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
                )
                self.page = self.context.new_page()
                self.page.goto(url, wait_until='networkidle')
                self.is_running = True
                
                return {
                    "status": "success",
                    "message": f"تم تشغيل المتصفح Chrome بنجاح وفتح {url}",
                    "browser_info": {"type": "chromium", "headless": headless, "viewport": "1920x1080"}
                }
                
            except Exception as e:
                print(f"خطأ في تشغيل المتصفح: {str(e)}")
                self._cleanup()
                return {"status": "error", "message": f"خطأ في تشغيل المتصفح: {str(e)}"}
    
    def navigate_to_url(self, url):
        """التنقل إلى رابط معين"""
        with self._lock:
            try:
                if not self.is_running or not self.page:
                    return {"status": "error", "message": "المتصفح غير مشغل"}
                
                self.page.goto(url, wait_until='networkidle', timeout=30000)
                return {
                    "status": "success",
                    "message": f"تم التنقل إلى {url}",
                    "current_url": self.page.url,
                    "title": self.page.title()
                }
            except Exception as e:
                return {"status": "error", "message": f"خطأ في التنقل: {str(e)}"}
    
    def get_page_content(self):
        """الحصول على محتوى الصفحة الحالية"""
        with self._lock:
            try:
                if not self.is_running or not self.page:
                    return {"status": "error", "message": "المتصفح غير مشغل"}
                
                self.page.wait_for_load_state('networkidle', timeout=10000)
                elements = self.page.evaluate("""
                    () => {
                        const elements = [];
                        document.querySelectorAll('*').forEach((element, index) => {
                            const rect = element.getBoundingClientRect();
                            const styles = window.getComputedStyle(element);
                            if (rect.width > 0 && rect.height > 0 && styles.display !== 'none' && styles.visibility !== 'hidden') {
                                const elementInfo = {
                                    id: index + 1, tag_name: element.tagName.toLowerCase(),
                                    element_id: element.id || '', class_name: element.className || '',
                                    text_content: element.textContent ? element.textContent.trim().substring(0, 100) : '',
                                    inner_html: element.innerHTML ? element.innerHTML.substring(0, 200) : '',
                                    attributes: {}, position: {x: Math.round(rect.left), y: Math.round(rect.top), width: Math.round(rect.width), height: Math.round(rect.height)},
                                    is_clickable: ['button', 'a', 'input'].includes(element.tagName.toLowerCase()) || element.onclick || styles.cursor === 'pointer',
                                    is_input: ['input', 'textarea', 'select'].includes(element.tagName.toLowerCase()),
                                    input_type: element.type || '', href: element.href || '', src: element.src || ''
                                };
                                ['id', 'class', 'name', 'value', 'placeholder', 'title', 'alt'].forEach(attr => {
                                    if (element.hasAttribute(attr)) elementInfo.attributes[attr] = element.getAttribute(attr);
                                });
                                elements.push(elementInfo);
                            }
                        });
                        return elements;
                    }
                """)
                page_info = {"url": self.page.url, "title": self.page.title(), "elements_count": len(elements), "elements": elements}
                return {"status": "success", "message": "تم الحصول على محتوى الصفحة", "data": page_info}
            except Exception as e:
                return {"status": "error", "message": f"خطأ في قراءة محتوى الصفحة: {str(e)}"}
    
    def _cleanup(self):
        """تنظيف الموارد"""
        try:
            if self.page: self.page.close()
            if self.context: self.context.close()
            if self.browser: self.browser.close()
            if self.playwright: self.playwright.stop()
        except: pass
        finally:
            self.page = None
            self.context = None
            self.browser = None
            self.playwright = None
            self.is_running = False
    
    def close_browser(self):
        """إغلاق المتصفح"""
        with self._lock:
            try:
                self._cleanup()
                return {"status": "success", "message": "تم إغلاق المتصفح"}
            except Exception as e:
                return {"status": "error", "message": f"خطأ في إغلاق المتصفح: {str(e)}"}

# إنشاء مدير المتصفح
browser_manager = BrowserManager()

# تنظيف عند إغلاق التطبيق
def cleanup_on_exit():
    browser_manager.close_browser()

atexit.register(cleanup_on_exit)

@app.route('/', methods=['GET'])
def home():
    """الصفحة الرئيسية"""
    return jsonify({
        "message": "API المتصفح يعمل",
        "endpoints": {
            "/navigate": "POST - التنقل إلى رابط",
            "/content": "GET - الحصول على محتوى الصفحة",
            "/close": "POST - إغلاق المتصفح",
            "/status": "GET - حالة المتصفح"
        }
    })

@app.route('/navigate', methods=['POST'])
def navigate():
    """التنقل إلى رابط معين"""
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"status": "error", "message": "الرجاء تقديم الرابط (url)"})
    url = data['url']
    result = browser_manager.navigate_to_url(url)
    return jsonify(result)

@app.route('/content', methods=['GET'])
def get_content():
    """الحصول على محتوى الصفحة الحالية"""
    result = browser_manager.get_page_content()
    return jsonify(result)

@app.route('/close', methods=['POST'])
def close_browser():
    """إغلاق المتصفح"""
    result = browser_manager.close_browser()
    return jsonify(result)

@app.route('/status', methods=['GET'])
def get_status():
    """الحصول على حالة المتصفح"""
    return jsonify({
        "status": "success",
        "browser_running": browser_manager.is_running,
        "current_url": browser_manager.page.url if browser_manager.page else None,
        "current_title": browser_manager.page.title() if browser_manager.page else None
    })

if __name__ == '__main__':
    # تحليل المعلمات
    parser = argparse.ArgumentParser(description="تشغيل API المتصفح مع رابط اختياري")
    parser.add_argument('--url', type=str, default="about:blank", help="الرابط الافتراضي لفتح المتصفح")
    args = parser.parse_args()

    print(f"بدء تشغيل API المتصفح المحسن مع فتح المتصفح Chrome على {args.url}...")
    print("الـ API متاح على: http://0.0.0.0:5000")
    print("\nنقاط النهاية المتاحة:")
    print("POST /navigate - التنقل إلى رابط")
    print("GET /content - الحصول على محتوى الصفحة")
    print("POST /close - إغلاق المتصفح")
    print("GET /status - حالة المتصفح")
    
    # فتح المتصفح فورًا مع الرابط المحدد
    result = browser_manager.start_browser(url=args.url, headless=False)
    print(f"حالة فتح المتصفح: {result}")
    
    app.run(host='0.0.0.0', port=5000, debug=False)