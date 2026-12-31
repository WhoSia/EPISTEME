# EPISTEME — GigaScience 감사 재가동 지침 (RESTART_GIGASCIENCE_AUDIT)

**작성** Pickle 비서 (김우준 님의 AI 비서) · 2026-12-24 10:10 KST (UTC 01:10)
**대상 독자** EPISTEME에서 재가동을 맡는 Claude·GPT
**위치** `WhoSia/EPISTEME` `main` → `workflow/RESTART_GIGASCIENCE_AUDIT.md`
**현재 상태(스냅샷)** 최신 과학 작업 **W75 (2026-12-31)**; `STRATEGY_P77_CURRENT.md` = P77 identity `REVIEW ACTIVE`, S-BIAD602 독립 사례 `PAUSED`, **P78/PAPER `HOLD`**; 미해결 공백 **18개 = F7 / A6 / B5** (2026-12-25 W70: B10·B11 종결 → 활성 **16개 = F7 / A6 / B3**; 2026-12-27 W71: 활성 **16개 그대로**; 2026-12-29 W72: 활성 **16개 그대로**; 2026-12-31 W74: A10 종결 → 활성 **15개 = F7 / A5 / B3**; 2026-12-31 W75: A12 날짜 아카이브 8/8 확인·NARROWED, A02 404 재확인·저자 전용 → 활성 **15개 = F7 / A5 / B3** 그대로). 이 문서는 P77 원장 안에서 **감사 보고서**를 재가동하는 절차이지 P78 승격·새 이론 주장이 아니다.
**근거** `RESEARCH_STATUS.md`(W50~W68), `active/p77_w56_20261121_missing_source_register_21.md`, `active/p77_w53_20261121_director_decision.md`, `active/p77_w60/w64/w65/w66/w66b/w67/w68_*.md`, `README.md`.

> ⚠️ 18줄 표의 **원문 목록은 Notion P77 원장**에 있다. 이 문서의 18줄은 저장소 기록(W56 21줄 등록부 − W60에서 A05·A06 해소 − W66에서 A09 종결 = 18, W65가 "F01–F07, A02–A04, A08, A10, A12" + "B04–B06, (B10/B11)"로 명시)에서 **재구성**한 것이다. 작업 시작 시 Notion 원장 원문과 항목명·상태를 한 번 대조하라(다르면 Notion이 우선).

---

## 1. 대상과 정본 아티팩트

- **논문**: Sundaram et al., *GigaScience* 2026 — DOI `10.1093/gigascience/giag019` (게재 2026-03-03, corrected/typeset 2026-04-24). 최종 게재본 HTML 직접 확인(W67).
- **보유 원문**: R2 original PDF (Drive 보관본), SHA-256 `d8e6f1235e3d187824b1d0ce4d761e55e7908c54b73e95c909a4ea392cfa75e0` — Appendix C GEO Table 9가 **렌더링 p.16**에 `df (2,10), F≈1.08, p=0.439`로 실제 인쇄됨(게재본에도 동일).
- **Zenodo 원자료**: v1 ZIP 4,001,077 B (Drive 보관본); v2/v3 공통 ZIP **3,992,768 B** (Drive 보관본), SHA-256 `bebd5b8771bd8e572f5efe7fe9c9f0177dcca98e874021b5fefbdd240f81595c`; **33/33 `Data/` 파일이 v1·v2·v3에서 바이트 동일**(v1엔 `__MACOSX/` 20개만 추가).
- **저자 워크북**: 29,533 B, SHA-256 `3c95456d42326dba210c0943489988895ffeba2ac09eb3d0e84124e54fcfb935`.
- **원 저자 노트북**: `musen-lab/FAIRMetadataCuration` 고정 커밋 `fcc91cc321c649fd96895eb435e978fb57d00acc`(2025-06-07)의 `Rules.ipynb`·`metadata-refine.ipynb` 등 — 5/5 blob이 현재 HEAD와 동일, 저장 출력 없음.
- **A09 동료심사 패킷**: 9/9 원문 확보(Work 다운로드 9/9, 우리 6 재다운로드·재해시, Reviewer 2 p1·Methods pp7/9/10·R2 ANOVA appendix pp14–16 열람).
- 워크플로 상호 참조: 문헌 원장 규칙은 `AGENTS.md`·Google Doc `00_MISSING_LITERATURE`; 절차·역할은 `workflow/WORKFLOW_FROM_ZERO.md`.

---

## 2. 이미 확립된 것 — 무엇을 주장할 수 있고, 무엇은 못 하는가

| # | 발견 | 정확한 수치 | 상태 | 이 발견이 **말하지 않는 것** |
|---:|---|---|---|---|
| 1 | 6개 800입력 서브코호트 disjoint 멤버십 | 저장소별 6×800=**4,800** vs 논문 서술 **2,400** 입력 → 최소 2,400 위치 재사용 | `DISCREPANCY`(조건부) | 원 실행 ANOVA가 실제로 겹쳤다는 증명 아님 — 별도 미공개 표본 풀·다른 subject 정의·재실행이면 해소 |
| 2 | 원자료 행 중복 | 2,400 위치 중 distinct canonical JSON **2,309**(91개 완전 반복) | `COMPUTATIONAL` | distinct JSON ≠ 생물학적 subject ID |
| 3 | 게재 GEO F/p 산술 | `F(2,10)≈1.08, p=.439` vs 표준 F-tail **p≈.3761249** (F±.005 반올림 구간 [.374582,.377675] **밖**); BioSample `F=27.68, p=.0001`은 표시 반올림 구간 **일치**(음성 대조) | `DISCREPANCY`(비반올림) | 어느 쪽이든 GEO는 .05에서 유의하지 않음. 원 6×3 표 미재현 |
| 4 | 워크북 재계산 | 6행 RM-ANOVA **F(2,10)=2.740247, p=.112480**; ovarian blood 제거 시 F(2,8)=2.954477, p=.109441; tie-corrected Friedman **χ²=4.588235, p=.100850**(보고 4.59와 반올림 일치, ANOVA는 불일치) | `REPLAYED`(조건부 위치 매칭) | 5개 행이 논문의 통계적 subject라는 확인 아님; liver GEO 라벨 파일 부재 |
| 5 | 라벨 규칙 재생 | 5개 800행 라벨 파일 **4,000/4,000 위치 일치**; GEO liver 라벨 멤버 부재; 재구성 comparator는 1.0(순환) | `REPLAYED`(in-sample) | 독립 생물학적 정답 아님; 실제 생산 실행 규칙 증명 아님 |
| 6 | Zero-support GEO ovarian blood | 양성 라벨 0 → 3개 레이어 모두 exact 검색 0, recall은 **정의 불가**; 워크북 `geo-gpt4!G5:G7`에 리터럴 `0`; 시트 제목 GPT-4 vs 행 라벨 Llama3+DD/Llama3+CEDAR | `DISCREPANCY`(0/0 규약·정체 모호) | 모델·런 정체 미증명 |
| 7 | 파서 민감도 | exact lowercase `tissue` 검색 → casefold/strip만으로 108 대조 중 **2건 strict 부호 역전**(ovarian blood recall·F1: BioSample F1 .3958→.9967, GPT4+CEDAR .6473→.7744); alias `tissue_type`만은 1/56 셀 | `REPLAYED`(조건부) | 의미 정확도 해석 제한 — 오정렬 794/800·721/800에서도 역전 생존 |
| 8 | 출판 아티팩트 이상 | liver·ovarian **Llama3 GEO** 출력 = 800/800 lung accession, 자기 코호트 0; liver Llama3 GEO는 lung Llama3 GEO와 바이트 동일 | `DISCREPANCY`(아티팩트) | 어느 파일이 게재 통계를 구동했는지 미증명(A08) |
| 9 | 구형성 | 세 번째 paired-difference 분산 미보고(둘만 .013, .080; 세 번째는 [.028502,.157498]) | `NOT IDENTIFIED` | 독립표본 F 비교 정당화 못 함 |
| 10 | 동료심사 이력 | Reviewer 2가 2025-08에 stemming/normalization 기준선 문제 제기; 저자 "5% 수동 gold 검토·precision만" 답변, exact-string 검색은 의도적 유지 | `SOURCE-VERIFIED` | — |

**정리 문장(원고·보고서에 쓸 수 있는 최대 강도)**: "게재 논문 본문·Appendix C와 공개 Zenodo 아티팩트·저자 워크북 사이에 반올림·버전 차이로 설명되지 않는 불일치가 있으며, 저자 원 실행의 6×3 통계 입력은 공개되지 않아 독립 재현은 식별되지 않는다(conditions: 위치 기반 라벨 매칭, 저자 실행 미확인)."

---

## 3. 18개 증거 공백 체크리스트 — 정확한 ID·상태·이번 재가동에서 할 일

**표기**: 상태 = 2026-11-24(W68)/12-24 스냅샷. 우선순위 = W56 `Priority discipline` + W67/W68 갱신.
**W56 우선순위 원칙**: ① Figure 2E 재현에는 **F01–F05** ② EPISTEME 기원 인과 정체성에는 **F06–F07 + A04** ③ **A08·A10** 은 기술적 정합성(완전 성공해도 Z→A→T 식별 아님) ④ **B10/B11** 은 비AI 기준선(인과 접근 관문 뒤).

### F — Figure 2E 기술 재생 및 P77 인과 재개 (7개)

| ID | 공백(원문 요지) | 1차 경로 | 현재 상태 | 이번 재가동에서 할 일 | 우선순위 |
|---|---|---|---|---|---:|
| F01 | Figure 2E 16개 배아 전부의 논문 arm·파일 매핑(제외 포함) | S-BIAD602 | 미확보 (W53은 WT 1표본만) | Research OS 재현을 할 때만 착수. 감사 보고서 A에는 "한계"로 인용 | 중 |
| F02 | 배아별 권위 있는 t0·프레임 번호·누락/제외 프레임·측정 시각 기준 | TwoPhoton 아카이브 | **부분**(W59/W60에서 9개 time note 확보, W67도 "unresolved") | 남은 배아 time note 존재 여부 확인; 30초 프레임 정합 유보 유지 | 중 |
| F03 | 실제 사용된 배아별 origin/quadrant·D-cw/ccw·픽셀 스케일·PIV·평균 설정 | modelTissueFlow 코드 | 미확보 | 코드 버전에서 "실제 사용 설정" 분리 확인; 확인 못 하면 UNVERIFIED | 중 |
| F04 | 배아별 프레임별 velocity 원본과 Figure 2E 분석 표 | Gehrels et al. | 미확보 | 투고 논문 부속물 목록 확인(Data availability 문) | 중 |
| F05 | 원 게재 런타임과 중간 참조 trace | Open methodology comparator | 미확보 | 접근 불가로 표기 | 중 |
| F06 | 오브젝트별 time-stamped ingestion/conversion/index-selection 이벤트 | Archive study API | 미확보 | **감사 보고서 A 범위 밖**. BIA 트랙 재개 때만 | P77 인과 |
| F07 | 같은 연구자들의 관측 route 선택 + 사전/사후 과학적 rival-test 결과·통제 | W53 decision | 미확보 — **독립 인과 재개에 필수** | 지금은 다루지 않음(P77 인과 정체성 트랙) | P77 인과 |

### A — AI 보조 생의학 메타데이터 정합 복제/리뷰 기록 (6개)

| ID | 공백 | 1차 경로 | 현재 상태 | 이번 재가동에서 할 일 | 우선순위 |
|---|---|---|---|---|---:|
| A02 | GenCDE 정확 릴리스 SHA·모델/프롬프트/임계값·평가된 31데이터셋 스냅샷 | `datatecnica/GenCDE` (GitHub API 이전 404) | 미확보 — 2026-12-31 W75 재확인: GitHub 404·미러/Wayback 없음, 후속 `RoP_biomedical`(2026-05-13)은 다른 어휘 파이프라인 → **저자 전용** | 공개 저장소 현재 상태 재확인(1회); 없으면 "저자 전용"으로 표기 | 중 |
| A03 | Long 2026 샘플/필드 수준 전문가 편집 결정·판정 프로토콜 | Long 2026 DOI | 미확보 | 부속물·데이터 가용성 문 확인 | 중 |
| A04 | FAIRkit 사이트 사용·후속 지역사회 표준 선택·연결 기관의 독립 시험 결과 | CDE browser | 미확보 | P77 인과 트랙 전용. 감사 보고서엔 범위 밖 | P77 인과 |
| **A08** | **저자 워크북 배후의 정확한 accession/study/query/model 결합과 원 스크립트** | Sundaram 2026 DOI | 미확보 — **최우선**. W67: "6×3 recall 행렬, 800멤버 서브코호트 목록, 실제 독립 실행 ID". W68이 3개 요청으로 좁힘: **(a)** 원 라벨 생성기(liver/ovarian 우선순위·약어 처리, 누락된 liver GEO 라벨) **(b)** 쿼리별 TP/FP/FN + zero-support 규약 명시 **(c)** 원 6×3 통계 입력과 model/run/cell 정체 | **W69 첫 작업**: §5의 저자 요청 초안으로 (a)(b)(c)를 문서화 → 사용자 승인 후 발송. 확보 시 ANOVA·Friedman·Holm·공분산 구형성 재실행; 미확보 시 "공개 데이터만으로 재현 불가"로 원고 고정 | **1** |
| A10 | Ikeda Table 4의 정확한 MetaSRA 평가 입력·실행 가능 코드/버전 | `sh-ikeda/MetaSRA-pipeline` | **종결 (W74, 2026-12-31)**: Zenodo v1 출력·testset MD5 핀, 저자 AWK로 Table 4 8/8 재현(다중 후보 출력을 not unique→미매핑) | 완료 — A12만 잔여 | 3 |
| A12 | 정확한 MetaSRA 온톨로지 덤프·초기 소스 스냅샷·실행 환경 | `deweylab/MetaSRA-pipeline` | **OPEN — NARROWED (W75)**: 8/8 소스에 2025-02-24 이전 날짜 아카이브 존재(Uberon v2025-01-15·DOID v2025-02-03·EFO v3.75.0·Cellosaurus rel51·CL v2025-02-13·ChEBI rel244·UO 2023-05-23·ORDO 4.6 zip)+2024 Lexicon; 저자 다운로드 날짜 미공개·ext.obo/ORDO 4.4 URL 소실·pip 미고정 | 206/422 레코드 재생에 필요; 후순위 | 3 |

### B — 비AI 문헌·데이터/기술 대조 (5개)

| ID | 공백 | 출처 | 현재 상태 | 이번 재가동에서 할 일 | 우선순위 |
|---|---|---|---|---|---:|
| B04 | Sheridan EXCHANGE Campaign 1 evaluator CSV·정확 버전 | PNNL DOI 10.15485/1960313 | 미확보(데이터) | 감사 보고서 범위 밖. 비AI 기준선용 | 4 |
| B05 | Sheridan Global Soil Virus Atlas evaluator CSV·정확 버전 | PNNL DOI 10.25584/2229733 | 미확보(데이터) | 동상 | 4 |
| B06 | Sheridan PNNL DataHub node 33553 evaluator CSV (원 직접 URL HTTP 400) | data.pnnl.gov 노드 33553 | 미확보(데이터) | 동상 | 4 |
| B10 | Courtot et al. 2022 BioSamples **+** Davis & Meltzer 2007 GEOquery 원문 PDF(1개 레거시 ID 아래 2편) | DOI 10.1093/nar/gkab1046 · 10.1093/bioinformatics/btm254 | **종결 (W70, 2026-12-25)**: Courtot 2022 + Davis & Meltzer 2007 `10_PAPERS` 실물·SHA·1쪽 확인 | 완료 — `10_PAPERS` 확인 | 4 |
| B11 | DataSHaPER 2011 **+** Maelstrom 2017 **+** Rolland 2015 원문 PDF(1개 ID 아래 3편) | DOI 10.1093/ije/dyr106 · 10.1093/ije/dyw075 · PubMed 26589709 | **종결 (W70, 2026-12-25)**: Fortier 2011·Fortier 2017 + Rolland 2015 `10_PAPERS` 실물·SHA·1쪽 확인 | 완료 — `10_PAPERS` 확인 | 4 |

**종결·해소된 항목(다시 요청 금지)**: A05·A06 (W60 Zenodo v1/v2/v3 Drive 확보·33/33 동일); A09 (W66 9/9 심사 패킷); A10 (W74 Table 4 8/8 재현·종결); B02 Moore 2021·B09 Gonçalves & Musen 2019 (W56 10_PAPERS 입고); W55 원문 7건; CRI ZIP·PNAS 비평 3편·ISSP 관련 원문.
**집계 규칙**: "18개"는 항목 수이지 논문 수가 아니다(B10=2편, B11=3편). 항목이 해소되면 이 표에서 "종결"로 내리고 **새 번호를 만들지 않는다**.

**2026-12-25 W70 갱신**: B10·B11 종결(B10=2편·B11=3편 모두 `10_PAPERS` 실물·SHA 확인). 활성 공백 **16 = F7/A6/B3**. 근거: `evidence/p77_w70_b10_b11_holdings_check_20261225.json`, `active/p77_w70_20261225_scout_b10_b11_gap_closures.md`.

**2026-12-27 W71 갱신**: 워크북-원자료 대조·Appendix C 지문 법정(검증). 활성 공백 **16 = F7/A6/B3 그대로**(종결 없음, 새 번호 없음). GEO 108개 라벨 보유 셀 중 105개 재계산 일치, 단일 불일치는 `geo-gpt4` B26:D26(0/0/0 vs 재계산 1.0/0.115789/0.207547, 33 TP·0 FP·252 FN). 게재 GEO Var(d1) .113·Var(d2) .376·비율 F 3.32·p .21·Friedman 4.59·p .10은 `geo-gpt4` recall 행렬과 일치하고, 게재 GEO F(2,10)≈1.08·p=.439는 불일치(행렬 F=2.740247, p=.112480). 근거: `analysis/p77_w71_workbook_source_reconciliation_receipt.json`, `active/p77_w71_20261227_workbook_to_source_reconciliation_and_appendix_c_fingerprint_court.md`.

**2026-12-29 W72 갱신**: 커밋된 영수증만으로 W71 Appendix C 지문 재계산(0.0 델타, 저장소별 14필드+통합 4비율), source↔overview 행순서 12/18열 차이에도 0.0, GEO recall 720 순열 0.0, 684개 행 부분집합 RM-ANOVA에서 게재 GEO F 1.08±.005·p .439±.0005 밴드 적중 0(최근접 F 1.071214·p .482809), 정수 df 격자(600쌍)에서 1.08의 p 밴드 적중은 (10,13) p .439223 하나뿐. 활성 공백 **16 = F7/A6/B3 그대로**. 근거: `analysis/p77_w72_receipt_only_replication_receipt.json`, `active/p77_w72_20261229_receipt_only_fingerprint_replication_and_row_order_court.md`.

**2026-12-31 W73 갱신**: B04–B06 PNNL 평가 CSV 출처 법정(탐색). PNNL-38797 §3.0은 landing 경로만 기재(버전·파일명·날짜 없음). B04 ESS-DIVE v3(CC BY 4.0), B05 CC0·버전 없음, B06 노드 경로 열림(DOI·라이선스 없음), 바이트 0, 공백 변화 없음. 근거: `evidence/p77_w73_b04_b06_provenance_check_20261231.json`, `active/p77_w73_20261231_b04_b06_pnnl_evaluator_csv_provenance_court.md`.

**2026-12-31 W74 갱신**: Ikeda 2025 Table 4 다중 후보 규약 법정(검증). **A10 종결**. Zenodo v1 평가파일 4개 MD5 핀 재확인, 저자 AWK(`sh-ikeda/bsllmner` 2f2bc0b0)로 MetaSRA 다중 후보 10행(오답 7·누락 3)을 not unique→미매핑 처리하면 게재 Table 4 MetaSRA 행 4/4 재현(.903361/.721477/.781768/.937086), LLM-assisted 행 4/4(.923333/.929530/.940000/.933775) → Table 4 8/8. 다중 후보를 원문 그대로 단일 CVCL로 채점하면 W51의 .867/.721/.795/.927. 정수 유일해 [215, 23, 283, 79]. 활성 공백 **16 → 15 = F7/A5/B3**(F01–F07, A02, A03, A04, A08, A12, B04–B06). A12(ontology 덤프) 잔여. 근거: `analysis/p77_w74_ikeda_table4_receipt.json`, `active/p77_w74_20261231_ikeda_table4_convention_court.md`.

**2026-12-31 W75 갱신**: A12 MetaSRA ontology 스냅샷 핀 법정 + A02 GenCDE 재확인(탐색). 공개 HTTP/API 메타데이터만. A12: 코드 핀 확보(fork e0c99283, bsllmner 2f2bc0b0, Ikeda 2025가 SWH 스냅샷 2건 인용), 8/8 ontology 소스에 2025-02-24 이전 날짜 아카이브 존재(Uberon v2025-01-15, DOID v2025-02-03, EFO v3.75.0, Cellosaurus rel51 Zenodo 14527217, CL v2025-02-13, ChEBI rel244, UO 2023-05-23→2026-01-09 불변, ORDO 4.6 zip)+2024 Lexicon; 그러나 저자 다운로드 날짜 미공개·ext.obo(403)/ORDO 4.4 URL(404)·pip 미고정 → **A12 OPEN — NARROWED**(IRRECOVERABLE 아님). A02: GenCDE GitHub 404, 미러·Wayback 없음, 후속 RoP_biomedical(2026-05-13)은 다른 어휘 파이프라인 → **A02 OPEN — 저자 전용**. 활성 공백 **15 = F7/A5/B3 그대로**. 근거: `analysis/p77_w75_a12_a02_receipt.json`, `active/p77_w75_20261231_a12_ontology_pin_and_a02_gencde_court.md`.

---

## 4. 재현 확인 — 지금 당장 돌려 볼 스위트

clone 직후 `analysis/` 디렉터리에서 실행한다(테스트는 같은 디렉터리의 모듈을 import하는 형식).

```bash
cd analysis
# W67: 주제 입도·구형성 대수·F/p 수치 (총 18 테스트)
python3 -m unittest test_p77_w67_subject_grain_court test_p77_w67_sphericity_court test_p77_w67_anova_numeric_court -v
# W68: 라벨 규칙 재생(7) + zero-support 통계(3) = 10 테스트
python3 -m unittest test_p77_w68_label_rule_replay test_p77_w68_zero_support_statistics -v
# W65/W66: 파서 민감도(9)·순위 역전(4)·provenance gate(7)·파서 factorial(12)·subcohort grain(3)
python3 -m unittest test_p77_w65_query_parser_sensitivity test_p77_w65_rank_reversal_court test_p77_w65_provenance_gate test_p77_w66_parser_factorial_and_label_court test_p77_w66_subcohort_grain_audit -v
# W64: 노트북 DAG(10)·GEO title(5)·출력 형태(5)
python3 -m unittest test_p77_w64_notebook_lineage_court test_p77_w64_geo_title_crosscheck test_p77_w64_output_shape_fingerprint -v
# W60/W62: Zenodo 코호트(6)·반복 응답(10)·가중 bound(5)·cta 프레임(6)
python3 -m unittest test_p77_w60_zenodo_cohort_court test_p77_w62_repeated_response_audit test_p77_w62_accession_weighting_bound test_p77_w62_cta_candidate_frame_map -v
# W58/W59: receipt court(5)·source anchor(9)
python3 -m unittest test_p77_w58_receipt_court test_p77_w59_source_anchor_audit -v
```

**주의(문서에 기록된 한계 그대로)**
- 위 테스트는 **합성/구조 테스트**가 다수이고, 실제 ZIP·워크북 대상 스크립트(`p77_w67_*_court.py`, `p77_w68_label_rule_replay.py` 등)는 Drive 원본 파일 경로를 인자/환경으로 받는다. 실행 전 각 스크립트 상단의 입력 경로·기대 SHA-256을 확인하고 **해시가 맞지 않으면 실행하지 말고 UNVERIFIED로 기록**한다.
- W65 문서는 "저장소 테스트 파일에는 아직 clean clone에서 재실행 안 한 20번째 missing-query 테스트가 있다"고 적어 두었다 → 재실행 후 결과를 W69에 기록.
- W67·W68은 "18/18", "10" 로컬 통과를 보고했지만 **GitHub Actions 수용은 주장하지 않았다**(CI 없음). 이번 재실행 결과를 그대로 새 receipt로 남긴다. 통과하지 않으면 **그 실패가 W69의 첫 발견**이다(숨기지 말 것).
- `analysis/W65_REPRODUCE.md`에 재현 안내가 있으니 먼저 읽는다.
- 원본 파일: Zenodo v2/v3 ZIP, 저자 XLSX, R2 PDF — Drive 보관본을 재다운로드 후 해시 대조. (로컬 셸에서 Drive 접근 권한이 없으면 사용자·메인 에이전트에 요청.)

**재현 후 W69 보고서에 남길 항목**: 실행한 테스트 개수(pass/fail/skip), 입력 해시, 실패가 있으면 그 테스트·원인·커밋, "이전 W의 통과 보고를 유지/정정" 문장.

---

## 5. 저자 문의 → 코멘트/재현성 보고서 경로 비교와 투고 전 안전 체크리스트

### 5.1 경로 비교 (투고 전에 해당 저널·트랙의 공식 안내를 반드시 원문 확인; 아래 "미확인"은 이번 조사에서 확인하지 않은 것)

| 경로 | 무엇을 요구/제공하나 | 적합 조건 | 주요 리스크 | 준비물 | 확인 상태 |
|---|---|---|---|---|---|
| **저자 원자료 요청(이메일)** | A08 (a)(b)(c) + F04 등 | 어느 경로든 첫 단계. 2주 응답 창 제안 | 응답 없음·거부 가능 | 요청서 1쪽: 인용 논문·DOI, 구체 3항목, 공개 데이터로 확인한 수치, 우리가 요청하는 파일 목록, 기한 | 초안 작성 가능 |
| **Reproducibility note / Research note(정식 논문)** | 방법·데이터·결과를 독립 재현한 짧은 논문 | 공개 아티팩트만으로 수치 재생 가능(후보 A) | 심사 지연·기각, 표현 분쟁 | 원고 + 번들 + Red-team | 저널에 해당 논문 유형이 있는지 **UNVERIFIED** (GigaScience 저널 안내 확인 필요) |
| **Comment / Matters Arising 류** | 게재 논문의 특정 표·주장에 대한 이의 | 원 논문의 구체 오류 지적 | 저널마다 명칭·허용 여부가 다름(예: Nature 계열 용어 "Matters Arising"이 GigaScience에도 있는지 **UNVERIFIED**) | 원 논문 쪽·표 정확 인용, 반론 대응 | **UNVERIFIED** — 공식 페이지 확인 필수 |
| **PubPeer 코멘트** | 빠른 공개 질의(비동료심사) | 시간 민감·저자 응답 유도 | 비검증 게시물로 인식될 수 있음, 표현 리스크 | 모든 수치의 재현 가능 링크·조건부 표현 | 존재·정책 확인 필요 |
| **arXiv preprint** | 우선권·공개 피드백 | 정식 투고 전 형태 고정 | 분류·endorsement 확인 필요, 후속 투고 정책 | 원고 + 번들 | 분류 **UNVERIFIED** |

**권장 순서**: ① A08 요청(사용자 승인 후 발송) → ② 응답 대기(2주) 동안 후보 A 원고 골격·번들·Red-team → ③ 응답 유무에 따라 "확보 시 전체 재분석" / "미확보 시 공개 데이터만으로 재현 불가 보고"로 원고 고정 → ④ 트랙 공식 안내 원문 확인 → ⑤ 사용자 결정으로 투고.

### 5.2 A08 저자 요청서에 담을 3항목 (초안 뼈대)

1. 원 **라벨 생성기**의 정확한 규칙과 코드(의약어 대문자 처리, liver/ovarian 우선순위, lung의 역사적 분기 포함) 및 누락된 **GEO liver 라벨 멤버**의 위치/정의.
2. 각 쿼리별 **TP/FP/FN**과 **zero-support**(양성 0, 예: GEO ovarian blood)일 때의 지표 규약(정의 불가 vs 0 삽입).
3. 원 **6×3 통계 입력** — 각 subcohort의 800 멤버 목록(또는 안정적 ID), 쿼리별 recall/precision/F1 행렬, model/run/cell 식별자(시트 제목 GPT-4 vs 행 라벨 Llama3+DD/CEDAR 불일치 해소 포함).

### 5.3 투고 전 안전·윤리 체크리스트 (하나라도 빠지면 제출 금지)

- [ ] **문장 강도**: "fraud / manipulation / fabricated / false results" 같은 단정 **0개**. 대신 "discrepancy not explained by rounding / version, conditional on positional pairing, we did not obtain the authors' original run scripts, our replay does not reproduce the reported ANOVA".
- [ ] **원 논문 인용의 정확성**: 쪽·표 번호(예: R2 PDF 렌더링 p.16 Appendix C Table 9)와 게재본·R2 PDF의 SHA-256을 함께 적는다. 게재본 HTML 확인일 기록.
- [ ] **자기정정 반영**: BioSample F/p 초기 false-positive를 "정정된 음성 대조"로 명시(W67) — 다른 곳의 자기정정(W26, W68)도 목록.
- [ ] **재현 가능성**: 모든 수치에 스크립트·입력 해시·테스트. 공개 Zenodo 원본만 재배포, 라이선스 확인(원자료 라이선스 문구 확인·필요 시 "Zenodo record 접근").
- [ ] **개인정보·비공개 자료 0**: 저자 이메일·Drive ID·Notion 링크를 원고·공개 저장소에서 제거. Drive 링크는 `[private Drive copy]`/공개 Zenodo URL로.
- [ ] **저자·저널 대응 절차**: 저널 규정상 저자에게 사전 통보/반론 기회가 요구되는지 확인; 있다면 요청서에 "응답 기회 2주" 문구.
- [ ] **저자명·순서·소속·연락처**: **사용자 결정**. 에이전트가 정하지 않는다(현재 GitHub 기여자 WhoSia 1명).
- [ ] **AI 사용 공시**: 저널 AI 정책 확인(미확인이면 원고 작성 시 재확인, 체크리스트에 UNVERIFIED 표기).
- [ ] **이해상충·펀딩** 문단(없으면 "없음").
- [ ] **Red-team 통과**: 작성 세션과 다른 에이전트·새 컨텍스트가 10문항(선행연구 차이·표본 선택·다중비교·버전 의존·반올림·구형성/df·라벨 순환·재현 명령·불확실 범위·표현 강도)으로 공격하고 10/10 대응 기록.
- [ ] **사용자 제출 승인**: 최종 파일·타깃·일정 카드. **제출 버튼은 사용자가 누른다.**

---

## 6. 재가동 첫 3커밋 (제안)

1. `W69: Resume GigaScience artifact audit with 18-item register` — 이 문서 + 18줄 표(Notion 원문 대조 결과 포함) + `workflow/WORKFLOW_FROM_ZERO.md`.
2. `W69: Rerun W67/W68 local regression suites` — §4 실행 결과 receipt(테스트 개수·fail이 있으면 fail 기록).
3. `W69: Draft author data request for A08` — 요청서 초안(발송 전; Drive 링크 없는 공개용 버전 + 비공개 발송 문안 분리).
