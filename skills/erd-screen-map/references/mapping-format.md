# mapping.json 형식

화면 → API → 테이블 연결, 테이블 설명·도메인, 화면 설정(`site`)을 담는다. 연결은 판단이 들어가므로
**모든 연결에 근거(file:line)를 단다. 근거 없는 연결은 넣지 않는다.** 전체 예시: `assets/example/mapping.json`.

## 근거(ref)

```json
{"repo": "backend", "location": "server/repositories/orders.py:57"}
```

`repo`는 저장소 별칭(기본 `app`·`backend`)이다. `location`에는 루트 상대 경로와 1부터 시작하는 줄 번호를
`경로:줄` 또는 `경로:시작-끝`으로 적는다. 화면 표시 접두어는 `site.repoPrefixes`다.
`build.py --repo-root app=<경로> --repo-root backend=<경로>`를 주면 파일과 줄 범위를 확인한다.
파일·줄이 없거나 저장소 루트를 벗어나는 경로는 오류이며, 등록하지 않은 별칭은 경고로 표시한다.

## 최상위

| 필드 | 필수 | 내용 |
| --- | --- | --- |
| `site` | 아니오 | 화면 설정. 아래 "site". 페이지 데이터에는 넣지 않고 따로 내장된다 |
| `domains` | 예 | 테이블 묶음: `{"id", "title", "color"}`. `color`가 없으면 `site.palette`에서 차례로 |
| `tables` | 예 | **스키마의 모든 테이블**에 `{"domain", "description", "collapsed"}`. `description`은 사용자 어휘 한 줄, `collapsed: true`는 앱이 직접 쓰지 않는 내부 표(로그·캐시·백업) |
| `screenGroups` | 예 | 화면 묶음(탭 등): `{"id", "title", "domain", "description"}`. `domain`은 점 색 |
| `screens` | 예 | 아래 "화면" |
| `logicalRelations` | 아니오 | FK 없이 코드가 id로 잇는 관계: `{"from", "fromColumns", "to": "public.x", "toColumns", "label", "evidence": [ref]}` |
| `appRoutes` | 아니오 | 앱 라우터의 **전체** 경로 목록: `{"path", "screens": [화면 id], "note", "source": ref}`. 화면 개요의 "앱 라우트 대조표" |
| `routeNotes` | 아니오 | 라우트 대조표 아래 문장들 |
| `verification` | 아니오 | `{"summary", "notes": []}`: 상단 검증 범위 한 줄과 펼침 설명 |
| `coverage` | 아니오 | 하단 범례 끝 문장 |
| `backendCommit`, `appCommit` | 아니오 | 기록용(상단 표시는 schema.json 값) |
| `domainView` | 아니오 | 아래 "도메인 ERD" |

`tables`의 키와 화면·도메인의 `table` 참조에는 테이블 이름을 쓴다. 여러 스키마에 같은 이름이 있으면
각각 `스키마.테이블`을 쓴다. 논리 관계의 `from`은 지도 키 또는 스키마를 붙인 이름으로 적고 `to`에는 스키마를 붙인다.

## 화면

```json
{"id": "SH-02", "group": "shop", "title": "주문하기", "description": "장바구니를 주문으로 확정합니다.",
 "state": null, "source": {"repo": "app", "location": "lib/pages/checkout_page.dart:40"},
 "apis": [{
   "method": "POST", "path": "/api/orders", "verification": "sample", "note": "주문과 항목을 한 트랜잭션으로 씁니다.",
   "screenEvidence": [], "client": {"repo": "app", "location": "lib/api/shop_api.dart:48"}, "clientAlternatives": [],
   "route": [{"repo": "backend", "location": "server/routes/orders.py:25"}],
   "tables": [{"table": "orders", "access": "W", "evidence": [{"repo": "backend", "location": "server/repositories/orders.py:57"}]}]
 }]}
```

- `id`가 `site.screenCodePattern`(기본 `^[A-Z]{2}-`)에 맞으면 목록에 코드 배지를 붙인다. 화면 코드가 없으면 아무 문자열.
- `state`는 화면 상태 배지(예: "준비 중"), 없으면 `null`.
- 한 API = 앱 호출(`screenEvidence`, 선택) → 클라이언트(`client`) → 서버 라우트(`route`, 배열) → 테이블.
- `tables[].access`는 `R`·`W`·`RW`. `evidence`는 그 테이블을 실제로 읽거나 쓰는 줄(쿼리·리포지토리·마이그레이션 함수).
- `verification`: `sample`(검토에서 표본 대조) · `followup`(추가로 코드 경로를 다시 따라감) · 생략 시 `catalog`(근거만 수록).
- 화면 묶음마다 화면이 하나 이상 있어야 한다.

## 도메인 ERD (`domainView`)

```json
{"roles": [], "domains": [
  {"id": "sales", "name": "주문", "summary": "주문 · 항목", "owners": [], "connections": [
    {"title": "추천용 최근 주문 읽기", "kind": "배치 작업", "functions": ["recommend.load_recent_orders"],
     "description": "밤마다 최근 주문을 읽어 추천 후보를 만듭니다.",
     "tables": [{"table": "orders", "access": "R"}], "evidence": [{"repo": "backend", "location": "server/jobs/recommend.py:33"}]}
  ]}
]}
```

- `domains[].id`는 위 `domains`의 id와 같게 둔다(색·테이블 범위). 레일 순서 = 이 배열 순서, 첫 항목이 기본 선택
  (`site.defaultDomain`으로 바꿀 수 있다). 상세 설정이 없는 도메인은 위 `domains` 순서대로 레일 뒤에 붙는다.
  `domainView` 전체를 생략해도 같은 순서로 도메인과 관계도를 생성한다.
- `connections`의 `kind`가 `site.httpKind`(기본 "HTTP 경로")면 앱·HTTP 경로, 그 밖은 **허브 연결**이다.
  허브는 여러 도메인을 읽는 중심 소비자(대화 AI, 배치, 워커 등)로 이름은 `site.hub.name`. 허브 연결은 관계도에
  보라색 상자로 그려진다.
- `owners`(도메인 담당)와 `roles`(함께 보는 담당)는 선택. 공개 자료에는 사람 이름을 넣지 않는다.

## site (화면 설정)

기본값은 `assets/site-defaults.json`. 덮어쓰는 순서: 기본값 < `mapping.json`의 `site` < `build.py --site 파일`.
**프로젝트마다 다른 값은 여기에만 쓴다. 템플릿은 고치지 않는다.**

| 키 | 기본값 | 내용 |
| --- | --- | --- |
| `brand` | `""` | 왼쪽 위 이름. 제목은 `brand · ui.heroTitle` |
| `title` | `null` | 브라우저 탭 제목을 직접 정할 때 |
| `lang`, `locale` | `ko`, `ko-KR` | 문서 언어, 날짜 형식·검색 소문자화 |
| `timeZone`, `timeZoneLabel` | `UTC`, `UTC` | 기준 시각 표시 |
| `storageKey` | `erd-theme` | 테마 저장 키(같은 브라우저에서 여러 지도를 열면 다르게) |
| `dbSchema` | `public` | 스키마 이름이 없는 이전 입력에 사용하는 기본 이름 |
| `defaultDomain` | `null` | 도메인 ERD 첫 선택 |
| `hub` | `{"name": "도구", "domain": null, "screenGroup": null}` | 허브 이름, 허브 자신의 도메인(그 도메인 화면은 "허브가 쓰는 도메인" 목록으로 바뀜), 허브 화면 묶음(앱·HTTP 전용 테이블 계산에서 뺌) |
| `httpKind` | `HTTP 경로` | `connections[].kind` 중 앱·HTTP 경로를 뜻하는 값 |
| `apiPathPrefix` | `/api/` | 앱·HTTP 테이블 분류에 쓰는 접두어. 모든 경로를 포함하려면 `""` |
| `screenCodePattern` | `^[A-Z]{2}-` | 화면 코드 배지 정규식, `null`이면 끔 |
| `statusColumnPattern`, `dateColumnPattern` | 상태·날짜 이름 정규식 | 테이블 상세 "주요 컬럼" 우선순위 |
| `repoPrefixes` | `{"app": "app/", "backend": "backend/", "*": ""}` | 근거 경로 앞 표시. `*`는 그 밖의 저장소 |
| `apiHeadingByScreen` | `{}` | 특정 화면의 "연결된 API" 제목을 바꿀 때 `{화면 id: 제목}` |
| `palette` | 8색 | `domains[].color`가 없을 때 |
| `ui` | 한국어 문구 전부 | 화면 문구. `{n}`·`{hub}`·`{schema}` 같은 자리표시자를 쓴다. 영어 등 다른 언어는 `ui` 전체를 덮어쓴다 |
