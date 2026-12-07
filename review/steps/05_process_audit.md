# Step 5 of 8: 연구 과정 감사(process audit)

- 작성일: 2026-12-08. 읽기 전용 검토다. 빌드, 실행, Python 실행, 기존 파일 수정은 하지 않았다.
- 프로젝트 루트: `/Users/tio/Documents/mscs_utrgv/mscs_utrgv_cs6371_robot/submodule_project`. 아래 경로는 이 루트 기준이다.
- 앞 단계: `review/steps/01_baseline.md`, `02_prior_work.md`, `03_limitations.md`, `04_options.md`. 그 단계의 일은 다시 하지 않고 인용한다.
- 쓴 도구: `git log`, `git show`, `git diff`, `grep`, `shasum`, 파일 읽기. 숫자는 저장된 파일에서 옮겼다.
- 시각 표기: 11월 커밋은 모두 −0600이다. 실행 폴더 이름의 시각도 같은 시간대다. 파일 수정 시각(+0900)은 쓰지 않았다.
- 2026-11-17 이전 커밋의 경로는 `p2_assigned_informed_search/` 아래다 (D-087로 옮김). 아래에서는 현재 경로로 적는다.
- `runs/`는 git이 무시하는 폴더다. 그 안의 파일을 근거로 든 곳은 그렇게 적었다.
- 용어 풀이는 맨 끝 [용어 부록](#terms)에 있다.

## 결론 먼저

**연구 절차는 잘 지켰다. 그러나 가장 중요한 질문인 "이득이 어디서 오나"를 가르는 실험을 돌리지 않고 끝냈다. 절차 점수는 높고, 인과 규명 점수는 낮다.**

핵심 5줄:

- [사전 등록(pre-registration)](#term-prereg) 파일이 있는 9개 세트 모두에서 기준 파일의 커밋이 실행 계획보다 앞선다. 1 seed 연기 시험(smoke run) SMK만 기준 파일이 없다. 주 평가 실행 600개의 `prereg_sha`가 기준 파일의 sha256과 같다 (이 단계에서 직접 확인).
- [연구 질문(research question, RQ)](#term-rq) 3개의 문장은 2026-11-12 이후 한 글자도 바뀌지 않았다. 결과 뒤에 바뀐 것은 상태 칸과 근거 칸뿐이다.
- 약한 곳 1: [제거 실험(ablation)](#term-ablation) S5가 없다. RQ3은 처음부터 있던 질문인데 답이 없다. 기한 2026-11-27이 기록 없이 지났다.
- 약한 곳 2: 표본 크기 50은 과제가 준 값이다. 검정력으로 정한 값이 아니다. 군집 분포는 실행 전부터 가리기 어렵다는 미리보기가 있었다.
- 약한 곳 3: 실험은 약 25시간 안에 끝났다. 그 뒤 약 20일 동안 실험이 없다. 문서와 게이트에 쓴 노력에 견주어 핵심 실험 하나가 빠졌다.

```
Figure 1. 시간선: 기준 고정과 실행의 순서 (11월 시각은 −0600, 12-08만 +0900)

 11-12 ───────────── 11-16 ─────────────────────────── 11-17 ──────────────────────────── 11-27 ─── 12-08
 설계, RQ 3개,        12:15 S0, S1, G1 기준 커밋          03:34 T7 기준 → 03:40 T7 계획        S5 기한     보고서,
 D-001 ~ D-021       17:39 S0, S1 계획                   05:10 SW 기준 → 05:12 SW 계획        (기록 없이   슬라이드
                                                        08:34:10 S2 기준 → 08:34:26 S2 계획   지남)
                                                        09:34:31 S3, S4 기준 → 09:34:45 S3 계획
                                                        12:00 판정 커밋 (D-073)
                                                        13:26 마지막 실험 관련 커밋
 └─ 설계 1일 ─┘       └────────── 실험 전체: 약 25시간 ──────────┘  └── 약 20일 공백 ──┘
```

- 캡션: Figure 1은 기준 커밋과 실행 계획 시각을 한 줄에 놓는다. 왜: 순서는 지켰고, 실험 기간이 매우 짧았다는 두 사실이 함께 보인다.
- 출처: `git log --follow -- prereg/*.json`, `runs/<set>/` 폴더 이름 (git 무시 폴더), `results/real/S3/run_log.txt:1`.

## 0. 무엇을 알려고 하나

| 칸 | 내용 |
| --- | --- |
| 질문 | 이 프로젝트는 연구를 제대로 했나. 결과가 아니라 과정을 본다 |
| 왜 중요한가 | 소유자 규칙은 "성공과 실패는 상관없다. 절차가 엄밀해야 한다"이다 (상위 저장소 `CLAUDE.md` Execution, 2026-11-11) |
| 쓴 자료 | 이 프로젝트의 git 커밋 40개 (`0f5a459` 이후), `prereg/` 23개 파일, `DECISIONS.md` 90행, `tools/analyze.py`, `runs/S3`와 `runs/S4`의 매니페스트 600개, 검토 파일 4개 |
| 한 일 | (1) 기준 커밋과 실행 시각 대조 (2) 기준 파일 수정 내용 대조 (3) 분석 코드 읽기 (4) 결정 행 6개를 git 날짜와 대조 (5) 실패 사건마다 원인 메모 유무 확인 |
| 판정 단어 | 잘함, 보통, 부족. 세 단어만 쓴다 |
| 독립성 | `results/reviews/*.md`는 프로젝트의 자체 감사다. 단서로만 썼다. 다시 확인한 것과 옮긴 것을 항목마다 구분했다 |

## 1. 연구 질문

- 이 절의 용어: [연구 질문(research question, RQ)](#term-rq), [사후(post hoc) 분석](#term-posthoc), [사전 등록(pre-registration)](#term-prereg).

**판정: 잘함.**

| 점검 | 결과 | 근거 |
| --- | --- | --- |
| 분명한가 | 3개 모두 한 문장, 예/아니오 또는 둘 중 하나로 답한다 | `RQ.md:8-10` |
| 시험할 수 있나 | RQ1은 S3, RQ2는 비용 시험, RQ3은 S5에 대응한다 | `DESIGN.md:534-548` (6.1절), `PLAN.md:16-21` |
| 과제와 이어지나 | RQ1은 과제 2, 3 (3개 분포 평가, 원본 대비). RQ2는 과제 1 (위치 정리 비용) | `review/steps/01_baseline.md:42`, `:43`, `:45`, `:47` |
| 결과 뒤에 질문을 바꿨나 | 아니다. 질문 칸은 첫 커밋 `abfcda7` (2026-11-12)과 현재가 같다 | `git diff abfcda7:02_informed_search_assigned/RQ.md HEAD:RQ.md` (4줄 변경, 상태와 근거 칸) |
| 상태를 부풀렸나 | 아니다. RQ1, RQ2는 "partly answered", RQ3은 "open"이다. RQ1 상태 칸에 사후 분할이라고 적었다 | `RQ.md:8-10`, 커밋 `a1bf703`, `212d42b` |

- 좋은 점: RQ3 (목표 선택인가, 출발 규칙 변경인가)이 실행 전인 2026-11-12에 이미 있었다. 뒤에 드러난 혼동을 미리 물었다.
- 약한 점 1: RQ1은 방향과 크기가 없다 ("change"). 판정 규칙은 `prereg/S3_eval.json`이 채운다.
- 약한 점 2: 목표 G2, G3은 활동 목표다. "300회 실행", "판정 파일과 원인 메모"는 결과와 무관하게 MET이 된다 (`PLAN.md:18-21`).
- 고칠 것: RQ1에 기대 방향과 최소 의미 크기를 한 줄로 적는다.

## 2. 문헌

- 이 절의 용어: [중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA)](#term-cpfa).

**판정: 보통.** 서지는 정확하다. 읽은 순서와 쓴 정도가 약하다. 상세는 Step 2와 Step 4가 했다.

| 점검 | 결과 | 근거 |
| --- | --- | --- |
| 서지의 정확성 | Lu 계열 12편 중 11편 확인. 틀린 arXiv 번호, 저자, 연도는 없다 | `review/steps/02_prior_work.md:12-13` |
| 보고서 서술 | 고칠 곳 8개. 가장 큰 것은 "받은 논문은 추정"이라는 문장이다 | `review/steps/02_prior_work.md:272-283` |
| 범위 | 넓은 선택지 8개를 조사했다. 이 과제 조건에서 잰 결과를 가진 것은 없다 | `review/steps/04_options.md:20` |
| 읽은 순서 1 | 넓은 조사는 알고리즘 선택보다 앞선 커밋이다 (같은 날, 22분 차이) | 조사 `0f5a459` 11-12 19:20, D-010 `abfcda7` 11-12 19:42 |
| 읽은 순서 2 | Lu 논문 12편 조사는 커밋 기준으로 선택 4일 뒤다. 커밋 날짜는 상한이다. 실제로 읽은 날은 더 이를 수 있다 | `DECISIONS.md:19`, 커밋 `86f1141` (2026-11-16 12:05) |
| 핵심 논문 | 교수가 준 격자 논문 파일은 저장소에 추적되지 않는다 (`git status`의 `??`). 보고서는 그 방법을 추정으로 적었다 | `docs/` 목록, `review/steps/02_prior_work.md:276` |
| 조사가 설계에 닿았나 | 조사는 2026-11-12에 "매개변수가 가장 큰 손잡이"라고 적었다. 설계는 공정성 이유로 그 길을 닫았다 | `review/steps/04_options.md:19`, `DECISIONS.md:18` (D-009) |

- 고칠 것: 비교 대상 논문의 원문을 설계 결정 전에 읽고, 읽은 날짜를 조사 파일에 적는다.

## 3. 사전 등록

- 이 절의 용어: [사전 등록(pre-registration)](#term-prereg), [해시(sha256)](#term-sha), [매니페스트(manifest)](#term-manifest), [seed](#term-seed), [연기 시험(smoke run)](#term-smoke), [게이트(gate) 검토](#term-gate).

**판정: 잘함.** 순서는 모든 세트에서 지켰다. 흠은 3개이고 모두 조정 단계에 있다.

### 3.1 순서 표

| 세트 | 기준 파일 | 기준의 마지막 커밋 | 실행 계획 시각 (폴더 이름) | 간격 | 순서 |
| --- | --- | --- | --- | --- | --- |
| S0, S0det | `prereg/S0_invariance.json` | `b919da6` 11-16 12:15:42 | 11-16 17:39:26 | 약 5.4시간 | 지킴 |
| S1 | `prereg/S1_headroom.json` | `b919da6` 11-16 12:15:42 | 11-16 17:41:59 | 약 5.4시간 | 지킴 |
| 비용 시험 (G1) | `prereg/G1_bench.json` | `b919da6` 11-16 12:15:42 | 결과 첫 커밋 `be02e22` 11-16 15:01:42 | 커밋 순서만 확인 | 지킴 |
| T7 | `prereg/T7_screen.json` | `367ba0d` 11-17 03:34:12 (둘째 커밋) | 11-17 03:40:37 | 6분 25초 | 지킴 |
| S0v2 (v6) | `prereg/S0_invariance.json` (재사용) | `b919da6` | 11-17 05:10:24 | 해당 없음 | 지킴 |
| SW | `prereg/step2_screen.json` | `c2ff72c` 11-17 05:10:01 | 11-17 05:12:45 | 2분 44초 | 지킴 |
| S2 | `prereg/S2_tuning.json`, `S2_grid.json` | `4036f0b` 11-17 08:34:10 (둘째 커밋) | 11-17 08:34:26 | 16초 | 지킴 |
| S3 | `prereg/S3_eval.json` | `4415d22` 11-17 09:34:31 | 11-17 09:34:45 | 14초 | 지킴 |
| S4 | `prereg/S4_eval.json` | `4415d22` 11-17 09:34:31 | 11-17 09:58:21 | 약 24분 | 지킴 |
| SMK | 없음 | 해당 없음 | 11-16 23:02:16 | 해당 없음 | 기준 없음 ("1 seed, no claim", D-058) |

<span style="color:gray">출처: `git log --follow --format='%h %ad' -- prereg/<file>`, `ls runs/<set>` (git 무시 폴더). 폴더 이름의 시각은 계획 시각이다. 한 세트의 폴더는 모두 같은 시각을 가진다.</span>

이 단계에서 직접 확인한 것:

1. `shasum -a 256 prereg/S3_eval.json`은 `c8004c09…389c32`다. 커밋 `f5af006`의 같은 파일도 같은 값이다. 판정 뒤 수정이 없다.
2. `runs/S3/*/manifest.json` 300개의 `prereg_sha`가 모두 그 값이다. `runs/S4` 300개는 모두 `01861afb…0bc2`이고 `prereg/S4_eval.json`의 sha256과 같다.
3. 매니페스트 600개의 `git_commit`은 모두 `4415d22`이고 `git_dirty`는 0이다.
4. S4는 S3 실행이 끝난 직후 같은 스크립트로 시작했다 (`results/real/S3/run_log.txt:1`, `:308`). S3 판정을 보고 S4를 설계한 것이 아니다.
5. S3 기준 파일은 본 자료를 스스로 적는다. "seen" 목록은 조정 seed의 파일 2개뿐이다 (`prereg/S3_eval.json` `prior_knowledge`).

### 3.2 흠 3개

| # | 무엇 | 언제 | 판정에 준 영향 | 근거 |
| --- | --- | --- | --- | --- |
| 1 | T7 기준의 `smk_reproduction` 점검이 "판정 없음" 조건에서 "보고 전용"으로 바뀌었다. 작업 폴더의 시험 실행 뒤, T7 실행 전이다. D-행은 M4 검토가 지적한 뒤에야 생겼다 | 11-17 03:34 수정, D-074와 D-082는 12:31 이후 | 없다고 적혀 있다 (3쌍 모두 같음) | `git diff 1baad3b 367ba0d -- prereg/T7_screen.json`, `DECISIONS.md:83`, `:91`, `results/reviews/M4_gate.md:18` |
| 2 | D-063이 T7 자료를 본 뒤, 기준 파일이 이름 붙인 다음 단계 (DistCap 1.5 m)를 버렸다 | 11-17 05:10 | 기준선이나 판정선은 바뀌지 않았다. 다음 후보만 바뀌었다. 조정 seed다 | `DECISIONS.md:72`, `:88` (D-079가 표현을 고침) |
| 3 | 판정 코드 `tools/analyze.py`와 `results/real/S3/eval_precheck.py`가 첫 S3 실행 시작 뒤에 git에 들어왔다 | `f5af006` 11-17 12:00:52 | 바뀐 것은 완전성 규칙과 통과 걸러내기다. 기준 파일의 `needs_code`가 미리 이름 붙인 것이다 | `git diff 4415d22 f5af006 -- tools/analyze.py`, `CHANGELOG.md:23` |

- 흠 3에 대해 직접 확인한 것: 그 diff에는 50 ~ 139줄을 건드리는 구간이 없다. 그래서 `decide` (71줄), `improvement` (89줄), `bootstrap_interval` (94줄)은 그대로다. `compare`에서 바뀐 것은 쌍 고르기와 `incomplete` 단어뿐이다.
- 흠 3의 시각: 두 파일의 수정 시각은 09:35:45와 09:36:39라고 적혀 있다 (`results/reviews/M4_gate.md:172`, 옮김). S3 실행은 약 09:58에 끝났다 (`results/real/S3/run_log.txt:308`, `wall_s=1415`). 결과가 다 나오기 전의 수정이다.
- 실행 로그 머리줄도 같은 순서를 적는다. T7: "committed at 367ba0d, 2026-11-17 03:40" (`results/real/T7/run_log.txt:1`). S2: "prereg/S2_tuning.json at 4036f0b, src dirty files: 0, 2026-11-17 08:34" (`results/real/S2/run_log.txt:1`).
- 비용 시험 기준 파일은 커밋이 하나뿐이다 (`b919da6`, D-059가 sha256을 적음, `DECISIONS.md:68`). 다만 D-036이 첫 비용 시험 실행 뒤에 시험 방법을 정리했다 (`STATUS.md:46-47`, `DECISIONS.md:45`). 판정선을 옮겼는지는 확인하지 못했다.
- T7, SW, S2의 판정 스크립트 (`t7_verdict.py`, `sw_verdict.py`, `s2_verdict.py`)도 결과와 같은 커밋에 들어왔다 (`results/reviews/M4_gate.md:175`, 옮김).
- 좋은 점: D-070은 연기 시험이 규칙 문장을 통과하지 못하자 규칙을 다시 읽지 않고 요인을 뺐다. "자료를 본 뒤 규칙을 구부린다"를 거절 칸에 적었다 (`DECISIONS.md:79`).
- 좋은 점: D-044는 점검 규칙 D-043이 S1 실행 뒤에 바뀐 것을 인정하고, 원래 규칙으로 다시 읽은 값을 우선했다 (`DECISIONS.md:53`).
- 고칠 것: 기준 파일과 판정 코드를 같은 커밋에 넣고, 그 커밋 뒤에만 실행을 계획한다.

## 4. 설계

- 이 절의 용어: [arm](#term-arm), [대조군(control arm)](#term-control), [쌍 설계(paired design)](#term-paired), [seed](#term-seed), [고정(freeze)](#term-freeze), [검정력(statistical power)](#term-power), [다중 비교(multiple comparisons)](#term-multiplicity), [Holm 보정(Holm correction)](#term-holm), [민감도 세트(sensitivity set)](#term-sensitivity), [불변성(invariance)](#term-invariance).

**판정: 보통.** 공정성과 seed 분리는 좋다. 표본 크기와 기준선 매개변수가 약하다.

| 점검 | 결과 | 판정 | 근거 |
| --- | --- | --- | --- |
| 기준선 공정성 (같은 경기장, 값, seed) | 두 arm이 같은 빌드, 같은 CPFA 속성 8개 (CPFA 값 7개와 `PrintFinalScore`), 같은 초기 배치를 쓴다. 점검 6개가 모두 빈 목록이다 | 잘함 | `results/real/S3/precheck.json` `states` (6개 키 모두 `[]`), `n_kept_runs` 300 |
| 대조군이 교수 코드와 같은가 | 스위치를 끄면 교수 빌드와 같다. 15쌍 중 15쌍 | 잘함 | `review/steps/01_baseline.md:213`, `:217` |
| 쌍 seed | 분포마다 seed 2001 ~ 2050, 두 arm이 같은 seed와 같은 `layout_sha` | 잘함 | `prereg/S3_eval.json` `primary_contrast`, `precheck.json` `layout_mismatch` `[]` |
| 조정 seed와 평가 seed 분리 | 조정 1001 ~ 1030, 평가 2001 ~ 2050, 불변성 3001 ~ 3005. 코드가 섞임을 거절한다 | 잘함 | `tools/make_runs.py:98-118`, `DECISIONS.md:31` (D-022) |
| 고정(freeze) | 조정에서 고른 `qmap-s2c07`을 파일로 고정한 뒤 S3 기준을 썼다 | 잘함 | 커밋 `f21ac6a` 09:24:32, `4415d22` 09:34:31 |
| 표본 크기와 검정력 | 50은 과제의 값이다. 검정력으로 정하지 않았다. 군집의 검출 가능 차이는 19.97개, 관측은 7.98개다 | 부족 | `results/real/S3/improvement.csv` clustered 행, `DESIGN.md:563-566` |
| 그 위험을 미리 알았나 | 알았다. S1 미리보기에서 30 seed의 군집 검출 가능 차이가 32.8개였다. "seed만으로는 군집을 고치지 못한다"고 적었다 | 부족 | `results/reviews/S2_design_update.md:78-84` |
| 다중 비교 | 판정 6개 (2세트 × 3분포)에 보정이 없다. 기준 파일이 그렇게 정했다. Holm 값은 참고로만 냈다 | 보통 | `prereg/S3_eval.json` `multiplicity`, `review/steps/03_limitations.md:180` |
| 민감도 세트 S4 | 둥지 반지름의 두 읽기를 실행 전에 주 세트와 민감도 세트로 나눴다. 결과 뒤에 주 세트를 바꾸지 않았다 | 잘함 | `DECISIONS.md:15` (D-006, 11-12), `:93` (D-084) |
| S4의 독립성 | 같은 seed, 같은 고정 설정이다. 독립 재현이 아니다 | 보통 | `review/steps/03_limitations.md:187` |
| 대조군 매개변수 세트 | 5 × 5 m, 자원 64개, 로봇 2대용 세트다. 민감도 세트가 없다 | 부족 | `review/steps/03_limitations.md:182`, `review/steps/04_options.md:291` |
| 선별 3회가 같은 조정 seed를 씀 | T7, SW, S2 모두 1001 ~ 1030이다. 주장은 평가 seed에서만 낸다 | 보통 | `review/steps/03_limitations.md:186` |

- 읽는 법: 비교의 틀은 공정하다. 그러나 틀 안에서 군집 분포의 답을 얻을 만큼 실행 수를 잡지 않았다.
- 실행 한 번은 약 4.74초다 (`prereg/S3_eval.json` `n_runs_arithmetic`). seed를 늘리는 비용은 작았다.
- 고칠 것: 조정 seed의 쌍 차이 표준편차로 필요한 쌍 수를 먼저 계산하고, 과제의 50회는 보고용 부분집합으로 둔다.

## 5. 통계

- 이 절의 용어: [부트스트랩 구간(bootstrap interval)](#term-bootstrap), [쌍 설계(paired design)](#term-paired), [Wilcoxon 부호 순위 검정(Wilcoxon signed-rank test)](#term-wilcoxon), [Holm 보정(Holm correction)](#term-holm), [다중 비교(multiple comparisons)](#term-multiplicity), [변이(mutant)](#term-mutant), [붕괴(collapse)](#term-collapse).

**판정: 보통.** 쌍 설계에 맞는 방법이다. 경계에 있는 칸 하나에서 방법의 약점이 드러난다.

코드로 확인한 것 (`tools/analyze.py`, 읽기만 했다):

| 항목 | 코드가 하는 일 | 쌍 설계에 맞나 | 줄 |
| --- | --- | --- | --- |
| 통계량 | 평균의 비: 100 × (평균 qmap − 평균 cpfa) / 평균 cpfa | 맞다 | `:89-91` |
| 구간 | 백분위 [부트스트랩 구간(bootstrap interval)](#term-bootstrap). 10,000회, 고정 seed | 맞다 | `:94-107` |
| 쌍 유지 | 색인 행렬 하나가 두 arm을 함께 뽑는다. 뽑는 단위는 seed다 | 맞다 | `:102-103` |
| 판정 | 구간 끝만 읽는다. 하단 > 0이면 "improves", 상단 < 0이면 "worse" | 기준 파일과 같다 | `:71-86`, `prereg/S3_eval.json` `verdict` |
| 참고 검정 | Wilcoxon 부호 순위 검정(Wilcoxon signed-rank test), 정규 근사, 동점 보정. Holm 보정 | 쌍 검정이다. 판정에 쓰지 않는다 | `:110-136` |
| 검출 가능 차이 | 2.8 × √2 × σ / √n. σ는 대조군의 표준편차다 | 쌍 차이의 표준편차가 아니라 보수적 대용값이다 | `:178-195` |

약한 곳:

| # | 약점 | 영향 | 근거 |
| --- | --- | --- | --- |
| 1 | 꼬리가 두꺼운 50쌍에서 백분위 구간은 95 %보다 덜 덮을 수 있다 | 주 세트 random 한 칸. 하단 0.19 %, Wilcoxon p 0.100, Holm p 0.201 | `results/real/S3/improvement.csv` random 행, `results/reviews/project_end_analyst.md:31-32` (추론이라고 적혀 있다) |
| 2 | 판정 규칙에 다중 비교 보정이 없다 | 효과가 없어도 세 판정 중 하나가 바뀔 확률이 약 14 %라는 계산이 있다 (독립 가정) | `results/reviews/project_end_analyst.md:66` (옮김) |
| 3 | 자체 점검이 구간 수준 0.95를 고정하지 못한다. 수준 0.90 변이가 점검을 통과한다 | 판정에는 영향이 없다고 적혀 있다. 열린 항목이다 | `results/reviews/M4_gate.md:353` (C2-N7, 옮김) |
| 4 | 평균이 붕괴 seed에 끌린다. powerlaw 대조군은 평균 167.04, 중앙값 197.0이다 | 평균의 비가 소수 seed에 민감하다 | `results/real/S3/improvement.csv` powerlaw 행 |
| 5 | 출력 키 이름 `sigma_s1`은 실제로 S3 대조군의 σ다 | 읽는 사람이 헷갈린다. 기준 파일이 인정한다 | `prereg/S3_eval.json` `known_mismatch` |

- 좋은 점: 판정 규칙이 하나뿐이고 실행 전에 고정됐다. 참고 검정이 판정과 어긋나도 (random) 단어를 바꾸지 않고 둘 다 냈다.
- 좋은 점: 구간 계산을 일부러 망가뜨린 변이 5개가 모두 종료 코드 1로 잡혔다고 적혀 있다 (`results/real/M4/gate_log.txt:50`, `STATUS.md:135`, 옮김).
- 고칠 것: 다음 기준 파일에서는 쌍 차이의 평균을 통계량으로 하고, 편향 보정 구간이나 Holm 보정 판정을 주 규칙으로 둔다.

## 6. 제거 실험과 원인 귀속

- 이 절의 용어: [제거 실험(ablation)](#term-ablation), [사후(post hoc) 분석](#term-posthoc), [seed](#term-seed).

**판정: 부족.**

| 점검 | 결과 | 근거 |
| --- | --- | --- |
| 질문이 있었나 | 있었다. RQ3, 2026-11-12 | `RQ.md:10` |
| 계획이 있었나 | 있었다. S5 "시간이 되면" | `TASKS.md:263` |
| 돌렸나 | 아니다. 기준 파일, 실행 폴더, 판정 파일이 모두 없다 | `ls prereg`, `ls runs`, `review/steps/01_baseline.md:223` |
| 미룬 결정 | D-081: 보고서 뒤로 미룬다. 2026-11-27까지 기준 파일과 D-행이 없으면 "skipped"로 적는다 | `DECISIONS.md:90` |
| 그 뒤 | 기한이 지났다. "skipped" 기록이 없다. M5-05는 `[ ]`다 | `grep -i skipped STATUS.md TASKS.md PLAN.md` (D-081을 옮긴 4줄뿐: `PLAN.md:80`, `TASKS.md:263`, `:265`, `:276`) |
| 원인 주장의 근거 | 사후 분할과 추론이다. 원인 메모의 주장 18개 중 7개에 inference, pending, not shown이 붙어 있다 | `results/real/S3/root_cause.md:285-305` (주장 7, 8, 10, 13, 14, 16, 18) |
| 조정 요인 분석 | S2의 요인 효과는 조정 seed이고 보고 전용이다. 주장의 근거가 아니다 | `review/steps/04_options.md:17` |

- 과정의 문제: 조정 결과가 `QMap` 추첨만 가리킨 시점 (11-17 09:24)에 원인 실험의 값이 가장 컸다. 그 시점에 평가를 먼저 돌리고 원인 실험은 "시간이 되면"으로 두었다.
- 비용: 후보 1은 코드 변경이 없다 (`TASKS.md:290`). 300회는 약 24분이다 (`prereg/S3_eval.json` `n_runs_arithmetic`).
- 정직성은 좋다. 보고서와 D-085가 "이득은 페로몬 분기를 건너뛴 데서 온 것으로 보인다"고 적었다 (`DECISIONS.md:94`).
- 고칠 것: `prereg/S5_ablation.json`을 새 seed 블록으로 쓰고 돌린다. 못 돌리면 "skipped" D-행을 지금 적는다.

## 7. 실패 처리

- 이 절의 용어: [게이트(gate) 검토](#term-gate), [연기 시험(smoke run)](#term-smoke), [arm](#term-arm), [사후(post hoc) 분석](#term-posthoc).

**판정: 보통.** 큰 실패의 메모는 정직하고 자세하다. 작은 실패 몇 개는 메모가 비어 있다.

소유자 규칙: 실패마다 원인 메모를 쓴다 (상위 저장소 `CLAUDE.md`, 2026-11-11).

| 실패 사건 | 원인 메모 | 상태 | 근거 |
| --- | --- | --- | --- |
| T7 선별 FAIL | `results/real/T7/root_cause.md` (275줄) | 있다. "pending" 칸이 남아 있다 | 커밋 `c2ff72c`, `:9`, `:152`, `:160`, `:213` |
| S3 군집 "not resolved" | `results/real/S3/root_cause_clustered.md` (169줄) | 있다. 주장마다 [E], [I] 표시 | 커밋 `b9f7a54` 11-17 12:52 |
| S4 random "not resolved" | `results/real/S4/root_cause_random.md` (146줄) | 있다 | 같은 커밋 |
| S4 powerlaw "not resolved" | `results/real/S4/root_cause_powerlaw.md` (170줄) | 있다 | 같은 커밋 |
| S1 powerlaw "incomplete" | `results/real/S1/root_cause_powerlaw_incomplete.md` (8줄) | 있다. 교수 코드의 기록 순서까지 추적했다 | `:5-6` |
| M1 게이트 2회 ISSUE (K1 중단) | `results/reviews/M1_cycle2_root_cause.md` (24줄) | 있다. 메인 세션의 실수를 적었다 | `:6-13` |
| SW 선별의 실패 arm 3개 (`qmap-sw1`, `qmap-arr`, `qmap-t7b`) | `results/real/SW/SW_memo.md` 5.3절 | **원인이 없다.** 어느 점검에서 떨어졌는지는 적혀 있다. 왜 떨어졌는지는 없다. 메모 머리줄이 아직 TEMPLATE이고 5.3절이 "to fill"이다. `{...}` 자리 표시가 35줄에 남아 있다. 7절과 8절 (재현 주의)만 채워졌다 | `results/real/SW/SW_memo.md:1-3`, `:71-75`, `DECISIONS.md:76`, `DESIGN.md:596` (`qmap-sw1`이 졌다는 사실만), `paper_report/main.tex:787` |
| S2 조정 메모 | `results/real/S2/S2_memo.md` | 틀 그대로다. 실패는 아니다. 조정 읽기가 비어 있다 | `results/real/S2/S2_memo.md:3` |
| D-068 연기 시험 실패 | 전용 메모 없음 | D-070 한 행뿐이다. 군집에서 0회인 이유는 적지 않았다 | `DECISIONS.md:79` |
| M2, M3, M4 게이트 1회차 ISSUE | 전용 메모 없음 | 게이트 파일과 D-044, D-053, D-075가 처리를 적었다 | `results/reviews/M4_gate.md:9`, `:231` |
| T7 코드 결함 (찾은 뒤 멈추지 않음) | D-065 | 결함을 인정하고 고친 arm을 새 기준으로 다시 시험했다 | `DECISIONS.md:74` |
| S5 미실행, M5 미종료 | 없음 | 기록이 없다 | 6절 |

정직성 점검:

- 사후 분석이라는 표시가 메모 머리에 있다 ("Post hoc. No verdict is changed or reread").
- 추론과 증거를 주장마다 갈라 적었다 (`results/real/S3/root_cause.md:285-305`).
- 자기 실수를 기록한 행이 5개다: D-074, D-077, D-079, D-082, D-083. "The main session made both errors" (`DECISIONS.md:83`).
- 종료 검토의 분석가가 과한 표현 3곳을 지적했고, 그 뒤 "not better (not resolved)"로 고쳤다 (`results/reviews/project_end_analyst.md:73-82`, `STATUS.md` 2026-11-17 마지막 줄).
- 약한 점: 메모 일부는 손 계산이다. "Hand arithmetic: no shell was used" (`results/real/T7/root_cause.md:6`). 스크립트의 JSON이 우선한다고 적혀 있다.
- 고칠 것: `SW_memo.md` 5.3절을 `SW_verdict.json`에서 채운다. 틀로 남은 메모는 게이트가 실패로 잡게 한다.

## 8. 재현성

- 이 절의 용어: [매니페스트(manifest)](#term-manifest), [해시(sha256)](#term-sha), [모의(mock) 자료](#term-mock), [seed](#term-seed).

**판정: 잘함.**

| 점검 | 결과 | 확인 방법 | 근거 |
| --- | --- | --- | --- |
| 기준 코드 고정 | 교수 코드 커밋 `9480f2e`, 수정 금지 | 옮김 | `DECISIONS.md:10` (D-001) |
| 우리 변경 | `patches/ours.diff` 한 파일. 추가된 난수 줄 3개는 스위치 안에 있다 | 옮김 | `CHANGELOG.md:30`, `review/steps/01_baseline.md:164-178` |
| 실행 폴더 구조 | 실행마다 `manifest.json`, `run.argos`, `plan.json`, `check_result.json`, `stdout.log`, 자료 3개 | 직접 봄 | `runs/S3/20261117-093445_qmap_clustered_s2001/` (git 무시 폴더) |
| 매니페스트의 고정 값 | `git_commit`, `git_dirty` (`src/`만 본다. 로그 머리줄 "src dirty files 0"), `lib_sha` 3개, `xml_sha`, `layout_sha`, `prereg_sha`, `code_sha`, `tool_sha` 3개, seed, CPFA 값 전체 | 직접 봄 | 같은 폴더의 `manifest.json` |
| seed 목록 | 기준 파일과 `tools/schema.py`의 `SET_CELLS`에 있다. 다른 seed는 거절한다 | 코드 읽음 | `tools/make_runs.py:98-118`, `tools/schema.py:49` |
| sha 거절 장치 | 매니페스트의 `prereg_sha`가 기준 파일과 다르면 분석이 종료 코드 1로 멈추고 실행 이름을 댄다 | 저장된 로그 읽음 | `results/real/M4/gate_log.txt:52-53`, `CHANGELOG.md:24` |
| 판정 파일의 해시 | `verdict.json`이 기준, 자료, 코드의 sha256을 담는다 | 직접 봄 | `results/real/S3/verdict.json:6-10` |
| 모의와 실제의 분리 | 모의 실행은 `mock/runs/`, 결과는 `results/mock/`, 파일 이름에 `_MOCK`. 기준 파일에 `"mock": false` | 직접 봄 | `prereg/S3_eval_MOCK.json`, `prereg/S3_eval.json:2` |
| 코드 버전 대장 | v1 ~ v6, 버전마다 영향받은 실행을 적었다 | 직접 봄 | `CHANGELOG.md:7-12` |

약한 곳:

| # | 약점 | 근거 |
| --- | --- | --- |
| 1 | `runs/`와 `vendor/`가 git 밖이다. 원인 메모의 일부 숫자는 그 폴더에서 온다 | `review/steps/03_limitations.md:212` |
| 2 | 판정 파일의 `code_sha256`이 현재 `tools/analyze.py`와 맞지 않는다. 바이트 동일 재현은 `f5af006`에서만 성립한다고 적혀 있다 | `CHANGELOG.md:24` |
| 3 | S4 매니페스트 300개가 모두 `tools_dirty` 1이다. S3 300개는 0이다 | `runs/S3`, `runs/S4` 매니페스트 (직접 셈) |
| 4 | T7, SW 판정 스크립트는 그때의 `runs.csv`가 있어야 다시 돈다 | `results/reviews/M4_gate.md:174` |
| 5 | 모든 실행이 한 기계다. 다른 환경에서 다시 돌린 기록이 없다 | `review/steps/03_limitations.md:220` |

- 고칠 것: 판정을 낸 커밋에 태그를 달고, `runs/`의 매니페스트와 `queries.csv` 요약만이라도 저장소에 넣는다.

## 9. 결정 기록

- 이 절의 용어: [게이트(gate) 검토](#term-gate), [붕괴(collapse)](#term-collapse).

**판정: 보통.** 기록 자체는 충실하다. 다만 git 커밋이 굵어서 "먼저"는 증명되지 않는다. "늦지 않았다"만 증명된다.

행 6개를 git 날짜와 대조했다.

| D-행 | 내용 | 행이 처음 나온 커밋 | 그 행에 달린 작업 | 순서 |
| --- | --- | --- | --- | --- |
| D-022 | 탐색 seed와 평가 seed를 가른다 | `86f1141` 11-16 12:05:23 | 첫 실제 실행 11-16 17:39 | 앞섬 |
| D-047 | 붕괴 표시와 허용선 공식 | `8b6e46c` 11-16 18:24:27 | S2 계획 11-17 08:34:26 | 앞섬 |
| D-064 | SW 묶음의 arm과 점검 | `c2ff72c` 11-17 05:10:01 | SW 계획 05:12:45 | 앞섬. 기준 파일과 같은 커밋 |
| D-071 | `qmap-s2c07` 고정 | `f21ac6a` 11-17 09:24:32 | S3 기준 `4415d22` 09:34:31 | 앞섬 |
| D-072 | S3, S4 기준 승인 | `4415d22` 11-17 09:34:31 | S3 계획 09:34:45 | 앞섬. 기준 파일과 같은 커밋 |
| D-073 | 최종 판정 기록 | `f5af006` 11-17 12:00:52 | 판정 파일과 같은 커밋 | 같은 커밋 |

<span style="color:gray">출처: `git log --reverse -S"| D-0xx |" -- DECISIONS.md` (옛 경로 포함).</span>

- 좋은 점: 행마다 "거절한 선택지" 칸이 있다. 90행 모두 날짜, 이유, 결정자, 근거를 가진다 (`DECISIONS.md:8`).
- 좋은 점: 틀린 기록을 지우지 않고 정정 행을 더했다. D-074는 "before its first commit"이 사실이 아님을 git으로 확인하고 고쳤다.
- 약한 점 1: 정정 행 5개 (D-074, D-077, D-079, D-082, D-083)는 게이트 검토가 지적한 뒤에 생겼다. 스스로 잡지 못했다.
- 약한 점 2: 임무 칸의 상태 줄 수정에 D-행이 없다 (`results/reviews/project_end_reviewer.md:141`, E8, 옮김).
- 약한 점 3: 2026-11-17 13:26과 12-08 사이에 결정 행이 없다. S5를 건너뛴 결정이 기록되지 않았다.
- 고칠 것: D-행을 그 행에 달린 실행보다 앞선 별도 커밋으로 넣는다.

## 10. 과정의 무게

- 이 절의 용어: [게이트(gate) 검토](#term-gate), [제거 실험(ablation)](#term-ablation).

**판정: 부족.** 절차에 쓴 노력은 컸다. 그 노력이 가장 값진 실험에 닿지 못했다.

| 재는 것 | 값 | 출처 |
| --- | --- | --- |
| 실험 기간 | 11-16 12:05 ~ 11-17 13:26, 약 25시간 | `git log` (`86f1141` ~ `7f1abf0`) |
| 그 뒤 실험 없는 기간 | 11-17 13:26 (−0600) ~ 12-08 01:37 (+0900), 약 20일 | `git log`, `review/steps/04_options.md:296` |
| 계획한 기한 | G2, G3은 11-27 | `PLAN.md:18-21` |
| 실제 실행 | 2,015회 | `review/steps/01_baseline.md:203` |
| 그중 주장에 쓰인 실행 | S3 300회 (S4 300회는 옆에 보임) | `prereg/S3_eval.json` `serves` |
| 결정 행 | 90개 | `grep -c '^| D-' DECISIONS.md` (검토 시점의 셈) |
| 게이트 검토 | M1 ~ M4 모두 1회차 ISSUE. M1은 접근을 한 번 바꿨다 | `review/steps/01_baseline.md:184-188` |
| 문서 줄 수 | 약 9,750줄 (설계, 결정, 과제, 상태, 계획, 검토 13개, 결과 메모, 조사) | `wc -l` (검토 시점의 셈) |
| 코드 줄 수 | 약 7,100줄 (`patches/ours.diff` 2,207줄 + `tools/*.py`) | `wc -l` (검토 시점의 셈) |
| 기준 파일 줄 수 | 약 2,700줄 (23개 파일) | `wc -l prereg/*.json` (검토 시점의 셈) |

읽는 법:

1. M4 게이트의 막는 항목 3개는 모두 문서 정합성이다 (없는 파일 이름, 낡은 과제 행, "첫 커밋 전" 표현). 실험의 잘못은 아니다 (`results/reviews/M4_gate.md:16-18`).
2. M4 검토 처리에 D-074 ~ D-080, D-082, D-083의 9행이 쓰였다 (`DECISIONS.md:83-92`). 같은 묶음에서 S5는 미뤄졌다 (D-081, 커밋 `683d165` 12:45).
3. 순서도 어긋났다. S3와 S4는 M5의 일인데 M4 게이트 전에 돌았다 (`results/reviews/M4_gate.md:171`, N1).
4. 조정 단계 실행은 1,260회다 (T7 210 + SW 420 + S2 630). 다섯 번 걸러진 것이 모두 "지도 목표를 어떻게 쓸까"였다 (`review/steps/04_options.md:298`).
5. 끝에 빠진 것: S5, M5 종료, M5 게이트 로그, 임무 문장에 대한 소유자 답, 종료 검토의 열린 항목 E6 ~ E16 (`TASKS.md:268-296`).
6. 좋은 점도 있다. 절차 덕분에 결과를 믿을 수 있다. 판정 6개 중 3개가 "not resolved"인데 그대로 보고했다.

- 단서: 공백 약 20일의 이유는 기록에 없다. 누구의 잘못으로 읽지 않는다 (`review/steps/04_options.md:296`).
- 고칠 것: 게이트의 막는 항목을 "판정에 영향을 주는 것"으로 좁히고, 문서 정합성 항목은 열린 항목으로 넘긴다.

## 점수표

| # | 항목 | 판정 | 가장 강한 근거 | 한 줄 수정 |
| --- | --- | --- | --- | --- |
| 1 | 연구 질문 | 잘함 | 질문 문장이 `abfcda7` (11-12) 이후 같다. RQ3이 실행 전에 있었다 | RQ1에 기대 방향과 최소 의미 크기를 적는다 |
| 2 | 문헌 | 보통 | 서지 12편 중 11편 확인. Lu 논문 조사는 커밋 기준으로 알고리즘 선택 4일 뒤다 (`86f1141`) | 비교 대상 원문을 설계 결정 전에 읽는다 |
| 3 | 사전 등록 | 잘함 | 기준 파일이 있는 9개 세트 모두 기준 커밋이 앞선다. 매니페스트 600개의 `prereg_sha`가 같다 | 기준 파일과 판정 코드를 같은 커밋에 넣는다 |
| 4 | 설계 | 보통 | `precheck.json` 점검 6개가 모두 비었다. 그러나 군집의 검출 가능 차이 19.97개 대 관측 7.98개 | 쌍 수를 검정력으로 먼저 정한다 |
| 5 | 통계 | 보통 | 색인 행렬 하나로 쌍을 지킨다 (`tools/analyze.py:102`). 보정 없는 판정 6개, 경계 칸 하나 | 쌍 차이 평균과 보정된 규칙을 주 규칙으로 둔다 |
| 6 | 제거 실험 | 부족 | `prereg/S5_ablation.json`이 없다. RQ3이 열려 있다 | S5를 새 seed로 돌리거나 "skipped" 행을 적는다 |
| 7 | 실패 처리 | 보통 | 원인 메모 6개가 있고 [E], [I]로 가른다. `SW_memo.md`는 틀 그대로다 | `SW_memo.md` 5.3절을 채운다 |
| 8 | 재현성 | 잘함 | 매니페스트 600개가 커밋 `4415d22`, `git_dirty` 0이다. sha 거절 로그가 있다 | 판정 커밋에 태그를 달고 매니페스트를 저장소에 넣는다 |
| 9 | 결정 기록 | 보통 | 대조한 6행 모두 달린 작업보다 늦지 않다. 그중 3행은 같은 커밋이다. 정정 행 5개, 빠진 기록 3곳 | D-행을 실행보다 앞선 별도 커밋으로 넣는다 |
| 10 | 과정의 무게 | 부족 | 실험 약 25시간, 공백 약 20일, 기한 11-27이 기록 없이 지났다 | 게이트의 막는 항목을 판정에 영향을 주는 것으로 좁힌다 |

합계: 잘함 3, 보통 5, 부족 2.

**종합 판정: 보통. 절차는 평균보다 강하다. "측정은 믿을 수 있고, 설명은 끝나지 않았다."**

- 믿을 수 있는 것: S3와 S4의 판정 단어 6개. 기준이 먼저 고정됐고, 기준 파일과 실행이 해시로 묶여 있고, 불리한 결과를 그대로 냈다.
- 끝나지 않은 것: 그 이득이 지도에서 오는가. 이 질문은 프로젝트의 임무 문장 자체다 (D-085).
- 소유자 규칙에 비추면: "엄밀한 절차"는 지켰다. "실패마다 원인 메모"는 큰 실패에서 지켰고 SW arm 3개와 S5 건너뜀에서 빠졌다.

## 가장 중요한 과정 수정 3개

| 순위 | 수정 | 닫는 항목 | 비용 |
| --- | --- | --- | --- |
| 1 | 원인 실험을 사전 등록하고 돌린다. `prereg/S5_ablation.json` + D-행, 새 seed 블록, 우회 arm 포함 (Step 4의 7a). 못 돌리면 "skipped" 행과 이유를 지금 적고 M5를 닫는다 | 6, 10, RQ3 | 코드 약 10줄, 실행 약 600회 (`review/steps/04_options.md:308`, `:317`) |
| 2 | 쌍 수를 검정력으로 정한다. S3의 쌍 차이 표준편차로 필요한 쌍 수를 실행 전에 적는다. 군집과 random은 새 seed로 재현한다 | 4, 5 | 실행당 약 4.74초 |
| 3 | 기록의 빈 곳을 닫고 순서를 고정한다. `SW_memo.md` 5.3절을 채운다. 다음부터 기준 파일, 판정 코드, D-행을 한 커밋에 넣고 그 뒤에만 계획한다 | 3, 7, 9 | 실행 없음 |

- 1번과 2번은 실행이 필요하다. 소유자가 명령해야 한다. 이 단계에서는 아무것도 돌리지 않았다.

## 확인 못함 (모음)

| 항목 | 이유 |
| --- | --- |
| 실제 실행 시작 시각 | 폴더 이름은 계획 시각이다. 로그 머리줄은 분 단위다. S3 (09:34), T7 (03:40), S2 (08:34)만 확인했다. SW 로그의 첫 줄은 S0v2 줄이라 SW 시작 줄은 보지 않았다. S0, S1 로그는 열지 않았다 |
| D-036이 비용 시험의 판정선을 옮겼는가 | D-036과 D-059 행만 읽었다. 첫 비용 시험 결과와 판정 때 결과를 견주지 않았다 |
| 비용 시험이 기준 파일보다 뒤에 돌았는가 | 커밋 순서 (`b919da6` 12:15, `be02e22` 15:01)와 `STATUS.md:30`, `:46`의 줄 순서만 봤다. 실행 시각 자체는 없다 |
| `b919da6` 이전에 작업 폴더에서 돈 실행이 있었는가 | git에 남지 않는다. T7 앞의 작업 폴더 시험 실행은 기준 파일이 스스로 적었다 (`prior_smoke`) |
| 관측된 쌍 차이 표준편차 대 대용값 √2·σ | `results/real/S3/verdict.json`에서 그 키를 찾지 못했다. 직접 계산하지 않았다 |
| 판정의 바이트 동일 재현, 변이 5개 중 5개 검출 | `CHANGELOG.md:24`와 `results/real/M4/gate_log.txt`의 기록을 옮겼다. 다시 돌리지 않았다 |
| 불변성 15쌍 중 15쌍 | Step 1이 읽은 값을 옮겼다. JSON을 다시 열지 않았다 |
| 14 % 계산과 0.90 변이 (5절 약점 2, 3) | 프로젝트 자체 검토의 추론을 옮겼다 |
| T7, SW, S2 판정 스크립트의 통계 코드 | 열지 않았다. `tools/analyze.py`만 읽었다 |
| `prereg/S4_eval.json`, `S2_tuning.json`, `step2_screen.json`의 본문 | 해시와 커밋만 봤다. S3 기준 파일만 전부 읽었다 |
| D-행 90개 전체의 순서 | 6개만 대조했다. 커밋이 굵어서 같은 커밋 안의 순서는 알 수 없다 |
| 문서 줄 수와 코드 줄 수 | `wc -l`의 검토 시점 값이다. 묶는 범위에 따라 달라진다 |
| 공백 약 20일의 이유, 기한 뒤 S5를 건너뛴 이유 | 기록이 없다 |
| Step 2, 3, 4에서 옮긴 값 | 그 단계의 줄 번호로 인용했다. 원문을 다시 대조하지 않았다 |

## 용어 부록

<a id="terms"></a>

- <a id="term-prereg"></a>사전 등록(pre-registration): 실행 전에 지표, 비교, 판정 규칙을 파일로 고정하는 일. 여기서는 `prereg/*.json`이다.
- <a id="term-rq"></a>연구 질문(research question, RQ): 프로젝트가 답하려는 질문. `RQ.md`의 RQ1 ~ RQ3.
- <a id="term-ablation"></a>제거 실험(ablation): 방법의 부품 하나를 끄고 효과가 어디서 오는지 가르는 실험. 여기서는 돌리지 않은 S5다.
- <a id="term-bootstrap"></a>부트스트랩 구간(bootstrap interval): 자료를 되풀이해 다시 뽑아 얻는 신뢰 구간. 여기서는 seed 50개를 10,000번 다시 뽑는다.
- <a id="term-cpfa"></a>중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA): 과제의 기준 알고리즘. 로봇이 둥지에서 나가 자원을 찾아 돌아온다.
- <a id="term-seed"></a>seed: 난수의 시작값. 같은 seed는 같은 초기 배치를 준다.
- <a id="term-arm"></a>arm: 비교하는 실험 조건 하나. `cpfa` (대조군)와 `qmap` (지도 사용).
- <a id="term-paired"></a>쌍 설계(paired design): 두 arm을 같은 seed에서 돌려 seed마다 차이를 보는 설계.
- <a id="term-power"></a>검정력(statistical power): 실제 차이가 있을 때 그것을 가려낼 확률. 검출 가능 차이는 80 % 검정력에서 가려낼 수 있는 가장 작은 차이다.
- <a id="term-holm"></a>Holm 보정(Holm correction): 여러 검정을 함께 할 때 p 값을 키워 거짓 양성을 줄이는 방법.
- <a id="term-wilcoxon"></a>Wilcoxon 부호 순위 검정(Wilcoxon signed-rank test): 쌍 차이의 순위로 하는 검정. 평균 대신 순위를 본다.
- <a id="term-posthoc"></a>사후(post hoc) 분석: 결과를 본 뒤에 정한 분할이나 기준으로 하는 분석. 주장의 근거로는 약하다.
- <a id="term-manifest"></a>매니페스트(manifest): 실행 하나의 조건과 해시를 적은 파일. `runs/<set>/<run>/manifest.json`.
- <a id="term-sha"></a>해시(sha256): 파일 내용에서 계산한 지문. 한 글자만 바뀌어도 값이 달라진다.
- <a id="term-gate"></a>게이트(gate) 검토: 이정표 끝에서 하는 통과 여부 검토. 판정 단어는 PASS 또는 ISSUE.
- <a id="term-collapse"></a>붕괴(collapse): 대조군의 수집량이 일부 seed에서 크게 떨어지는 현상. 사후에 정한 선으로 표시한다.
- <a id="term-mock"></a>모의(mock) 자료: 흐름을 시험하려고 만든 가짜 자료. 실제 결과와 폴더와 이름으로 갈라 둔다.
- <a id="term-multiplicity"></a>다중 비교(multiple comparisons): 판정을 여러 개 함께 내는 일. 판정이 많을수록 우연히 하나가 통과할 확률이 커진다.
- <a id="term-invariance"></a>불변성(invariance): 스위치를 끄면 우리 빌드가 교수 코드와 같은 결과를 내는 성질.
- <a id="term-sensitivity"></a>민감도 세트(sensitivity set): 설정 하나를 바꿔 결론이 흔들리는지 보는 실행 묶음. 여기서는 작은 둥지의 S4다.
- <a id="term-smoke"></a>연기 시험(smoke run): 돌아가는지만 보는 짧은 실행. 주장의 근거가 아니다.
- <a id="term-mutant"></a>변이(mutant): 일부러 한 곳을 망가뜨린 코드. 점검이 그것을 잡는지 본다.
- <a id="term-control"></a>대조군(control arm): 비교의 기준이 되는 arm. 여기서는 지도를 끈 `cpfa`다.
- <a id="term-freeze"></a>고정(freeze): 조정에서 고른 값을 파일로 묶어 평가 중에 못 바꾸게 하는 일.
