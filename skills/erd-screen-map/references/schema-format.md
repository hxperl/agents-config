# schema.json 형식

`scripts/extract_schema.py`가 만든다. **손으로 쓰지 않는다.** 마이그레이션을 모두 적용한 빈 PostgreSQL에서
읽기 전용 트랜잭션으로 PostgreSQL 카탈로그를 조회한다. 아래 표는 `build.py`와 템플릿이 읽는 필드다.

## 최상위

| 필드 | 필수 | 내용 |
| --- | --- | --- |
| `method` | 예 | `postgres_catalog`(카탈로그 추출) 또는 다른 값(예: `migration_parse`). 카탈로그가 아니면 화면에 "마이그레이션 파싱 기준"이 표시된다 |
| `extractedAt` | 예 | 추출 시각, ISO-8601 UTC (`2026-01-31T09:00:00Z`) |
| `tableCount` | 예 | `tables` 개수 |
| `tables` | 예 | 아래 "테이블" |
| `foreignKeys` | 예 | 아래 "물리 FK". 없으면 `[]` |
| `externalTargets` | 아니오 | 지도 대상 스키마 밖 FK 대상(예: `auth.users`). 화면에서 링크 없이 표시 |
| `migrationCount`, `lastMigration` | 아니오 | 마이그레이션 추적 테이블의 개수·마지막 버전(`--migrations-table`) |
| `backendCommit`, `appCommit` | 아니오 | 기준 커밋. 있으면 상단에 앞 8자리 표시 |
| `postgres` | 아니오 | 추출한 서버 버전 |
| `dbSchema`, `dbSchemas` | 아니오 | 대상 스키마 이름 또는 여러 스키마의 이름 배열. `--db-schema`를 반복해 대상을 추가한다 |
| `devComparison` | 아니오 | 실제 DB 카탈로그와 대조했을 때만 넣는 객체(날짜·테이블 수·일치 개수 등). 있으면 상단에 "카탈로그 대조" 표시 |

## 테이블

```json
{"name": "orders", "schema": "public", "primaryKey": ["id"], "columns": [
  {"name": "id", "type": "uuid", "nullable": false, "enum": null},
  {"name": "status", "type": "text", "nullable": false, "enum": null, "checkValues": ["pending", "paid", "shipped", "cancelled"]}
]}
```

- `columns`는 테이블 정의 순서. `type`은 `format_type()` 결과다. 사용자 정의 타입에는 스키마가 붙을 수 있다.
- `primaryKey`는 복합 키 순서를 보존한 배열, PK가 없으면 `[]`.
- `schema`와 `name`이 테이블을 식별한다. `name`이 유일하면 짧은 이름을, 이름이 겹치면 `스키마.테이블`을
  지도 키로 사용한다. 점이 포함된 스키마명·테이블명은 지원하지 않는다.
- `enum`은 PostgreSQL enum의 라벨 배열이며 그 외 타입은 `null`이다.
- `checkValues`는 검증된 단일 컬럼 CHECK의 등식 또는 `IN` 허용값이다. text·varchar·enum·정수의 단순 리터럴을
  문자열 배열로 저장한다. 여러 CHECK가 같은 컬럼을 제한하면 허용값의 교집합을 사용한다. 범위·복합 조건·
  백슬래시 이스케이프 리터럴·`NOT VALID` 제약은 생략한다.
- CHECK를 읽을 컬럼은 `--check-columns` 정규식으로 선택한다. 기본값은 status·state·phase·role·kind·type·source이며,
  모든 컬럼을 검사하려면 `--check-columns .`을 전달한다.

## 물리 FK

```json
{"name": "orders_customer_id_fkey", "from": "orders", "fromColumns": ["customer_id"],
 "to": "public.customers", "toColumns": ["id"]}
```

- `from`은 지도 키 또는 `스키마.테이블`이며 `to`는 항상 `스키마.테이블`이다. 선택한 다른 스키마의 테이블도
  지도 안에서 연결한다. 선택 범위 밖의 대상은 `externalTargets`에 기록한다.
- 복합 FK는 `fromColumns`·`toColumns`가 같은 순서로 짝을 이룬다.

## 작은 예시

`assets/example/schema.json`이 가상 쇼핑몰(`customers`, `products`, `orders`, `order_items` + 추적 테이블)을
`assets/example/migrations/001_init.sql`에서 실제로 추출한 결과다.
