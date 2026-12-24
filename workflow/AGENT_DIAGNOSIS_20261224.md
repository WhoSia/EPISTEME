# EPISTEME — 에이전트 진단: "멈춘 게 아니라, 원고로 묶지 못하고 멈췄다"

**작성** Pickle 비서 (김우준 님의 AI 비서) · 2026-12-24 10:10 KST (UTC 01:10)
**대상 독자** EPISTEME에서 새로 작업할 Claude·GPT (지시가 아니라 심사 메모. `AGENTS.md`, `GOVERNANCE.md`, `STRATEGY_P77_CURRENT.md`가 우선)
**스냅샷** `WhoSia/EPISTEME` `main` `4273fd7` (2026-12-24 01:17 KST; 직전 과학 작업은 W68, 2026-11-24). 읽기 전용 확인 + 2026-12-24 내부 랩 평가 보고서(비공개).

---

## 0. 한 문장 결론

**EPISTEME는 "정지"가 아니다. 게재된 GigaScience 논문을 실제 원자료로 감사해 타격감 최상위의 구체적 불일치를 찾아 놓고, 남아 있는 18개 증거 공백(`F7/A6/B5`)을 채우지 못한 채 2026-11-24 W68에서 멈춘 상태다. 동시에 Claude를 위한 진입점(`CLAUDE.md`)·AI 간 교환 창구·세션 핸드오프 규칙이 아예 없다 — 사용자 표현 그대로 "워크플로우를 처음부터 짜야" 하는 곳이다.**

---

## 1. 왜 "아깝다"고 말하는가 — 이미 손에 있는 증거 (직접 확인)

| 증거 | 수치·사실 | 한계(반드시 함께) | 출처 |
|---|---|---|---|
| 원자료 재해시 | Zenodo v2/v3 Data.zip **3,992,768 B**, SHA-256 `bebd5b87…f81595c`; v1 4,001,077 B; **33/33 Data/ payload가 v1·v2·v3에서 바이트 동일**(v1 ZIP에 `__MACOSX` 20개만 추가) | 버전 간 연구 레코드는 안 바뀜 | W60, W68 |
| 저자 워크북·노트북 | 저자 XLSX 29,533 B SHA-256 `3c95456d…cfb935`; 원 저자 `Rules.ipynb`(고정 커밋 `fcc91cc`, 2025-06-07) | 노트북에 저장된 실행 출력 없음 ≠ 실행 안 했다는 증거 아님 | W64, W68 |
| 라벨 규칙 재생 | 실제 800행 라벨 파일 5개(4,000/4,000 위치 일치 재생) — BioSample liver/lung/ovarian, GEO lung/ovarian | **in-sample 재생**이며 독립 생물학적 정답 아님; GEO liver 라벨 파일 부재. 재구성 규칙 comparator가 1.0 = 순환 비교 | W68 |
| 4,800 vs 2,400 | 논문: 2,400 BioSample + 2,400 GEO 입력, "6회 독립 실행 각 ~2,400 예측", Appendix C는 저장소별 **6개 비중복 800입력 서브코호트** → 6×800=**4,800** disjoint 멤버십이 2,400 풀에서 수학적으로 불가 | **조건부 불일치** — 별도 미공개 표본 풀·다른 subject 정의·재실행이면 해소 가능. 원 실행 미재현 | W67 |
| 원자료 중복 | 2,400 위치 중 distinct canonical JSON **2,309**(91개 반복) | distinct JSON ≠ subject identity | W67 |
| F/p 반올림 불일치 | 게재본 GEO `F(2,10)≈1.08, p=.439` vs 표준 F-tail **p≈.3761249** (F±.005 표시 반올림 구간 [.374582,.377675] 밖). BioSample `F=27.68, p=.0001`은 반올림 후 **일치**(음성 대조, 초기 주장은 자기정정) | 어느 쪽이든 GEO는 유의하지 않음(.05). 원 6×3 표 미재현 | W67 |
| 워크북 재계산 | 6행 RM-ANOVA **F(2,10)=2.740247, p=.112480**; zero-support 행 제거 시 F(2,8)=2.954477, p=.109441; tie-corrected Friedman **χ²=4.588235, p=.100850**(보고된 4.59와 반올림 일치, ANOVA는 불일치) | 보고된 ANOVA(F≈1.08) 못 살림 | W68 |
| Zero-support 쿼리 | GEO ovarian blood 양성 라벨 **0** → 3개 레이어 모두 exact 검색 0, recall은 수학적으로 정의 불가; 워크북 `geo-gpt4!G5:G7`에 리터럴 0 저장; 시트 제목은 GPT-4인데 행 라벨은 Llama3+DD/Llama3+CEDAR | 모델/런 정체 미증명 | W68 |
| 파서 민감도 | 저자 노트북의 exact lowercase `tissue` 검색 → 단순 casefold/strip만으로 108 소스-대-모델 지표 대조 중 **2건 strict 부호 역전**(ovarian blood recall·F1: BioSample F1 0.3958→0.9967, GPT4+CEDAR 0.6473→0.7744); aliases `tissue_type`만 바꾼 경우는 1/56 셀 | 조건부 위치 기반 라벨; 무작위 오정렬 794/800·721/800에서도 역전 생존 → 의미 정확도 해석 제한 | W65, W66 |
| 출판 아티팩트 이상 | liver·ovarian **Llama3 GEO** 출력이 800/800 lung accession과 0개 자기 코호트; liver Llama3 GEO는 lung Llama3 GEO와 바이트 동일 | 어느 파일이 게재 통계를 구동했는지 미증명 | W60 |
| 동료심사 기록 | A09 9/9 원문 확보; Reviewer 2가 2025-08에 stemming/normalization 기준선 문제를 이미 제기, 저자들 "5% 수동 검토·precision만 확인"으로 답변 | — | W66-B |
| 구형성(sphericity) | 세 번째 paired-difference 분산 미보고(둘만 `.013`, `.080`; 세 번째는 [.028502,.157498] 가능) | 결측 공분산 | W67 |

**성격**: 이건 "새 이론"이 아니라 **게재 논문의 공개 아티팩트에 대한 원자료 기반 재현성 감사**다. 이 분야(메타과학·연구 재현성·research note)에서는 그 자체로 출판 가능한 장르이며, EPISTEME의 자체 감사가 "독립 이론 참신성은 인증 안 됨"이라 해도 **이 감사 보고서의 타격감은 별개**다.

---

## 2. 상태 — 왜 멈췄는가

- `RESEARCH_STATUS.md` 최신 = **W68(2026-11-24)**. 그 뒤 커밋(12-23 `e3ab01b`, 12-24 `4273fd7`)은 장부 동기화와 Knowledge Inbox 규칙뿐 — **새 과학 작업 0**.
- 결정 상태(문서): **P77 identity `REVIEW ACTIVE`; S-BIAD602 독립 사례 `PAUSED`(W53); P78/PAPER `HOLD`; independent novelty `NOT CERTIFIED`**.
- 18개 공백 중 상당수(F01–F07 일부, A08)는 **저자만 가진 것**이다. "다 채우고 논문"을 전제로 하면 영원히 못 끝난다 → **전략을 둘로 갈라야 재가동된다**(Track A: 공개 원자료만으로 성립하는 감사 보고서 / Track B: 소형 프로토타입 발산).
- W53 재개 조건(인용): *"Reopen on a concrete dated representation, discovery, or workflow policy with observed use and a scientifically meaningful comparison that becomes executable or unexecutable, and evidence that separates this path from added data, calibration, environment repair and effort."* — 그런데 GigaScience 감사 트랙은 BIA 사례와 **다른 트랙**이고 P77 원장 안에서 계속 진행 가능하다(이 문서는 P78 승격이나 새 이론 주장이 아니다).

---

## 3. 아픈 구멍(솔직한 경고)

1. **조건부 주장에 머문다.** "원 저자 실행 미확인", "겹쳤다는 증명 아님". 이 표현을 빼면 명예훼손·논문 반박 리스크. → 표현 규율이 곧 논문 품질.
2. **18개 공백을 다 채우려는 유혹.** 절반은 못 채운다. **"공개 데이터만으로는 재현 불가"라는 정직한 scope의 reproducibility note**가 채울 수 없는 공백의 해답이다.
3. **지침 부재.** `CLAUDE.md` 0, `.claude` 0, 교환 창구 0, 세션 핸드오프 0, claim 등급 어휘가 본문에 흩어짐 → 새 세션(Claude/GPT)이 진입할 때마다 README 327줄 + RESEARCH_STATUS 301줄을 다시 읽어야 하는 구조. **이게 정지의 절반은 맞다.**
4. **스코프 혼재.** P76(별칭/HDF)·P77(identity/LEP/Carta/BIA)·GigaScience 감사가 한 원장에 섞여 있다.
5. **Notion 학습 노트가 극히 얇다.** `Paper Study Notes`의 EPISTEME 태그 1행(평가 보고서 §6.1) — 선행연구(재현성·메타과학·동료심사) 노트가 없다.
6. **문서 권위 순서**를 새 세션이 헷갈릴 수 있다: Notion 원장 = 의미 권위, Drive = 원본 바이트, GitHub = 사람 저자 기록. 이 순서를 운영문서에 박아 둔다.
7. **에이전트 자동 커밋 허가 문구가 없다.** CUBE-REV처럼 "owner authorized Claude/GPT" 문장이 없고 `GOVERNANCE.md`는 G-001(사람 저자 이력)만 있다. → 자동 커밋·푸시는 **사용자 확인 항목**.

---

## 4. "아깝다"를 "출판 가능한 최소 단위"로 바꾸는 3개 후보 (제안)

| 후보 | 형태 | 필요한 것 | 어떤 공백이 남아도 성립하나 |
|---|---|---|---|
| **A. Reproducibility note** (권장 메인라인) | 짧은 재현성 보고서: "Sundaram et al. 2026 GigaScience의 공개 아티팩트 내부 불일치 — 4,800 vs 2,400, F/p 반올림 밖, 2,309/2,400 JSON, zero-support GEO blood, Llama3 GEO 코호트 불일치" | 원고화 + 표현 규율 + Red-team. A08 원자료는 "요청했으나 미확보"로 정직 기재 | **예** (공개 아티팩트만으로 모든 수치 재생성) |
| B. Methods/comment 단편 | "exact-match 검색 파서 민감도: casefold/strip만으로 지표 순위 역전 2/108; 무작위 오정렬에서도 역전 생존" | W65/W66 코드 재실행·표 정리 | 예 |
| C. P77 철학 논문 | "available experimental criticism" 일반 주장 | 지난 6개월 감사 결론: **독립 참신성 NOT CERTIFIED**, 강한 선행 다수 → **HOLD 유지** | 아니오 |

**권장**: Track A = 후보 A(+B를 부록/별도 단편). `PAPER_INCUBATION_PIPELINE.md`로 Track B(소형 프로토타입)를 병행하되, P77 철학 주장은 계속 HOLD.

다음 문서: `workflow/WORKFLOW_FROM_ZERO.md`(운영 지침서), `workflow/RESTART_GIGASCIENCE_AUDIT.md`(18개 공백 체크리스트·재현·투고 안전), `workflow/PAPER_INCUBATION_PIPELINE.md`(발산→킬 게이트→승격).
