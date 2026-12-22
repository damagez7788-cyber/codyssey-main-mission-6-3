# 회원별 프로젝트 작업 노트

강준권 · 코디세이 본과정 6-3.
6-2의 FastAPI SSR·Jinja·계층 분리·폼/303·SQLite ORM 구조를 바탕으로 인증과 1:N 관계를 추가한 별도 프로젝트입니다. 6-2의 DB 파일이나 기존 노트를 변환·삭제하지 않습니다.

## 과제 목표와 확인 위치

**회원별로 자기 작업만 관리하는 방법** · 인용문은 코디세이의 과제 목표 원문입니다.

로그인한 회원이 자신의 프로젝트에 작업을 등록하고 완료하는 서비스입니다. 같은 작업 주소라도 로그아웃한 사람, 다른 회원, 소유자가 열었을 때 결과가 어떻게 달라지는지 살펴봅니다.

### 1. 로그인 확인과 작업 권한 확인을 나눈 이유

> FastAPI에서 인증/인가를 Depends 기반으로 어떤 흐름으로 처리하는지 설명할 수 있다.

**쉽게 이해하기**

로그인은 내 이름을 확인하는 단계입니다. 그다음에는 열려고 하는 작업이 내 프로젝트에 속하는지도 봅니다. FastAPI의 Depends는 요청을 처리하기 전에 이런 확인을 거치게 연결합니다.

**구현 원리**

**인증**은 누가 접속했는지 확인하는 일이고, **인가**는 그 사람이 이 작업을 열거나 바꿔도 되는지 확인하는 일입니다. 보호할 주소에 `Depends(current_user)`를 지정했습니다. FastAPI가 요청을 처리하기 전에 로그인한 회원을 찾아 함수에 전달합니다.

**예시와 확인 방법**

작업 상세 화면에서는 `require_task`가 작업이 속한 프로젝트의 소유자 번호와 로그인한 회원 번호를 비교합니다. 다른 회원이면 로그인에 성공했더라도 작업 내용을 보여주지 않고 없는 작업과 같은 404 응답을 보냅니다.

**관련 소스코드**

- [회원 확인 · `app/auth/security.py` 22~26줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/auth/security.py#L22-L26)
- [상세 요청의 Depends · `app/routers/work.py` 27~28줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/routers/work.py#L27-L28)
- [소유자 비교 · `app/services/work.py` 6~13줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/services/work.py#L6-L13)
- [다른 계정으로 접근하는 시험 · `tests/test_http.py` 80~83줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/tests/test_http.py#L80-L83)

### 2. 로그인하지 않으면 로그인 화면으로 이동하는 과정

> 로그인하지 않은 사용자의 요청이 왜 차단되는지, 어디에서 처리되는지 설명할 수 있다.

**쉽게 이해하기**

로그인하지 않은 상태에서 주소를 직접 입력해도 같은 확인 절차가 필요합니다. 서버가 로그인 화면으로 돌려보내는지, 보호된 내용이 먼저 보이지 않는지 확인합니다.

**구현 원리**

서버가 로그인 상태를 기억하는 기록을 **세션**이라고 합니다. 브라우저가 쿠키로 보낸 값을 이용해 서버에서 유효한 세션을 찾습니다. 기록이 없거나 시간이 지났으면 회원을 확인할 수 없으므로 개인 프로젝트를 보여주기 전에 처리를 중단합니다.

**예시와 확인 방법**

로그아웃한 상태에서 `/projects`를 열면 `current_user`가 401 오류를 발생시킵니다. 공통 오류 처리 함수가 이를 받아 브라우저에 303 응답을 보내고, `/login?required=1`에서 다시 로그인하라는 안내가 나타납니다.

**관련 소스코드**

- [세션 검사 · `app/auth/security.py` 22~26줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/auth/security.py#L22-L26)
- [로그인 주소로 이동 · `app/main.py` 16~21줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/main.py#L16-L21)
- [로그인 안내 · `app/routers/auth.py` 9~12줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/routers/auth.py#L9-L12)
- [로그인 전 요청 검사 · `tests/test_http.py` 58~62줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/tests/test_http.py#L58-L62)

### 3. 회원과 프로젝트, 작업을 객체로 연결한 방법

> SQLAlchemy 연관관계를 객체 관점에서 이해하고, 왜 그렇게 매핑했는지 설명할 수 있다.

**쉽게 이해하기**

회원에서 프로젝트 목록을 열고, 프로젝트에서 작업 목록을 여는 순서가 코드에도 나타납니다. 객체 사이에 이 관계를 연결하면 작업 한 건에서 소유자까지 거슬러 확인할 수 있습니다.

**구현 원리**

회원 한 명은 프로젝트를 여러 개 만들 수 있고, 한 프로젝트에는 작업이 여러 개 들어갑니다. 데이터베이스에는 소유자 번호와 프로젝트 번호로 관계를 기록하고, SQLAlchemy의 `relationship`을 이용해 파이썬에서도 서로 연결된 항목을 따라갈 수 있게 했습니다.

**예시와 확인 방법**

회원의 `user.projects`에는 프로젝트 목록이, 프로젝트의 `project.tasks`에는 작업 목록이 들어 있습니다. 반대로 작업 하나에서 `task.project.owner_id`를 읽으면 해당 프로젝트의 소유자를 알 수 있어 작업 접근 권한을 확인할 때 사용합니다.

**관련 소스코드**

- [회원과 프로젝트 · `app/models.py` 6~20줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/models.py#L6-L20)
- [작업과 프로젝트 · `app/models.py` 21~29줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/models.py#L21-L29)
- [관계를 따라 소유자 확인 · `app/services/work.py` 10~13줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/services/work.py#L10-L13)

### 4. 작업 내용 수정과 완료 처리를 구분한 이유

> 단순 CRUD가 아니라 "상태 변경 로직"이 왜 중요하며, 이를 어디에 두었는지 설명할 수 있다.

**쉽게 이해하기**

제목을 수정하는 것과 일을 끝냈다고 표시하는 것은 의미가 다릅니다. 완료 요청 뒤에는 화면의 표시와 데이터베이스의 상태가 함께 바뀌어야 합니다.

**구현 원리**

작업 제목의 오타를 고쳤다고 업무가 끝나는 것은 아닙니다. 그래서 새 작업은 진행 중(`in_progress`)으로 시작하고, 일반 수정에서는 제목과 내용만 바꾸도록 했습니다. 완료 버튼을 눌렀을 때 소유자를 확인하고 상태를 완료(`done`)로 바꾸는 규칙은 서비스의 `complete_task`에 모았습니다.

**예시와 확인 방법**

완료 버튼을 누르면 서버가 요청을 확인하고 완료 처리를 호출합니다. 화면에 완료 표시가 나타나는지 확인하고, 테스트에서는 데이터베이스의 상태도 `done`으로 바뀌었는지 함께 확인합니다.

**관련 소스코드**

- [등록·수정·완료 규칙 · `app/services/work.py` 15~24줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/services/work.py#L15-L24)
- [완료 요청 · `app/routers/work.py` 37~39줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/routers/work.py#L37-L39)
- [화면과 저장값 비교 · `tests/test_http.py` 66~70줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/tests/test_http.py#L66-L70)

### 5. 로그인부터 작업 완료 화면까지 이어지는 흐름

> 이 서비스의 전체 구조(인증 → 도메인 → 화면 흐름)를 사용자 관점과 개발자 관점에서 설명할 수 있다.

**쉽게 이해하기**

도메인은 이 서비스에서 다루는 일과 그 규칙입니다. 여기서는 회원이 자기 프로젝트 안에서 작업을 만들고 완료하는 과정입니다. 사용자가 누른 버튼과 서버가 검사한 조건을 한 단계씩 연결해 봅니다.

**구현 원리**

사용자는 로그인한 뒤 내 프로젝트를 만들고, 그 안에 작업을 등록하고, 상세 화면에서 완료를 누릅니다. 서버에서는 로그인할 때 세션을 만들고 이후 요청마다 회원을 확인합니다. 서비스가 소유권과 입력값을 검사하면 저장소가 변경을 저장하고, 브라우저가 상세 주소를 다시 열어 최신 상태를 보여줍니다.

**예시와 확인 방법**

브라우저 기록에서 프로젝트 생성부터 완료 표시까지 순서대로 봅니다. 코드에서는 로그인 후 `/projects`로 이동하는 부분, 새 작업 번호로 상세 주소를 만드는 부분, 완료 후 같은 주소를 다시 여는 부분을 따라가면 됩니다.

**관련 소스코드**

- [로그인과 세션 발급 · `app/routers/auth.py` 13~25줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/routers/auth.py#L13-L25)
- [프로젝트와 작업 등록 · `app/routers/work.py` 11~28줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/routers/work.py#L11-L28)
- [저장소의 처리 · `app/repositories/work.py` 3~7줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/app/repositories/work.py#L3-L7)
- [실제 화면 확인 기록 · `evidence/browser-checks.md` 3~4줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/evidence/browser-checks.md?plain=1#L3-L4)
- [로그인과 권한 검사 기록 · `evidence/tests.txt` 1~8줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-3/blob/main/evidence/tests.txt#L1-L8)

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

## 로그인 안내, 상태 변경과 API 확장 설계

보호된 화면에서 세션이 없거나 만료되면 auth/security.py의 current_user가 401을 발생시키고, app/main.py 핸들러가 /login?required=1로 303을 보냅니다. 로그인 화면은 이유를 표시하고 로그인 성공 후 /projects로 이동합니다. 원래 요청 주소나 인증정보는 로그인 URL에 넣지 않습니다. 다른 사용자 소유 데이터는 권한 실패 응답을 유지하고 회원 정보나 원문 토큰을 로그에 기록하지 않습니다. 추후 관리자 진단이 필요하면 상태 코드·시각·요청 ID 정도만 보존합니다.

현재 상태 변경 예는 현장 설치 준비의 “진행 중” 작업을 “완료”로 전환하는 경우입니다. 목록·상세의 상태가 바뀌고 아직 처리할 일과 끝난 일을 분리할 수 있습니다. 청구 전표 발급·다른 작업 상태·담당자 배정까지 자동으로 바꾸지 않습니다. 라우터에서 current_user 및 CSRF를 검사하고 services/work.py의 complete_task가 소유 여부와 업무 상태를 확인한 뒤 repositories/work.py의 save에서 한 번 커밋합니다. 충돌 제어가 필요한 공동 편집으로 확장하면 수정 버전을 추가해 다른 요청의 변경을 덮어쓰기 전에 감지하고 409와 재조회 절차를 제공합니다. 삭제 복원이 요구될 때는 deleted_at 및 기본 조회 필터, 복원 권한, 감사 기록을 함께 넣습니다.

| 직렬화 대상 | DTO 정책 |
| --- | --- |
| Project | id·title 공개. 기본 목록에서 모든 tasks를 펼치지 않고 작업 목록 경로를 사용 |
| Task | id·project_id·title·content·status·created_at만 명시 |
| User | 본인 표시용 id·username 수준만 반환. 비밀번호 해시, 세션 키/해시, 내부 관계 객체는 제외 |
| 관계 | 사용자→프로젝트 및 프로젝트→작업은 1:N. 부모 한 건에 자식 여러 건을 따로 조회할 수 있어 쓰기 중복을 줄이고, 큰 목록은 페이지·FK 인덱스와 selectinload를 검토 |

역할을 추가한다면 models.py와 DB 이관에 초기 기본 역할을 넣고, auth/security.py에서 인증된 사용자 정보를 가져옵니다. services/work.py의 require_project/require_task에 권한 판단을 모으며 라우터와 템플릿 버튼도 함께 수정합니다. UI 숨김과 서버 검사 둘 다 필요합니다. 테스트는 역할별 읽기·수정·삭제 허용과 거부를 확인합니다. Depends는 경로마다 필요한 인증 정책이 보이며 미들웨어는 공통 준비가 간단하지만 공개·보호 경로 예외가 복잡해질 수 있습니다.

| 방식 | 장점 | 전환 시 확인 |
| --- | --- | --- |
| 현재 서버 세션 | DB에 저장한 토큰 해시를 확인하고 로그아웃 때 즉시 폐기 | 로컬 HTTP에서 SESSION_SECURE 미설정, 실제 HTTPS에서 1. 쿠키 HttpOnly·SameSite와 POST CSRF 검사 유지 |
| 짧은 JWT 액세스 토큰 | 서버 간 검증 가능, 매 요청 DB 세션 조회 감소 가능 | 만료·대상 검증, 노출 시 만료까지의 위험, 갱신과 회수 정책 필요 |

REST로 전환하는 예시는 짧은 액세스 토큰을 메모리에 두고, 갱신 토큰을 HTTPS 전용 HttpOnly 쿠키로 제한해 회전·재사용 감지·로그아웃 폐기를 적용하는 것입니다. 동일 출처에서는 CORS가 필요 없고 분리 출처에서는 허용 출처를 명시합니다. 쿠키를 교차 출처에서 보내려면 자격 증명·SameSite·Secure 정책을 검토하며 자격 증명과 와일드카드 출처를 함께 사용하지 않습니다. 쿠키 기반 변경 요청에는 CSRF 보호를 유지합니다. 로컬 예시는 현재 SQLite 기본값, 운영은 DATABASE_URL로 환경을 구분하고 운영 DB 자격값을 저장소에 올리지 않습니다.

주요 호출은 work 라우터 → services의 require_project·require_task·new_task·complete_task → repositories의 project·task·save입니다. 실제 검증은 로그인·생성·완료·재조회·로그아웃과 다른 사용자 차단을 tests/test_http.py에서 실행합니다.
