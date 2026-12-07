# Step 3 of 8: 한계(limitations)

- 작성일: 2026-12-08. 읽기 전용 검토다. 빌드, 실행, Python 실행, 기존 파일 수정은 하지 않았다.
- 프로젝트 루트: `/Users/tio/Documents/mscs_utrgv/mscs_utrgv_cs6371_robot/submodule_project`. 아래 경로는 이 루트 기준이다.
- 앞 단계: `review/steps/01_baseline.md`, `review/steps/02_prior_work.md`.
- 숫자는 저장된 파일에서 옮겼다. 새로 계산한 숫자는 없다.
- `runs/`는 git에서 무시되는 폴더다. 그 안의 파일을 근거로 든 곳은 그렇게 적었다.
- 용어 풀이는 맨 끝 [용어 부록](#terms)에 있다.

## 결론 먼저

**가장 큰 한계는 하나다. 측정된 이득이 "지도가 안 간 땅을 찾아서"가 아니라 "[페로몬(pheromone)](#term-pheromone) 분기를 건너뛰어서" 나온 것으로 보이는데, 둘을 가르는 [제거 실험(ablation)](#term-ablation) S5를 돌리지 않았다.**

핵심 5줄:

- 지도 목표는 도착지가 아니다. 주 세트에서 지도 출발의 97 %가 도착 전에 탐색으로 바뀐다 (`paper_report/main.tex:371-373`).
- 이득은 대조군이 [붕괴(collapse)](#term-collapse)한 seed에 몰려 있다. 둥지 반지름을 바꾸면 세 분포의 판정 단어가 모두 바뀐다 (`paper_report/main.tex:525`).
- 대조군의 매개변수 세트는 5 × 5 m, 자원 64개, 로봇 2대에 맞춰 진화한 것이다 (`DESIGN.md:123`). 보고서는 이 출처를 적지 않는다.
- 보고서는 이 프로젝트의 한계 42개 중 13개를 그대로 말하고, 14개를 일부만 말하고, 15개를 말하지 않는다 (B절 표의 합).
- 방문 기억을 쓰는 선행 연구 2편(GCFA, ARPC)은 "전부 모으는 시간"을 쟀다. 과제는 12분 동안 모은 수를 잰다. 그 이득이 이 과제로 옮겨 온다는 근거는 없다.

```
Figure 1. 설계가 기대한 사슬과 실제로 확인된 고리

 방문 기록 ──► 쿼드트리 지도 ──► 가장 가까운 가용 칸 ──► 그 칸에서 탐색 ──► 12분 수집량
   [확인됨]      [확인됨]           [확인됨]              [끊김]            [일부만]
   2초, 100개    비용 시험 통과      질의 중앙값 133      도착 0.26 ~ 1.10 %   random, powerlaw만 "improves"

 옆길 (추첨은 설계에 있었다. 이득이 여기서 나올 줄은 예상하지 않았다)
 QMap 0.5 추첨 ──► 페로몬 분기 건너뜀 ──► 대조군 붕괴 seed에서만 차이 ──► 12분 수집량
   [코드 확인]        [코드 확인]            [사후 분할, 추론]
```

- 캡션: Figure 1은 설계의 사슬에서 끊긴 고리와 실제 이득 경로를 견준다. 왜: B절의 한계 대부분이 이 끊긴 고리에서 나온다.
- 출처: `paper_report/main.tex:56`, `:371-376`, `:380-381`. `results/reviews/project_end_architect.md` Figure 1과 §3.1.

## 0. 무엇을 알려고 하나

| 칸 | 내용 |
| --- | --- |
| 질문 | 선행 연구와 이 프로젝트의 한계는 무엇인가 |
| 왜 중요한가 | 한계를 알아야 보고서의 주장이 증거를 넘는 곳을 찾는다. Step 4 ~ 7이 이 목록을 쓴다 |
| 쓴 자료 | 앞 단계 파일 2개, 받은 GCFA PDF (p. 3, 6, 7을 이 단계에서 다시 읽음), `paper_report/main.tex` 40 ~ 924줄, `DECISIONS.md` 전체, `RQ.md`, `STATUS.md` 120 ~ 155줄, `TASKS.md` 255 ~ 296줄, 종료 검토 2개, 원인 메모, `results/real/` 판정 파일, `src/` 일부 |
| 한 일 | (1) 논문별 한계를 저자 진술과 검토자 추론으로 나눔 (2) 프로젝트 한계를 네 묶음으로 나눔 (3) 한계마다 보고서의 줄과 대조 (4) 상위 8개 순위 |
| 구분 | "저자 진술" = 논문이 직접 적은 것. "과제 진술" = 과제 PDF가 적은 것. "검토자 추론" = 이 검토가 끌어낸 것 |

## A. 선행 연구의 한계

- 과제 조건: 12분, 자원 256개, 집으면 다시 생김, 3개 분포 × 50회, 점수는 모은 수 (`review/steps/01_baseline.md:52-62`, `:82`).
- GCFA의 쪽은 이 단계에서 p. 3, 6, 7을 직접 읽었다. 나머지 논문의 쪽은 Step 2가 읽은 것을 옮겼다.

### A.1 CPFA (Hecker, Moses 2015)

[중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA)](#term-cpfa)은 과제의 [기준선(baseline)](#term-baseline)이다.

| # | 한계 | 구분 | 근거 | 이 과제에서의 결과 |
| --- | --- | --- | --- | --- |
| C1 | 매개변수가 자원 분포에 따라 달라야 한다 | 저자 진술 (결과로 보인다) | 군집에 맞춘 전략이 무작위에 맞춘 전략보다 2배 효율적이다 (p. 59, `review/steps/02_prior_work.md:119`) | 과제는 3개 분포를 요구한다. 기준 코드는 10 × 10 m 세트를 하나만 준다 (`DESIGN.md:123`). 한 세트가 세 분포에 모두 맞을 수 없다 |
| C2 | 로봇이 간 곳을 기억하지 않는다 | 과제 진술 | "Some other locations are never visited" (과제 p. 2, `review/steps/01_baseline.md:36`) | 과제가 풀라고 한 문제다. 다만 재탐색이 얼마나 되는지는 어디에도 수치가 없다 (B2의 E16) |
| C3 | 정보 없는 출발은 목표에 닿기 전에 탐색으로 바뀐다 | 저자 진술 (GCFA가 CPFA를 설명) | "76% every 5 seconds" (GCFA p. 3). 기준 코드 값은 0.723이다 (`paper_report/main.tex:369`) | 서버가 준 목표로 로봇을 보내기 어렵다. 이 프로젝트의 지도 목표가 방향 구실만 하게 된 원인이다 |
| C4 | 페로몬 모집이 로봇을 한곳에 몰아 점수를 무너뜨릴 수 있다 | 검토자 추론 (이 프로젝트의 자료) | 주 세트 대조군에서 군집 50회 중 11회, powerlaw 50회 중 14회가 붕괴 선 아래다 (`results/real/S3/root_cause.md:104`, `:180`). 원인이 페로몬이라는 것은 추론이다 (`:295`) | 대조군 점수가 두 봉우리로 갈린다. 구간이 넓어지고 평균 비교가 몇 개 seed에 좌우된다 |
| C5 | 로봇 오류, 복잡한 환경, 큰 실제 군집은 다음 연구다 | 저자 진술 (향후 연구) | p. 67 (`research/lu_papers_p2.md` §1.4). 이 단계에서 그 쪽을 직접 읽지 않았다 | 과제는 모의실험만 요구한다. 점수에는 영향이 없다 |

- CPFA 논문의 "한계" 절은 저장소 조사에서도 읽지 않았다고 적혀 있다 (`research/lu_papers_p2.md` §1.4 "Stated limits: Not read"). 확인 못함으로 둔다.

### A.2 MPFA (Lu, Moses, Hecker 2016)

| # | 한계 | 구분 | 근거 | 이 과제에서의 결과 |
| --- | --- | --- | --- | --- |
| P1 | 둥지를 나누면 통신이 줄고, 탐색 시간과 이동·혼잡이 맞바뀐다 | 저자 진술 | p. 6 (`review/steps/02_prior_work.md:130`) | 과제는 둥지가 하나라서 이 맞바꿈을 쓸 수 없다 |
| P2 | 둥지 4개가 전제다 | 검토자 추론 | 방법 pp. 1 ~ 3 (`review/steps/02_prior_work.md:127`). 과제는 수집 구역 1개다 (`review/steps/01_baseline.md:57`) | [다중 장소 채집 알고리즘(multiple-place foraging algorithm, MPFA)](#term-mpfa)은 과제에 적용할 수 없다. 한 둥지의 혼잡은 그대로 남는다 |
| P3 | 실험이 15 × 15 m, 부분 군집 분포 하나다 | 검토자 추론 | p. 3 Table I (`review/steps/02_prior_work.md:128`) | 과제의 random과 powerlaw에 대한 증거가 없다 |

### A.3 MDBSA (Lu, Luna 2023)

| # | 한계 | 구분 | 근거 | 이 과제에서의 결과 |
| --- | --- | --- | --- | --- |
| D1 | 중앙 배달이 큰 문제다 | 저자 진술 | "delivering to the center is a major issue" (p. 231). 중앙 배달판은 실험 3에서 약 30.4 % 적게 모은다 (p. 231, `review/steps/02_prior_work.md:157-158`) | 과제는 바로 그 중앙 배달 경우다. 서버가 영역을 나눠 줘도 둥지 혼잡으로 질 수 있다 |
| D2 | 영역이 많으면 둥지 주변 충돌이 는다 | 저자 진술 | 64 영역에서 약 25 % 적다 (p. 229) | 작은 목표 칸을 많이 쓰는 방법에 주는 경고다. 이 프로젝트의 예약 반지름 1.0 m와 닿는다 |
| D3 | 모의실험만 했다. 센서 오류와 장애물은 다음 연구다 | 저자 진술 | p. 232 | 과제 점수에는 영향이 없다. 일반화의 한계다 |
| D4 | CPFA와 비교한 실험이 없다 | 검토자 추론 | 비교 대상은 DDSA뿐이다 (`review/steps/02_prior_work.md:159`) | 과제가 요구하는 "원본 CPFA 대비"의 근거로 쓸 수 없다 |
| D5 | 미리 짠 나선 경로가 전제다 | 검토자 추론 | 방법 pp. 227 ~ 228 | 자원이 다시 생기면 한 번 훑은 영역에도 자원이 다시 놓인다. 12분 창에서의 이득은 시험되지 않았다 |

- 표의 DDSA는 [분산 결정적 나선 알고리즘(distributed deterministic spiral algorithm, DDSA)](#term-ddsa)이다.
- [다중 분산 양방향 나선 알고리즘(Multiple-Distributed Bidirectional Spiral Algorithm, MDBSA)](#term-mdbsa)은 12분 고정 시간으로 잰 유일한 연구실 논문이다 (`research/lu_papers_p2.md` §1.5 "Evidence regime").

### A.4 GCFA (받은 논문, Gonzalez 외 2026)

[격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA)](#term-gcfa)은 교수가 준 석사생 논문이다.

| # | 한계 | 구분 | 근거 (받은 PDF) | 이 과제에서의 결과 |
| --- | --- | --- | --- | --- |
| G1 | 군집 분포에서 CPFA와 같거나 진다 | 저자 진술 | "CPFA outperformed, or had very similar results to, our GCFA method in clustered environments" (p. 7). 마지막 구간 680.7 s 대 593.5 s, −14.69 % (p. 6 Table III) | 과제의 세 분포 중 하나에서 이득이 없을 수 있다 |
| G2 | 군집 근처 칸의 방문 횟수가 높아져 덜 뽑힌다 | 저자 진술 | "Cells near resource clusters accumulate high visit counts" (p. 7). 로봇이 "empty corners"로 간다 (p. 7) | 다시 생기는 자원은 군집 근처에도 놓인다. 방문한 땅을 피하면 그 자원을 놓친다 |
| G3 | 영역 선택이 O(n²) 시간이다. 칸 수와 비용의 관계는 분석하지 않았다 | 저자 진술 (향후 연구) | "sorting cells by visit count requires O(n²) time", "In future work, we will conduct a theoretical analysis" (p. 7) | 과제의 "서버가 더 효율적으로 찾게 하라"에 답하지 못한다. 이 프로젝트의 비용 시험이 겨냥한 틈이다 |
| G4 | 큐 20개와 25초는 경험으로 골랐다. 조정은 다음 연구다 | 저자 진술 | "chosen based on our experience", "left for future work" (p. 3) | 25초 간격이면 12분 동안 로봇 하나의 기록 점이 적다. 지도가 성기다 |
| G5 | 전역 좌표를 안다고 가정한다 | 저자 진술 (가정) | "We assume that robots have access to global (x, y) coordinates via onboard sensors (e.g., via odometry" (p. 3 끝) | 과제의 모의실험에서는 성립한다. 실제 로봇으로 옮길 때의 한계다 |
| G6 | 로봇은 둥지에 돌아올 때만 서버와 통신한다 | 저자 진술 (가정) | "Robots only upload visit histories and receive target regions when returning to the central server" (p. 3) | 지도가 늦게 갱신된다. 12분 창에서는 귀환 횟수가 지도 품질을 정한다 |
| G7 | 경기장이 크면 칸이 커진다 | 과제 진술 | "the grid map has a limitation when the search arena is large" (과제 p. 2, `review/steps/01_baseline.md:39`) | 과제가 직접 든 한계다. n의 값은 논문에 없다 (`review/steps/02_prior_work.md:172`) |
| G8 | 이득이 임무의 끝에 몰려 있다 | 저자 진술 (결과) + 검토자 추론 | "the biggest strength of GCFA is preventing this slowdown at the end of the mission" (p. 6). 지표는 전부 모으는 시간이다 | 과제는 자원이 다시 생긴다. 256개가 늘 있어서 "마지막 구간"이 없다. 이득이 옮겨 오지 않을 수 있다 (추론) |
| G9 | 같은 영역에 로봇이 겹치는 것을 막는 장치가 적혀 있지 않다 | 검토자 추론 | `review/steps/02_prior_work.md:240` (F절 7행) | 로봇 24대가 같은 최소 묶음을 받을 수 있다 |
| G10 | 실행 수가 표와 본문에서 다르다 | 검토자 추론 | Table I은 30회, 본문은 50회 (`review/steps/02_prior_work.md:172`) | 숫자를 견줄 때 표본 크기를 확정할 수 없다 |

### A.5 ARPC (Pena-Caballero 외 2026)

[적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC)](#term-arpc)의 쪽 번호는 Step 2가 읽은 것이다.

| # | 한계 | 구분 | 근거 | 이 과제에서의 결과 |
| --- | --- | --- | --- | --- |
| R1 | powerlaw에서 군집 근처의 외딴 자원이 반발 구역에 든다 | 저자 진술 | p. 11. 마지막 10 % 구간에서 격자 방법보다 31.79 % 느리다 (p. 10 Table 2, `review/steps/02_prior_work.md:182-183`) | 과제의 powerlaw 분포에서 질 수 있다. 다만 진 상대는 격자 방법이고, 그 구간에서 CPFA보다는 15 % 낫다 (p. 11) |
| R2 | 군집에 들지 않은 점은 계산 시간 때문에 건너뛴다 | 저자 진술 | pp. 6 ~ 7 (`review/steps/02_prior_work.md:183`) | 방문 기록 일부가 지도에 반영되지 않는다 |
| R3 | 동적 목표, 통신 한계, 에너지는 다음 연구다 | 저자 진술 (향후 연구) | p. 12 (`research/lu_papers_p2.md` §1.3) | 다시 생기는 자원이 "동적 목표"인지는 묻지 않았다. 확인 못함 |
| R4 | 서버 계산 시간을 재지 않았다 | 검토자 추론 | 14쪽 전체에서 찾지 못했다 (`review/steps/02_prior_work.md:183`) | 과제의 비용 문제에 답하지 못한다 |
| R5 | 무작위 후보 최대 1000개 중 첫 통과 점을 쓴다. 빈 땅이 있어도 못 찾을 수 있다 | 검토자 추론 | 방법 pp. 5 ~ 6, 8. 저장소도 "no completeness bound"라고 적는다 (`DESIGN.md:44`) | 방문 면적이 넓어질수록 질의가 실패하거나 비싸진다 (추론) |
| R6 | 이득이 나오는 때가 논문 안에서 어긋난다 | 검토자 추론 | 60 % 또는 80 % 이후 (p. 9) 대 "초반 발견도 빠르다" (p. 12) (`review/steps/02_prior_work.md:184`) | 12분 창은 초반 구간이다. 이 불일치 때문에 이득을 기대할 근거가 약하다 |

### A.6 공통: 지표가 과제와 다르다

| 연구 | 지표 | 자원 수 | 다시 생김 | 로봇 | 경기장 |
| --- | --- | --- | --- | --- | --- |
| 과제 | 12분 동안 모은 수 | 256 | 있음 | 24 | 10 × 10 m |
| GCFA | 전부 모으는 시간 | 16 ~ 80 | 없음 | 16 | 8 ~ 16 m |
| ARPC | 전부 모으는 시간, 10 % 구간별 시간 | 16 ~ 80 | 없음 | 16 | 14 × 14 m |
| MDBSA | 12분 또는 16분 동안 모은 수 | 100 ~ 300 | 적혀 있지 않다 | 8 ~ 32 | 8 × 8 m |
| MPFA | 채집 속도, 탐색 시간 | 128 ~ 2048 | 적혀 있지 않다 | 4 ~ 64 | 15 × 15 m |

- 출처: `review/steps/01_baseline.md:52-62`, `review/steps/02_prior_work.md:128`, `:156`, `:169`, `:181`. MDBSA의 로봇 수와 자원 수는 `research/lu_papers_p2.md` §1.5다.
- GCFA와 ARPC의 "다시 생김: 없음"은 지표에서 끌어낸 검토자 추론이다. 전부 모으면 끝나는 실험이기 때문이다.
- 읽는 법: 과제와 같은 지표, 같은 밀도로 CPFA를 이긴 선행 결과는 없다.
- 보고서도 이 불일치를 적는다 (`paper_report/main.tex:254-259`). 추론이라고 표시했다.

## B. 이 프로젝트의 한계

이 절의 용어: [영역 쿼드트리(region quadtree)](#term-quadtree), [예약(reservation)](#term-reservation), [후광(halo)](#term-halo), [사후(post hoc)](#term-posthoc), [seed](#term-seed), [arm](#term-arm), [Holm 보정(Holm adjustment)](#term-holm), [불변성(invariance)](#term-invariance), [연기 시험(smoke run)](#term-smoke), [매니페스트(manifest)](#term-manifest), [임무(mission)](#term-mission).

칸 설명:

- 심각도: 높음 = 주 주장을 흔든다. 중간 = 주장의 범위를 좁힌다. 낮음 = 기록이나 표현의 문제다.
- "보고서가 말하나": yes = 그대로 적는다. partly = 일부만 적는다. no = 적지 않는다. 줄은 `paper_report/main.tex`의 줄이다.

### B.0 과제가 든 예시 점검

| 예시 | 답 | 아래 행 |
| --- | --- | --- |
| 완벽한 위치 인식을 가정하나 | 그렇다. 위치 잡음이 0이다 | M4 |
| 통신을 가정하나 | 그렇다. 서버 질의가 둥지 밖에서도 일어난다 | M5 |
| 메모리 크기 | 로봇 버퍼 100개 (`src/source/CPFA/CPFA_controller.h:106`), 마디 16바이트 (`src/source/InformedSearch/visit_map.h:171`). 보고서의 메모리 숫자는 합성 입력 것뿐이다 (`paper_report/main.tex:547`, `:597-601`) | M9 |
| 쿼드트리 매개변수 | 칸 크기, 기록 간격, 예약 반지름, 낡음 시간은 조정하지 않았다 | M6 |
| 예약 충돌 | 예약이 방향을 흩는다는 것은 저장된 수치가 없다 | M7 |
| 확장성 | 실제 실행은 10 m, 24대뿐이다. 큰 경기장은 합성 입력이다 | M9 |
| 표본 크기 | 50쌍. 군집 분포의 검출 가능 크기가 관측 차이보다 크다 | E2 |
| 조정과 평가가 같은 seed인가 | **아니다. 한계가 아니다.** 조정은 1001 ~ 1030, 평가는 2001 ~ 2050이다 (`paper_report/main.tex:436-444`) | E10 (남은 문제만) |
| 군집 "not resolved" | 그대로다 | E2 |
| 제거 실험 S5 없음 | 그대로다. "skipped" 기록도 없다 | E1, R5 |
| 기준선 매개변수 세트의 공정성 | 한 세트를 세 분포에 썼다. 그 세트의 출처가 과제 설정과 다르다 | E6 |
| 모의실험만 | 그렇다 | E13 |

### B1. 방법과 설계

| ID | 한계 | 심각도 | 근거 | 보고서가 말하나 |
| --- | --- | --- | --- | --- |
| M1 | 지도 목표가 도착지가 아니라 방향이다. 지도의 내용이 탐색 위치를 바꾸지 못한다 | 높음 | 군집 주 세트: 질의 171.48회 중 166.24회가 가는 길에 탐색으로 바뀐다. 첫 출발 뒤 도착은 6개 칸에서 0.26 % ~ 1.10 % (`paper_report/main.tex:371-376`, 원자료 `results/real/S3/root_cause_numbers.json` `trip_table`) | yes (`:366-378`, `:747-761`) |
| M2 | 지도 확률 추첨이 페로몬 분기를 건너뛴다. 지도 효과와 섞인다 | 높음 | `src/source/CPFA/CPFA_controller.cpp:584` (추첨), `:596` (페로몬 분기). 추첨 자체는 설계대로다 (`results/reviews/project_end_architect.md` Table 1 `q_map` 행). 설계는 이것을 곁가지 조절 손잡이로 봤다. 실제로는 이 추첨이 작용한다 (같은 파일 Table 4 마지막 행) | yes (`:380-381`, `:827-829`) |
| M3 | 방문한 칸은 실행 끝까지 닫힌다. 다시 생긴 자원은 지도에 보이지 않는다 | 중간 | `TStale` 기본값이 무한대다 (`src/source/InformedSearch/informed_params.h:24`). "2,900초에 한 번 다시 찬다"는 추론이다 (`DESIGN.md:176`). 합성 입력에서는 10 m와 20 m에서 모든 칸이 방문되어 지도가 답을 못 준다 (`results/real/bench/G1_verdict.json` `line3_candidates`: 방문 100 %) | partly (`:343-344`는 추론이라고 적는다. `:626`은 0회 행을 뺐다고 적는다. 지도가 포화하면 쓸모가 없어진다는 점은 적지 않는다) |
| M4 | 위치 잡음이 0이다. 완벽한 위치 인식을 가정한다 | 중간 | `PositionNoiseStdev="0.00"`, `DestinationNoiseStdev="0.0"` (`runs/S3/20261117-093445_qmap_clustered_s2001/run.argos:19`, git 무시 폴더). 기준 코드의 설정을 그대로 쓴 것이다 | no |
| M5 | 서버 질의가 둥지 밖에서도 일어난다. 지연 없는 전역 통신을 가정한다 | 낮음 | 벽 도달과 첫 출발 때 `SetMapTarget()`을 부른다 (`src/source/CPFA/CPFA_controller.cpp:309-312`). GCFA는 "둥지에 돌아올 때만" 통신한다고 적는다 (받은 PDF p. 3). 드문 경로다 (`results/reviews/project_end_analyst.md:132`) | no |
| M6 | 구조 매개변수 4개는 조정하지 않았다 | 낮음 | 최소 칸 0.3125 m, 기록 간격 2초, 예약 반지름 1.0 m, 낡음 시간 무한대 (`src/source/InformedSearch/informed_params.h:22-25`). 설계 표는 시작값이 "all inference"라고 적는다 (`DESIGN.md:574`) | partly (`:329`, `:337`, `:349`에 값이 있다. 조정한 4개만 `:353-359`에 적는다. 나머지를 조정하지 않았다고는 적지 않는다) |
| M7 | 예약이 로봇을 흩는다는 증거가 없다 | 중간 | "That it still spreads directions is inference, no saved reading" (`DESIGN.md:582`). 예약 시간 120초와 후광 0.6 m는 조정 seed에서 구간이 모두 0을 포함한다 (`paper_report/main.tex:791`) | partly (`:379`는 "질의에서 작용한다"고만 적는다. `:791`은 효과가 해결되지 않았다고 적는다) |
| M8 | 후광(halo)은 자기 버퍼만 지운다. 다른 로봇이 올린 점은 남는다 | 낮음 | `src/source/CPFA/CPFA_controller_informed.cpp:28-39`, `results/reviews/project_end_architect.md` Table 2 5행 | yes (`:361-362`) |
| M9 | 확장성은 합성 입력으로만 보였다. 실제 실행은 10 m, 24대뿐이다 | 중간 | 실제 실행의 질의 중앙값은 16, 16, 15 마디다 (`paper_report/main.tex:616`). 80 m의 합격선은 관측 최댓값 226에 기댄다. 상한 증명이 아니다 (`results/reviews/project_end_analyst.md:136`). 모든 시험 질의가 둥지에서 출발한다 | partly (`:615`, `:623-626`, `:840`, `:842`가 경기장 크기를 적는다. 로봇 수를 바꿔 보지 않았다는 점은 적지 않는다) |
| M10 | "방문"의 정의가 거칠다. 2초마다 점 하나로 0.3125 m 칸 전체를 방문으로 친다 | 낮음 | 감지 반지름은 0.13 m다 (`paper_report/main.tex:236`). 칸은 0.3125 m다 (`:329`). 칸의 일부만 감지해도 닫힌다 (검토자 추론) | partly (`:329`는 "감지 반지름에 가깝다"고만 적는다) |

### B2. 실험과 평가

| ID | 한계 | 심각도 | 근거 | 보고서가 말하나 |
| --- | --- | --- | --- | --- |
| E1 | 제거 실험 S5가 없다. [연구 질문(research question, RQ)](#term-rq) RQ3이 열려 있다 | 높음 | `RQ.md:10` (open). `TASKS.md:263` (M5-05 `[ ]`). `prereg/`에 `S5_ablation.json`이 없다. `runs/S5`도 없다 | yes (`:829`, `:852-857`) |
| E2 | 주 세트 군집 분포는 "not resolved"다. 50쌍으로는 관측 차이를 가릴 수 없다 | 높음 | 개선율 6.43 %, 구간 −3.18 ~ 17.98. 검출 가능 차이 19.97개, 관측 7.98개 (`results/real/S3/improvement.csv` clustered 행) | yes (`:53`, `:473-476`, `:839`) |
| E3 | 주 세트 random의 "improves"는 경계에 있다 | 중간 | 구간 하단 0.19 %. Wilcoxon p 0.100, Holm p 0.201 (`results/real/S3/improvement.csv` random 행). seed 2014 하나가 +5.46 중 +2.82다 (`results/reviews/project_end_analyst.md:44`) | yes (`:469-470`, `:679-681`, `:900`) |
| E4 | 세 분포에 다중 비교 보정이 없다 | 중간 | `results/real/S3/verdict.json` `multiplicity_line`. "효과가 없어도 약 14 %의 세트가 한 단어 이상 바뀐다"는 분석가의 추론이다 (`results/reviews/project_end_analyst.md:66`) | partly (`:456`은 보정이 없다고 적는다. 그 결과는 적지 않는다. Holm 값은 본문에 2개만 있다 (`:472`, `:524`). 주 세트 random의 0.201은 부록 `:900`에만 있다) |
| E5 | 이득이 대조군 붕괴 seed와 둥지 설정에 달려 있다 | 높음 | 군집: 대조군만 붕괴한 10개 seed가 +7.98 중 +14.84다 (`results/real/S3/root_cause.md:94-98`). powerlaw: 12개 seed가 +21.02 중 +25.12다 (`:180`). 작은 둥지 세트에서는 세 단어가 모두 바뀐다 (`results/real/S4/improvement.csv`) | yes (`:55`, `:525`, `:825-826`) |
| E6 | 대조군의 매개변수 세트가 과제 설정에 맞춘 것이 아니다 | 높음 | "evolved for 5 × 5 m, 64 items, 2 robots" (`DESIGN.md:123`). 원문은 기준 코드의 `vendor/Collision_Free_CPFA/evolved_parameters.txt:1`이다 (git 무시 폴더, 이 단계에서 직접 읽음). 그 파일 4줄의 값 7개가 실행 설정과 같다. 세 분포와 두 arm에 그 한 세트를 썼다 (`DECISIONS.md:17`, D-008). CPFA 값 7개는 다시 조정하지 않았다 (`DECISIONS.md:18`, D-009). 붕괴가 이 세트의 부작용일 수 있다 (검토자 추론, 재지 않았다) | partly (`:261-263`, `:842`는 "random에 가장 맞을 수 있다"고만 적는다. 5 × 5 m 출처와 붕괴와의 관계는 적지 않는다) |
| E7 | 대조군은 우리 빌드다. 교수 코드와 같다는 확인은 15쌍, 둥지 값 하나다 | 낮음 | `results/real/S0v2/invariance.json` (15 중 15). 작은 둥지 세트의 대조군은 vendor 쌍이 없다 (`results/reviews/project_end_architect.md` §2 Limit 1) | yes (`:392-399`, `:830-831`) |
| E8 | 쌍 비교가 부분적이다. 초기 배치만 같고 다시 생기는 위치는 갈린다 | 낮음 | `DESIGN.md:469-472` ("Pairing limit, stated in the report"), `:836` (R9) | no (설계는 "보고서에 적는다"고 했다. `main.tex`에서 그 문장을 찾지 못했다. `:412`는 두 세트 사이의 배치 차이만 적는다) |
| E9 | 다시 생김 때문에 군집과 powerlaw 배치가 random 쪽으로 흘러간다. 그 정도를 재지 않았다 | 중간 | `DESIGN.md:113` (F2-a "drift toward Random"), `:835` (R8 "stated in the report") | no (`:256`은 다시 생긴다고만 적는다. 분포가 흐려진다는 점은 없다) |
| E10 | 조정 seed와 평가 seed는 분리했다. 남은 문제는 둘이다. 선별 3회가 같은 조정 seed를 썼고, 8개 중 최고를 골랐다 | 중간 | T7, SW, S2가 모두 1001 ~ 1030을 쓴다 (`DECISIONS.md:64`, `:73`, `:55`). 조정에서는 powerlaw가 8개 설정 모두 음수였다 (`results/real/S2/S2_config_table.csv`, `paper_report/main.tex:807`). 평가에서는 +12.58 %다 | yes (`:436-444`, `:653`, `:807-810`, `:838`) |
| E11 | 작은 둥지 세트는 독립 재현이 아니다. 같은 seed와 같은 고정 설정이다 | 중간 | seed 2001 ~ 2050 (`paper_report/main.tex:426`). 둥지 반지름의 두 읽기 중 어느 쪽이 채점되는지 교수에게 물은 기록이 없다 (`review/steps/01_baseline.md:85`) | partly (`:401-413`은 민감도 세트라고 적는다. 교수에게 묻지 않았다는 점은 없다) |
| E12 | 붕괴 분할은 사후(post hoc)다. seed를 결과로 골랐다 | 중간 | 붕괴 선은 사전 등록에 없다 (`results/real/S3/root_cause.md:72`). 선의 계수 0.6은 S1을 보고 정했다 (`DECISIONS.md:56`, D-047) | yes (`:631-633`, `:645`, `:841`) |
| E13 | 모의실험만 했다. 실제 로봇도 잡음 있는 모의실험도 없다 | 중간 | ARGoS 실행만 있다 (`results/real/runs.csv`). 선행 연구는 모의실험의 이득이 야외에서 사라진 예를 든다 (ICRA 2019 초록, `review/steps/02_prior_work.md:145`) | no (`:615`의 "Real runs"는 모의실험 실행을 뜻한다) |
| E14 | "페로몬이 혼잡과 붕괴를 일으킨다"는 고리는 추론이다 | 중간 | 원인 메모의 주장 7, 8, 10, 14가 inference다. 주장 16은 "not shown"이다 (`results/real/S3/root_cause.md:294-303`) | partly (`:752`는 마지막 고리가 추론이라고 적는다. `:821`은 "원인을 찾았다"고 적는다) |
| E15 | 꼬리가 두꺼운 50쌍에서 백분위 [부트스트랩 구간(bootstrap interval)](#term-bootstrap)은 95 %보다 덜 덮을 수 있다 | 낮음 | 분석가의 추론이다 (`results/reviews/project_end_analyst.md:31`). 영향은 0 근처의 칸 하나, 곧 주 세트 random이다 (`:32`) | no |
| E16 | "로봇이 간 곳을 다시 탐색한다"는 전제를 재지 않았다 | 높음 | 대조군은 방문 점을 기록하지 않는다 (`DECISIONS.md:24`, D-015). 조용한 29개 seed에서 두 arm이 비긴다 (`paper_report/main.tex:646-647`) | yes (`:762-763`, `:832`) |

### B3. 주장

| ID | 주장이 증거를 넘는 곳 | 심각도 | 근거 | 보고서가 말하나 |
| --- | --- | --- | --- | --- |
| K1 | 제목과 서론의 틀은 "지도로 하는 정보 탐색"이다. 측정된 이득 경로는 페로몬 건너뛰기다. 임무(mission) 첫 문장과 맞지 않는다 | 높음 | D-085: "the result does not support the Mission's first sentence as written" (`DECISIONS.md:94`). 소유자 질문이 열려 있다 (`TASKS.md:272`). 제목은 `paper_report/main.tex:37`, 서론 첫 문단은 `:62-72` | partly (본문 `:827-829`와 `:747-752`는 인정한다. 제목, 서론 첫 문단, 그림 `:147`의 틀은 그대로다) |
| K2 | 비용 비교가 가장 유리한 상대를 앞세운다 | 중간 | 582,088은 GCFA의 3 × 3 최소 합 규칙으로 모든 칸을 훑은 값이다 (`src/source/InformedSearch/bench_visit_map.cpp:138-141`, `:171-182`). 같은 질의, 같은 칸 크기의 고운 격자는 12,321이다 (`results/real/bench/bench.csv:59`). 가정한 학생 격자 n = 12는 1,156회, 576바이트다 (`:57`). 초록, 서론, 결론은 582,088만 든다 | partly (표 `:562-568`과 `:550-552`에 세 값이 다 있다. 앞세운 문장 `:56`, `:65`, `:817`은 한 값만 든다) |
| K3 | 비용 이점은 과제 규모에서 점수와 무관하다 | 중간 | 10 m 실제 실행의 질의는 중앙값 15 ~ 16 마디다 (`paper_report/main.tex:616`). 80 m 이상은 합성 입력이다. 80 m만 판정했다 (`DECISIONS.md:21`, D-012) | yes (`:615-626`, `:840`) |
| K4 | "No distribution was worse"는 규칙의 단어다. 손해가 없다는 뜻이 아니다 | 낮음 | 구간 하단이 −3.18 % (주 세트 군집), −8.55 % (작은 둥지 powerlaw)다. 작은 둥지 powerlaw의 점 추정은 −1.14 %다 (`results/real/S3/improvement.csv`, `results/real/S4/improvement.csv`) | partly (숫자는 표 `:487-497`에 있다. 문장 `:466`, `:819-820`은 풀어 쓰지 않는다) |
| K5 | "개선되지 않은 칸마다 원인을 찾았다"는 표현이 세다 | 중간 | 원인은 사후 분할과 추론에 기댄다 (E12, E14). 작은 둥지 군집의 건강한 seed가 왜 양수인지는 "not shown"이다 (`results/real/S3/root_cause.md:303`) | partly (`:631-635`는 사후와 추론을 표시한다. 결론 `:821`은 "cause that we traced"라고 적는다) |
| K6 | powerlaw +12.58 %는 지도의 일반 효과가 아니다 | 중간 | 붕괴가 없는 34개 seed에서는 −2.15개다. 조정 seed에서는 −2.83개다. 대조군 붕괴가 조정 30개 중 3개, 평가 50개 중 14개다 (Fisher p 0.089) (`results/real/S4/sensitivity_note.md:46`, `paper_report/main.tex:708-711`) | yes (`:711`) |
| K7 | 메모리 이점은 방문 면적이 좁을 때만 크다 | 낮음 | 80 m: 방문 22.1603 %, 157,456 대 524,288바이트. 40 m: 방문 83.606 %, 109,328 대 131,072바이트 (`results/real/bench/G1_verdict.json` `line3_candidates`) | partly (`:546-547`은 80 m 값만 든다. `:576`은 방문 면적을 고정했다고 적는다) |

### B4. 재현성과 엔지니어링

보고서는 과제 보고서라서 이 묶음을 다루지 않는다. 그래서 모두 no다.

| ID | 한계 | 심각도 | 근거 | 보고서가 말하나 |
| --- | --- | --- | --- | --- |
| R1 | 실행 폴더가 저장소에 없다. 원인 메모의 일부 숫자는 그 폴더에서 온다 | 중간 | `runs/`와 `vendor/`는 git 무시다 (`PLAN.md:60`). 도착률과 전환 횟수는 `runs/*/queries.csv`와 매니페스트에서 읽는다 (`DECISIONS.md:95`, D-086) | no |
| R2 | 판정 파일의 코드 해시가 현재 도구와 맞지 않는다 | 중간 | `analyze_figures_sha256` 불일치 (`STATUS.md:153`). `analyze.py` 해시 불일치. 바이트 동일 재현은 커밋 `f5af006`에서만 성립한다 (`CHANGELOG.md:24`) | no |
| R3 | 분석 도구가 첫 S3 실행이 시작된 뒤에 git에 들어왔다 | 중간 | `CHANGELOG.md:23`. S4 매니페스트 300개가 모두 `tools_dirty` 1이다 (같은 줄) | no |
| R4 | [사전 등록(pre-registration)](#term-prereg) 파일 2개가 둘째 커밋에서 고쳐졌다 | 낮음 | T7과 S2. 모든 수정은 그 세트의 첫 실행 전이다 (`DECISIONS.md:83`, `:91`) | no |
| R5 | 이정표 M5가 열려 있다. S5는 돌지도 않았고 "skipped" 기록도 없다 | 낮음 | 기한 2026-11-27 (`DECISIONS.md:90`, D-081). `TASKS.md:263`, `:276`. `PLAN.md:80`. M5 게이트 로그가 없다 (`TASKS.md:279`) | no |
| R6 | 원인 메모에 손 계산이 섞여 있다. "pending" 칸이 남아 있다 | 낮음 | "Hand arithmetic: no shell was used" (`results/real/S3/root_cause.md:20`). 스크립트의 JSON이 우선한다고 적혀 있다 (`:21`). `rq2_query_cost.md`의 pending 상태는 두 기록이 다르다 (`TASKS.md:296` 대 `STATUS.md:149`) | no |
| R7 | 낡은 기록이 남아 있다 | 낮음 | `README.md:3`이 `../docs/`를 가리킨다. `CHANGELOG.md:12`의 "no ARGoS run yet". 설계 본문의 낡은 줄 (`TASKS.md:293`) | no |
| R8 | 자동 시험이 없다. 동작은 동등성 검사와 변이 검사로만 확인했다 | 낮음 | 격자 A와 쿼드트리 B가 21개 줄에서 같다 (`results/reviews/project_end_analyst.md:134`). 변이 5개 중 5개가 잡혔다 (`STATUS.md:135`). 저장소 규칙이 시험 작성을 멈춰 두었다 | no |
| R9 | 모든 실행이 로컬 기계 하나에서 돌았다. 다른 환경에서 다시 돌린 기록은 없다. 최종 페이지는 상위 저장소 안에서만 빌드된다 | 낮음 | `DECISIONS.md:11` (D-002). `TASKS.md:284` (E12). 폴더 이동 뒤 다시 빌드했고 연기 시험 3회가 옛 값과 같았다 (`STATUS.md:151`) | no |

보고서 인정 합계 (B1 ~ B4, 42행):

| 묶음 | 행 | yes | partly | no |
| --- | --- | --- | --- | --- |
| B1 방법 | 10 | 3 | 5 | 2 |
| B2 실험 | 16 | 8 | 4 | 4 |
| B3 주장 | 7 | 2 | 5 | 0 |
| B4 재현성 | 9 | 0 | 0 | 9 |
| 합 | 42 | 13 | 14 | 15 |

## C. 상위 8개 한계

| 순위 | 한계 (ID) | 심각도 | 보고서가 말하나 | 보고서에서 고칠 것 | 새 실행이 필요한 것 |
| --- | --- | --- | --- | --- | --- |
| 1 | 이득의 원인이 갈리지 않았다. 지도인가, 페로몬 건너뛰기인가 (E1, M2) | 높음 | yes | 없음. 이미 적었다 | 필요하다. D절 P1, P2 |
| 2 | 제목과 서론의 틀이 측정된 기전과 다르다. 임무 문장과 어긋난다 (K1) | 높음 | partly | 제목이나 서론 첫 문단에 "이득 경로는 페로몬 건너뛰기"를 올린다. 임무 문장은 소유자만 고친다 | 없음 |
| 3 | 이득이 대조군 붕괴 seed와 둥지 설정에 달려 있다 (E5, K6) | 높음 | yes | 없음. 이미 적었다 | 일반화하려면 필요하다. D절 P4 |
| 4 | 대조군 매개변수 세트가 과제 설정에 맞춘 것이 아니다 (E6) | 높음 | partly | 세트의 출처 (5 × 5 m, 자원 64개, 로봇 2대)를 한 줄로 적는다. 붕괴가 그 세트의 부작용일 수 있다고 적는다 | 가리려면 필요하다. D절 P5 |
| 5 | 주 세트 군집 분포가 "not resolved"다 (E2) | 높음 | yes | 없음. 이미 적었다 | 필요하다. D절 P4 |
| 6 | 지도 목표가 방향이다. 재탐색 전제를 재지 않았다 (M1, E16) | 높음 | yes | 없음. 이미 적었다 | 필요하다. D절 P3 |
| 7 | 비용 비교가 582,088을 앞세운다. 같은 질의의 격자는 12,321이다 (K2) | 중간 | partly | 초록과 서론에 12,321과 n = 12 격자의 1,156을 함께 적는다 | 없음 |
| 8 | 모의실험만 했고 위치 잡음이 0이다 (E13, M4) | 중간 | no | 한계 목록에 한 줄을 더한다 | 선택. D절 P6 |

- 순위 기준: 주 주장 ("지도가 수집량을 늘린다")을 흔드는 정도가 먼저다. 그다음이 과제 요구 (3개 분포, 원본 대비)다.
- 9위 후보: 다중 비교와 random 경계 (E3, E4). 보고서 수정으로 닫힌다. random의 Holm 값 0.201을 본문에 올리면 된다.

## D. 제안 실행 (실행하지 않았다)

- 아래는 제안이다. 이 단계에서 아무것도 돌리지 않았다.
- 모두 기준을 실행 전에 파일로 적어야 한다. 실행은 소유자나 메인 세션이 정한다.

| ID | 무엇 | 닫는 한계 | 형태 | 출처 |
| --- | --- | --- | --- | --- |
| P1 | 제거 실험: 지도 기억을 끈 arm (`TStale` 1)과 예약을 줄인 arm (`RRes` 0). 고정 arm과 비교 | E1, M3, M7 | 코드 변경 없음. `prereg/S5_ablation.json`과 D-행이 먼저다 | `results/reviews/project_end_architect.md` §3.2 후보 1, `TASKS.md:290` |
| P2 | 지도 없는 우회 arm: 추첨은 페로몬을 건너뛰되 목표는 기준 코드의 무작위 벽 점 | E1, M2, K1 | 코드 약 10줄. 불변성 검사를 다시 돌린다 | 같은 파일 후보 2, `TASKS.md:291` |
| P3 | 대조군의 재탐색 비율 측정 | E16, M1 | 대조군에 방문 점 기록 추가. 스키마 변경이라 모의 단계로 돌아간다 | 같은 파일 후보 3, `TASKS.md:292` |
| P4 | 새 seed 블록으로 주 세트 재현. 쌍 수는 S3의 쌍 차이 표준편차로 실행 전에 정한다 | E2, E5, E11 | 새 사전 등록. 2001 ~ 2050을 다시 쓰지 않는다 (검토자 제안) | `results/real/S3/improvement.csv` `detectable_diff` |
| P5 | 대조군 매개변수 민감도: 군집 분포에 16 × 16 세트를 쓴 세트, 또는 두 arm에 같은 예산으로 조정 | E6 | 설계가 선택 항목으로 적어 둔 것이다 | `DESIGN.md:130`, `:135`, `:146` |
| P6 | 위치 잡음을 켠 민감도 세트 (두 arm 모두) | E13, M4 | 실험 파일의 `PositionNoiseStdev`만 바꾼다 | 검토자 제안 |

- P1과 P2에 대해 설계 검토는 seed 2001 ~ 2050을 다시 쓰자고 적는다 (`results/reviews/project_end_architect.md` §3.2).
- 검토자 의견: 같은 seed를 쓰면 S3와 독립인 증거가 아니다. 새 블록이 더 낫다 (추론).

## 확인 못함 (모음)

| 항목 | 이유 |
| --- | --- |
| 실제 10 m 실행에서 지도가 얼마나 포화하는가 (M3) | 주 세트의 `fallback_random` 비율을 저장된 메모에서 찾지 못했다. 연기 시험에서는 561회 중 0회다 (`results/reviews/SMK_diagnosis.md:210`). `runs.csv`를 직접 세지 않았다 |
| 붕괴가 대조군 매개변수 세트 탓인가 (E6) | 다른 세트로 돈 실행이 없다. 검토자 추론이다 |
| 다시 생김으로 분포가 얼마나 흐려지는가 (E9) | 실행 끝의 자원 배치를 본 분석이 없다 |
| CPFA 논문의 저자 진술 한계 (A.1) | 저장소 조사도 "Not read"다. 이 단계에서 논문을 다시 읽지 않았다 |
| ARPC, MDBSA, MPFA의 쪽 번호 | Step 2가 읽은 것을 옮겼다. 이 단계에서 다시 열지 않았다 |
| GCFA p. 4, 5, 8 | 이 단계에서는 p. 3, 6, 7만 다시 읽었다 |
| `root_cause_numbers.json`의 값 | 보고서와 메모가 옮긴 값을 인용했다. JSON을 직접 열어 대조하지 않았다 |
| `results/reviews/project_end_architect.md`의 줄 번호 | 절과 표 번호로만 인용했다 |
| "보고서가 말하나"의 no 판정 | `main.tex` 40 ~ 924줄 읽기와 낱말 검색 (noise, simulat, stream, respawn)에 기댄다. 그림 안 글자는 보지 않았다 |
| 교수의 답 (둥지 반지름, 매개변수 세트, 다시 생김) | 질문 목록만 있다 (`review/steps/01_baseline.md:85`) |
| 저장소 규칙의 시험 중단이 이 프로젝트에 어떻게 적용됐는가 (R8) | `src/`와 `tools/`에 시험 파일이 있는지 세지 않았다 |

## 용어 부록

<a id="terms"></a>

- <a id="term-cpfa"></a>중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA): 로봇이 중앙 둥지에서 나가 자원을 찾고 둥지로 가져오는 개미 모방 알고리즘. 과제의 기준선이다.
- <a id="term-mpfa"></a>다중 장소 채집 알고리즘(multiple-place foraging algorithm, MPFA): 둥지를 여러 개 두는 방법.
- <a id="term-mdbsa"></a>다중 분산 양방향 나선 알고리즘(Multiple-Distributed Bidirectional Spiral Algorithm, MDBSA): 경기장을 영역으로 나누고 영역마다 나선 경로를 주는 방법.
- <a id="term-gcfa"></a>격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA): 칸마다 방문 횟수를 세는 격자를 쓰는 방법. 교수가 준 석사생 논문이다.
- <a id="term-arpc"></a>적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC): 방문 점을 군집으로 묶고 그 밖으로 로봇을 보내는 방법.
- <a id="term-ddsa"></a>분산 결정적 나선 알고리즘(distributed deterministic spiral algorithm, DDSA): 로봇이 미리 짠 나선 경로를 따라 탐색하는 방법. 위 표에서는 약어 DDSA로 적었다.
- <a id="term-quadtree"></a>영역 쿼드트리(region quadtree): 정사각형을 4등분하며 나누는 나무 구조. 이 프로젝트의 방문 지도다.
- <a id="term-reservation"></a>예약(reservation): 서버가 한 로봇에게 준 칸을 일정 시간 다른 로봇에게 주지 않는 것.
- <a id="term-pheromone"></a>페로몬(pheromone): 자원이 많은 곳을 다른 로봇에게 알리는 가상 표시. 서버가 지점 목록으로 나눠 준다.
- <a id="term-collapse"></a>붕괴(collapse): 한 실행의 수집량이 정한 선 아래로 떨어진 경우. 선은 페로몬을 안 쓴 대조군 평균의 0.6배다. 사후에 정한 선이다.
- <a id="term-ablation"></a>제거 실험(ablation): 부품 하나를 빼고 효과가 어디서 오는지 보는 실험.
- <a id="term-baseline"></a>기준선(baseline): 비교의 바탕이 되는 원본 방법. 여기서는 교수 코드의 CPFA다.
- <a id="term-prereg"></a>사전 등록(pre-registration): 실행 전에 판정 기준을 파일로 적어 커밋하는 것.
- <a id="term-bootstrap"></a>부트스트랩 구간(bootstrap interval): 표본을 다시 뽑아 얻는 신뢰 구간. 주 세트와 작은 둥지 세트는 쌍 부트스트랩 95 % 구간으로 판정한다.
- <a id="term-rq"></a>연구 질문(research question, RQ): 작업이 답해야 하는 질문. `RQ.md`에 있다.
- <a id="term-posthoc"></a>사후(post hoc): 결과를 본 뒤에 정한 분석. 판정을 바꾸지 못한다.
- <a id="term-halo"></a>후광(halo): 자원을 집은 곳 둘레의 자기 방문 기록을 버리는 장치. 반지름은 0.6 m다.
- <a id="term-seed"></a>seed: 난수 초기값. 같은 seed의 두 arm을 쌍으로 비교한다.
- <a id="term-arm"></a>arm: 비교하는 한쪽 조건. 대조군 `cpfa`와 지도 arm `qmap`이 있다.
- <a id="term-invariance"></a>불변성(invariance): 스위치를 끄면 원본 코드와 결과가 같다는 성질.
- <a id="term-smoke"></a>연기 시험(smoke run): 1 seed로 돌아가는지만 보는 짧은 실행. 주장에는 쓰지 않는다.
- <a id="term-manifest"></a>매니페스트(manifest): 실행 하나의 설정, 코드 해시, 결과를 적은 파일.
- <a id="term-mission"></a>임무(mission): 프로젝트가 왜 있는지를 적은 한 줄. 소유자만 고친다.
- <a id="term-holm"></a>Holm 보정(Holm adjustment): 여러 검정을 함께 볼 때 p 값을 키워 잘못된 발견을 줄이는 방법.
