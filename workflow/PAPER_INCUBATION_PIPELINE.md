# EPISTEME — 페이퍼 인큐베이션 파이프라인 (PAPER_INCUBATION_PIPELINE)

**작성** Pickle 비서 (김우준 님의 AI 비서) · 2026-12-24 10:10 KST (UTC 01:10)
**사용자 지시 반영** "#2375": *"재미삼아 페이퍼를 여러 개 만들어 봐라 … 페이퍼들 중에서 좀 유망한 것들을 골라서 좀 게재를 해 보자"* — 단 **과열·쓰레기 양산 방지용 킬 기준을 반드시 포함**.
**위치** `WhoSia/EPISTEME` `main` → `workflow/PAPER_INCUBATION_PIPELINE.md` (운영 시 `workflow/INCUBATION_LEDGER.md` 1개 장부).
**경계** 이 파이프라인은 **내부 발산·선별 절차**다. 프로토타입은 `P78`도 정식 논문 승격도 아니다. `STRATEGY_P77_CURRENT.md`의 `P78/PAPER HOLD` 문장은 사용자 승인 없이 바꾸지 않는다. 승격(L3)은 K2 통과 + 사용자 승인으로만.

---

## 0. 원칙 — "발산은 싸게, 승격은 비싸게"

1. **프로토타입 1개 = 질문 1문장 + 최소 반증 시험 1개 + 보고서 1편 + 최대 3세션.** 그 이상은 프로토타입이 아니다.
2. **병렬 슬롯 최대 N = 3.** 슬롯이 비기 전 새 프로토타입을 시작하지 않는다(킬/보관으로 슬롯 회수).
3. **한 번에 하나만 승격.** L3(정식 트랙)에 들어간 프로토타입이 있으면 새 L3 승격은 그 원고가 제출되거나 기각될 때까지 없다.
4. **킬은 성공이다.** 킬 판정 1줄 + 기록이 다음 사람의 시간을 아낀다. 죽은 프로토타입의 기록은 지우지 않는다.
5. **재미는 허용, 과장은 금지.** 프로토타입 단계의 모든 주장은 `CONJECTURE` / `PARTIAL` / `DISCREPANCY`로만 라벨한다(어휘는 `WORKFLOW_FROM_ZERO.md` §4).
6. **같은 주제 2연속 금지(브레드스).** 최근 2개 프로토타입이 같은 주제면 다음은 다른 주제. "형식 변경·동치 재서술·용어 정리"는 새 프로토타입이 아니라 킬 사유다.
7. **하루 신규 프로토타입 1개 초과 금지.** 같은 세션에서 두 번째 프로토타입을 시작하지 않는다.

---

## 1. 단계 구조

```
L0 Seed  ──(1쪽 seed card)──▶  L1 Prototype(≤3세션)  ──K1 Kill Gate──▶  L2 Working Paper Sketch  ──K2 Promotion Gate──▶  L3 Formal Track(사용자 승인)
                                   │ 실패: PARK/KILL(기록 보존)              │ 실패: PARK
```

### L0 — Seed (반나절 이하)
- **입력**: `RESEARCH_STATUS.md`의 "Certified bounded records", `README.md`의 P56~P76 요약, `active/p75·p76·p77_w*` 중 미채택 결과, `STRATEGY_P77_CURRENT.md`의 선행연구 목록, W56 18줄 공백 표.
- **행동**: Seed card 1쪽 작성 — 질문 1문장 / 왜 아닌 것이 아닌가(이미 알려진 것은 아닌가: 강적 2개) / 최소 반증 시험 1개(이번 세션에 실행 가능한가: Y/N) / 쓸 데이터·원문(보유 여부) / 예상 등급(`SOURCE-VERIFIED`~`CONDITIONAL`) / 예상 비용(세션).
- **Exit gate**: "최소 반증 시험"이 **오늘 실행 가능**하다고 Y가 붙음. N이면 seed 단계에서 PARK(이유 1줄).
- **금지**: 실행 불가능한 "앞으로 조사하겠다" seed.

### L1 — Prototype (최대 3세션, P-ID 부여)
- **입력**: seed card, 보유 원문·데이터, `analysis/` 기존 코드.
- **행동**:
  1. 세션 1: 사전등록 커밋(질문·지표·결정 규칙·정지 규칙) → 최소 반증 시험 실행 → 결과(negative 포함) 기록.
  2. 세션 2(필요 시): 부정 대조 1개 + 독립 재구현 1개(같은 결과가 나오는지).
  3. 세션 3(필요 시): 보고서 초안 `active/p77_w{NN}_{YYYYMMDD}_incubation_P-YYYYMMDD-NN.md`(W 번호와 P-ID 병기; W 원장 흐름과 충돌 안 나게).
- **Exit gate (L1 끝)**: 아래 K1 표를 5/5 통과하거나, 실패 항목을 명시해 PARK/KILL.

### K1 — Kill Gate (하나라도 fail이면 KILL 또는 PARK)

| # | 기준 | 판정 질문 | fail 시 |
|---:|---|---|---|
| K1-1 | 실행됨 | 질문의 참/거짓을 가를 관측·계산·정리가 프로토타입 안에서 **실제로 실행**됐나? (계획만이면 fail) | KILL |
| K1-2 | 이미 아는 것 아님 | 강적(rival) 2개를 원문에서 대조해, "같은 질문·결과가 이미 없다"를 1문장으로 말할 수 있나? (이미 알려진 것을 다시 확인했으면 fail) | KILL ("이미 앎"으로 종료) |
| K1-3 | 증거 등급 | 결과가 `SOURCE-VERIFIED` / `REPLAYED` / 건전한 `CONDITIONAL` / `DISCREPANCY` 중 하나이고 부정 대조 ≥1? | PARK(증거 보강 1세션 후 재심) |
| K1-4 | 판을 바꾸는가 | 기존 W/P 결론을 바꾸거나 새 관측을 제공하나? (재서술·동치 환원·용어 정리·형식 변경이면 fail) | KILL |
| K1-5 | 반박 가능한 예측 | 외부 심사자가 반박할 **구체 예측 1개**(또는 반례 탐색 경로)가 있나? | PARK |

- **PARK**: 1세션 동안만 보류 가능; 그 뒤에도 이표가 그대로면 KILL.
- **KILL 기록 필수**: P-ID, 질문, 죽인 기준 번호, 1줄 이유, 재시도 금지 사유(또는 "다른 데이터가 오면 재시도 가능").

### L2 — Working Paper Sketch (1편, 1~2세션)
- **입력**: K1 통과 프로토타입 보고서.
- **행동**: 4쪽 상당 스케치 — 제목(가제) / Abstract 5문장 / 주장-증거 표(주장 1개 + 근거 2개 이상, 각 라벨·출처) / 그림·표 초안 2개 이하 / Limitations·반대 설명 / 타깃 트랙 2개(공식 페이지 조회일 포함, 미확인은 UNVERIFIED) / 필요한 추가 작업(있으면 최대 1세션).
- **Exit gate**: K2 표를 채울 수 있거나, "L3 불가" 판정으로 PARK.

### K2 — Promotion Gate (정식 트랙 승격, 전부 통과 + 사용자 승인)

| # | 기준 | 요구 증거 |
|---:|---|---|
| K2-1 | 주장 1개·독립 근거 2개 | 서로 다른 소스 또는 서로 다른 독립 재계산 2개; 각각 라벨·해시·명령 |
| K2-2 | 외부 독립 검토 1회 | 작성 세션·작성 모델과 **다른** 세션/모델(가능하면 사람)의 적대 검토 보고서. "same-model self review" 불인정 |
| K2-3 | 1명령 재현 번들 | 입력 해시·스크립트·테스트(pass/fail/skip)·receipt; clone 직후 실행 가능 |
| K2-4 | 윤리·법 | 원자료 재배포 금지·개인정보·사전 동의·표현 강도 체크(§4) 모두 통과 |
| K2-5 | 비용 기록 | 프로토타입 총 세션 수 ≤ 6, 사용한 외부 자원·비용 명시 |
| K2-6 | 사용자 승인 | 편집장(사용자)의 L3 승격 승인 기록(날짜·범위) |

### L3 — Formal Track (정식 게재 트랙)
- L3에 들어가면 `RESTART_GIGASCIENCE_AUDIT.md` §5와 같은 **정식 트랙 절차**(원고 골격 → 번들 → Red-team 10문항 → 제출 체크리스트 → 사용자 제출)를 따른다. 트랙당 원고 1편, 동시 1편.
- L3 원고도 "P78/PAPER HOLD" 문구를 바꾸지 않는다 — 승격은 사용자 승인과 함께 `STRATEGY_P77_CURRENT.md`를 갱신하는 별도 커밋으로만.

---

## 2. 단일 장부 `workflow/INCUBATION_LEDGER.md` (표 1개만 유지)

| P-ID | 질문(1문장) | 단계 | 시작 | 사용 세션 | 최근 판정 | 상태(KILL/PARK/L1/L2/L3) | 다음 |
|---|---|---|---|---|---|---|---|
| P-20261224-01 | (예) 게재 GigaScience 논문 공개 아티팩트의 불일치를 원자료만으로 재현 가능한가 | L3(감사 트랙) | 12-24 | 0 | W68 | L3 지명(사용자 승인 후) | W69 재현 스위트 |
| P-20261224-02 | (예) 저자 노트북 exact-match 파서를 casefold만으로 바꾸면 순위가 역전되는가 | L2 | 12-24 | 0 | W65/66 | 스케치 후보 | K2-2 독립 검토 |

- 이 표는 **전체 프로토타입의 유일한 목록**이다. 프로토타입마다 보고서는 1편, 표 행은 1개.
- 상태 변경·킬 기록은 커밋 1개로 남긴다.

---

## 3. Seed 후보 (현재 자산 기준, 정직한 킬 위험 평가)

| # | 씨앗 질문 | 이미 있는 자산 | K1 킬 위험 | 메모 |
|---:|---|---|---|---|
| S1 | GigaScience 공개 아티팩트 내부 불일치(4,800/2,400, F/p, zero-support) 재현성 보고서 | W60~W68 | 낮음 → **L3 직행 후보(A)** | 이미 K1 상당 부분 통과; K2-2 독립 검토·번들 필요 |
| S2 | exact-match 검색 파서가 지표 순위를 뒤집는다(casefold 2/108) | W65/W66 | 중간 | 방법 단편(B). "이미 아는 것"은 아님(저자 노트북 행동 기반)이나 학술 기여 폭이 좁음 |
| S3 | BLADE fish 250 visit: 4개의 서로 다른 estimand와 Poisson 과분산 | W34/W35 | 높음 | BLADE 자신이 이미 벤치마크·주석 보유 → K1-2 "이미 앎"으로 킬될 가능성 |
| S4 | CRI 73팀: 2024 corrected Fig1 재현(25.4/57.7/16.9)과 CI 카테고리 0/1252 역전 | W24~W30 | 높음 | 원 논문·비평 3편이 이미 같은 지적 → 재현 노트 이상은 K1-2 위험 |
| S5 | 태양 중성미자·LEP 2000: "가능했던 시험의 역사" | W9~W14 | 높음(철학) | 강한 선행(HPS) 다수 → K1-2 위험; P77 철학 주장은 계속 HOLD |
| S6 | 18줄 공백 중 A08이 확보되면 6×3 ANOVA·구형성을 재실행해 보고된 F≈1.08을 복원할 수 있는가 | W67/W68 | 응답 의존 | 원자료 요청 결과에 종속 — 독립 프로토타입 아니라 S1의 하위 작업 |

**권장 시작**: S1은 L3로 지명(사용자 승인 시), S2를 L2 스케치로, 새 L1 프로토타입은 S3/S4 중 하나만 파일럿으로 시험. **슬롯 3개를 동시에 다 채우지 말 것**(처음엔 1개).

---

## 4. 킬 기준을 우회하지 못하게 하는 안전장치 (과열 방지)

- **anti-spam 체크 5문항**(L1 시작 전):
  1. 이 질문이 "이미 안다"를 1문장으로 말할 수 없는가?
  2. 결과가 나빠도(negative) 보고할 가치가 있는가?
  3. 최소 반증 시험이 오늘 1세션에 끝나는가?
  4. 같은 주제 최근 2개 연속이 아닌가?
  5. 기존 W/P 번호를 새로 붙이는 것 말고 **실제로 새 관측**이 들어가는가?
  → 하나라도 No면 시작하지 않는다.
- **"페이퍼 모양" 규칙**: 프로토타입 보고서에 Abstract/Section 구조를 씌우지 않는다(그 순간 원고 욕심이 과열을 만든다). L2부터 스케치 형식.
- **수치 인용 규칙**: 프로토타입 Abstract 비슷한 요약에도 원 보고서·receipt 경로를 붙인다.
- **문헌 규칙**: 새로 인용하는 논문이 Drive에 없으면 Google Doc `00_MISSING_LITERATURE` 한 곳에만 적는다(병렬 목록 금지).
- **표현 규율**: `DISCREPANCY`를 "fraud"로 쓰지 않는다. 공개 저장소엔 사설 링크 0.
- **세션 상한**: L1 3세션·L2 2세션·총 K2까지 6세션. 넘기면 PARK 사유 1줄 + 편집장 판단.

---

## 5. 산출 파일 템플릿 (복사·사용)

### 5.1 Seed card `workflow/seeds/SEED-YYYYMMDD-NN.md`
```
# Seed SEED-YYYYMMDD-NN — <제목>
Question (1 sentence):
Not already known (2 rivals, cite original):
Minimum falsification test (runnable today? Y/N):
Data/sources held? (hash or "missing → 00_MISSING_LITERATURE"):
Expected label: CONJECTURE | PARTIAL | SOURCE-VERIFIED | REPLAYED | CONDITIONAL | DISCREPANCY
Estimated sessions: N (≤3)
Owner role: Scout
```

### 5.2 Prototype report `active/p77_w{NN}_{YYYYMMDD}_incubation_P-YYYYMMDD-NN.md`
```
# EPISTEME-P77 W{NN} — Incubation Prototype P-YYYYMMDD-NN: <제목>
{date} KST. Role: Verifier (or Scout). Ledger: workflow/INCUBATION_LEDGER.md
Status: internal prototype; not P78, not a paper claim.
## 1. Question and preregistered rule (commit SHA)
## 2. What ran / what did not run
## 3. Result (exact numbers, label)
## 4. Negative control
## 5. K1 verdict: PASS | KILL (criteria #) | PARK (reason)
## 6. Next (only if PASS)
```

### 5.3 K2 판정 기록 `workflow/promotions/K2-P-YYYYMMDD-NN.md`
```
# K2 Promotion Record — P-YYYYMMDD-NN
K2-1 independent grounds (2): ...
K2-2 independent review (who/when/model): ...
K2-3 one-command bundle + tests: ...
K2-4 ethics/law/expression: ...
K2-5 sessions used ≤6: ...
K2-6 user approval (date, scope): ...
Verdict: PROMOTE to L3 | PARK | KILL
```
