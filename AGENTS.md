# AGENTS.md — Project Harness & Karpathy Guidelines

이 문서는 본 저장소(`frontend/` + `backend/`)에서 작업하는 모든 AI 에이전트가 반드시 준수해야 하는 **아키텍처 하네스(데이터 흐름 경계)** 와 **카파시 코딩 원칙(Karpathy Guidelines)** 을 정의합니다.

---

## 1. 아키텍처 불변 규칙 (Data Flow Harness)

**모든 데이터 입출력은 반드시 `Frontend ↔ Backend ↔ Supabase` 경로를 통해서만 흐릅니다.**

```text
[Frontend (React/Vite)]
   │  입력 데이터 (fetch -> FastAPI)
   ▼
[Backend (FastAPI + httpx)] ◄──▶ [backend/.env (SUPABASE_URL, SUPABASE_KEY)]
   │  조회/저장 요청 및 응답 수신
   ▼
[Supabase (Auth / DB)]
   │  결과 반환
   ▼
[Backend (FastAPI)]
   │  정제된 JSON 응답 (성공/실패/데이터)
   ▼
[Frontend (React/Vite)]
```

### 필수 준수 사항 (MUST)
- **입력 경로 강제**: `frontend/`에서 입력된 모든 사용자 데이터(로그인 정보, 질문, 폼 데이터 등)는 반드시 `backend/` API 엔드포인트로 전송한 뒤, `backend/`가 `httpx` 등을 통해 Supabase에 전달해야 합니다.
- **출력 경로 강제**: Supabase에서 조회하거나 승인한 모든 결과/데이터는 반드시 `backend/`를 거쳐 가공·검증된 응답 형태로 `frontend/`에 전달되어야 합니다.
- **환경변수 격리**: `SUPABASE_URL`, `SUPABASE_KEY` 등 모든 Supabase 접속 정보와 시크릿은 `backend/.env`에만 보관하고 `backend/`에서 `python-dotenv`로 로드합니다.

### 절대 금지 사항 (MUST NOT)
- `frontend/`에서 Supabase URL 또는 API Key를 직접 참조하거나 `VITE_SUPABASE_*` 환경변수를 생성·노출하지 마세요.
- `frontend/`에 `@supabase/supabase-js` 등 Supabase 클라이언트 SDK를 설치하거나 직접 `fetch("https://*.supabase.co/...")` 호출을 작성하지 마세요.
- 인증·승인 판단 로직을 프론트엔드 상태/조건문에만 의존하여 우회 가능하게 두지 마세요. 승인 여부 판단은 반드시 `backend/`가 Supabase 응답을 확인해 결정합니다.

---

## 2. 카파시 코딩 원칙 (Karpathy Guidelines)

### 2-1. 코딩 전 생각하기 (Think Before Coding)
- 구현 전에 **가정(Assumptions)** 을 명시적으로 드러내세요. 임의로 추측해 구현을 밀어붙이지 마세요.
- 해석이 여러 개일 경우(예: Supabase Auth vs 커스텀 DB 테이블, 테이블명/컬럼명, 승인 조건 컬럼 값, HTTP 상태 코드 처리 등) 임의로 결정하지 말고 먼저 사용자에게 질문하거나 선택지를 제시하세요.
- `backend/.env`가 비어 있거나 스키마 정보가 누락된 경우 즉시 알리고 진행 여부를 확인하세요.

### 2-2. 단순함 우선 (Simplicity First)
- 요청된 문제를 해결하는 **최소한의 코드**만 작성하세요.
- 추측성 기능, 한 번만 쓰이는 추상화 계층, 불필요한 디자인 패턴이나 과도한 설정 옵션을 만들지 마세요.
- 현재 스택(`frontend`: React + Vite + shadcn/ui, `backend`: FastAPI + `httpx` + `python-dotenv`)을 그대로 활용하고, 단순한 함수와 명확한 입출력 모델(`BaseModel`)을 우선하세요.

### 2-3. 외과적 수정 (Surgical Changes)
- 사용자의 요청과 직접 관련된 파일과 줄만 수정하세요.
- 요청과 무관한 주변 코드 리팩터링, 기존 주석·포맷·스타일 임의 변경(drive-by refactoring)을 하지 마세요.
- 모든 변경 라인은 사용자의 요구사항으로 직접 추적 가능해야 합니다.

### 2-4. 목표 기반 실행 (Goal-Driven Execution)
- 작업을 시작하기 전에 검증 가능한 완료 기준을 먼저 세우세요.
  - 예: *"로그인 추가"* → *"1) 잘못된/미승인 계정 요청 시 백엔드가 실패 응답 반환, 2) 승인된 계정만 성공 반환, 3) 프론트엔드가 백엔드 응답에 따라 화면 전환 또는 에러 표시, 4) `frontend/` 내 직접 Supabase 호출 없음 확인"*
- 여러 단계의 작업은 `구현 → 검증 → 실패 시 수정` 루프로 진행하고, 직접 실행해 확인한 결과만 보고하세요.

---

## 3. 작업 완료 전 하네스 검증 체크리스트

코드를 수정한 뒤 완료 보고 전에 반드시 아래 항목을 확인합니다.

1. **경계 검증 (Boundary Check)**
   - `frontend/` 내 코드에 `supabase`, `SUPABASE_`, `.supabase.co` 직접 호출/키 참조가 0건인지 확인합니다.
   - Supabase 호출 코드가 `backend/` 내부에만 존재하는지 확인합니다.
2. **프론트엔드 빌드 검증**
   - `frontend`에서 `npm run build` (`tsc --noEmit && vite build`)가 오류 없이 통과하는지 확인합니다.
3. **백엔드 검증**
   - `backend/main.py` 문법/임포트 오류가 없는지 확인합니다.
   - 입력 검증 실패, Supabase 미승인/불일치(로그인 실패), Supabase 승인(로그인 성공), Supabase 연결 오류 등 핵심 분기가 기대한 상태 코드와 JSON 형식을 반환하는지 확인합니다.
4. **보고 규칙**
   - 직접 실행하지 않은 테스트나 확인하지 않은 동작을 통과했다고 보고하지 않습니다.
   - 사용자에게 검증용 명령어/코드를 안내할 때는 설명 어미(`-습니다`, `-에서` 등)를 섞지 않고 실행 코드만 제공합니다.
