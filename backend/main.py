# 메인 파이썬
import os
import re
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv(Path(__file__).with_name(".env"), override=True)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)

PLANETS = {
    "수성": "1번째",
    "금성": "2번째",
    "지구": "3번째",
    "화성": "4번째",
    "목성": "5번째",
    "토성": "6번째",
    "천왕성": "7번째",
    "해왕성": "8번째",
}

# '지구는 몇 번째 행성인가요?'와 같은 짧은 질문 형식만 받습니다.
PLANET_QUESTION = re.compile(
    r"^(수성|금성|지구|화성|목성|토성|천왕성|해왕성)(?:은|는)"
    r"(?:\s*몇\s*번째\s*행성(?:이야|인가요|입니까|이에요|예요)?|"
    r"\s*몇\s*번째)?[?!.]*$"
)

class Question(BaseModel):
    question: str


class LoginRequest(BaseModel):
    email: str
    password: str


@app.post("/login")
def login(data: LoginRequest):
    email = data.email.strip()
    if not email or not data.password:
        raise HTTPException(status_code=400, detail="이메일과 비밀번호를 입력하세요.")

    supabase_url = (os.getenv("SUPABASE_URL") or "").rstrip("/")
    supabase_key = os.getenv("SUPABASE_KEY") or ""
    if not supabase_url or not supabase_key:
        raise HTTPException(status_code=500, detail="Supabase 환경변수가 설정되지 않았습니다.")

# 프론트에서 넘어온 이메일과 진입시간을 작성하는 로그 위치에 프론트에서 전송한 이메일을 프린트해줘,
    print(f"Login attempt from email: {email}")

    try:
        response = httpx.post(
            f"{supabase_url}/auth/v1/token?grant_type=password",
            headers={
                "apikey": supabase_key,
                "Content-Type": "application/json",
            },
            json={"email": email, "password": data.password},
            timeout=10.0,
        )
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Supabase 연결에 실패했습니다.")

    if response.status_code == 200:
        payload = response.json()
        user = payload.get("user")
        if payload.get("access_token") and isinstance(user, dict):
            return {"success": True, "email": user.get("email", email)}

    if response.status_code in (400, 401, 422):
        print(f"Supabase auth failed: {response.status_code} {response.text}")
        try:
            error_data = response.json()
        except ValueError:
            error_data = {}

        error_code = error_data.get("error_code")
        error_msg = error_data.get("msg") or error_data.get("error_description")

        if error_code == "email_not_confirmed":
            raise HTTPException(
                status_code=401,
                detail="이메일 인증이 완료되지 않았습니다. Supabase에서 사용자를 Confirm 처리해 주세요.",
            )

        reason = f" ({error_msg})" if error_msg else ""
        raise HTTPException(
            status_code=401,
            detail=f"로그인 실패 [{email}]{reason}: 이메일 또는 비밀번호가 올바르지 않거나 승인되지 않았습니다.",
        )

    raise HTTPException(status_code=502, detail="인증 서버 오류가 발생했습니다.")


@app.post("/chat")
def chat(data: Question):
    match = PLANET_QUESTION.fullmatch(data.question.strip())

    if match:
        planet = match.group(1)
        return {"answer": f"{PLANETS[planet]} 행성입니다."}

    return {"answer": "해당 정보가 없습니다."}