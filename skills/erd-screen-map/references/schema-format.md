# schema.json 형식

`scripts/extract_schema.py`가 만든다. **손으로 쓰지 않는다.** 마이그레이션을 모두 적용한 빈 PostgreSQL에서
`pg_catalog`·`information_schema`만 읽어 만든다. 아래 표는 `build.py`와 템플릿이 읽는 필드다.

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
| `postgres`, `dbSchema` | 아니오 | 추출한 서버 버전, 대상 스키마 이름(참고용) |
| `devComparison` | 아니오 | 실제 DB 카탈로그와 대조했을 때만 넣는 객체(날짜·테이블 수·일치 개수 등). 있으면 상단에 "카탈로그 대조" 표시 |

## 테이블

```json
{"name": "orders", "schema": "public", "primaryKey": ["id"], "columns": [
  {"name": "id", "type": "uuid", "nullable": false, "enum": null},
  {"name": "status", "type": "text", "nullable": false, "enum": null, "checkValues": ["pending", "paid", "shipped", "cancelled"]}
]}
```

- `columns`는 테이블 정의 순서. `type`은 `format_type()` 결과 그대로.
- `primaryKey`는 복합 키 순서를 보존한 배열, PK가 없으면 `[]`.
- `enum`은 PostgreSQL enum 타입일 때 라벨 배열, 아니면 `null`.
- `checkValues`는 `col IN ('a','b')` 꼴의 **단일 컬럼 단순 CHECK**에서만, 그리고 `--check-columns` 정규식에
  맞는 이름(기본: status·state·phase·role·kind·type·source)일 때만 넣는다. 복합 조건은 넣지 않는다.

## 물리 FK

```json
{"name": "orders_customer_id_fkey", "from": "orders", "fromColumns": ["customer_id"],
 "to": "public.customers", "toColumns": ["id"]}
```

- `from`은 스키마 없는 테이블 이름, `to`는 `스키마.테이블`로 한정한다(다른 스키마 대상과 구분하기 위해).
- 복합 FK는 `fromColumns`·`toColumns`가 같은 순서로 짝을 이룬다.

## 작은 예시

`assets/example/schema.json`이 가상 쇼핑몰(`customers`, `products`, `orders`, `order_items` + 추적 테이블)을
`assets/example/migrations/001_init.sql`에서 실제로 추출한 결과다.
