---
name: flash-worker-orchestration
description: >-
  Cost-efficient parallel orchestration designed for Gemini 3.8 Flash coordinators.
  Maximizes the use of Gemini Flash and Qwen Code for fact-finding, exploration, and
  drafting, while escalating to Claude or Argon High only for complex architectural
  decisions, obscure bug analysis, or high-stakes validation.
globs: "**/*"
alwaysApply: false
---

# Flash Worker Orchestration (Cost-Efficient & Tier-Aware)

이 스킬은 **Gemini 3.8 Flash(Antigravity)**가 코디네이터일 때 사용하는 **비용 효율적이고 체급을 고려한 병렬 오케스트레이션 지침**입니다.

기존 `parallel-worker-orchestration`이 고지능 추론 모델(Claude Opus/Sonnet, Codex)을 코디네이터 전제로 둔 것과 달리, 이 스킬은 **"Flash의 빠른 속도와 넓은 컨텍스트 + Qwen의 무제한 쿼터"**를 주력으로 삼고, **고난도 판단이나 최종 검증에만 Claude / Argon High를 상급 자문관으로 에스컬레이션**합니다.

---

## 1. 기본 원칙 (Core Philosophy)

1. **체급 역전 방지 (Tier Awareness):**
   * 코디네이터(Flash)는 자신의 추론 한계를 인지하고 미묘한 동시성 버그, 복잡한 아키텍처 결정 등을 단독으로 독단하지 않는다.
   * Flash는 **작업 분해, 사실 수집 지휘, 초안 작성, 기계적 테스트 실행**을 주도한다.
2. **비용 & 쿼터 최적화 (80/20 법칙):**
   * 전체 작업량의 80~90%는 **Qwen Code(사내 무제한 게이트웨이)**와 **Gemini 3.8 Flash(5시간 리필 버킷)**가 소화한다.
   * **Claude(유료/쿼터 소모)**와 **Gemini 4 Argon High(주간 쿼터 극소량)**는 핵심 판단 10~20%에만 전략적으로 투입한다.
3. **증거 기반 위임 (Evidence-Backed Delegation):**
   * 상위 모델(Claude)을 호출할 때는 문제를 백지상태로 던지지 않는다. Flash/Qwen이 수집한 `file:line` 인용과 쟁점 요약, 실패 로그를 정제하여 **최소 토큰으로 최고의 판단**을 이끌어낸다.

---

## 2. 모델별 역할 분담 (Role Routing)

| 모델 / 패밀리 | 주력 역할 | 쿼터 특성 | 사용 시점 |
|---|---|---|---|
| **Qwen Code** (`qwen3.8-27b`) | 대규모 텍스트 탐색, 전수 조사, 단순 grep | **무제한** (사내 게이트웨이) | 1차 파일/호출부 탐색, 키워드 전수 조사, 단순 데이터 추출 |
| **Gemini 3.8 Flash** (Coordinator / Worker) | 작업 분해, 로직 분석, 코드 초안 작성, 테스트 실행 | **넉넉함** (5시간 단위 리필) | 일상적 기능 구현, 리팩토링, 단위 테스트 작성/수정, 결과 취합 |
| **Claude** (Sonnet / Opus) | 아키텍처 설계, 미묘한 버그 분석, 심층 코드 리뷰 | **제한적** (유료 / 일일 쿼터) | **[에스컬레이션 전용]** 고난도 추론, 인터페이스 설계, 애매한 판단 |
| **Gemini 4 Argon High** | 고위험 검증, 최종 타이 브레이커 | **극도로 희소** (주간 단위 쿼터) | 프로덕션 배포 전 최종 보안/비즈니스 판정, Claude와의 의견 대립 시 |

> ⚠️ **Codex (`gpt-6.1-sol`):** 구독 종료(2026-11-16)로 현재 사용 불가하므로 소환하지 않는다.

---

## 3. 에스컬레이션 트리거 (언제 Claude를 소환하는가?)

Flash는 다음 조건 중 하나에 해당할 때만 **Claude**를 상급 자문관/리뷰어로 호출한다:

1. **복잡한 아키텍처 및 트레이드오프 결정:**
   * 두 가지 이상의 설계 안(예: 상태 경계 설정, 모듈 분리 방식, DB/캐시 정합성) 중 어떤 것이 구조적으로 안전한지 판단이 필요할 때.
2. **원인 불명의 복잡한 디버깅:**
   * 비동기 레이스 컨디션, 복잡한 상태 머신 충돌, 메모리 누수 등 Flash/Qwen의 단순 추론으로 2회 이상 원인 규명 또는 테스트 통과에 실패했을 때.
3. **고위험 변경사항의 최종 리뷰:**
   * 인증/보안(KYC, 암호화, 토큰), 결제/송금 트랜잭션, 공용 코어 패키지 수정 등 회귀 버그 발생 시 치명적인 영역의 PR 전 최종 검증.

---

## 4. 오케스트레이션 단계별 워크플로우

### Step 1. 요구사항 분석 및 1차 탐색 (Flash + Qwen)
* Flash(코디네이터)는 요청을 분석하고 독립적인 단위 작업으로 분해한다.
* 대량의 파일 검색, 호출 지점 카운팅, 선언부 확인은 `Qwen Code` 워커에게 위임하여 사내 게이트웨이로 처리한다.
* 수집된 근거를 바탕으로 영향받는 파일 목록(`file:line`)과 베이스라인을 확정한다.

### Step 2. 초안 작성 및 기본 검증 (Flash)
* 기능 추가나 코드 수정은 Flash가 직접 작성하거나 Flash 워커에게 분담한다.
* 컴파일 검사 및 포맷팅, 기본 단위 테스트를 실행하여 신택스나 단순 에러를 스스로 해결한다.
  ```bash
  dart format -o none --set-exit-if-changed ... && flutter analyze ... && flutter test ...
  ```

### Step 3. 상위 판정 요청 (필요 시에만 Claude 소환)
* 에스컬레이션 조건에 해당할 경우 Claude 워커(`--agent claude`)를 소환한다.
* **프롬프트 구성 규칙:**
  * 백그라운드 맥락: 현재 목표와 비즈니스 요구사항.
  * Flash가 수집한 사실: 관련 코드 스니펫(`file:line`), Qwen/Flash의 탐색 결과.
  * 구체적인 의뢰 사항: "A안과 B안 중 모노레포 규칙상 어느 쪽이 적합한가?", "이 동시성 테스트가 간헐적으로 깨지는 근본 원인과 해결책은?"
* Claude의 판단과 가이드를 받으면 터미널을 즉시 회수/종료하여 쿼터를 아낀다.

### Step 4. 반영 및 최종 마무리 (Flash)
* Claude가 제시한 솔루션이나 리뷰 피드백을 바탕으로, 실제 코드 수정과 테스트 실행/수렴은 Flash가 진행한다.
* 사용자에게 최종 보고 시 다음을 명시한다:
  * 전체 작업 요약 및 변경 내용.
  * 사실 수집 및 기본 검증에 사용된 모델(Flash/Qwen).
  * (소환된 경우) Claude가 검토/판정한 핵심 포인트.

---

## 5. 실행 체크리스트 (Flash Self-Check)

- [ ] 단순 grep이나 텍스트 전수 조사를 Claude에게 시키지 않았는가? (Qwen/Flash 활용)
- [ ] Claude를 소환할 때 구체적인 `file:line` 증거와 명확한 질문을 준비했는가?
- [ ] 일상적인 단위 테스트 실패를 해결하기 전에 성급하게 Claude를 부르지 않았는가?
- [ ] Argon High 쿼터를 불필요하게 낭비하지 않았는가? (최후의 보루로만 사용)
- [ ] 최종 결과물에 구체적인 근거와 검증 명령어 실행 결과가 포함되어 있는가?
