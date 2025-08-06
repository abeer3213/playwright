from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import requests
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)  # تمكين CORS للسماح بالطلبات من مصادر مختلفة

# عنوان API المتصفح
BROWSER_API_URL = "http://localhost:5000"

class ControllerManager:
    def __init__(self, browser_api_url):
        self.browser_api_url = browser_api_url
        
    def start_browser_session(self, headless=True):
        """التحقق من حالة المتصفح أو إعادة بدء الجلسة إذا لزم الأمر"""
        try:
            # التحقق من حالة المتصفح
            status = self.get_browser_status()
            if status.get("status") == "success" and status.get("browser_running"):
                return {"status": "success", "message": "المتصفح يعمل بالفعل"}
            
            # إذا لم يكن المتصفح يعمل، يمكننا إعادة التشغيل عبر الواجهة الحالية
            # لكن بما أن المتصفح يفتح تلقائيًا، سنعتمد على حالة الخادم
            return {"status": "success", "message": "المتصفح جاهز (يفتح تلقائيًا عند تشغيل الخادم)"}
        except requests.exceptions.RequestException as e:
            return {"status": "error", "message": f"خطأ في الاتصال بـ API المتصفح: {str(e)}"}
    
    def navigate_browser(self, url):
        """توجيه المتصفح إلى رابط معين"""
        try:
            response = requests.post(f"{self.browser_api_url}/navigate", 
                                   json={"url": url},
                                   timeout=30)
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"status": "error", "message": f"خطأ في التنقل: {str(e)}"}
    
    def get_page_elements(self):
        """الحصول على عناصر الصفحة وتنسيقها كجدول"""
        try:
            response = requests.get(f"{self.browser_api_url}/content", timeout=30)
            data = response.json()
            
            if data.get("status") == "success":
                elements = data["data"]["elements"]
                
                # تنسيق البيانات كجدول
                table_data = []
                for element in elements:
                    row = {
                        "id": element["id"],
                        "tag": element["tag_name"],
                        "type": self._get_element_type(element),
                        "text": element["text_content"][:50] + "..." if len(element["text_content"]) > 50 else element["text_content"],
                        "element_id": element["element_id"],
                        "class": element["class_name"],
                        "clickable": element["is_clickable"],
                        "input": element["is_input"],
                        "input_type": element["input_type"],
                        "position": element["position"],
                        "attributes": element["attributes"],
                        "href": element["href"],
                        "src": element["src"]
                    }
                    table_data.append(row)
                
                return {
                    "status": "success",
                    "message": "تم الحصول على عناصر الصفحة",
                    "page_info": {
                        "url": data["data"]["url"],
                        "title": data["data"]["title"],
                        "elements_count": data["data"]["elements_count"],
                        "timestamp": datetime.now().isoformat()
                    },
                    "elements_table": table_data
                }
            else:
                return data
                
        except requests.exceptions.RequestException as e:
            return {"status": "error", "message": f"خطأ في الحصول على المحتوى: {str(e)}"}
    
    def _get_element_type(self, element):
        """تحديد نوع العنصر"""
        if element["is_input"]:
            return f"input_{element['input_type']}" if element['input_type'] else "input"
        elif element["tag_name"] == "button":
            return "button"
        elif element["tag_name"] == "a":
            return "link"
        elif element["tag_name"] in ["h1", "h2", "h3", "h4", "h5", "h6"]:
            return "heading"
        elif element["tag_name"] == "img":
            return "image"
        elif element["tag_name"] in ["div", "span"]:
            return "container"
        elif element["tag_name"] == "p":
            return "paragraph"
        else:
            return element["tag_name"]
    
    def get_browser_status(self):
        """الحصول على حالة المتصفح"""
        try:
            response = requests.get(f"{self.browser_api_url}/status", timeout=10)
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"status": "error", "message": f"خطأ في الحصول على حالة المتصفح: {str(e)}"}
    
    def close_browser_session(self):
        """إغلاق جلسة المتصفح"""
        try:
            response = requests.post(f"{self.browser_api_url}/close", timeout=10)
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"status": "error", "message": f"خطأ في إغلاق المتصفح: {str(e)}"}

# إنشاء مدير المتحكم
controller = ControllerManager(BROWSER_API_URL)

# HTML template لعرض الجدول
HTML_TEMPLATE = """
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>جدول عناصر الصفحة</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .page-info {
            background: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: right;
        }
        th {
            background-color: #4CAF50;
            color: white;
        }
        tr:nth-child(even) {
            background-color: #f2f2f2;
        }
        .clickable {
            color: #2196F3;
            font-weight: bold;
        }
        .input {
            color: #FF9800;
            font-weight: bold;
        }
        .position {
            font-size: 0.8em;
            color: #666;
        }
        .text-content {
            max-width: 200px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>جدول عناصر الصفحة</h1>
        
        <div class="page-info">
            <h3>معلومات الصفحة:</h3>
            <p><strong>الرابط:</strong> {{ page_info.url }}</p>
            <p><strong>العنوان:</strong> {{ page_info.title }}</p>
            <p><strong>عدد العناصر:</strong> {{ page_info.elements_count }}</p>
            <p><strong>وقت الفحص:</strong> {{ page_info.timestamp }}</p>
        </div>
        
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>النوع</th>
                    <th>العنصر</th>
                    <th>النص</th>
                    <th>معرف العنصر</th>
                    <th>الفئة</th>
                    <th>قابل للنقر</th>
                    <th>حقل إدخال</th>
                    <th>الموقع</th>
                </tr>
            </thead>
            <tbody>
                {% for element in elements %}
                <tr>
                    <td>{{ element.id }}</td>
                    <td class="{% if element.clickable %}clickable{% endif %} {% if element.input %}input{% endif %}">
                        {{ element.type }}
                    </td>
                    <td>{{ element.tag }}</td>
                    <td class="text-content">{{ element.text }}</td>
                    <td>{{ element.element_id }}</td>
                    <td>{{ element.class }}</td>
                    <td>{{ "نعم" if element.clickable else "لا" }}</td>
                    <td>{{ element.input_type if element.input else "لا" }}</td>
                    <td class="position">
                        X: {{ element.position.x }}, Y: {{ element.position.y }}<br>
                        W: {{ element.position.width }}, H: {{ element.position.height }}
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def home():
    """الصفحة الرئيسية"""
    return jsonify({
        "message": "API المتحكم يعمل",
        "description": "هذا API للتحكم في المتصفح وقراءة محتوى الصفحات",
        "endpoints": {
            "/start": "POST - بدء جلسة المتصفح",
            "/navigate": "POST - التنقل إلى رابط",
            "/scan": "GET - فحص الصفحة الحالية وإرجاع الجدول",
            "/scan/html": "GET - فحص الصفحة وإرجاع جدول HTML",
            "/status": "GET - حالة المتصفح",
            "/close": "POST - إغلاق المتصفح"
        },
        "browser_api_url": BROWSER_API_URL
    })

@app.route('/start', methods=['POST'])
def start_session():
    """بدء جلسة المتصفح"""
    data = request.get_json() or {}
    headless = data.get('headless', True)
    
    result = controller.start_browser_session(headless=headless)
    return jsonify(result)

@app.route('/navigate', methods=['POST'])
def navigate():
    """التنقل إلى رابط معين"""
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"status": "error", "message": "الرجاء تقديم الرابط (url)"})
    
    url = data['url']
    result = controller.navigate_browser(url)
    return jsonify(result)

@app.route('/scan', methods=['GET'])
def scan_page():
    """فحص الصفحة الحالية وإرجاع جدول العناصر"""
    result = controller.get_page_elements()
    return jsonify(result)

@app.route('/scan/html', methods=['GET'])
def scan_page_html():
    """فحص الصفحة الحالية وإرجاع جدول HTML"""
    result = controller.get_page_elements()
    
    if result.get("status") == "success":
        return render_template_string(HTML_TEMPLATE, 
                                    page_info=result["page_info"],
                                    elements=result["elements_table"])
    else:
        return jsonify(result)

@app.route('/status', methods=['GET'])
def get_status():
    """الحصول على حالة المتصفح"""
    result = controller.get_browser_status()
    return jsonify(result)

@app.route('/close', methods=['POST'])
def close_session():
    """إغلاق جلسة المتصفح"""
    result = controller.close_browser_session()
    return jsonify(result)

@app.route('/full-workflow', methods=['POST'])
def full_workflow():
    """سير عمل كامل: بدء المتصفح، التنقل، الفحص"""
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"status": "error", "message": "الرجاء تقديم الرابط (url)"})
    
    url = data['url']
    headless = data.get('headless', True)
    
    # بدء المتصفح
    start_result = controller.start_browser_session(headless=headless)
    if start_result.get("status") != "success":
        return jsonify(start_result)
    
    # التنقل إلى الرابط
    navigate_result = controller.navigate_browser(url)
    if navigate_result.get("status") != "success":
        return jsonify(navigate_result)
    
    # فحص الصفحة
    scan_result = controller.get_page_elements()
    
    return jsonify({
        "status": "success",
        "message": "تم تنفيذ سير العمل الكامل",
        "workflow_steps": {
            "browser_start": start_result,
            "navigation": navigate_result,
            "page_scan": scan_result
        }
    })

if __name__ == '__main__':
    print("بدء تشغيل API المتحكم...")
    print("الـ API متاح على: http://0.0.0.0:8000")
    print(f"يتصل بـ API المتصفح على: {BROWSER_API_URL}")
    print("\nنقاط النهاية المتاحة:")
    print("POST /start - بدء جلسة المتصفح")
    print("POST /navigate - التنقل إلى رابط")
    print("GET /scan - فحص الصفحة وإرجاع جدول JSON")
    print("GET /scan/html - فحص الصفحة وإرجاع جدول HTML")
    print("GET /status - حالة المتصفح")
    print("POST /close - إغلاق المتصفح")
    print("POST /full-workflow - سير عمل كامل")
    
    app.run(host='0.0.0.0', port=8000, debug=True)