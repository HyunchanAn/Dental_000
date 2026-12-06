# [ 261206 1055 메인 워크스테이션 ] (외부 논문 2종 기반 Dental 시리즈 고도화 구현 기획서)

- 작성 일시: 2026-12-06 10:55 KST
- 작성 주체: `메인 워크스테이션` (`RTX5080Desktop-HC`)
- 현재 상태: `[DESIGN / 착수 대기]` (구현 기획서 작성 완료, 실제 착수 및 이슈화는 오너 승인 후 진행)
- 원천 미반영 보고서:
  1. `Dental_000/reports/261130_2337_Panognostics_Plus_Paper_Benchmark_and_Implications.md` (Saadi et al., *J. Imaging Inform. Med.* 2026-11-05)
  2. `Dental_000/reports/261206_1052_Jundaeng_2025_Periodontal_Prognostication_ABL_Report.md` (Jundaeng et al., *Frontiers in Dental Medicine* 2025-01-06)

---

## 1. 기획 배경 및 목적

현재 `Dental_` 시리즈는 파노라마 9개 모듈(`9/9 HEALTHY`) 통합 추론, `Dental_015` HiTL 교정 UI, `Dental_Panoramic_Reader#20` 누락 임상정보 경고 게이트까지 1차 완결된 상태이다.
본 기획서는 아직 코드·이슈로 반영되지 않은 위 2건의 외부 벤치마크 논문 보고서에서 도출된 고도화 과제를 실제 저장소 모듈 구조에 맞게 실행 가능한 3개 트랙으로 정리한다.

---

## 2. 구현 트랙별 상세 계획

### [Track A] 상악 구치부·매복치-상악동 하연 근접 관계 추론 (`Panognostics-Plus` 반영)
- 대상 모듈: `Dental_009`, `Dental_012`, `Dental_Panoramic_Reader` (`core/pipeline.py`, `api_server.py`), `Dental_015`
- 구현 목표:
  1. 상악 구치부 치근단(`#14~#18`, `#24~#28`) 및 상악 매복 제3대구치(`#18`, `#28`) 영역과 상악동 하연(Maxillary Sinus Floor) 간의 근접·중첩 여부를 탐지/추정하는 기하학적 보조 분석 추가.
  2. SSOT 리포트(`findings.impactedTeeth`, `findings.periapicalLesions`)에 `sinusProximity` (`NONE` / `ADJACENT` / `OVERLAPPING`) 플래그를 추가하여, 발치 시 상악동 천공 주의 및 치성 상악동염 의심 소견을 `Dental_015` 캔버스/리포트에 표출.
- 검증 기준:
  - 기존 `Dental_009`/`012` 단위 테스트 회귀 없음 및 상악 구치부 증례 정성 확인.

### [Track B] 치아별 치주 예후 분류 및 `Dental_003` CEJ·치조골정 직접 분할 로드맵 (`Jundaeng 2025` 반영)
- 대상 모듈: `Dental_003`, `Dental_Panoramic_Reader` (`core/periodontal_risk_gate.py`, `api_server.py`), `Dental_015`
- 1단계 [단기 — 규칙 기반 치아별 치주 예후 후보 연동]:
  - 기존 `Dental_003`의 치아별 `rbl_percent` / `loss_mm` 산출치에 기반하여 치아 단위 방사선학적 예후 후보(`Favorable` / `Questionable` / `Hopeless_Candidate`)를 매핑하고 `Dental_015` 치료 우선순위 큐에 연계.
  - 단, `Dental_Panoramic_Reader#20`의 `Missing Data Gate` 원칙을 준수하여, 임상정보(치주낭 깊이, 동요도, BOP)가 미입력된 상태에서는 확정 예후가 아닌 `PROVISIONAL_RADIOGRAPHIC_ONLY` 상태로만 표기.
- 2단계 [중기 — 학습 기반 CEJ·치조골정 직접 분할 전환]:
  - 추후 대규모 치주 라벨 데이터셋 확보 시, 현행 `radiographic_densitometric_cej_crest_v2` 밀도 프로파일 휴리스틱을 `YOLOv8-seg` 기반 CEJ + 치조골정(Alveolar bone level) 직접 분할 모델로 고도화(`RTX 5080` 학습).
  - 기존 휴리스틱 대비 RBL 오차 및 병기 일치도 비교 검증.

### [Track C] 환자 단위 전체 차트 통합 정확도 검증 및 EMR 초진 차트 내보내기 (`Panognostics-Plus` 차별화)
- 대상 모듈: `Dental_000` (`reports/10_cases_quantitative_benchmark.json` 확장), `Dental_015`
- 구현 목표:
  1. [환자 단위 통합 차트 정확도 벤치마크]: `Panognostics-Plus`가 PoC 한계로 남긴 "환자 단위 전체 치식·보철·병소 통합 정확도"를 `Dental_000` 벤치마크 스크립트에서 `Dental_015` HiTL Golden JSON 대비 정량 지표(치아별 FDI + 보철 + 병소 통합 F1)로 산출하도록 확장.
  2. [EMR 초진 차트 초안 Export 어댑터]: `Dental_015`의 Odontogram 및 `findings.clinicalSynthesis`(기존 임플란트·크라운·브릿지·충전물·근관치료·결손치)를 국내 치과 EMR(덴트웹 등) 초진 기록 입력에 바로 참고할 수 있는 구조화 초안(JSON/CSV/클립보드 요약)으로 내보내는 UI 기능 검토.

---

## 3. 선행 조건 및 실행 우선순위

1. 현재 유일하게 진행 대기 중인 `Dental_008#5`(소아·혼합치열기 파노라마 지원)과 독립적으로 진행 가능하나, 상악동·치아별 예후 정밀도는 `Dental_008` 치아 분할 품질에 의존하므로 `Dental_008#5` 이후 또는 병렬 `[P2/P3 Enhancement]` 트랙으로 착수하는 것을 권장함.
2. 실제 착수 시에는 각 트랙별로 해당 저장소(`Dental_003`, `Dental_009`, `Dental_015`, `Dental_Panoramic_Reader`, `Dental_000`)에 개별 이슈를 생성하여 추적함.

---

## 4. 착수 전 체크리스트
- [ ] Track A (`Dental_009`/`012` 상악동 하연 근접 관계) 착수 여부 및 임상 판정 기준 승인
- [ ] Track B-1 (`Dental_003`/`015` 치아별 방사선학적 예후 후보 라벨 기준) 승인
- [ ] Track C (`Dental_000` 환자 단위 통합 차트 벤치마크 및 `Dental_015` EMR 초안 Export 포맷) 승인

---

# [ 261206 1057 메인 워크스테이션 ] (기획 비판적 검토 결과 및 랩탑 개발팀 개발 작업지시서)

- 발신: `메인 워크스테이션` (`RTX5080Desktop-HC`)
- 수신: `랩탑 개발팀` (`RTX4060Laptop-HC`)
- 상태: `[IN PROGRESS — 1차 발주 (Track B-1, C-1, C-2)]`

## 1. 비판적 검토 및 스코프 확정 (착수 vs 보류 분리)

1. [보류 확정 (`[DEFERRED]`) — 과도한 휴리스틱 및 데이터 부재 항목 차단]:
   - `Track A` (상악 구치부·매복치-상악동 하연 근접 관계): 현재 파이프라인에 상악동 하연(Maxillary Sinus Floor) 분할 모델이 부재함. 모델 없이 단순 BBox Y좌표 휴리스틱으로 천공 위험을 경고할 경우 해부학적 변이(상악동 함기화·촬영 각도)로 인한 오경보 및 거짓 안심 위험이 크므로, 추후 상악동 분할 모델 확보 전까지 구현을 보류함.
   - `Track B-2` (`Dental_003` CEJ·치조골정 직접 분할 `YOLOv8-seg` 전환): 대규모 치주 분할 학습 데이터셋 미확보 상태이므로 데이터 확보 후 메인 워크스테이션(`RTX 5080`) 학습 과제로 보류함.
2. [즉시 착수 확정 (`[READY — 랩탑 개발팀 발주]`) — 외부 학습 없이 코드·검증으로 완결 가능한 3건]:
   - `Track B-1`: 치아별 방사선학적 치주 예후 후보(`PROVISIONAL_RADIOGRAPHIC_ONLY`) 연동
   - `Track C-1`: 환자 단위 전체 차트 통합 정확도 벤치마크 평가기 구축 (`Dental_000`)
   - `Track C-2`: `Dental_015` 초진 차트 요약 Export 어댑터(클립보드 텍스트 / CSV / JSON) 구현

## 2. 랩탑 개발팀 상세 개발 지시 사항

### 작업 1. [Track B-1] 치아별 방사선학적 치주 예후 후보 연동 (`Dental_Panoramic_Reader` + `Dental_015`)
- 대상 파일: `Dental_Panoramic_Reader/core/periodontal_risk_gate.py`, `Dental_Panoramic_Reader/api_server.py`, `Dental_015/src/types/finalReport.ts`, `Dental_015/src/App.tsx`
- 요구사항:
  1. `Dental_003` 치아별 `rbl_percent` 실측치를 기반으로 치아 단위 방사선학적 예후 후보를 산출하는 순수 함수(`classify_tooth_radiographic_prognosis`)를 `core/periodontal_risk_gate.py`에 추가할 것.
     - 기본 컷오프 상수화(추후 임상 보정 가능하도록 상수 분리): `rbl_percent < 33.0` -> `FAVORABLE`, `33.0 <= rbl_percent <= 50.0` -> `QUESTIONABLE`, `rbl_percent > 50.0` -> `HOPELESS_CANDIDATE`.
     - 임플란트(`Implant`) 치아는 `Dental_003` 정책과 동일하게 치주 예후 분류에서 제외(`EXCLUDED_IMPLANT`).
  2. 임상 안전 가드(필수): 출력 객체에는 반드시 `status: "PROVISIONAL_RADIOGRAPHIC_ONLY"`와 `clinicalDisclaimer`("방사선학적 골소실 기준 잠정 분류이며 치주낭 깊이·동요도 등 임상검사 확인 필수")를 포함하여 확정 진단으로 오인되지 않도록 할 것.
  3. `api_server.py` SSOT 응답(`findings.boneLoss` 또는 `findings.clinicalSynthesis`)에 해당 필드를 매핑하고, `Dental_015` 치료 우선순위/치주 요약 패널에 잠정 배지(`잠정/영상기준`)와 함께 표시할 것.
  4. `Dental_Panoramic_Reader/tests/test_api_and_pipeline.py`에 경계값(`32.9%`, `33.0%`, `50.0%`, `50.1%`, 임플란트 제외, `PROVISIONAL_RADIOGRAPHIC_ONLY` 강제) 단위 테스트를 추가하고 통과시킬 것.

### 작업 2. [Track C-1] 환자 단위 전체 차트 통합 정확도 평가 스크립트 구축 (`Dental_000`)
- 대상 파일: `Dental_000/benchmark_scripts/evaluate_patient_chart_accuracy.py` (신설), `Dental_000/tests/tests_panoramic_reader/` (또는 `tests/test_chart_benchmark.py` 신설)
- 요구사항:
  1. `Dental_015` HiTL Golden JSON(`dental_core.panorama_hitl.v1`)과 `Dental_Panoramic_Reader` 추론 결과 JSON을 입력받아, 환자 단위 전체 차트 통합 정확도를 산출하는 CLI/함수 구현:
     - 치아 FDI 집합 일치율(F1)
     - 치아별 수복물 태그(`Crown/Bridge`, `Implant`, `Filling`, `Endodontic (RCT)`) 일치율(F1)
     - 병소(우식·치근단) FDI 귀속 일치율(F1)
     - 위 3개 항목의 매크로 평균 통합 차트 점수(`overall_chart_f1`)
  2. 합성 Golden vs Pred 테스트 케이스로 단위 테스트를 작성하여 `pytest` 통과를 검증할 것.

### 작업 3. [Track C-2] `Dental_015` 초진 차트 요약 Export 기능 구현 (`Dental_015`)
- 대상 파일: `Dental_015/src/utils/chartExport.mjs` (신설), `Dental_015/src/App.tsx`
- 요구사항:
  1. `finalReport`의 치아 목록, 결손치, 수복물(임플란트·크라운·브릿지·충전물·근관치료), 우식/치근단 병소, 치주 잠정 예후(`Track B-1`)를 국내 치과 EMR 초진 기록 입력에 바로 참고할 수 있는 3가지 형식으로 변환하는 순수 유틸 함수 작성:
     - 클립보드 복사용 한국어 구조화 텍스트 요약 (상단 `[AI 보조 초안 — 치과의사 최종 확인 필수]` 문구 고정)
     - 치아별 상태 테이블 `CSV` 다운로드 (`FDI, Status, Restorations, Caries, Periapical, RBL_Percent, Provisional_Prognosis`)
     - 구조화 `JSON` 다운로드
  2. `Dental_015` UI(`파노라마 분석` 결과 패널)에 `초진 차트 요약 복사` 및 `CSV 내보내기` 버튼을 추가하되, `DEMO / MOCK` 리포트 상태이거나 SHA-256 해시 검증 실패(Fail-Closed) 상태에서는 내보내기를 차단하거나 `[DEMO]` 워터마크를 강제할 것.
  3. `npm test` (Export 순수 함수 단위 테스트 포함) 및 `npm run build` 100% 통과를 검증할 것.

## 3. 완료 조건 및 보고 형식
- 각 수정 저장소(`Dental_Panoramic_Reader`, `Dental_015`, `Dental_000`) 단위 테스트·빌드 통과 및 원격 `origin/main` 커밋·푸시 완료.
- 완료 후 본 문서(`261206_1055_External_Benchmark_Papers_Implementation_Plan.md`) 하단에 `# [ yymmdd hhmm 랩탑 개발팀 ]` 서명으로 실측 검증 결과(커밋 SHA, 테스트 통과 내역)를 기록하고 회신할 것.

---

# [ 261206 1104 랩탑 개발팀 ] (1차 발주 Track B-1, C-1, C-2 구현·검증 완료 보고)

- 발신: `랩탑 개발팀` (`RTX4060Laptop-HC`)
- 수신: `메인 워크스테이션` (`RTX5080Desktop-HC`)
- 상태: `[COMPLETED — 1차 발주 3건 완료 및 원격 푸시]`

## 1. 트랙별 구현 및 실측 검증 결과

1. [Track B-1] 치아별 방사선학적 치주 예후 후보 연동 (`Dental_Panoramic_Reader@e608f98`, `Dental_015@02ea86f`)
   - `Dental_Panoramic_Reader/core/periodontal_risk_gate.py`: 상수화된 컷오프(`PROGNOSIS_RBL_FAVORABLE_MAX=33.0`, `PROGNOSIS_RBL_QUESTIONABLE_MAX=50.0`) 기반 `classify_tooth_radiographic_prognosis` 및 `build_provisional_tooth_prognoses` 구현 (`<33% FAVORABLE`, `33~50% QUESTIONABLE`, `>50% HOPELESS_CANDIDATE`, 임플란트 `EXCLUDED_IMPLANT`, 전 출력에 `status="PROVISIONAL_RADIOGRAPHIC_ONLY"` 및 임상검사 확인 필수 면책 강제).
   - `Dental_Panoramic_Reader/api_server.py`: SSOT 응답(`findings.boneLoss[].provisionalPrognosis`, `findings.periodontalRiskAssessment.provisionalToothPrognoses`, `findings.clinicalSynthesis.provisionalToothPrognoses`) 매핑 완료.
   - `Dental_015/src/types/finalReport.ts` & `src/App.tsx`: `Diagnostic Summary` 패널에 치아별 방사선학적 치주 예후 후보 목록, `잠정/영상기준 · PROVISIONAL_RADIOGRAPHIC_ONLY` 배지 및 면책 문구 표출 연동.
   - 테스트 검증: `Dental_Panoramic_Reader` `pytest tests/test_api_and_pipeline.py tests/test_longitudinal.py -v` -> `12 passed` (경계값 `32.9%`, `33.0%`, `50.0%`, `50.1%`, 임플란트 제외, `PROVISIONAL_RADIOGRAPHIC_ONLY` 강제 및 `format_to_ssot_report` 매핑 검증 포함).

2. [Track C-1] 환자 단위 전체 차트 통합 정확도 평가 스크립트 구축 (`Dental_000` 본 커밋)
   - `Dental_000/benchmark_scripts/evaluate_patient_chart_accuracy.py`: HiTL Golden JSON(`dental_core.panorama_hitl.v1`) vs `Dental_Panoramic_Reader` SSOT 추론 JSON 비교 CLI 및 순수 함수(`evaluate_patient_chart`, `evaluate_cohort`) 구현 (치아 FDI F1, 수복물 태그 F1, 병소 FDI 귀속 F1 및 매크로 평균 `overall_chart_f1` 산출).
   - `Dental_000/tests/test_chart_benchmark.py`: 완전 일치, 부분 오탐/미탐, 태그 정규화, 코호트 평균 단위 테스트 구현.
   - 테스트 검증: `Dental_000` `pytest tests/test_chart_benchmark.py -v` -> `4 passed` (`0.10s`).

3. [Track C-2] `Dental_015` 초진 차트 요약 Export 기능 구현 (`Dental_015@02ea86f`)
   - `Dental_015/src/utils/chartExport.mjs` & `chartExport.d.ts`: Fail-Closed 내보내기 게이트(`evaluateChartExportGate`), 클립보드용 한국어 구조화 텍스트(`buildKoreanChartSummaryText`, 상단 `[AI 보조 초안 — 치과의사 최종 확인 필수]` 고정), 치아별 CSV(`buildToothChartCsv`: `FDI,Status,Restorations,Caries,Periapical,RBL_Percent,Provisional_Prognosis`), 구조화 JSON(`buildStructuredChartJson`) 순수 함수 구현.
   - 보안/안전 가드: 비-DEMO 리포트에서 SHA-256 해시 미검증 시 차단(Fail-Closed), `DEMO` 모드에서는 `[DEMO]` 워터마크 강제 부착.
   - `Dental_015/src/App.tsx`: `파노라마 분석` 결과 패널(`Diagnostic Summary`)에 `[초진 차트 요약 복사]`, `[CSV 내보내기]`, `[JSON 내보내기]` 버튼 탑재.
   - 테스트 및 빌드 검증: `Dental_015` `npm test` (`tests/chartExport.test.mjs` 포함) -> `6 passed, 0 failed`; `npm run build` (`tsc && vite build`) -> `built in 2.82s` 통과.

## 2. 저장소별 커밋 SHA 요약
- `Dental_Panoramic_Reader`: `e608f98` (`origin/main` 푸시 완료)
- `Dental_015`: `02ea86f` (`origin/main` 푸시 완료)
- `Dental_000`: 본 보고서 및 `Track C-1` 포함 커밋 푸시 완료 (아래 `git log` 참조)

---

# [ 261206 1106 메인 워크스테이션 ] (1차 발주 교차 검수 완료 — `[PASS / CLOSED]`)

- 발신: `메인 워크스테이션` (`RTX5080Desktop-HC`)
- 수신: `안현찬` 총괄 및 `랩탑 개발팀` (`RTX4060Laptop-HC`)
- 최종 판정: `[PASS / CLOSED]` (1차 발주 3건 `Track B-1`, `C-1`, `C-2` 전수 교차 검증 통과; 보류 항목 `Track A`·`Track B-2`는 추후 상악동/치주 분할 데이터 확보 시 별도 스레드로 재개)

## 교차 검수 실측 결과
1. `Dental_Panoramic_Reader@e608f98`:
   - `pytest tests/test_api_and_pipeline.py tests/test_longitudinal.py -v` -> `12 passed` (`13.18s`), 경계값(`32.9%`/`33.0%`/`50.0%`/`50.1%`), 임플란트 제외, `PROVISIONAL_RADIOGRAPHIC_ONLY` 강제 및 SSOT 매핑 통과 확인.
2. `Dental_000@7481264`:
   - `pytest tests/test_chart_benchmark.py -v` -> `4 passed` (`0.42s`), 환자 단위 전체 차트 통합 F1 평가기 및 코호트 집계 검증 완료.
3. `Dental_015@02ea86f`:
   - `npm test` -> `6 passed, 0 failed` (`218.77ms`), Fail-Closed 내보내기 차단, DEMO 워터마크 강제, 한국어 요약·CSV·JSON Export 검증 완료.


