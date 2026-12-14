---
name: erd-screen-map
description: 앱 화면 → API → DB 테이블을 이어서 보는 로컬 HTML ERD(DB 지도)를 만들거나 다시 만든다. "ERD 만들어줘", "테이블 구조 한눈에", "스키마랑 관계 보기", "화면이랑 DB 연결해서 보기", "ERD 갱신" 요청에 사용. 마이그레이션으로 스키마를 관리하는 PostgreSQL 백엔드 + 앱(웹·모바일) 저장소에 맞춘다.
---

# 화면과 이어서 보는 DB 지도(ERD)

사람이 앱 화면에서 출발해 "이 화면이 어느 API로 어느 테이블을 읽고 쓰는지"를 따라가게 하는 단일 HTML.
렌더러는 이 스킬에 들어 있다(`assets/template.html`). 프로젝트마다 바뀌는 것은 두 JSON뿐이다.

프로젝트별 메모(`references/example-*.md`)가 이 폴더에 있으면 그 프로젝트 작업 전에 먼저 읽는다.

## 빠른 경로

```sh
SKILL=<이 스킬 폴더>; OUT=<결과 폴더, 예: docs/erd-<MMDD>>
# 1) 빈 DB에 마이그레이션 전체 적용 (아래 "스키마 추출" 참고)
eval "$($SKILL/scripts/fresh_pg.sh start $OUT/.pg)"   # 새 클러스터, 전용 Unix 소켓
#    ... 프로젝트의 마이그레이션 도구로 $PGDATABASE에 적용 ...
# 2) 카탈로그 추출
python3 -I $SKILL/scripts/extract_schema.py --out $OUT/schema.json \
  --migrations-table <추적 테이블> --backend-commit <sha> --app-commit <sha>
$SKILL/scripts/fresh_pg.sh stop $OUT/.pg
# 3) mapping.json 작성 (references/mapping-format.md, 예시 assets/example/mapping.json)
# 4) 검사 후 생성
python3 -I $SKILL/scripts/build.py --check --schema $OUT/schema.json --mapping $OUT/mapping.json \
  --repo-root app=<앱 저장소> --repo-root backend=<백엔드 저장소>
python3 -I $SKILL/scripts/build.py --schema $OUT/schema.json --mapping $OUT/mapping.json --out $OUT/index.html
```

`build.py`는 표준 라이브러리만 쓴다. 참조가 틀리면(없는 테이블·화면·도메인, 근거 없는 연결, 범위 밖 줄) 아무것도
쓰지 않고 오류를 낸다.

## 템플릿 규칙

- `assets/template.html`을 **그대로 쓴다.** 복사해서 고치거나 새 HTML을 손으로 짜지 않는다. 같은 데이터면 같은 화면이 나와야 한다.
- 프로젝트 이름·화면 문구·허브 이름·색·정규식 같은 **프로젝트별 값은 `mapping.json`의 `site`(또는 `--site` 파일)에만** 둔다.
  넣을 수 있는 키는 `references/mapping-format.md`의 "site", 기본값은 `assets/site-defaults.json`.
- 템플릿 자체를 고쳐야 할 정도의 요구(새 보기, 새 데이터 필드)는 스킬 개선으로 따로 다룬다: 템플릿·`build.py`·
  형식 문서·예시를 함께 고치고 예시와 기존 결과물로 회귀 확인(아래 검증)을 한다.

## 결과물

결과 폴더 하나에 네 파일.

| 파일 | 내용 |
| --- | --- |
| `index.html` | `build.py` 산출물. 외부 CDN·네트워크 요청 없이 `file://`로 열림. 라이트·다크 |
| `schema.json` | DB 카탈로그에서 **기계 추출**한 테이블·칸·타입·NULL·PK·FK·enum·단순 CHECK 허용값 (`references/schema-format.md`) |
| `mapping.json` | 화면 → API → 테이블 연결과 근거, 테이블 설명·도메인, `site` 설정 (`references/mapping-format.md`) |
| `build-report.md` | 기준 시각·커밋, 개수, 검증 결과, 문서와 구현이 다른 곳, 확인 안 한 것 |

## 화면 구성 (템플릿이 그리는 것)

1. **화면 지도(첫 화면).** 앱 라우터의 화면 묶음 → 화면 → 그 화면이 부르는 API → 닿는 테이블. 화면을 누르면 관련
   API·테이블·관계만, API를 누르면 그 경로의 읽기·쓰기만 강조. 개요에 앱 라우트 전체 대조표.
2. **도메인 ERD.** 테이블 묶음별 색. 앱이 직접 쓰지 않는 내부 표(로그·캐시·백업)는 접힘. SVG 관계도: PK·FK 칸,
   물리 FK 실선, FK 없이 id로 잇는 논리 관계 점선(근거 file:line), 허브(대화 AI·배치·워커처럼 여러 도메인을 읽는
   중심 소비자) 연결은 보라색. 드래그·확대·축소·전체 맞춤·키보드 이동.
3. **테이블 상세.** 사용자 어휘 한 줄 설명, 주요 칸(PK·FK·상태값·날짜), 펼치면 전체 칸, 이 테이블을 쓰는 화면·API 역링크, 관계 따라가기.
4. 검색(테이블·칸·화면·API), URL 해시로 선택 상태 복원, 상단에 기준 시각·커밋·테이블 수.

도메인 묶음은 프로젝트에 맞게 정한다. 흔한 출발점: 계정·프로필, 핵심 기능별 묶음, 결제·구독, 콘텐츠·관리자, 엔진·캐시·로그.

## 스키마 추출 (정확도 규칙 — 가장 중요)

- **스키마는 손으로 쓰지 않는다.** 백엔드 기준 브랜치를 `git archive`나 별도 worktree로 꺼내(원본 작업 트리는
  건드리지 않음), **빈 PostgreSQL에 마이그레이션 전체를 순서대로 적용한 뒤** 카탈로그에서 추출한다.
- 적용 방법은 프로젝트에서 찾는다. 1순위는 **백엔드 테스트가 테스트 DB를 만드는 방식**(테스트 헬퍼·conftest·
  fixture·setup 스크립트)을 그대로 따르는 것이다. 테스트가 미리 만드는 역할·확장·외부 스키마 스텁(예: 인증
  사용자 테이블)도 같이 만든다.
  - 순수 SQL 마이그레이션 폴더: 파일 이름 순서로 `psql -v ON_ERROR_STOP=1 -f`.
  - Alembic `alembic upgrade head`, Prisma `prisma migrate deploy`, Rails `bin/rails db:migrate`, Django `manage.py migrate`,
    Flyway·Liquibase·Knex 등도 같다: 접속 정보만 빈 DB로 돌려 적용한 뒤 같은 추출을 한다.
- 마이그레이션 추적 테이블은 테스트용 스텁이 아니라 **실제 배포 적용 스크립트·도구가 만드는 DDL**로 만든다(칸이 다르면
  실제 DB와 어긋난다).
- 로컬 DB는 `scripts/fresh_pg.sh`(새 클러스터, 전용 Unix 소켓, TCP 없음)나 Docker 매핑 포트를 쓴다. 실행 전에 접속
  대상을 출력한다(`extract_schema.py`가 출력함). 호스트에서 이미 돌고 있는 PostgreSQL에 붙지 않는다.
- 무거운 작업은 프로젝트에 직렬 실행 래퍼(동시 실행 제한 스크립트)가 있으면 그것으로 감싼다.
- 이 방법이 막히면 이유를 보고서에 쓰고 마이그레이션 파싱으로 대체하되 `schema.json`의 `method`를 카탈로그가 아닌 값으로
  둔다(화면에 "마이그레이션 파싱 기준" 표시).
- 실제 DB(개발 환경 등)와 대조한다: 테이블 수·PK·FK·칸을 **읽기 전용 카탈로그 조회**로 비교하고 차이를 보고서에 적는다.
  행 데이터는 보지 않는다. 대조했으면 `schema.json`에 `devComparison`을 넣는다.

## 연결 작성 (mapping.json)

- 경로는 프레임워크와 무관하게 **앱 라우터 → 화면 → API 클라이언트 → 서버 라우트 → 테이블을 읽고 쓰는 줄**로 따라간다.
  각 단계 file:line을 근거로 남긴다.
- 앱 라우터 파일의 경로를 **전수로** `appRoutes`에 옮기고, 화면이 없는 경로(리디렉트·로딩)도 메모와 함께 남긴다.
- 화면↔API↔테이블 연결은 판단이므로 **근거 없는 연결은 넣지 않는다.** 표본 검토한 연결은 `verification: "sample"`,
  다시 따라간 연결은 `"followup"`, 나머지는 생략(근거만 수록)으로 구분한다.
- 테이블 설명은 사용자 어휘 한 줄. 스키마의 모든 테이블에 도메인과 설명을 단다.

## 진행 방식

- 만들기 1 + 다른 사람(또는 다른 모델 계열) 검토 1. 검토는 실제 DB 카탈로그 대조, 연결 표본 file:line 확인, 브라우저 확인을 한다.
- 금지: 앱·백엔드 원본 저장소 수정·커밋·푸시, 원본 작업 트리의 checkout·reset·stash, 실제 DB 쓰기, 행 데이터·비밀 출력.

## 검증 (완료라고 말하기 전)

- `build.py --check --repo-root ...` 통과(참조 무결성, 근거 파일·줄 범위). 개수(테이블·FK·화면·연결)를 보고서에 적는다.
- 브라우저 자동화로 `file://` 직접 열기: 1440×900·390×844, 라이트·다크에서 콘솔 오류 0, 페이지 오류 0,
  외부 요청 0, 가로 넘침 0. 화면 선택·API 선택·역링크·검색·새로고침 복원·관계도 확대/드래그/키보드를 실제로 눌러 본다.
  `node scripts/browser_check.cjs <playwright 패키지 폴더> index.html shots new`가 이 순서를 네 조합에서 돌리고
  스크린샷과 `new-log.json`(오류·요청·조작 결과)을 남긴다.
- 확인 못 한 것(배포 환경 플래그, 실 API 응답, 표본 밖 연결, Safari·실기기)은 보고서에 '확인 안 함'으로 적는다.
- 스킬(템플릿·build.py)을 고쳤다면: 예시(`assets/example`)와 이전 결과물을 새 build.py로 다시 만들어 같은 조작 순서의
  스크린샷을 픽셀 비교한다(`browser_check.cjs`를 old·new 접두어로 두 번, 그다음 `python3 scripts/pixel_diff.py shots old new`,
  Pillow 필요). 차이가 있으면 `DUMP_DOM=<폴더>`로 단계별 마크업을 남겨 원인을 밝힌다.

## 다시 만들 때

마이그레이션이 추가·삭제되면 같은 절차로 `schema.json`을 다시 추출하고 `build.py --check`를 돌린다. 사라진 테이블을
가리키는 연결과 `tables` 항목은 오류·경고로 나오므로 지우고, 새 테이블에는 도메인·설명을 단 뒤 `index.html`을 다시
생성한다. 기준 커밋과 시각을 갱신한다.
