# Step 6 of 8: 실험 사슬(experiment chain)

- 작성일: 2026-12-08. 읽기 전용 검토다. 빌드, 실행, Python 실행, 기존 파일 수정은 하지 않았다.
- 프로젝트 루트: `/Users/tio/Documents/mscs_utrgv/mscs_utrgv_cs6371_robot/submodule_project`. 아래 경로는 이 루트 기준이다.
- 앞 단계: `review/steps/01_baseline.md` (D절 실험 목록), `03_limitations.md`, `04_options.md`, `05_process_audit.md`. 그 내용은 다시 하지 않고 인용한다.
- 숫자는 저장된 파일에서 옮겼다. 손 계산은 "손 계산"이라고 적고 식을 보였다.
- `runs/`는 git에서 무시되는 폴더다. 이 단계는 `runs/` 안을 열지 않았다.
- 용어 풀이는 맨 끝 [용어 부록](#terms)에 있다.

## 결론 먼저

**실험 사슬은 "예상 → 실행 → 결과 → 왜"까지는 대부분 이어져 있다. 끊긴 곳은 마지막 고리다. "왜"가 가리킨 원인(페로몬 분기 건너뛰기)을 시험하는 다음 실험 S5가 없다.**

핵심 6줄:

- 사슬 카드 10장 가운데 완전한 것은 5장이다 (S0, S1, G1, T7, S4). 고리가 빠진 것은 5장이다 (아이디어 선별, SW, S2, S3, S5).
- 가장 일찍 나온 신호는 2026-11-16의 S1이다. 대조군이 [페로몬(pheromone)](#term-pheromone) 때문에 [붕괴(collapse)](#term-collapse)한다는 것을 그날 알았다 (`results/real/S1/headroom_memo.md:164-186`).
- 그 뒤 실험 3개(T7, SW, S2)는 "지도 목표로 어떻게 갈까"를 다뤘다. 이득은 `QMap` 추첨 하나에서만 나왔다 (`results/real/S2/S2_effects.csv:9`, `:15`).
- SW의 PASS는 "이득"이 아니라 "해 없음" 통과다. powerlaw −11.7개, 군집 −5.8개였다 (`results/real/SW/SW_contrasts.csv:3-4`).
- 주 평가 S3의 이득은 대조군이 붕괴한 seed에 있다. 군집은 10개 seed가 +14.84개를 주고, 나머지 40개는 합해서 −6.86개다 (`results/real/S3/root_cause_clustered.md:10-13`).
- 다음 실험은 준비할 수 있다. 실행 2,550회, 약 3.4시간이다 (D절). 초안은 `review/steps/06_next_prereg_draft.json`이다.

## 0. 무엇을 알려고 하나

- 소유자의 질문: "무엇을 예상했나, 무엇을 돌렸나, 무엇을 얻었나, 왜 그런가, 다음에 무엇을 하나."
- 이 단계는 실험마다 그 다섯 칸을 채운다. 빈 칸이 있으면 "고리 빠짐"이라고 적는다.
- "왜" 칸의 근거 등급은 세 가지다.

| 등급 | 뜻 |
| --- | --- |
| 근거 있음 | 저장된 파일의 숫자나 코드 줄이 그 주장을 직접 보인다 |
| 추정 | 메모가 스스로 추론(inference)이라고 적었거나, 사후(post hoc) 분할에만 기댄다 |
| 근거 없음 | 메모가 비어 있거나 "보이지 않았다"고 적었다 |

## A. 실험별 사슬 카드

- 이 절의 용어: [사전 등록(pre-registration)](#term-prereg), [arm](#term-arm), [seed](#term-seed), [부트스트랩 구간(bootstrap interval)](#term-bootstrap), [붕괴(collapse)](#term-collapse), [페로몬(pheromone)](#term-pheromone), [불변성(invariance)](#term-invariance), [제거 실험(ablation)](#term-ablation), [여유(headroom)](#term-headroom), [비용 시험(benchmark)](#term-bench), [연기 시험(smoke run)](#term-smoke), [조정(tuning)](#term-tuning), [민감도 평가(sensitivity)](#term-sensitivity), [Holm 보정(Holm correction)](#term-holm), [장소 충실도(site fidelity)](#term-fidelity).
- 실행 시각은 `review/steps/05_process_audit.md:94-107`의 순서 표에서 옮겼다.
- 실행당 시간은 실행 로그의 `wall_s`를 실행 수로 나눈 손 계산이다.

### A.0 한눈에 보기

| 카드 | 실험 | 판정 단어 (파일 그대로) | 사슬 | 빠진 고리 |
| --- | --- | --- | --- | --- |
| 1 | S0, S0det, S0v2 불변성 | 15쌍 중 15쌍 같음 | 완전 | 없음 |
| 2 | S1 여유(headroom) | `not_evaluated` (사전 등록 규칙) | 완전 | 없음. 다음 수는 약했다 |
| 3 | G1 비용 시험 | `pass` | 완전 | 없음 |
| 4 | 아이디어 선별 (T5, T4, T6) | 전용 판정 없음 | 고리 빠짐 | 결과, 왜 |
| 5 | T7 선별 | `FAIL` | 완전 | 없음 |
| 6 | SW 선별 | `PASS`, `qmap-sw` | 고리 빠짐 | 왜 |
| 7 | S2 조정 | `PICKED`, `qmap-s2c07` | 고리 빠짐 | 왜 |
| 8 | S3 주 평가 | improves, improves, not resolved | 고리 빠짐 | 다음 |
| 9 | S4 민감도 | not resolved, not resolved, improves | 완전 | 없음. "왜" 한 칸이 열려 있다 |
| 10 | S5 제거 실험 | 실행 안 함 | 고리 빠짐 | 예상, 실행, 결과, 왜, 다음 전부 |

### 카드 1. S0, S0det, S0v2: 불변성(invariance)

| 칸 | 내용 |
| --- | --- |
| 예상 | "exact equality between the 2 runs". "15 of 15 pairs equal in collected and in every per-minute row" (`prereg/S0_invariance.json` `step_1_determinism.primary_metric`, `step_2_invariance.threshold`). 실패하면 S3를 돌리지 않는다 (Kill R2) |
| 실행 | S0det: vendor arm, random, seed 3001, 2회. S0: vendor 대 cpfa, 3분포 × seed 3001 ~ 3005, 30회, 2026-11-16 17:39. S0v2: 같은 설계를 v6 빌드에서 30회, 2026-11-17 05:10 |
| 결과 | "PASS determinism" (`results/real/mvp2/gate_log.txt:170`). S0 `pairs_equal` 15, `pairs_total` 15 (`results/real/S0/invariance.json`). S0v2도 15, 15 (`results/real/S0v2/invariance.json`) |
| 왜 | 통과라서 원인 메모가 없다. 뜻: 스위치를 끈 우리 빌드가 교수 코드와 같다. 그래서 같은 seed의 쌍 비교가 성립한다. **근거 있음** |
| 다음 | S1로 갔다. 옳다 |

- 사슬: **완전**.
- 주의 1: 판정 단어 키가 JSON에 없다. 숫자 15와 15로만 읽는다 (`review/steps/01_baseline.md:213`).
- 주의 2: 2026-12-08에 빌드를 새 경로에서 다시 만들었다. 그 뒤 확인은 1 seed 연기 시험 3회뿐이다 (`STATUS.md:151`). 다음 실험 전에 S0v2 30회를 다시 돌려야 한다.

### 카드 2. S1: 여유(headroom)와 기준선 잡음

| 칸 | 내용 |
| --- | --- |
| 예상 | "S1 is a measurement, not a comparison ... It makes no effect claim" (`prereg/S1_headroom.json` `role`). 선: `share_random` 0.20, 탐색/이동 비 1.0과 2.0. 30회 미만이면 그 분포는 읽지 않는다 (`failure_condition.incomplete`) |
| 실행 | cpfa arm만. 3분포 × seed 1001 ~ 1030, 90회, 2026-11-16 17:41 |
| 결과 | 사전 등록 규칙: powerlaw 29회라 `is_complete` false, 전체는 `not_evaluated` (`results/real/S1/headroom_prereg_rule.json`). random `share_random` 0.9999, 비 1.26, σ 5.77. 군집 0.881, 1.51, σ 45.36 (같은 파일) |
| 왜 | (1) powerlaw 1회 빠짐: 교수 코드의 기록기가 12분 값을 마지막 스텝 전에 뽑는다 (`results/real/S1/root_cause_powerlaw_incomplete.md:5-6`). **근거 있음** (코드 줄). (2) 더 큰 발견: 실행이 두 무리로 갈린다. 페로몬을 쓴 실행은 powerlaw 30회 중 5회, 군집 30회 중 15회다. 군집의 수집량은 39 ~ 154개 대 114 ~ 170개다 (`results/real/S1/headroom_memo.md:182-186`). 갈림 자체는 **근거 있음**. "페로몬이 붕괴를 일으킨다"는 **추정**이다 (같은 메모 3.5절 제목 "What stays unproven") |
| 다음 | 새 실행 없이 넘어갔다 (D-045). 붕괴 보호 규칙을 만들었다 (D-047). `q_map` 1.0과 페로몬 수 제한은 넣지 않았다 (D-049, `DECISIONS.md:58`) |

- 사슬: **완전**.
- 다음 수의 평가: 보호 규칙은 좋았다. 그러나 이 날 가장 큰 신호는 붕괴였다. 그 뒤 실험 3개는 지도 이동 전술을 다뤘다. `q_map` 1.0을 뺀 D-049가 나중의 S5 공백으로 이어진다 (`review/steps/04_options.md:292`).

### 카드 3. G1: 비용 시험(benchmark)

| 칸 | 내용 |
| --- | --- |
| 예상 | 선 3개. (1) 80 m에서 쿼드트리 B의 질의당 연산 중앙값 "value <= 4000". (2) "B value < grid_eq value, strict". (3) 방문 칸이 37 % 미만인 가장 큰 경기장에서 "B (merge on) memory bytes < A memory bytes" (`prereg/G1_bench.json` `lines`). 셋 다 통과해야 `pass`다 |
| 실행 | ARGoS 실행이 아니다. 합성 입력 400,000점. 경기장 10 ~ 320 m, 기록 주기 2, 8, 25초. `bench.csv` 126행. 결과 첫 커밋은 2026-11-16 15:01 (`review/steps/05_process_audit.md:100`) |
| 결과 | `"G1": "pass"`. 선 1: 133 대 4,000. 선 2: 133 대 582,088. 선 3: 80 m에서 157,456 대 524,288 바이트, 방문 칸 22.16 % (`results/real/bench/G1_verdict.json` `judged_values`, `lines`) |
| 왜 | 통과다. 연산 수는 결정적으로 세는 값이라 **근거 있음**. 범위는 합성 입력과 둥지에서 낸 질의뿐이다 (`prereg/G1_bench.json` `judged_scope.input`) |
| 다음 | 지도를 제어기에 넣고 1 seed 연기 시험(SMK)으로 갔다. 옳다 |

- 사슬: **완전**.
- 주의: 같은 질의에서 격자는 12,321이라는 지적이 있다 (`review/steps/03_limitations.md:242`). 첫 비용 시험 뒤 시험 방법이 정리됐다 (D-036). 판정선이 움직였는지는 확인되지 않았다 (`review/steps/05_process_audit.md:370`).

### 카드 4. 아이디어 선별: T5 후광, T4 탐색 방식, T6 블록 순회

| 칸 | 내용 |
| --- | --- |
| 예상 | T5: 가설 "clustered +, powerlaw +, random -" (`prereg/idea_halo_v2.json` `hypotheses`). 판정은 seed별 차이 평균의 95 % 부트스트랩 구간이다 (`decision_rule.only_rule`). T4, T6: 각자 사전 등록 파일이 있다 |
| 실행 | T5는 S2 안의 `RHalo` 요인으로만 돌았다. T4, T6은 돌지 않았다. "not run, dropped by D-068" (`prereg/idea_status.json`) |
| 결과 | `RHalo` 주 효과: random +0.05 [−3.5, +3.3], powerlaw +2.18 [−3.11, +7.29], 군집 +2.43 [−1.43, +6.52] (`results/real/S2/S2_effects.csv:2`, `:8`, `:14`, 보고 전용). 세 구간 모두 0을 덮는다. 후광 전용 판정 파일은 찾지 못했다 (`review/steps/01_baseline.md:242`) |
| 왜 | T4, T6을 뺀 이유는 적혀 있다. 지도 출발의 96 ~ 98 %가 도착 전에 탐색으로 바뀐다. 나선과 순회는 도착해야 시작한다 (`prereg/idea_status.json` `reason`). **근거 있음** (코드 줄과 SW 집계). T5의 효과가 왜 안 보였는지는 메모가 없다. **근거 없음** |
| 다음 | `RHalo` 0.6은 고른 설정 c07에 그대로 들어갔다. c07과 c03은 `RHalo`만 다르다. 두 점수는 521.57과 521.13이다 (`results/real/S2/S2_config_table.csv:5`, `:9`). 효과가 안 보인 요인이 0.43점 차이로 고정됐다 |

- 사슬: **고리 빠짐 (결과, 왜)**. T5는 자기 가설에 대한 판정 단어가 없다.
- 다음 수의 평가: 규칙대로 했다. 다만 후광은 "가설을 지지하지 못함"으로 닫는 한 줄이 필요하다.

### 카드 5. T7: 이동 중 감지 선별

| 칸 | 내용 |
| --- | --- |
| 예상 | "PASS = C1 and C2 and C3 all pass". C1: random에서 `qmap-t7` − `qmap-ref` ≥ 검출 가능 크기. C2: powerlaw와 군집에서 `qmap-t7` − `cpfa` ≥ −δ. C3: 붕괴 보호 (`prereg/T7_screen.json` `pass_rule`). 실패하면 `SenseOnTravel`은 0으로 둔다 (`fail_meaning.action`) |
| 실행 | arm 3개 (`cpfa`, `qmap-ref`, `qmap-t7`). random seed 1001 ~ 1010, powerlaw와 군집 1001 ~ 1030. 210회. 2026-11-17 03:40, 커밋 `367ba0d` (`results/real/T7/run_log.txt:1`). 1,019초, 실행당 4.85초 (`:220`) |
| 결과 | `"state": "FAIL"`. C1 −5.2개, 선 +7.77. C2 powerlaw −42.2개, 선 −23.97. C2 군집 +14.6개로 통과. C3 통과 (`results/real/T7/T7_contrasts.csv:2-4`). 보고 전용: `qmap-ref` − `cpfa`는 random −54.8, powerlaw −55.1, 군집 −17.6개다 (`:8-10`) |
| 왜 | 메모: 지도 출발은 한 번에 약 24초 더 길다 (89.4초 대 65.6초). 출발당 수집은 0.82 ~ 0.84개로 같다 (`results/real/T7/root_cause.md:58-59`). **근거 있음**. 감지가 왜 시간을 줄이지 못했나: 길 위의 발견이 목표의 발견을 대신한다 (**근거 있음**, 0.843 대 0.837). 발견이 길의 끝에서 난다 (**추정**, 8개 자취). 코드 결함: 길에서 찾고도 멈추지 않는다 (**근거 있음**, D-065). 군집 통과는 `cpfa`가 8개 seed에서 붕괴해서다 (**근거 있음**, C3의 c 8) |
| 다음 | 사전 등록이 이름 붙인 다음 후보(DistCap 1.5 m)를 버렸다 (D-063). 대신 "가는 길에 탐색 전환" arm을 SW로 시험했다 (D-064). 결함을 고친 T7b도 넣었다 (D-065) |

- 사슬: **완전**. 이 프로젝트에서 가장 잘 이어진 카드다.
- 다음 수의 평가: 옳다. 원인 메모의 숫자(출발 시간)에서 다음 후보를 다시 정했다. 흠: 사전 등록의 문구에서 벗어났고, 근거는 선형 추정이다 (`review/steps/05_process_audit.md:124`).
- 주의: 파일의 `written`은 2026-11-16이다. 마지막 커밋은 2026-11-17 03:34다 (`review/steps/05_process_audit.md:101`).

### 카드 6. SW: 복구 2단계 선별

| 칸 | 내용 |
| --- | --- |
| 예상 | arm마다 C1: random에서 arm − `cpfa` ≥ −δ. C2: powerlaw와 군집에서 arm − `cpfa` ≥ −δ. C3: 붕괴 보호. 통과한 arm이 여럿이면 세 분포 평균의 합이 큰 것 (`prereg/step2_screen.json` `pass_rule`, `pick_rule`). 이 선은 "해 없음" 선이다. 이득 선이 아니다 |
| 실행 | arm 6개 (`cpfa`, `qmap-ref`, `qmap-sw`, `qmap-sw1`, `qmap-arr`, `qmap-t7b`). T7과 같은 seed. 420회. 2026-11-17 05:12, 커밋 `c2ff72c`. 1,992초, 실행당 4.74초 (`results/real/SW/run_log.txt:499`) |
| 결과 | `"state": "PASS"`, `"winner": "qmap-sw"`. `qmap-sw` − `cpfa`: random +7.2 [0.8, 13.4], powerlaw −11.7 [−33.0, +8.8], 군집 −5.8 [−30.8, +18.5] (`results/real/SW/SW_contrasts.csv:2-4`). 나머지 3개는 random에서 −30.6, −54.9, −49.1개로 실패했다 (`:5`, `:8`, `:11`) |
| 왜 | 원인 메모가 비어 있다. `SW_memo.md`의 머리줄이 아직 "TEMPLATE"이고 5.3절이 "to fill"이다 (`results/real/SW/SW_memo.md:3`, `:71-75`). **근거 없음** (메모 기준). 다른 파일의 단서: 이 arm에서 지도 출발의 96 ~ 98 %가 도착 전에 탐색으로 바뀐다 (`prereg/idea_status.json`). 곧 이긴 arm은 지도 목표에 거의 가지 않는 arm이다. 이 읽기는 **추정**이다 |
| 다음 | `SwitchWithin` 1000을 바탕으로 고정하고 S2로 갔다 (D-067). 규칙대로다 |

- 사슬: **고리 빠짐 (왜)**.
- 다음 수의 평가: 절반만 옳다. 규칙은 지켰다. 그러나 통과의 뜻을 적지 않았다. powerlaw와 군집은 여전히 음수였다. 지도는 이때 "목적지"에서 "방향"으로 바뀌었다 (`results/real/S3/root_cause_clustered.md:76`). 그 변화가 무엇을 남기는지 묻는 실험이 여기서 필요했다.

### 카드 7. S2: 조정(tuning)

| 칸 | 내용 |
| --- | --- |
| 예상 | 효과 가설이 없다. 자격 규칙과 고르기 규칙만 있다. E1: 세 분포 모두 설정 − `cpfa` ≥ −δ. E2: 붕괴 보호. 고르기: 자격 있는 설정 중 세 분포 평균의 합이 가장 큰 것 (`prereg/S2_tuning.json` `eligibility`, `pick_rule`). 조정 seed의 숫자는 주장이 아니다 (D-071) |
| 실행 | 설정 8개 (`RHalo` {0, 0.6} × `QMap` {0, 0.5} × `TRes` {60, 120}) + `cpfa`. 630회. 조정 seed. 2026-11-17 08:34, 커밋 `4036f0b` (`results/real/S2/run_log.txt:1`). 2,956초, 실행당 4.69초 (`:641`) |
| 결과 | `"state": "PICKED"`, `"pick": "qmap-s2c07"`. 점수 합: c07 521.57, c03 521.13, `cpfa` 504.7 (`results/real/S2/S2_config_table.csv`). `QMap` 주 효과: random 0.0 [0.0, 0.0], powerlaw +7.01 [2.99, 11.68], 군집 +16.45 [9.77, 23.46] (`results/real/S2/S2_effects.csv:3`, `:9`, `:15`). `RHalo`와 `TRes`는 모든 구간이 0을 덮는다. powerlaw에서는 설정 8개가 모두 `cpfa`보다 낮다 (−0.6 ~ −6.7 %, `S2_config_table.csv:3-10`) |
| 왜 | 조정 메모가 틀 그대로다 (`results/real/S2/S2_memo.md:3`, "TEMPLATE"). **근거 없음** (메모 기준). 효과 표가 말하는 것: 구간이 0을 벗어난 요인은 `QMap` 하나다. 코드에서 `QMap` 추첨은 페로몬 분기 앞에서 지도를 고르게 한다 (`src/source/CPFA/CPFA_controller.cpp:581-585`, `:850`). random에서 효과가 정확히 0인 것도 맞는다. random에는 페로몬이 거의 없다 (카드 2). 이 읽기는 **근거 있음**이나 보고 전용이고 조정 seed다 |
| 다음 | c07을 고정하고 10분 뒤 S3, S4의 기준을 커밋했다 (`4415d22`, 09:34). 원인 실험은 "시간이 되면"으로 두었다 |

- 사슬: **고리 빠짐 (왜)**.
- 기준: 실행 전에 판정선이 있으면 "예상" 고리는 있는 것으로 봤다. 효과의 방향 가설은 S1, S2, S3 모두에 없다. 다음 기준 파일은 가설을 적어야 한다.
- 다음 수의 평가: 규칙대로다. 그러나 여기가 갈림길이었다. `QMap`만 효과를 보인 시점에 지도 없는 건너뛰기 arm 하나를 S3에 더했다면 RQ3가 같은 300회 옆에서 닫혔다 (`review/steps/05_process_audit.md:208`).

### 카드 8. S3: 주 평가(primary evaluation)

| 칸 | 내용 |
| --- | --- |
| 예상 | "improves": "ci_low > 0". "worse": "ci_high < 0". "not resolved": "otherwise" (`prereg/S3_eval.json` `verdict`). 통계량은 100 × (평균 qmap − 평균 cpfa) / 평균 cpfa. 95 % 쌍 백분위 부트스트랩, 10,000회. 방향이나 크기의 가설은 없다. 검출 가능 크기 식만 있다 (`noise_line`) |
| 실행 | `cpfa` 대 고정 `qmap` (c07). 3분포 × seed 2001 ~ 2050. 300회. 2026-11-17 09:34, 커밋 `4415d22`, 둥지 XML 0.25 (`results/real/S3/run_log.txt:1`). 1,415초, 실행당 4.72초 (`:308`) |
| 결과 | random improves +2.64 % [0.19, 6.33]. powerlaw improves +12.58 % [2.92, 24.36]. 군집 not resolved +6.43 % [−3.18, 17.98] (`results/real/S3/improvement.csv`). 참고 검정의 Holm p: 0.201, 0.048, 0.206 (같은 파일 `holm_p`) |
| 왜 | 군집: +7.98개는 `cpfa`만 붕괴한 10개 seed의 +14.84개에서 온다. 나머지 40개는 −6.86개다 (`results/real/S3/root_cause_clustered.md:10`, `:22-27`). **근거 있음**, 다만 사후 분할이다. 조용한 29개 seed는 +0.93개, 표준편차 13.8이다 (`:85-97`). **근거 있음**. powerlaw: `cpfa`만 붕괴한 12개 seed가 +21.02개 중 +25.12개를 준다 (`results/real/S4/sensitivity_note.md:26`). **근거 있음**. random: +5.46개 중 +2.82개가 seed 2014 하나다 (`results/real/S3/root_cause.md:299`). **근거 있음**. "`QMap` 0.5가 붕괴를 줄인다"와 "페로몬 몰림이 붕괴의 원인이다"는 **추정**이다 (`results/real/S3/root_cause_clustered.md:164-165`, 주장 9, 10) |
| 다음 | 원인 메모 3개와 보고서를 썼다. S5는 보고서 뒤로 미뤘다 (D-081). 그 뒤 실험이 없다 |

- 사슬: **고리 빠짐 (다음)**.
- 다음 수의 평가: 메모는 좋다. 주장마다 증거와 추론을 갈랐다. 그러나 "왜"가 가리킨 원인을 시험하지 않았다. 추정 2개가 그대로 보고서의 설명이 됐다.

### 카드 9. S4: 민감도 평가(sensitivity)

| 칸 | 내용 |
| --- | --- |
| 예상 | S3와 같은 규칙. 둥지 XML 0.137 (실효 약 0.25 m). "S4 never replaces, overrides or averages into an S3 verdict" (`prereg/S4_eval.json` `relation_to_S3.rule`) |
| 실행 | S3와 같은 arm, 같은 seed. 300회. 2026-11-17 09:58. 7,310초, 실행당 24.4초 (`results/real/S3/run_log.txt:618`) |
| 결과 | random not resolved +0.48 % [−4.65, 5.75]. powerlaw not resolved −1.14 % [−8.55, 7.00]. 군집 improves +11.41 % [3.73, 20.05] (`results/real/S4/improvement.csv`) |
| 왜 | random과 powerlaw: 작은 둥지에서는 `cpfa`의 붕괴가 사라진다. powerlaw는 두 arm 모두 붕괴 실행이 0회다. 페로몬 실행의 손해가 113.9개에서 5.5개로 준다 (`results/real/S3/root_cause.md:32`, `results/real/S4/root_cause_powerlaw.md:15-16`). **근거 있음**. "실행 전체가 이미 둥지에 묶여 있어서"는 **추정**이다 (`:19`). 군집: 붕괴가 8 대 2로 갈려 +7.46개, 붕괴 없는 seed도 +5.1개다. 그 +5.1의 이유는 "not shown"이다 (`results/real/S3/root_cause.md:248-249`). **근거 없음** |
| 다음 | S3를 앞세우고 S4를 옆에 보였다 (D-084). 좋아 보이는 세트를 앞세우지 않았다. 옳다 |

- 사슬: **완전**. "왜" 한 칸(군집의 붕괴 없는 seed)이 열려 있다.
- 읽는 법: S3와 S4를 함께 보면 "이득 = 대조군 붕괴"라는 읽기가 한 번 더 지지된다. 붕괴가 없는 곳에서는 이득이 없다. 붕괴가 남은 곳(S4 군집)에서는 이득이 남는다. 이것도 사후 읽기다.

### 카드 10. S5: 제거 실험(ablation)

| 칸 | 내용 |
| --- | --- |
| 예상 | 없다. `prereg/S5_ablation.json`이 없다 (`TASKS.md:198`). 질문만 있다. "Does the effect come from target choice or from the departure-rule change?" (`RQ.md:10`, RQ3) |
| 실행 | 0회 |
| 결과 | 없음 |
| 왜 | 미룬 결정만 있다. 2026-11-27까지 기준 파일이 없으면 "skipped"로 적는다 (D-081, `DECISIONS.md:90`). 기한이 지났다. "skipped" 기록도 없다 (`review/steps/05_process_audit.md:204`). 멈춘 이유는 기록에 없다 |
| 다음 | 없음. M5-05가 `[ ]`로 열려 있다 (`TASKS.md:263`) |

- 사슬: **고리 빠짐 (전부)**. D절이 이 카드를 채우는 계획이다.

## B. 전체 순서 그림

- 이 절의 용어: [arm](#term-arm), [붕괴(collapse)](#term-collapse), [제거 실험(ablation)](#term-ablation).

```
Figure 1. 실험 순서와 화살표마다의 결정 (11월 시각은 −0600)

 11-16 12:15 ~ 17:41                         11-16 23:02                11-17 03:40
 ┌───────────────┐   ┌──────────────────┐   ┌──────────────────┐      ┌────────────────────┐
 │ S0  15/15 같음 │   │ S1  두 무리 발견   │   │ SMK 1 seed        │      │ T7  FAIL            │
 │ G1  pass      │──►│ 붕괴: pl 5, cl 15 │──►│ 지도 arm이 진다    │─────►│ C1 −5.2 (선 +7.77)  │
 │ 133 대 582,088 │   │ (30회 중)         │   │ 이동 2배          │      │ ref−cpfa −54.8     │
 └───────────────┘   └──────────────────┘   └──────────────────┘      └────────────────────┘
   결정: 쌍 비교 성립     결정 D-047, D-049:      결정 D-055:                 결정 D-063, D-064:
   지도를 제어기에        붕괴 보호 규칙 추가.      가는 길에 감지(T7)를         DistCap을 버린다.
   넣는다               q_map 1.0은 뺀다        선별한다                    가는 길에 탐색 전환을 시험한다
                                                                               │
                                                                               ▼
 11-17 09:34 ~ 09:58          11-17 08:34                          11-17 05:12
 ┌──────────────────────┐    ┌──────────────────────────┐        ┌──────────────────────────┐
 │ S3  주 평가            │    │ S2  PICKED c07            │        │ SW  PASS  qmap-sw         │
 │ rnd +2.64 improves   │    │ QMap 효과: rnd 0.0        │        │ rnd +7.2  pl −11.7       │
 │ pl  +12.58 improves  │◄───│  pl +7.01  cl +16.45     │◄───────│ cl −5.8  ("해 없음" 통과)  │
 │ cl  +6.43 not resolved│    │ RHalo, TRes: 0을 덮음     │        │ 지도 도착 2 ~ 4 %만        │
 ├──────────────────────┤    └──────────────────────────┘        └──────────────────────────┘
 │ S4  민감도 (작은 둥지)  │      결정 D-071: c07 고정.              결정 D-067, D-068:
 │ rnd, pl not resolved │      c03과 0.43점 차이                   SwitchWithin 1000 고정.
 │ cl +11.41 improves   │                                          나선, 순회를 뺀다 (도착이 없어 무효)
 └──────────────────────┘
   결정 D-073, D-081, D-085:
   판정을 그대로 적는다. 원인 메모를 쓴다.
   "이득은 페로몬 건너뛰기에서 온다"를 소유자에게 올린다.
   S5는 보고서 뒤로 미룬다
            │
            ▼
 ┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐
   S5  제거 실험 (RQ3)             기한 11-27이 지났다. 실행 0회. 기록 없음.
 │ 지도인가, 건너뛰기인가       │    ◄── 여기가 끊긴 고리다. D절이 채운다
 └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
```

- 캡션: Figure 1은 실험 9개와 화살표마다의 결정을 한 줄로 잇는다. 왜: 신호(S1의 붕괴)와 끊긴 곳(S5)의 거리가 한눈에 보인다.
- 출처: 카드 1 ~ 10의 파일. 약어: rnd는 random, pl은 powerlaw, cl은 군집(clustered) 분포다. 숫자의 단위는 S3, S4가 %, 나머지는 개다.
- 읽는 법: 위 줄은 "지도로 가는 길"을 고치는 실험이다. 아래 줄에서 이득이 `QMap` 추첨으로 옮겨 간다. 그 옮겨 감을 시험한 실험은 없다.

## C. 전체 이야기

- 이 절의 용어: [임무(mission)](#term-mission), [붕괴(collapse)](#term-collapse), [페로몬(pheromone)](#term-pheromone), [사후(post hoc) 분석](#term-posthoc), [검정력(power)](#term-power).

### C.1 처음에 무엇을 예상했나

- 임무 문장: "find ground no robot has searched, so the swarm collects more in 12 minutes" (D-003, `DECISIONS.md:12`).
- 예상한 사슬: 방문 기록 → 쿼드트리 지도 → 가까운 빈 칸 → 그 칸에서 탐색 → 수집량 증가 (`review/steps/03_limitations.md:25-27`).
- 위험도 알고 있었다. 같은 날 조사가 "이득이 작을 수 있다"고 적었다 (`review/steps/04_options.md:290`).

### C.2 실제로 배운 것 5개

| # | 발견 | 핵심 숫자 | 근거 세기 | 출처 |
| --- | --- | --- | --- | --- |
| 1 | 자료 구조는 싸다 | 80 m에서 질의당 133 연산. 선은 4,000 | 강함. 결정적으로 센 값이다. 범위는 합성 입력뿐 | `results/real/bench/G1_verdict.json` |
| 2 | 지도를 목적지로 쓰면 점수가 준다 | `qmap-ref` − `cpfa`: random −54.8, powerlaw −55.1개. 출발당 약 24초 더 든다 | 강함 (방향). 구간이 0을 벗어난다. 조정 seed, 보고 전용 | `results/real/T7/T7_contrasts.csv:8-9`, `results/real/T7/root_cause.md:58-59` |
| 3 | 전환을 켜면 지도는 방향일 뿐이다. 붕괴 없는 seed에서는 차이가 없다 | 도착 0.71 %. 조용한 29개 seed +0.93개, 표준편차 13.8 | 중간. 사후로 고른 부분 집합이다 | `results/real/S3/root_cause_clustered.md:61`, `:85-97` |
| 4 | 잰 이득은 `QMap` 추첨과 대조군 붕괴 seed에 있다 | S2 `QMap` 효과 +7.01, +16.45개. S3 군집 +14.84개가 10개 seed. S4에서 붕괴가 사라지자 이득도 사라짐 | 중간. 세 세트가 같은 쪽을 가리킨다. 전부 사후이거나 보고 전용이다. 가르는 실험은 없다 | `results/real/S2/S2_effects.csv:9`, `:15`, `results/real/S3/root_cause_clustered.md:10`, `results/real/S4/sensitivity_note.md:10` |
| 5 | 사전 등록된 주 판정: random, powerlaw는 improves, 군집은 not resolved. 둥지 크기에 따라 단어가 바뀐다 | +2.64 %, +12.58 %, +6.43 % | 판정으로는 강함. 일반화로는 약함. random은 하단 0.19 %, Holm p 0.201, 이득의 절반이 seed 하나 | `results/real/S3/improvement.csv`, `results/real/S4/improvement.csv`, `results/real/S3/root_cause.md:299` |

- 한 줄 요약: 예상은 "안 간 땅을 찾아서 더 모은다"였다. 배운 것은 "페로몬을 덜 따라가서, 대조군이 무너지는 날에 덜 무너진다"에 가깝다. 뒤 문장은 아직 추정이다.
- 덧붙임: random은 다르다. `QMap` 효과가 0인데도 S2의 설정 8개가 모두 `cpfa`보다 높다 (+0.9 ~ +3.4 %, `results/real/S2/S2_config_table.csv:3-10`). SW에서도 +7.2개다. random의 작은 이득은 지도 방향에서 나왔을 수 있다 (`review/steps/04_options.md:18`). D절의 실험이 이것도 가른다.

### C.3 아직 모르는 것

| # | 질문 | 왜 모르나 |
| --- | --- | --- |
| 1 | 이득이 지도에서 오나, 페로몬 건너뛰기에서 오나 (RQ3) | 두 가지가 한 arm에 묶여 있다. S5를 돌리지 않았다 |
| 2 | 대조군의 붕괴가 매개변수 세트 탓인가 | 세트는 5 × 5 m, 자원 64개, 로봇 2대용이다 (`DESIGN.md:123`). 다른 세트로 돈 실행이 없다 |
| 3 | 군집의 참 효과가 0보다 큰가 | 50쌍으로는 7.98개를 가릴 수 없었다. 검출 가능 크기가 19.97개였다 |
| 4 | "페로몬 몰림 → 붕괴"의 기전 | 원인 메모가 추론이라고 적었다 (`results/real/S1/headroom_memo.md:200`) |
| 5 | S4 군집의 붕괴 없는 seed가 왜 +5.1개인가 | "not shown", pending (`results/real/S3/root_cause.md:249`) |
| 6 | random의 +2.69개(49개 seed)가 지도 방향의 몫인가 | `QMap` 0과 지도 없는 arm을 새 seed에서 견준 적이 없다 |
| 7 | 2026-11-17 뒤 약 20일의 공백 이유 | 기록이 없다 |

## D. 다음 실험 계획

- 이 절의 용어: [사전 등록(pre-registration)](#term-prereg), [제거 실험(ablation)](#term-ablation), [검정력(power)](#term-power), [쌍 차이 표준편차(paired standard deviation)](#term-paired-sd), [부트스트랩 구간(bootstrap interval)](#term-bootstrap), [본페로니 보정(Bonferroni correction)](#term-bonferroni), [seed](#term-seed), [arm](#term-arm).
- 아래는 제안이다. 이 단계에서 아무것도 돌리지 않았다.
- 실행은 소유자가 명령해야 한다. 메인 세션이 로컬에서 돌린다. 코어 하나, `timeout`, 순차다 (저장소 루트 `CLAUDE.md` Execution).

### D.0 세 실험 한눈에 보기

| 순서 | ID | 닫는 질문 | 실행 수 | 예상 시간 | 코드 변경 | 12-11 전에 되나 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | S5 원인 가르기 + 군집 재현 | C.3의 1, 3, 6 | 2,550 (+ 관문 51) | 약 3.4시간 | `src` 약 10줄 (`MapTarget`). 도구: 새 seed 블록 | 된다. 소유자의 "go"와 코드 변경이 먼저다 |
| 2 | B1 기준선 민감도 | C.3의 2 | 2,460 | 약 3.2시간 | `src` 없음. 도구 변경 필요: 새 세트, seed 블록, 교수 코드 비율 속성의 허용 (확인 못함) | 어렵다. S5 뒤 도구 작업과 하루가 더 든다 |
| 3 | S6 군집 검정력 (S5에 넣음) | C.3의 3 | S5 안에 포함. 따로 하면 520 | 따로 하면 약 41분 | `src` 없음. 따로 하면 도구에 새 세트와 seed 블록 | 된다 |

- 시간의 근거: 실행당 4.74초 (`results/real/SW/run_log.txt:499`, 1,992초 / 420회). T7 4.85초, S2 4.69초, S3 4.72초도 같은 크기다.
- 주의: 작은 둥지(S4)는 실행당 24.4초다 (`results/real/S3/run_log.txt:618`). 아래 계획은 모두 둥지 XML 0.25다.
- 주의: 2026-12-08에 빌드를 다시 만들었다 (`STATUS.md:151`). 4.74초는 옛 빌드의 값이다. 첫 관문 실행에서 다시 잰다.

### D.1 seed 블록

| 블록 | 쓴 곳 | 근거 |
| --- | --- | --- |
| 0, 1 | 쓰지 않는다 | `tools/make_runs.py:53` |
| 1001 ~ 1030 | S1, SMK, T7, SW, S2 (조정) | D-046, D-057 (`DECISIONS.md:55`, `:66`) |
| 2001 ~ 2050 | S3, S4 (평가) | `prereg/S3_eval.json` `seeds` |
| 3001 ~ 3005 | S0, S0det, S0v2 | `prereg/S0_invariance.json` `seed_rules` |
| **4001 ~ 4260** | S5 (새 블록, 제안) | 위 어느 블록과도 겹치지 않는다 |
| **5001 ~ 5030** | B1 조정 (새 블록, 제안) | 같음 |
| **6001 ~ 6100** | B1 평가 (새 블록, 제안) | 같음 |

- 왜 새 블록인가: 2001 ~ 2050은 이미 결과를 봤다. 같은 seed를 다시 쓰면 S3와 독립인 증거가 아니다 (`review/steps/03_limitations.md:262-263`).
- 걸림돌: 설계와 도구는 S5를 2001 ~ 2050에 묶는다 (`DESIGN.md:543`, `tools/make_runs.py:51-52`, `prereg/S0_invariance.json` `seed_rules`). 새 블록은 `tools/schema.py`의 `SET_CELLS`와 `tools/make_runs.py`의 `EVAL_SETS` 수정, 그리고 D-행이 필요하다.

### D.2 실험 1: S5 원인 가르기 (권장하는 첫 실험)

**가설.**

- H1 (건너뛰기): 지도 없이 페로몬 분기만 건너뛰어도 powerlaw와 군집에서 `cpfa`보다 더 모은다.
- H2 (지도): 같은 건너뛰기 아래에서, 지도 방향은 무작위 목표보다 더 모으게 한다.
- H3 (재현): 고정 `qmap` − `cpfa`의 S3 판정이 새 seed에서 다시 나온다.

**arm 5개.**

| arm | 속성 | 페로몬 건너뛰기 | 목표 | 코드 |
| --- | --- | --- | --- | --- |
| `cpfa` | `InformedSearch` 0 | 없음 | 무작위 | 없음 |
| `qmap` | 고정 c07: `SwitchWithin` 1000, `RHalo` 0.6, `QMap` 0.5, `TRes` 60 | 0.5 | 지도 | 없음 |
| `qmap-q0` | c07에서 `QMap` 0 | 없음 | 지도 | 없음 |
| `qmap-q1` | c07에서 `QMap` 1.0 | 1.0 | 지도 | 없음 |
| `qmap-nomap` | c07에 `MapTarget` 0 | 0.5 | 무작위 (교수 코드의 벽 점) | 약 10줄, 새 속성 |

- `QMap` 1.0은 코드 변경이 없다. 추첨은 `Uniform(0, 1) < q_map`이다 (`src/source/CPFA/CPFA_loop_functions.cpp:711`). 읽기 함수에 `QMap`의 범위 검사가 없다 (`src/source/InformedSearch/informed_params.h:52`).
- `QMap`이 1.0이어도 장소 충실도(site fidelity) 분기는 남는다 (`src/source/CPFA/CPFA_controller.cpp:584`).
- `MapTarget`은 아직 없는 속성이다. 설계 검토가 약 10줄로 제안했다 (`results/reviews/project_end_architect.md:156`).
- `qmap-nomap`이 하는 일: 추첨이 맞으면 페로몬을 건너뛴다. 그다음 무작위 분기에서 지도 대신 교수 코드의 무작위 점으로 간다. 지도는 군집 출발의 93 %를 대신하고 있었다 (`results/real/S3/root_cause_clustered.md:73`). 이 arm에서는 그 93 %가 다시 무작위가 된다.
- 예측 (추론): random에는 페로몬이 거의 없다. 그래서 `qmap-nomap`은 random에서 `cpfa`와 거의 같을 것이다. random의 `qmap` − `qmap-nomap`이 지도 방향의 몫을 가장 깨끗하게 잰다.

**분포, seed, N.**

| 분포 | seed | 쌍 수 | 왜 이 수인가 (손 계산) |
| --- | --- | --- | --- |
| random | 4001 ~ 4150 | 150 | (2.8 × 22.39 / 5.46)² = 11.48² = 131.8. 132쌍 이상 |
| powerlaw | 4001 ~ 4100 | 100 | (2.8 × 58.51 / 21.02)² = 7.79² = 60.7. 61쌍 이상 |
| 군집 | 4001 ~ 4260 | 260 | (2.8 × 45.08 / 7.98)² = 15.82² = 250.2. 251쌍 이상 |

- 식: 쌍 수 = (2.8 × 쌍 차이 표준편차 / 효과)². 2.8은 검정력 80 %, 유의 수준 0.05 양측의 값이다 (`prereg/S3_eval.json` `noise_line.multiplier_basis`).
- 쌍 차이 표준편차와 효과의 출처: `results/real/S3/root_cause_numbers.json` `collapse["S3|random"].width`, `["S3|powerlaw"].width`, `["S3|clustered"].width`의 `paired_sd_all`과 `diff_mean`. 군집 45.1은 `results/real/S3/root_cause_clustered.md:135`에도 있다.
- 실행 수: arm당 150 + 100 + 260 = 510. 5 arm × 510 = 2,550회.
- 시간: 2,550 × 4.74초 = 12,087초, 약 3.4시간. 코어 하나, 순차.
- 한계 1: 이 쌍 수는 H3 (`qmap` − `cpfa`)에 맞춘 것이다. H1, H2의 쌍 차이 표준편차는 아직 모른다.
- 한계 2: 7.98개는 50쌍의 잡음 낀 추정이다. 참 효과가 절반이면 약 1,000쌍이 든다 (손 계산: 250 × 4). 260쌍은 하한이다.
- 한계 3: 차이의 분포는 꼬리가 두껍다 (`results/real/S3/root_cause_clustered.md:139`). 정규 근사 식은 어림이다.
- 한계 4: 주 가족(C1, C2)은 수준 0.9917로 읽는다. 그 수준의 승수는 약 2.64 + 0.84 = 3.48이다. 쌍 수는 (3.48 / 2.8)² = 1.55배가 든다 (손 계산).
- 한계 4의 값: 군집 약 387쌍 (계획 260), random 약 204쌍 (계획 150), powerlaw 약 94쌍 (계획 100). 건너뛰기 효과가 7.98개 근처라면 군집의 C1은 경우 E가 나올 가능성이 크다.
- 넉넉한 안: random 210, powerlaw 100, 군집 390. arm당 700, 3,500회, 16,590초, 약 4.6시간이다. 커밋 전에 둘 중 하나를 고른다.

**실행 전에 적는 선.**

| 대비 | 가족 | 통계량 | 구간 | 단어 |
| --- | --- | --- | --- | --- |
| C1 = `qmap-nomap` − `cpfa` | 주 (RQ3) | 쌍 차이 평균 (개) | 쌍 백분위 부트스트랩, 수준 1 − 0.05/6 = 0.9917, 100,000회 | "gain": 하단 > 0. "loss": 상단 < 0. "none": 구간이 ± 선 안. 그 밖은 "not resolved" |
| C2 = `qmap` − `qmap-nomap` | 주 (RQ3) | 같음 | 같음 | 같음 |
| R1 = `qmap` − `cpfa` | 재현 (RQ1) | 개선율 %, 평균의 비 | S3와 같은 규칙: 95 %, 10,000회 | improves, worse, not resolved (S3 단어 그대로) |
| `qmap-q1` − `qmap`, `qmap-q0` − `cpfa`, 붕괴 수, 분기 비율 | 보고 전용 | 쌍 차이 평균 | 95 % | 단어 없음 |

- 주 가족은 대비 2개 × 분포 3개 = 구간 6개다. 본페로니 보정으로 구간 수준을 0.9917로 올린다. 이유: Step 5가 다중 비교 보정이 없다고 지적했다 (`review/steps/05_process_audit.md:183`).
- ± 선: 2.8 × √2 × σ / √N. σ는 이 세트 자신의 `cpfa` 표준편차다 (D-045 형식). 값은 실행 뒤에 정해지고, 식은 지금 고정한다.
- 선의 미리보기 (S3의 σ로 한 손 계산, 선이 아니다): random 2.8 × 1.414 × 21.70 / √150 = 7.0개. powerlaw 2.8 × 1.414 × 55.11 / √100 = 21.8개. 군집 2.8 × 1.414 × 35.65 / √260 = 8.8개.
- 약점: powerlaw의 ± 21.8개는 넓다. "none"이 나와도 "21.8개 안에서 같다"는 뜻일 뿐이다.

**결과마다의 뜻 (실행 전에 적는다).**

| 경우 | C1 (powerlaw, 군집) | C2 | 뜻 | 그다음 |
| --- | --- | --- | --- | --- |
| A | gain | none | 이득은 건너뛰기다. 방법은 "모집 조절기"다 | `QMap` 수준 조정, B1. 임무 문장은 소유자에게 간다 |
| B | none 또는 not resolved | gain | 지도 방향이 이득을 준다. 조용한 seed의 동률과 어긋난다 | 지도를 지킨다. 재탐색 비율을 잰다 (`results/reviews/project_end_architect.md` 후보 3) |
| C | gain | gain | 둘 다 기여한다. 몫을 개수로 적는다 | 둘 다 지킨다 |
| D | gain | loss | 지도 방향이 무작위보다 나쁘다 | 점수에는 지도를 끈다. 지도는 자료 구조 결과로만 남긴다 |
| E | not resolved | not resolved | 가르지 못했다 | 관측된 쌍 차이 표준편차로 쌍 수를 다시 적는다. 같은 seed를 늘리지 않는다. 새 기준 파일이 필요하다 |

- random은 따로 읽는다. random의 C2가 gain이면 "지도 방향의 작은 이득"이 처음으로 확인된다. none이면 S3 random의 +2.64 %는 설명 없이 남는다.
- R1의 뜻: 군집이 improves면 S3의 not resolved는 쌍 수 부족이었다. 다시 not resolved면 참 효과가 7.98개보다 작다.
- 실패해도 된다. 다섯 경우 모두 RQ3에 한 줄 답을 준다.

**실행 전 관문 (순서대로).**

1. 기준 파일, 판정 코드, D-행을 한 커밋에 넣는다. 그 커밋 뒤에만 실행을 계획한다 (`review/steps/05_process_audit.md:361`).
2. 새 빌드에서 S0v2 30회. 15쌍 중 15쌍이 같아야 한다. 약 141초 (`results/real/SW/run_log.txt:56`).
3. 재현 관문: 새 빌드가 저장된 S3의 `collected`를 분포마다 seed 3개에서 다시 낸다. `cpfa`와 `qmap`, 18회. 다르면 멈춘다. 이 18회는 관문일 뿐 증거가 아니다. 도구는 평가 seed를 다른 세트에 허용하지 않는다 (`tools/make_runs.py:106-108`). 관문용 허용이 따로 필요하다.
4. 연기 시험: `qmap-nomap`을 분포마다 seed 1개씩. `share_map`이 0이고 `share_random`이 0보다 커야 한다 (`results/reviews/project_end_architect.md:189`).
5. 그다음 2,550회를 한 번에 돌린다. 도중에 결과를 보고 쌍 수를 바꾸지 않는다.

**12-11 전에 되나.**

- 실행은 3.4시간이다. 걸리는 것은 실행이 아니다.
- 걸리는 것 4개: 소유자의 "go", `MapTarget` 코드 약 10줄, 도구의 seed 블록 수정, 판정 스크립트.
- 코드 변경을 원하지 않으면 arm 4개(`qmap-nomap` 제외)로 줄일 수 있다. 2,040회, 약 2.7시간이다 (손 계산: 4 × 510 × 4.74초 = 9,670초). 그러면 C1, C2는 "not evaluated"가 된다. H1은 `qmap-q1` − `qmap-q0`으로만 간접으로 읽는다. 이 축소도 실행 전에 기준 파일에 적어야 한다.

### D.3 실험 2: B1 기준선 민감도

**무엇을 알려고 하나.** 대조군의 붕괴가 5 × 5 m용 매개변수 세트의 부작용인가 (`review/steps/03_limitations.md:239`).

**가설.**

- H4: 페로몬 매개변수를 이 경기장에 맞추면 `cpfa`가 powerlaw와 군집에서 더 모은다.
- H5: 그렇게 맞춘 `cpfa`에 견주면 `qmap`의 이득이 사라진다.

**설계 (같은 예산, `DESIGN.md:146` F4-c).**

| 단계 | arm | 분포, seed | 실행 수 | 시간 |
| --- | --- | --- | --- | --- |
| 조정 | `cpfa`와 고정 `qmap`, 각각 페로몬 설정 9개 | random 5001 ~ 5010, powerlaw와 군집 5001 ~ 5030 | 9 × 2 × 70 = 1,260 | 5,972초, 약 100분 |
| 평가 | `cpfa` 원본, `cpfa` 조정, `qmap` 원본, `qmap` 조정 | 3분포 × 6001 ~ 6100 | 4 × 300 = 1,200 | 5,688초, 약 95분 |

- 페로몬 설정 9개: `RateOfLayingPheromone` 3수준 × `RateOfPheromoneDecay` 3수준. 원본 값은 14.70과 0.0245다 (`prereg/T7_screen.json` `arms.xml10_rates_all_arms`).
- 수준 초안: 각각 원본의 0.5배, 1배, 2배. 방향(어느 쪽이 페로몬을 줄이나)은 설계자가 코드에서 확인한 뒤 고정한다 (`src/source/CPFA/CPFA_controller.cpp:540`, `:560`). 이 단계는 확인하지 않았다.
- 두 arm에 같은 후보 9개, 같은 seed를 준다. 고르기 규칙은 S2와 같다 (세 분포 평균의 합).
- 머리 숫자는 "원본 CPFA 대비"로 둔다. 이 비교는 옆에 둔다 (`DESIGN.md:152`).

**실행 전에 적는 선.**

| 대비 | 단어 |
| --- | --- |
| `cpfa` 조정 − `cpfa` 원본 (H4) | 95 % 구간 하단 > 0이면 "기준선이 맞지 않았다" |
| `qmap` 조정 − `cpfa` 조정 (H5) | 하단 > 0이면 "이득이 남는다". 구간이 ± 선 안이면 "이득이 사라진다" |
| 붕괴 수 (`cpfa` 원본 대 조정) | 보고 전용. D-047 (b)의 선으로 센다 |

**결과마다의 뜻.**

| H4 | H5 | 뜻 |
| --- | --- | --- |
| 기준선이 맞지 않았다 | 이득이 사라진다 | S3의 이득은 잘못 맞춘 기준선을 고친 것이다. 보고서에 그렇게 적는다 |
| 기준선이 맞지 않았다 | 이득이 남는다 | 방법이 조정된 기준선 위에서도 더한다. 가장 강한 결과다 |
| not resolved | 어느 쪽이든 | 작은 격자로는 붕괴를 고치지 못했다. 붕괴는 세트 탓만이 아닐 수 있다 |

- 더 싼 대안: 군집 분포에만 16 × 16 m용 세트를 쓴 100회 (`DESIGN.md:135`, F3-b). 파일은 `vendor/Collision_Free_CPFA/experiments/Clustered_CPFA_r64_tag512_16by16.xml`에 있다. 약 8분이다. 다만 그 세트는 로봇 64대용이라 해석이 약하다.
- 12-11 전에 되나: 어렵다. 도구가 교수 코드의 비율 속성을 arm 매개변수로 받는지 확인하지 못했다 (`tools/make_runs.py:145-157`). 권장: S5를 먼저 하고, B1은 S5가 경우 A로 끝날 때 연다.

### D.4 실험 3: 군집 검정력

- 질문: 군집의 참 효과가 0보다 큰가.
- 저장된 값: 쌍 차이 표준편차 45.1, 관측 효과 7.98개 (`results/real/S3/root_cause_clustered.md:135`, `:140`).
- 손 계산: (2.8 × 45.08 / 7.98)² = 250.2. 80 % 검정력에 251쌍 이상이 든다. S3는 50쌍이었다.
- 대용값과의 차이: 사전 등록은 √2 × σ = 1.414 × 35.65 = 50.4를 썼다. 관측값 45.1은 그보다 조금 작다. 쌍을 지어도 잡음이 거의 줄지 않았다는 뜻이다.
- 계획: S5의 R1이 이 실험이다. 군집 260쌍이다. 따로 돌리면 `cpfa`와 `qmap` 2 arm × 260 = 520회, 2,465초, 약 41분이다.
- 선: S3와 같다. 95 % 구간 하단 > 0이면 improves다.
- 결과의 뜻: improves면 군집에도 이득이 있다. not resolved면 효과는 7.98개보다 작고, 이 과제의 50회 평가로는 보이지 않는 크기다.
- 주의: 251은 관측 효과가 참값일 때의 수다. 넉넉한 수가 아니다.

### D.5 권장 순서

```
Figure 2. 다음 걸음

 소유자 "go"
    │
    ▼
 관문: S0v2 30회 + 재현 18회 + 연기 3회  (약 5분)
    │
    ▼
 S5: 5 arm × (150 + 100 + 260) = 2,550회  (약 3.4시간)
    │
    ├─ 경우 A (건너뛰기) ──► B1 기준선 민감도 (약 3.2시간) ──► 임무 문장은 소유자
    ├─ 경우 B, C (지도) ───► 재탐색 비율 측정 (스키마 변경, 모의 단계부터)
    ├─ 경우 D (지도가 해) ─► 지도는 자료 구조 결과로만 보고
    └─ 경우 E (못 가름) ──► 쌍 수를 다시 적고 새 기준 파일
```

- 캡션: Figure 2는 S5의 결과마다 다음 걸음을 잇는다. 왜: 어느 결과가 나와도 멈추지 않게 하려는 것이다.
- 못 돌리는 경우: "skipped" D-행과 이유를 지금 적고 M5를 닫는다 (`review/steps/05_process_audit.md:359`).

## E. 사전 등록 초안

- 파일: `review/steps/06_next_prereg_draft.json`. 초안이다. `prereg/`에 넣지 않았다.
- 형식은 `prereg/S3_eval.json`과 `prereg/step2_screen.json`의 키를 따랐다.
- 파일 안에 `"status": "DRAFT"`를 적었다. 커밋 전에 설계자와 분석가가 고쳐야 할 곳은 `open_before_commit`에 모았다.
- 새 `bootstrap_seed`는 20261209다. 이미 쓴 값은 20261112, 20261116 ~ 20261121이다 (`prereg/S3_eval.json` `decision_rule.bootstrap_seed_note`).
- `prior_knowledge.seen`에 이미 본 파일을 모두 적었다. S3, S4, S2 효과 표, 원인 메모가 들어 있다.

## 확인 못함 (모음)

| 항목 | 이유 |
| --- | --- |
| `qmap-nomap`이 random에서 `cpfa`와 같다는 예측 | 추론이다. `MapTarget` 코드가 아직 없다. `InformedSearch` 1의 다른 경로(방문 올리기)가 난수를 건드리는지 보지 않았다 |
| `QMap` 1.0이 실제로 도는가 | 코드 줄만 읽었다. 그 값으로 돈 저장 실행이 없다 |
| 페로몬 매개변수의 방향 (큰 값이 페로몬을 줄이나) | `CPFA_controller.cpp:540`, `:560`의 줄만 봤다. 식을 따라가지 않았다 |
| 새 빌드의 실행당 시간 | 4.74초는 2026-11-17 빌드의 값이다. 2026-12-08 빌드에서 다시 재지 않았다 |
| H1, H2의 쌍 차이 표준편차 | 그 arm이 돈 적이 없다. 쌍 수는 H3에 맞췄다 |
| 쌍 수 식의 정규 근사 | 차이의 꼬리가 두껍다. 모의 계산은 하지 않았다 (Python 실행 금지) |
| `paired_sd_all` 값 | `root_cause_numbers.json`의 값을 옮겼다. 다시 계산하지 않았다 |
| 후광(T5) 전용 판정 파일 | Step 1이 찾지 못했다. 이 단계도 `results/real/S2/`의 효과 표만 읽었다 |
| SW 실패 arm 3개의 원인 | `SW_memo.md`가 틀 그대로다. `SW_verdict.json`의 `report_only`를 끝까지 읽지 않았다 |
| 12-11 발표 창의 실제 일정 | 저장소에는 "2026-11-30 to 12-11"만 있다 (저장소 루트 `CLAUDE.md`) |
| 공백 약 20일의 이유 | 기록이 없다 |
| Step 1, 3, 4, 5에서 옮긴 줄 번호 | 대부분 낱말 검색으로 확인했다. `05_process_audit.md:94-107`, `:100`, `:101`, `:124`는 표 범위로만 맞췄다 |

## 용어 부록

<a id="terms"></a>

- <a id="term-ablation"></a>**제거 실험(ablation)**: 방법의 부품 하나를 빼고 돌려서 그 부품의 몫을 재는 실험.
- <a id="term-arm"></a>**arm**: 실험에서 견주는 한쪽 조건. 예: `cpfa`, `qmap`.
- <a id="term-bench"></a>**비용 시험(benchmark)**: 지도 질의 한 번의 연산 수와 메모리를 재는 시험. ARGoS 실행이 아니다.
- <a id="term-bonferroni"></a>**본페로니 보정(Bonferroni correction)**: 구간을 여러 개 볼 때 유의 수준을 구간 수로 나누는 보정.
- <a id="term-bootstrap"></a>**부트스트랩 구간(bootstrap interval)**: 표본을 여러 번 다시 뽑아 통계량의 흔들림을 재서 만든 구간.
- <a id="term-collapse"></a>**붕괴(collapse)**: 한 실행의 수집량이 기준선(X)보다 크게 낮은 상태. X는 페로몬을 안 쓴 `cpfa` 실행 평균의 0.6배다 (D-047).
- <a id="term-cpfa"></a>**중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA)**: 로봇이 둥지에서 나가 자원을 찾아 돌아오는 기준 알고리즘.
- <a id="term-headroom"></a>**여유(headroom)**: 새 방법이 끼어들 자리가 기준선에 얼마나 있는지 재는 측정.
- <a id="term-holm"></a>**Holm 보정(Holm correction)**: 검정을 여러 번 할 때 p 값을 작은 것부터 차례로 엄하게 보는 보정.
- <a id="term-invariance"></a>**불변성(invariance)**: 새 기능의 스위치를 끄면 우리 빌드가 교수 코드와 같은 결과를 내는 성질.
- <a id="term-mission"></a>**임무(mission)**: 프로젝트가 있는 이유를 적은 한 문장. 소유자만 고친다.
- <a id="term-paired-sd"></a>**쌍 차이 표준편차(paired standard deviation)**: 같은 seed의 두 arm 차이들의 표준편차.
- <a id="term-pheromone"></a>**페로몬(pheromone)**: 자원을 찾은 로봇이 남기는 길 표시. 다른 로봇이 그 길을 따라간다.
- <a id="term-posthoc"></a>**사후(post hoc) 분석**: 결과를 본 뒤에 정한 방법으로 한 분석. 판정의 근거가 되지 못한다.
- <a id="term-power"></a>**검정력(power)**: 참 효과가 있을 때 실험이 그것을 가려낼 확률.
- <a id="term-prereg"></a>**사전 등록(pre-registration)**: 실행 전에 가설, 판정선, 분석 방법을 파일로 고정하는 일.
- <a id="term-quadtree"></a>**영역 쿼드트리(region quadtree)**: 평면을 네 칸씩 거듭 나눠 저장하는 나무 구조.
- <a id="term-rq"></a>**연구 질문(research question, RQ)**: 실험이 답하려는 질문. 이 프로젝트는 RQ1 ~ RQ3이 있다.
- <a id="term-seed"></a>**seed**: 난수의 시작 값. 같은 seed는 같은 자원 배치를 만든다.
- <a id="term-sensitivity"></a>**민감도 평가(sensitivity)**: 설정 하나를 바꿔 결과가 얼마나 달라지는지 보는 평가. 여기서는 둥지 반지름이다.
- <a id="term-fidelity"></a>**장소 충실도(site fidelity)**: 로봇이 자원을 찾은 자리로 다시 가는 CPFA의 분기.
- <a id="term-smoke"></a>**연기 시험(smoke run)**: 돌아가는지만 보는 1 seed 실행. 주장의 근거로 쓰지 않는다.
- <a id="term-tuning"></a>**조정(tuning)**: 평가와 다른 seed에서 새 방법의 매개변수 값을 고르는 일.
