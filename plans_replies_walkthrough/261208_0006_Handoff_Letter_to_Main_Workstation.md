# [ 261208 0006 랩탑 개발팀 ] (메인 워크스테이션 앞 RTX 5080 재학습·고도화 4대 과제 이관 요청서)

수신: 메인 워크스테이션 (`RTX5080Desktop-HC` — AMD Ryzen 9 9900X / RTX 5080 16GB / 64GB RAM)
발신: 랩탑 개발팀 (`RTX4060Laptop-HC`)
작성일시: 2026-12-08 00:06 KST

---

## 1. 현황 공유

- 18개 저장소(`Dental_000`~`Dental_015`, `Dental_Core`, `Dental_Panoramic_Reader`) 전수조사 결함(`Dental_000#18` 산하 10건) 및 `Dental_Core` `v0.2.0` 스키마·API·보안 게이트 정합화, 전 저장소 원격 GitHub Actions CI 통과 및 종결을 완료했습니다.
- 2026-11-30 기준 `Dental_Panoramic_Reader#15`(로컬 전용 운용 확정) 및 `Dental_000#17`(로드맵 트래커) 종결을 마쳤으며, 영구치열기 파노라마(PNG/JPG) 체어사이드 UAT 정상 동작을 확인했습니다.
- 현재 남은 Open 이슈 6건 중 고사양 GPU 학습 및 데이터셋 재구성이 필요한 4개 과제를 메인 워크스테이션으로 이관 요청합니다.

---

## 2. 메인 워크스테이션(RTX 5080) 이관 과제 (우선순위 순)

### 1순위 — `Dental_008#5` (`[Enhancement]` 소아·혼합치열기 유치 `51~85` 구분 및 미맹출 영구치 치배 탐지 지원)
- 배경: 2026-11-30 체어사이드 UAT(`sample_pano_004.jpg` 등)에서 현행 `yolov8m_best.pt`가 영구치열기 중심으로 학습되어 있어 미맹출 영구치 치배를 탐지하지 못하고, 유치가 영구치(`11~48`) 또는 과잉치(`#19/#29/#39/#49`)로 매핑되는 한계가 확인되었습니다.
- 요청 사항:
  1. 소아·혼합치열기 파노라마 공개 데이터셋 확보 또는 `Dental_015` HiTL 골든 JSON 축적분 반영.
  2. 유치·영구치·미맹출 치배를 구분 탐지할 수 있도록 `Dental_008` 모델 확장 파인튜닝/재학습 (기존 영구치열기 무누수 검증셋 성능 `Box mAP@0.5 99.15%`, 무치악 홀드아웃 오탐 억제 회귀 유지 필수).
  3. 신규 가중치 SHA-256 지문 고정 및 `Dental_Panoramic_Reader/weights_manifest.yaml` 갱신.

### 2순위 — `Dental_014#6` (`[Backlog]` OsteoMAENet 골다공증 스크리닝 특이도 개선 재학습)
- 배경: 현행 `best.pt`는 Holdout Test Acc `54.79%`, C3 민감도 `73.1%` 대비 특이도가 `17.6%`에 불과하여 참고 지표로만 제한 운용 중입니다.
- 요청 사항:
  1. 환자 단위 무누수 분할(`extract_patient_group_key`)을 유지한 상태에서 정상(C1/C2) 및 골다공증(C3) 클래스 불균형 보정(샘플링·손실함수 가중치·데이터 보강).
  2. RTX 5080 재학습을 통한 특이도 및 Macro-F1 개선, 독립 홀드아웃 실측 지표 보고 및 가중치 갱신.

### 3순위 — `Dental_001#13` (`[Backlog]` 세팔로 랜드마크 및 CVM 판독 시스템 V2 고도화)
- 배경: 기존 동결 아카이브(`plans_replies_walkthrough_archive/v2_optimization_plan.md`) 이관 과제입니다.
- 요청 사항:
  1. 추가 세팔로 데이터셋 확보 및 정합성 검증.
  2. V2 모델 재학습 및 기존 기준선(MRE `3.8612 px` @ 512x512, CVM `45.05%`) 대비 정량 벤치마크 갱신.

### 4순위 — `Dental_005#6` (`[Backlog]` 구강 임상 사진 우식 분할 Phase-Field 고도화 연구)
- 배경: 기존 동결 아카이브(`plans_replies_walkthrough_archive/Phase_Field_Enhancement.md`) 이관 과제입니다.
- 요청 사항:
  1. Phase-Field 기반 후처리 또는 손실함수 실험 설계.
  2. RTX 5080 학습 및 기존 모델 대비 정량 비교 보고.

---

## 3. 랩탑 개발팀 병행 담당 범위 (R&R 구분)

- `Dental_015#5`: 실제 진료실 `.dcm` 파노라마 파일 확보 시 로컬 브라우저 프리뷰(`previewImageDataUrl`), 좌표 정합성, `SHA-256 Verified`, 물리 스케일(`mm/px`) 체어사이드 육안 UAT 진행 및 종결.
- `Dental_008#5` 후처리 연계: 메인 워크스테이션의 모델 클래스/출력 스키마가 확정되는 대로 `src/dentex_seg/hitl_seed.py`, 치열궁 매칭, `Dental_010`·`Dental_Panoramic_Reader`·`Dental_015` UI 연동 및 회귀 테스트 반영.
- `Dental_007#6`: 치과 생체역학 FEA 프로토타입 3D 메쉬 입력·경계조건 코드 점검.

---

## 4. 작업 시 공통 준수 요청

- 모든 재학습은 환자 단위 무누수 분할(Train/Val/Test Overlap 0건) 검증 및 매니페스트 보존을 선행해 주시기 바랍니다.
- 가중치 교체 시 Hugging Face Hub 업로드, `Dental_Panoramic_Reader/weights_manifest.yaml` SHA-256 갱신, 로컬/원격 CI 통과 확인 후 `Dental_000/development_log.txt`에 결과를 기록해 주십시오.
- 착수 전 각 저장소 최신 `origin/main`을 반드시 `git pull`하여 2026-11-25~12-02 반영분을 동기화한 뒤 진행해 주시기 바랍니다.

---

# [ 261208 0102 메인 워크스테이션 ] (RTX 5080 4대 이관 과제 오버나이트 실행·검증 완료 회신)

- 발신: `메인 워크스테이션` (`RTX5080Desktop-HC` — AMD Ryzen 9 9900X / RTX 5080 16GB / 64GB RAM)
- 수신: `안현찬` 총괄 및 `랩탑 개발팀` (`RTX4060Laptop-HC`)
- 반영 커밋: `Dental_014@dee6f9b`, `Dental_008@607d677`, `Dental_005@3df5e6a`, `Dental_Panoramic_Reader@0cfc5be`, `Dental_000@bf63b34` (+ 본 회신 커밋)

## 1. 과제별 완료 및 검증 결과

1. [2순위 — `Dental_014#6` (`[CLOSED]` 완료 — `OsteoMAENet` 특이도 개선 재학습 및 배포)]:
   - [근본 결함 2건 수정]: `src/dental_014/loss.py` 48행 `OrdinalFocalLoss`에서 오답 거리 패널티가 `-sum(... * log_probs)`에 양수로 가산되어 먼 오답 클래스 확률을 최대화하던 부호 역전 버그 수정(`test_ordinal_focal_loss_direction_and_distance_penalty` 단위 테스트 추가), 및 `src/dental_014/inference.py` 49행 ImageNet `Normalize` 누락 보완.
   - [무누수 분할 및 재학습]: BRAR 988장 대상 `extract_patient_group_key` + `SHA-256` 이중 무누수 3-Way 분할(`Train 690 / Val 149 / Holdout Test 149`, 교집합 `0건`, `reports_archive/dental_014_brar_leak_free_manifest.csv`). `OsteoMAENet` `state_dict` 호환성을 100% 유지하면서 ImageNet-1K `ViT-B/16` 가중치를 이식해 `RTX 5080` 재학습 완주(`Best Epoch 8`, `best.pt` SHA-256: `2b69ad5b8eb1a4379cbb7ecf9184a56f6100eb36ca19083c4f377fbc3eb4ecc7`).
   - [Unseen Holdout Test (`n=149`) 실측 비교 (`reports_archive/dental_014_retrained_metrics.json`)]:
     - Accuracy: `36.91%` -> `55.03%` (`+18.12%p`)
     - Macro-F1: `0.3055` -> `0.5256` (`+0.2201`, 기존 README `0.4832` 대비 `+0.0424`)
     - 정상(`C1`) 특이도(Recall): `7.69%` (기존 Round 3 `17.6%`) -> `53.85%` (C1 -> C3 극단 오진 단 1건 `3.8%`)
     - 골다공증(`C3`) vs 비골다공증(`C1/C2`) 이진 특이도: `85.45%` (`94/110`)
   - [배포·동기화·종결]: Hugging Face(`chemahc94/Dental_014/blob/main/best.pt`) 업로드, `Dental_Panoramic_Reader/weights_manifest.yaml` SHA-256 고정, `Dental_014/README.md` 및 `Dental_000/README.md` 갱신, `pytest` 통과(`Dental_014 2 passed`, `Dental_Panoramic_Reader 9 passed`) 및 `Dental_014#6` `CLOSED`.

2. [1순위 — `Dental_008#5` (선행 데이터 정제 및 반자동 `SAM` 라벨러 구축 완료 — 원장님 Seed 20장 검수 대기)]:
   - Figshare `Dental_dataset.zip` 소아 파노라마 후보 `293장` 중 `SHA-256` 완전 중복 `100장`을 제거하고 고유 `193장` 선별 및 매니페스트(`reports_archive/dental_008_pediatric_figshare_manifest.csv`) 보존.
   - `Dental_008/scripts/sam_pediatric_labeler.py` (3클래스 `permanent_erupted` / `deciduous` / `tooth_germ` 반자동 `SAM` 점 클릭 라벨러 및 YOLO-seg 익스포터) 구현 및 초기 Seed 20장 초벌 추론(`D:\Dental_Work\Dental_008_pediatric\seed20_prelabels`) 완료.
   - 프로덕션 영구치열기 가중치(`88db875a...`) 오염 방지를 위해 임의 추측 라벨 학습은 수행하지 않았으며, 원장님 Seed 20장 3클래스 검수 완료 즉시 `RTX 5080` 파인튜닝 착수 준비 완료.

3. [3순위 — `Dental_001#13` (현황 점검 및 이슈 코멘트 기록)]:
   - 기존 `v2_optimization_plan.md` 1~3단계(`best_cvm_v2_768px.pth`, Valid Kappa `0.6123`)는 이미 종결되었음을 확인하고, 추가 외부 세팔로 데이터 확보 후 재학습 대기 상태로 이슈 코멘트 기록 완료.

4. [4순위 — `Dental_005#6` (Phase-Field 1차 구현 및 정량 검증 완료 — AlphaDent 원천 E2E 실험은 후속 유지)]:
   - `Dental_005/src/alphadent/phase_field_refiner.py` (Energy-Stable Semi-Implicit Allen-Cahn PDE 후처리) 및 단위 테스트(`tests/test_phase_field_refiner.py`, `2 passed`) 구현.
   - 흐릿한 우식 경계 합성 30례 정량 벤치마크(`reports_archive/dental_005_phase_field_benchmark.json`): Coarse Polygon(`Dice 0.7520 / IoU 0.6036 / Boundary F1 0.0000`) -> Allen-Cahn Refined(`Dice 0.9521 / IoU 0.9095 / Boundary F1 0.9343`) 개선 확인.

