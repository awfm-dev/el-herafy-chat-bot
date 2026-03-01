# app.py
import os
import json
from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv

# 🔹 تحميل متغيرات البيئة من .env
load_dotenv()

app = FastAPI()

# 🔐 المفتاح مخزن في Environment Variable
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY غير موجود! تأكد من ضبطه في متغيرات البيئة.")

client = Groq(api_key=GROQ_API_KEY)
MODEL_NAME = "llama-3.3-70b-versatile"

# 📥 البيانات القادمة من Laravel
class CustomerQuery(BaseModel):
    message: str
    categories: list[str]

@app.post("/chatBot")
async def analyze_issue(query: CustomerQuery):
    try:
        jobs_list = "، ".join(query.categories)

        prompt = f"""
أنت مساعد ذكي في منصة حرفيين.

مهمتك:
تحليل رسالة العميل واختيار أنسب مهنة من القائمة فقط.

المهن المتاحة:
{jobs_list}

رسالة العميل:
"{query.message}"

شروط الإجابة:
- اختر مهنة واحدة فقط من القائمة، إذا لم يكن هناك مهنة مناسبة، أجب "none"
- لا تختر أي شيء خارج القائمة
- أجب بصيغة JSON فقط

الشكل المطلوب:
{{"job_title": "المهنة"}}
"""

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)

        # ضمان وجود المفتاح job_title
        if "job_title" not in result:
            result["job_title"] = "none"

        return result

    except Exception as e:
        return {
            "error": "AI processing failed",
            "details": str(e),
            "job_title": "none"
        }