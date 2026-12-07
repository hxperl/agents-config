---
name: flash-worker-orchestration
description: >-
  Cost-efficient parallel orchestration designed for Gemini 3.8 Flash coordinators.
  Maximizes the use of Qwen Code and Gemini Flash for frontline investigation, fact-finding,
  and drafting, while escalating to Claude and Codex for complex architectural decisions,
  obscure bug analysis, or adversarial cross-review.
globs: "**/*"
alwaysApply: false
---

# Flash Worker Orchestration (Cost-Efficient & Tier-Aware)

이 스킬은 **Gemini 3.8 Flash(Antigravity)**가 코디네이터일 때 사용하는 **비용 효율적이고 체급을 고려한 병렬 오케스트레이션 지침**입니다.

코디네이터(Flash)의 빠른 속도와 넓은 컨텍스트, 그리고 **사내 무제한 게이트웨이를 지원하는 Qwen Code**를 1선 주력 워커로 적극 활용하며, **고난도 판단이나 중요 설계 결정, 복잡한 디버깅에는 Claude와 Codex를 투톱 자문관 및 교차 리뷰어(Cross-Reviewer)**로 소환하여 해결합니다.

---

## 1. 기본 원칙 (Core Philosophy)

1. **자율적 Jira 작업 발행 및 관리 (Autonomous Jira Operation):**
   * 리팩토링이나 기능 작업 시 사용자에게 일일이 묻지 않고, 관련된 상위 에픽(Epic) 하위에 직접 Task("개발 작업" 타입, assignee: 이건석)를 스스로 제목과 내용을 작성하여 발급한다.
   * 발급된 티켓 번호(`MP2-XXXX`)를 기반으로 브랜치를 생성하고, 커밋 및 PR 규칙을 일관되게 준수하여 작업을 완수한다.
2. **Frontline Heavy (Qwen 중심 사실 수집):**
   * 반복적이고 대규모인 파일 탐색, grep, 정량 카운트, 코드 스니펫 추출은 무제한 쿼터인 **Qwen Code**가 최전방에서 도맡는다.
   * Flash(코디네이터)는 전체 파이프라인 관리, 증거 검증, 스크립트 실행(`flutter test`, `dart format` 등), 초안 작성을 총괄한다.
2. **High-Tier Judgment (Claude & Codex 교차 활용):**
   * 고난도 추론, 아키텍처 설계, 미묘한 버그, PR 머지 전 품질 게이트는 **Claude와 Codex**에게 맡긴다.
   * 단일 모델 편향을 막기 위해 중요한 안건은 두 모델에게 독립적으로 의견을 묻거나 **상호 교차 리뷰(Cross-Review / Debate)**를 시킨다.
3. **증거 기반 위임 (Evidence-Backed Delegation):**
   * 상위 모델(Claude/Codex)에게 질의할 때는 문제를 막연하게 던지지 않는다. Qwen과 Flash가 확인한 구체적인 사실(`file:line`), 시도한 테스트 로그, 쟁점을 정제하여 전달함으로써 **상위 모델의 토큰과 시간을 극도로 절약**한다.

---

## 2. 모델별 역할 분담 (Role Routing)

| 모델 / 패밀리 | 주력 역할 | 쿼터 특성 | 주 사용처 |
|---|---|---|---|
| **Qwen Code** (`qwen3.8-27b`) | **[1선 주력 워커]** 대규모 파일 탐색, grep 전수 조사, 단순 선언부 추출 | **무제한** (사내 게이트웨이) | 호출부 전수 카운트, 파일 인벤토리 작성, 키워드 검색 등 기계적 작업 일체 |
| **Gemini 3.8 Flash** (Coordinator / Fast Worker) | **[총괄 코디네이터]** 작업 분해, 증거 검증, 초안 작성, 빌드/테스트 실행 | **넉넉함** (5시간 단위 리필) | 로직 분석, 가벼운 수정, 1차 단위 테스트 작성 및 린트 검증 |
| **Claude & Codex** (Sonnet/Opus, Codex) | **[상급 자문 & 교차 리뷰]** 심층 추론, 아키텍처 판단, 복잡한 버그 규명 | **제한적** (유료 / 작업 단위 사용) | 고난도 설계 결정, 동시성/상태 머신 디버깅, 단독 또는 상호 교차 검토 |
| **Gemini 4 Argon High** | **[최후의 타이 브레이커]** Claude와 Codex 간 의견 대립 조정 | **극도로 희소** (주간 단위 쿼터) | 상위 모델 간 결론이 팽팽히 맞설 때 최종 판정용 |

---

## 3. Claude & Codex 에스컬레이션 트리거

Flash(코디네이터)는 다음 경우에 **Claude 또는 Codex(또는 둘 다)**를 소환한다:

1. **심층 아키텍처 및 트레이드오프 결정:**
   * 상태 경계(State Boundary), 모듈 분리, API/트랜잭션 정합성 등 시스템 구조에 중대한 영향을 미치는 설계 안을 결정할 때.
   * 💡 **추천:** Claude와 Codex 양쪽에 독립적으로 의견을 묻고 교차 리뷰(Debate) 진행.
2. **원인 규명이 까다로운 복잡한 버그:**
   * 비동기 레이스 컨디션, 복잡한 상태 머신 충돌, 메모리 누수 등 1선 탐색으로 명확한 원인이 짚이지 않을 때.
3. **고위험 핵심 변경사항의 최종 품질 게이트:**
   * 결제, 해외송금 코어 트랜잭션, 인증/보안(KYC, 암호화, 토큰), 공용 기반 프레임워크 변경 시 머지 전 안전성 검증.

---

## 4. 오케스트레이션 단계별 워크플로우

### Step 1. 요구사항 분해 및 1선 탐색 (Qwen Code 주력)
* Flash는 작업을 독립 단위로 쪼갠다.
* 대량 탐색, 영향 범위 조사, 호출부 카운트는 `Qwen Code` 워커에게 위임하여 사내 게이트웨이로 처리한다.
* Flash는 Qwen이 수집한 경로와 라인을 검증하여 베이스라인(`file:line`)을 잡는다.

### Step 2. 초안 작성 및 1차 검증 (Flash)
* 기능 구현이나 기본 코드 변경은 Flash가 작성하거나 조율한다.
* 컴파일 검사, 포맷팅, 기본 단위 테스트를 실행해 1차 신택스/단순 오류를 스스로 해결한다.

### Step 3. 상급 자문 및 교차 리뷰 (Claude & Codex)
* 에스컬레이션 조건에 도달하면 Claude, Codex를 소환한다.
  * **단일 자문:** 둘 중 하나에게 구체적 근거(`file:line`)와 함께 명확한 해법을 요청.
  * **교차 검토(Cross-Review):** Claude와 Codex에게 동일한 과제를 블라인드로 제시한 뒤, 상대방의 결론에 대해 서로 리뷰하게 하여 맹점을 보완.
* 합의가 이루어지면 즉시 터미널을 회수/종료하여 자원을 아낀다. (의견이 갈릴 경우에만 Argon High 투입)

### Step 4. 최종 반영 및 검증 (Flash)
* 상위 모델이 도출한 결정사항이나 솔루션을 바탕으로, 실제 코드 반영과 전체 테스트 스위트 통과는 Flash가 책임지고 완료한다.
* 사용자에게 최종 보고 시 1선 탐색 결과와 Claude/Codex의 판단 요점을 명확히 정리하여 전달한다.

---

## 5. 실행 체크리스트 (Flash Self-Check)

- [ ] 단순 grep이나 텍스트 전수 조사를 Claude/Codex에게 맡기지 않았는가? (Qwen 우선 활용)
- [ ] 중요한 아키텍처나 고위험 변경에 대해 Claude/Codex 교차 검토를 고려했는가?
- [ ] Claude/Codex를 호출할 때 정제된 `file:line`과 명확한 쟁점을 제공했는가?
- [ ] 상위 모델 작업이 끝나면 터미널/세션을 방치하지 않고 즉시 회수했는가?
- [ ] 최종 결과물에 구체적인 근거와 테스트 결과가 포함되어 있는가?
