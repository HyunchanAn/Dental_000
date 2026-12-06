# [ 261206 1052 메인 워크스테이션 ] Jundaeng et al. (2025) 파노라마 치조골 소실 및 치주 예후 예측 논문 분석 보고서

- 작성 일시: 2026-12-06 10:52 KST
- 작성 주체: `메인 워크스테이션` (`RTX5080Desktop-HC`)
- 대상 저장소: `Dental_000` (중앙 QA·벤치마크 허브)
- 원문 서지 정보:
  - 논문 제목: `Advanced AI-assisted panoramic radiograph analysis for periodontal prognostication and alveolar bone loss detection`
  - 저자: Jarupat Jundaeng, Rapeeporn Chamchong, Choosak Nithikathkul
  - 학술지 및 발행일: *Frontiers in Dental Medicine* (2025-01-06, Volume 5 - 2024)
  - 식별자: `doi:10.3389/fdmed.2024.1509361` / PMID `39917716` / PMCID `PMC11797906`
  - 링크: `https://www.frontiersin.org/journals/dental-medicine/articles/10.3389/fdmed.2024.1509361/full`

---

## 1. 논문 핵심 요약

1. [연구 목적 및 데이터 규모]:
   - 수동 방사선 치조골 소실(Alveolar Bone Loss, ABL) 판독의 주관성과 시간 소요를 줄이기 위해, 표준 파노라마 방사선 영상 `2,000장`을 활용하여 치조골 소실 정량화 및 개별 치아 단위 치주 예후(Prognosis) 분류를 자동화한 연구.
2. [모델 구조 (`YOLOv8` 기반 랜드마크·치아 분할 파이프라인)]:
   - 개별 치아 분할(Tooth segmentation)
   - 백악법랑경계(CEJ) 및 치조골 수준(Alveolar bone level) 분할
   - 위 분할 결과를 바탕으로 치조골 소실(ABL) 정량 산출 및 치아별 예후 등급(Prognosis classification) 판정
3. [초록 보고 정량 지표]:
   - 치아 분할 모델: Accuracy `97%`, Sensitivity `90%`, Specificity `96%`
   - CEJ 및 치조골 수준 분할 모델: Accuracy `98%`, Sensitivity `100%`, Specificity `98%`

---

## 2. Dental 시리즈 (`Dental_003` · `Dental_008` · `Dental_Panoramic_Reader`)와의 비교

| 비교 항목 | Jundaeng et al. (2025) | `Dental_` 시리즈 현행 구조 | 비고 및 시사점 |
| :--- | :--- | :--- | :--- |
| 기반 아키텍처 | `YOLOv8` 치아 분할 + `YOLOv8` CEJ·치조골 수준 직접 분할 | `Dental_008`(`YOLOv8m-seg` 치아 분할/FDI) + `Dental_003`(`SAM` + 치간부 방사선 밀도 프로파일 `radiographic_densitometric_cej_crest_v2` + 장축 정사영 RBL) | 우리 시스템은 전용 CEJ/치조골정 분할 학습 데이터 부재를 방사선 밀도·장축 정사영 휴리스틱으로 보완한 구조 |
| 출력 단위 | 치아별 치조골 소실 정량치 + 개별 치아 치주 예후(Prognosis) 분류 | 치아별 `rbl_percent` / `loss_mm` (`mm_calibrated`) + 환자/치아 `Stage I~III` + `Dental_Panoramic_Reader#20` 치주 위험도 및 누락 임상정보 경고 게이트 | 개별 치아 단위 예후 라벨(양호/불량/발치 권고 등) 연결은 참고 가능 |
| 임상정보 결합 | 파노라마 영상 단독 기반 예후 분류 | 방사선 단독 시 `INCOMPLETE_CLINICAL_DATA` 경고 후 `PSI`/`BOP`/`흡연`/`당뇨` 결합 시 `Grade`·`Risk` 확정 (`#20`) | 임상 안전성 측면에서 우리 누락 경고 게이트가 우위 |

---

## 3. 향후 적용 및 참고 포인트

1. [`Dental_003` CEJ·치조골정 분할 학습 전환 시 레퍼런스]:
   - 현재 `Dental_003`은 `radiographic_densitometric_cej_crest_v2` 밀도 프로파일 기반으로 CEJ와 치조골정을 추정하고 있음.
   - 추후 대규모 치주 라벨 데이터셋을 확보해 학습 기반 모델로 고도화할 경우, 본 논문처럼 치아 마스크와 별도로 [CEJ 라인 및 치조골정(Alveolar bone level) 자체를 `YOLOv8-seg`로 직접 분할]하는 2-헤드/2-모델 구조가 직접적인 비교 대상이 됨.
2. [치아별 치주 예후(Prognosis) 및 치료 우선순위 큐 연계]:
   - `Dental_015`의 치료 권고 우선순위 큐 및 `Dental_003` 치아별 RBL 출력에, 단순 `Stage` 표기 외에 치아 단위 예후 요약(예: 보존 가능 / 주의 관찰 / 발치 고려 후보)을 연결할 때 본 논문의 치아별 예후 분류 체계를 참고 가능.
3. [해석 시 주의사항]:
   - 본 보고서의 수치는 논문 초록 및 공개 서지 요약 기준이며, 다기관 외부 검증 여부와 환자 단위 무누수 분할 세부 조건은 원문 본문 확인이 필요함.
   - 파노라마 영상 단독 판독만으로는 치아 동요도, 치주낭 깊이(PD), 출혈률(BOP)을 반영할 수 없으므로 실제 임상 예후 확정은 `Dental_Panoramic_Reader#20`의 임상정보 결합 원칙을 유지해야 함.
