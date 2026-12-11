# 회원별 프로젝트 작업 노트

강준권 · 코디세이 본과정 6-3 · 작성·실행 지원: 루미짱(Codex).
6-2의 FastAPI SSR·Jinja·계층 분리·폼/303·SQLite ORM 구조를 바탕으로 인증과 1:N 관계를 추가한 별도 프로젝트입니다. 6-2의 DB 파일이나 기존 노트를 변환·삭제하지 않습니다.

## 설치·실행

```sh
python3 -m venv .venv
# Ubuntu: source .venv/bin/activate
# Windows PowerShell: .venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python seed_demo.py
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

venv는 분리된 실행 환경, pip -r은 목록의 패키지 설치, seed_demo.py는 학습용 계정 생성입니다. seed는 기존 계정을 덮어쓰거나 비밀번호를 바꾸지 않습니다. uvicorn은 app/main.py의 app을 웹서버로 실행합니다. 주소는 http://127.0.0.1:8000 입니다. 시작 완료 메시지는 준비 완료, HTTP 303은 폼 처리 후 다른 화면으로 이동, 200은 조회 성공, 404는 없는 자료 또는 내 소유가 아닌 자료입니다. 종료는 Ctrl+C입니다.

테스트 계정: `jun_demo` / `Learn-2026-demo!`, 소유권 확인용 다른 계정: `other_demo` / 같은 비밀번호. 모두 이 예제를 위해 만든 공개 학습용 계정이며 실제 사용자 계정이 아닙니다. 실제 외부 서비스에 배포할 때는 이 계정을 그대로 사용하지 않습니다.

실제 검증 Python·패키지 버전은 evidence/environment.txt, 직접 의존 버전은 requirements.txt, 전체 재현 버전은 requirements.lock.txt입니다. 6-2와 동일한 5개 직접 의존 패키지를 사용하며 인증은 Python 표준 라이브러리로 구현합니다.

## 핵심 시나리오와 접근 정책

로그인 → 내 프로젝트 생성 → 작업 등록 → 상세 보기 → 진행 중을 완료로 변경 → 목록·상세·DB에서 결과 확인 → 로그아웃 흐름입니다.

| 경로·기능 | 비로그인 | 로그인 |
|---|---|---|
| GET /, GET /login | 공개 | 공개 |
| POST /login | CSRF 검증 후 인증 | 기존 세션 교체 |
| GET/POST /projects | 로그인 화면 이동 | 내 프로젝트만 목록·생성 |
| GET /projects/{id}, POST /projects/{id}/tasks | 로그인 화면 이동 | 내 프로젝트만 조회·작업 추가 |
| GET /tasks/{id}, GET /tasks/{id}/edit | 로그인 화면 이동 | 내 작업만 조회·수정 폼 |
| POST /tasks/{id}/edit 또는 complete 또는 delete | 로그인 화면 이동 | 내 작업만 수정·완료·삭제 |
| POST /logout | CSRF 검사 후 세션 삭제 | 같은 처리 |

API JSON 서비스를 추가하는 미션이 아니라 화면 중심 SSR입니다. 보호 경로는 Depends(current_user), DB 연결은 Depends(get_db)로 처리합니다. 타인의 id를 직접 넣어도 조회·생성·수정·완료·삭제 모두 404로 막습니다. 제목·내용 길이를 서버에서 검사하고 Jinja가 HTML을 이스케이프합니다. 변경은 POST+CSRF 검사+303 이동입니다.

## 관계와 파일

```mermaid
erDiagram
 USER ||--o{ PROJECT : owns
 PROJECT ||--o{ TASK : contains
 USER ||--o{ LOGIN_SESSION : authenticates
```

User(id,username UNIQUE,password_hash), Project(id,owner_id FK,title), Task(id,project_id FK,title,content,status,created_at), LoginSession(token_hash PK,user_id FK,expires_at) 4개 모델입니다. 양방향 back_populates로 소유자와 하위 목록을 연결합니다. 사용자 삭제는 소유 프로젝트·작업·세션, 프로젝트 삭제는 작업에 CASCADE가 적용되며 그 정책을 모델 주석에 남겼습니다. 이번 UI는 사용자·프로젝트 삭제를 제공하지 않습니다.

auth는 비밀번호·세션 검증, routers는 요청/응답, services는 소유권·상태 규칙, repositories는 DB 접근, models는 관계, templates는 화면을 담당합니다. 핵심 상태 변경은 Task.status의 in_progress → done입니다. 재차 완료 요청도 같은 done으로 유지됩니다.

## 인증 선택과 운영 한계

서버측 DB 세션을 선택했습니다. 세션을 서버에서 삭제해 로그아웃을 즉시 반영하고 SSR 쿠키 흐름과 연결하기 쉽기 때문입니다. 비밀번호는 임의 salt+scrypt로 해시하며 평문 저장하지 않습니다. 쿠키에는 32바이트 임의 토큰만, DB에는 SHA256 토큰 해시·만료시각만 저장합니다. 2시간 후 만료되고 로그인 때 기존 쿠키의 세션을 교체합니다. 쿠키는 HttpOnly·SameSite=Lax이며 **로컬 HTTP** 실습에서는 Secure를 끕니다. HTTPS 운영 시 SESSION_SECURE=1을 설정해야 합니다. DB 기본 위치 data.sqlite3, 시험은 DATABASE_URL로 별도 파일입니다.

이 예제는 로컬 학습용입니다. 로그인 속도 제한·계정 잠금·비밀번호 변경·이메일 인증·다중 서버 운영·감사 로그는 구현하지 않았습니다. 외부 공개 운영 준비 완료라고 주장하지 않습니다. 실제 고객 데이터와 비밀키를 사용하지 않았습니다.

```sh
python -m unittest discover -s tests -v
python -c "import sqlite3; d=sqlite3.connect('data.sqlite3'); print(d.execute('SELECT id,title,status FROM tasks').fetchall())"
```

첫 명령은 표준 테스트 실행기의 상세 검사, 둘째는 SQLite 파일을 직접 조회합니다. `OK`는 검사 통과, DB 결과의 done은 실제 저장된 완료 상태입니다. 자동 검사는 실제 HTTP 서버와 서로 다른 학습 계정으로 인증 실패·로그아웃·CSRF·소유권·상태·재시작 저장을 확인합니다. 실제 결과는 evidence에서 확인합니다.

학습 질문: 인증과 소유권 검사는 왜 둘 다 필요한가? 1:N 관계의 FK는 어디에 두는가? 서버측 세션과 JWT의 차이는? 작업 완료를 화면뿐 아니라 DB에서 확인하는 이유는?

외부 배포와 코디세이 공식 평가 요청은 별도 단계입니다.
