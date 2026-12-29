# [ 261229 1921 랩탑 개발팀 ] Göz et al. (2026) Odontology 논문 검증 및 Dental 시리즈 반영 보고서

## 1. 열람 및 접속 결과

- [PubMed 43145203](https://pubmed.ncbi.nlm.nih.gov/43145203/): 정상 열람 완료 (서지 정보, 초록, 윤리승인 및 이해상충 선언 전체 확인)
- [Springer / DOI](https://doi.org/10.1007/s10266-026-01638-3): `HTTP 503 Service Unavailable (Backend is unhealthy)` 오류로 열람 불가 (세부 표, 외부 데이터셋 출처, Data/Code Availability 미확인)

## 2. 서지 정보 및 사실 대조

- 제목: Detection of dental treatments on panoramic radiographs using deep learning and vision-language models
- 저자/소속: Furkan Göz, Meryem Paşaoğlu, Göktuğ Yersel (Kocaeli University, Türkiye)
- 학술지/공개일: Odontology, 2026년 12월 6일 (Online ahead of print)
- 윤리/저작권: Kocaeli University 윤리위원회 승인(2025/11-1), 비-오픈액세스 라이선스 표기

| 요약글 주장 | PubMed 초록 대조 결과 |
| --- | --- |
| `GPT-6 Luna`, `GPT-6 Sol`, `Gemini 3.8 Flash`, `Gemini 3.1 Pro` | 정확히 일치 |
| `Faster R-CNN`, `YOLOv8`, `YOLO11`, `YOLO26`, `RT-DETR-L` | 정확히 일치 |
| 내부 테스트 F1 `0.909~0.940` | 정확히 일치 |
| 외부 영상 180장 F1 `0.663~0.683` | 일치 (5개 중 4개 탐지기 기준) |
| VLM 존재 여부 F1 `0.920` (외부 유지) | 정확히 일치 |
| 치아 단위 위치 F1: VLM `0.764` vs 탐지기 `0.933~0.956` | 정확히 일치 |
| 196장 중 4항목 개수 완전 일치: VLM `48` vs 탐지기 `87~123` | 정확히 일치 |

## 3. 아키텍처 및 후속 반영 판정

- 신규 모듈(`Dental_016` 이상) 신설 불필요: 4대 클래스(보철물, 근관치료, 수복물, 임플란트) 및 FDI 매핑은 이미 `Dental_013` + `Dental_Panoramic_Reader`가 담당.
- 주요 반영 사항:
  1. `Dental_013` (`77ecf2d`, `0bb3691`, 이슈 `#5`): 외부 도메인 일반화 및 Recall 개선 기획서, Phase 1 확장 평가 지표 유틸리티(`src/eval_metrics.py`) 구현, Phase 2 메인 워크스테이션 협조 요청 발송.
  2. `Dental_015` (`e6cff35`, `40b1006`, 이슈 `#8`): 규칙 기반 EMR 차트 비교(Diff) 유틸리티(`src/utils/chartDiff.mjs`), 단위 테스트 7건, Phase 3 접힘 UI 패널(`EmrChartDiffPanel.tsx`) 연동.
