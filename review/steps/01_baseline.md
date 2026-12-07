# Step 1 of 8: 기준선(baseline)

- 작성일: 2026-12-08. 읽기 전용 검토다. 빌드와 실행은 하지 않았다.
- 프로젝트 루트: `/Users/tio/Documents/mscs_utrgv/mscs_utrgv_cs6371_robot/submodule_project`. 아래 경로는 모두 이 루트 기준이다.
- 숫자는 저장된 파일에서 읽었다. 각 숫자 옆에 경로를 붙였다.
- 이 파일은 해석하지 않는다. 판정 단어는 저장된 파일의 단어 그대로다.
- 용어 풀이는 맨 끝 [용어 부록](#terms)에 있다.

## 결론 먼저

- 과제 문서는 3쪽이다. 보고서, 보고서 형식, 쪽수 제한, 발표, 마감일을 **하나도 적지 않았다**.
- 과제가 요구하는 것은 3가지다. 알고리즘 구현, 3개 분포 평가, 원본 [CPFA](#term-cpfa) 대비 비교와 그림.
- 프로젝트는 [영역 쿼드트리(region quadtree)](#term-quadtree) 방문 지도를 만들었다. 실험 세트 10개, 실제 실행 2,015회가 저장돼 있다 (`results/real/runs.csv`).
- 현재 보고서 PDF는 11쪽이다 (`paper_report/main.log:940`, `pdfinfo` Pages 11).

```
과제 PDF (3쪽)
   │  요구: 구현 + 3분포 × 50회 평가 + 원본 대비 % 개선 + 상자 그림
   ▼
프로젝트 (M1 → M5)
   M1 모의(mock) ─► M2 기준선 ─► M3 지도 + 비용 시험 ─► M4 조정 ─► M5 평가 + 보고서
   PASS            PASS          PASS                   PASS        열림 (PLAN.md 기준)
   ▼
산출물: 보고서 11쪽, 슬라이드 14장, 사이트 페이지 10개, 최종 결과 페이지 1개
```

## A. 과제 요구사항

출처: `docs/Autonomous_Mobile_Robot_Programming_Final Project 2.pdf` (3쪽, 전부 읽음).

### A.1 과제가 적은 요구 (체크리스트)

| 번호 | 요구 | 과제 원문 (짧게) | 쪽 |
| --- | --- | --- | --- |
| 1 | 배점 | "Final Project 2: Informed Search for Foraging Robot Swarms (100 pts)" | p. 1 |
| 2 | 풀 문제 | "Some other locations are never visited. ... how can robots find them quickly?" | p. 2 |
| 3 | 비용 문제의 예 | 로봇 200대, 로봇당 위치 100개, 왕복 20회, 합 400,000개. "The computation cost is very high." | p. 2 |
| 4 | 목표 | "find an efficient way to organize the number of locations. So, the server can find an unvisited location or region more efficiently." | p. 2 |
| 5 | 선행 방법의 한계 | "the grid map has a limitation when the search arena is large. The cell/region in the grid is large when the arena is large" | p. 2 |
| 6 | 힌트 1 (선택) | "cluster the locations more efficiently than grids. Clusters can be of different sizes" | p. 2 |
| 7 | 힌트 2 (선택) | "reduce the number of recorded locations, but still distinguish between visited and unvisited locations/regions" | p. 2 |
| 8 | 과제 1: 구현 | "implement the algorithm to organize the locations efficiently. You can also think about other methods to improve the search strategy. This is the ultimate goal." | p. 2 |
| 9 | 과제 2: 평가 | "Evaluate the foraging performance in the three resource distributions (Random, Powerlaw, and Clustered)." | p. 2 |
| 10 | 실험 설정 (Table 1) | 아래 A.2 표 | p. 3 |
| 11 | 과제 3: 비교와 그림 | "compare your algorithm with the original CPFA algorithm and plot the data." | p. 3 |
| 12 | 그림 형식 (권장) | "You can plot the results of the three distributions in a box plot. The data for each box plot is from 50 runs." | p. 3 |
| 13 | 개선율 보고 (필수) | "report the improvement. Please show me the percentage improvement in the collected resources." | p. 3 |
| 14 | 채점 방식 | "I will compare your foraging scores to those of other teams. The team that has a higher score will get a higher grade." | p. 3 |
| 15 | 기준 코드 | "https://github.com/MARSLab-UTRGV/Collision_Free_CPFA/tree/main" | p. 3 |
| 16 | 참고 영상 | "Multiple Place Foraging Algorithm: https://www.youtube.com/watch?v=CoRMhYpC9gw" | p. 3 |

### A.2 실험 설정 (과제 Table 1, p. 3)

| 항목 | 값 |
| --- | --- |
| 경기장 크기 (m) | 10 * 10 |
| 수집 구역 반지름 (m) | 0.25 |
| 자원 수 | 256 |
| 자원 분포 | Random, Powerlaw, Clustered |
| 로봇 수 | 24 |
| 채집 시간 (분) | 12 |
| 분포당 실행 수 | 50 |

### A.3 과제가 적지 않은 것 (명시)

| 항목 | 과제 PDF에 있나 | 저장소에서 온 값 (과제 값 아님) |
| --- | --- | --- |
| 보고서 제출 요구 | **없음**. "report the improvement", "show me", "plot"만 있다 (p. 3) | D-088이 영어 LaTeX 보고서를 제출 형태로 정했다 (`DECISIONS.md:97`) |
| 보고서 형식 (양식, 단 수, 글꼴) | **없음** | `paper_report/main.tex:4` `10pt,twocolumn` |
| **쪽수 제한** | **없음. 과제는 쪽수를 말하지 않는다** | 현재 11쪽 (`paper_report/main.log:940`) |
| 발표 | **없음** | 발표 기간 "2026-11-30 to 12-11"은 저장소 루트 `CLAUDE.md` 소유자 규칙과 `DECISIONS.md:90` (D-081)에 있다. "10 to 12 minute talk"는 `DECISIONS.md:99` (D-090)에 있다. 둘 다 과제 PDF에는 근거가 없다 |
| 마감일 | **없음** | 위와 같다. 보고서 참고문헌도 "Course handout, CSCI 6371, undated"라고 적는다 (`paper_report/main.tex:869`) |
| 코드 제출 형식 | **없음** | 없음 |
| 팀 구성 | "other teams"라는 말만 있다 (p. 3). 팀 크기 규정은 없다 | 보고서 저자는 1명이다 (`paper_report/main.tex:38`) |
| 참고문헌 [1]의 목록 | **없음**. p. 1이 "[1]"을 인용하지만 PDF에 문헌 목록이 없다 | 없음 |

### A.4 과제 문구의 해석이 갈리는 곳 (저장소 기록, 판단 없음)

| 문구 | 저장소의 처리 | 근거 |
| --- | --- | --- |
| 수집 구역 반지름 0.25 m | 읽기 2개를 모두 실행했다. XML 값 0.25 (실효 0.456 m) = 주 세트 S3. 실효 0.25 m (XML 0.137) = 민감도 세트 S4 | `DECISIONS.md:15` (D-006), `DESIGN.md:84` (F1) |
| 자원 256개 | 집으면 다시 생기는 기준 코드 동작을 두 arm 모두 유지 | `DECISIONS.md:16` (D-007), `DESIGN.md:107` (F2) |
| "original CPFA"의 매개변수 | 10x10 XML의 한 세트를 3개 분포와 두 arm에 썼다 | `DECISIONS.md:17` (D-008), `DESIGN.md:121` (F3) |
| 조정의 공정성 | 새 방법의 매개변수만 조정. CPFA 값 7개는 고정 | `DECISIONS.md:18` (D-009), `DESIGN.md:138` (F4) |
| 교수에게 물을 질문 | 답을 받은 기록은 찾지 못했다. **확인 못함** (질문 목록만 있다) | `DESIGN.md:869`, `research/applied_vs_not.md:291`, `research/baseline_code_map.md:481-483` |

## B. 지도 교수 단서

Step 2가 검색할 단서다. 과제 PDF에는 교수 이름이 없다. "I", "my MS students", "my CPFA algorithm"만 있다.

### B.1 과제 PDF 안

| 단서 | 원문 | 쪽 | 상태 |
| --- | --- | --- | --- |
| CPFA 원 논문 | "inspired by the foraging behavior of ant colonies [1]" | p. 1 | [1]의 서지 없음. 저장소는 Hecker and Moses 2015로 읽는다 (`paper_report/main.tex:870`) |
| 공유한 석사생 논문 | "I shared one of my MS students' papers with you. He demonstrates a grid-based method" | p. 2 | **확인 못함**. `docs/`에 그 논문 파일이 없다. 아래 B.2 첫 행 참고 |
| 기준 코드 | `MARSLab-UTRGV/Collision_Free_CPFA` | p. 3 | 고정 커밋 `9480f2e` (`README.md:4`) |
| 영상 | Multiple Place Foraging Algorithm (YouTube `CoRMhYpC9gw`) | p. 3 | 영상 내용은 보지 않았다 |

### B.2 저장소 안 (file:line)

| 단서 | 위치 | 메모 |
| --- | --- | --- |
| 석사생 격자 논문 = GCFA라는 추정 | `research/informed_search_survey.md:42-55`, `:148` | 저장소의 추정이다. `research/informed_search_survey.md:163`은 "Is it the paper he shared?"를 아직 묻는다 |
| 교수 이름과 연구실 | `research/lu_papers_p2.md:1` "Prof. Qi (Luki) Lu and MARS lab papers" | 논문 12편 (검증 4, 부분 8), `research/lu_papers_p2.md:12` |
| [GCFA](#term-gcfa): Gonzalez, Gao, Zhang, Lu. arXiv 2605.21947 | `research/lu_papers_p2.md:26-40`, `paper_report/main.tex:873` | 검증됨이라고 적혀 있다 |
| Gonzalez, Lu. "ANT-2025" 격자 논문 | `research/lu_papers_p2.md:42-51`, `paper_report/main.tex:874` | "Not found and not read" |
| [ARPC](#term-arpc): Pena-Caballero, Tarawneh, Lu. arXiv 2608.16822 | `research/lu_papers_p2.md:53-67`, `paper_report/main.tex:875` | 검증됨이라고 적혀 있다 |
| CPFA: Hecker and Moses 2015 | `research/lu_papers_p2.md:69-83`, `paper_report/main.tex:870` | 일부 쪽만 읽음 |
| [MDBSA](#term-mdbsa): Lu and Luna, CRV 2023 | `research/lu_papers_p2.md:85-100`, `paper_report/main.tex:876` | 검증됨이라고 적혀 있다 |
| [MPFA](#term-mpfa): Lu, Moses, Hecker 2016 | `research/lu_papers_p2.md:102`, `paper_report/main.tex:871` | 보고서에 단검표(†)가 붙어 있다 |
| Dynamic depots: Lu, Hecker, Moses 2018 | `paper_report/main.tex:872`, `check/access-needed.md` 1번 | 본문 못 구함 (Springer 로그인) |
| 그 밖의 박사 계열 논문 | `research/lu_papers_p2.md:116` | 초록이나 기록만 |
| 못 구한 논문 3편 | `check/access-needed.md` | Lu 2018, Lu 외 ICRA 2019, Lu 박사 논문 2019. "Obtained: None yet" |
| 적용한 것과 안 한 것 | `research/applied_vs_not.md:1` (266줄) | 교수 논문 대 우리 설계 |
| 교수 코드 지도 | `research/baseline_code_map.md:3` | 기준 코드의 파일과 줄 |
| 교수 힌트 3개 | `research/informed_search_survey.md:25-27` | 과제 p. 2의 재진술 |
| 옮겨진 선행 조사 | `x_deprecated/research/lu_qi.md`, `x_deprecated/deprecated_01_pheromone/research/lu_lineage.md` | `research/lu_papers_p2.md:6`이 인용한다. D-087이 옮겼다. 이 Step에서는 열지 않았다 |
| 설계 문서의 교수 언급 | `DESIGN.md:10`, `:80`, `:105`, `:285`, `:296`, `:310`, `:312`, `:504`, `:869` | 과제 재진술과 질문 |
| 보고서의 교수 언급 | `paper_report/main.tex:176`, `:389` | 석사생 격자, vendor arm |
| 결정 기록의 교수 언급 | `DECISIONS.md:12` (D-003), `:15` (D-006), `:16` (D-007), `:21` (D-012), `:93` (D-084), `:97` (D-088) | 채점 방식, 둥지 반지름, 80 m 예시, 영어 보고서 |
| 진행 기록의 논문 조사 | `STATUS.md:26` | "lu_papers_p2.md, 12 papers (4 verified); 3 papers to obtain" |
| 기준 코드의 README | `vendor/Collision_Free_CPFA/README*` (git 무시 폴더) | 논문 인용은 찾지 못했다 (`grep`). 7줄이 CPFA와 유전 알고리즘을 설명한다. 11줄에 "Matthew Fricke", 98줄에 "moses_cluster"가 있다 |
| 논문 PDF 사본 | 없음 | 루트 아래 PDF는 과제 1개와 보고서 3개뿐이다 (`find`, `x_*`와 `.venv` 제외) |

## C. 프로젝트 지도

### C.1 임무(mission)와 비전(vision)

| 줄 | 내용 (원문) | 출처 |
| --- | --- | --- |
| 임무(mission) | "Find ground no robot has searched, so the swarm collects more in 12 minutes. Keep server cost small as swarms and arenas grow." | `PLAN.md:9`, D-003 |
| 비전(vision) | "One page shows 3-distribution box plots with % improvement over original CPFA and its interval. A query-cost vs arena-size chart sits beside the student grid. Each failure has a cause." | `PLAN.md:10`, D-004 |
| 결정권 | 소유자가 Fable에게 위임했다. 모든 선택은 `DECISIONS.md`에 적는다 | `DECISIONS.md:6` |
| 열린 소유자 질문 | 측정된 이득은 페로몬 분기를 건너뛴 데서 온다. 임무 첫 문장을 그대로 지지하지 않는다 | `DECISIONS.md:94` (D-085), `TASKS.md:272` |

### C.2 목표와 연구 질문(research question, RQ)

| ID | 내용 | 저장된 상태 | 근거 파일 |
| --- | --- | --- | --- |
| G1 | 80 m, 400,000점에서 옵션 B의 질의당 연산 중앙값이 평면 목록의 1 % 이하이고 학생 격자보다 낮다 | MET | `PLAN.md:16-17`, `results/real/bench/G1_verdict.json` |
| G2 | 평가 실행 300회와 분포별 개선 표 | MET | `PLAN.md:18-19`, `results/real/S3/verdict.json` |
| G3 | 커밋된 `verdict.json`과, 개선이 확인되지 않은 분포마다 원인 메모 | MET | `PLAN.md:20-21`, `results/real/S3/root_cause.md` |
| RQ1 | 지도 기반 목표 지정이 분포별 12분 수집량을 바꾸는가 | partly answered | `RQ.md:8` |
| RQ2 | 질의 비용은 방문 면적을 따르는가, 경기장 크기를 따르는가 | partly answered | `RQ.md:9`, `results/real/final/rq2_query_cost.md` |
| RQ3 | 효과는 목표 선택에서 오는가, 출발 규칙 변경에서 오는가 | open (D-081로 미룸) | `RQ.md:10` |

### C.3 방법 5줄

1. 서버가 방문한 땅을 [영역 쿼드트리](#term-quadtree)에 저장한다. 마디마다 가용성 요약을 둔다 (`paper_report/main.tex:48`, D-010).
2. 서버는 가장 가까운 가용 칸을 탐색 목표로 돌려준다. 그 칸을 [예약(reservation)](#term-reservation)한다 (`paper_report/main.tex:49`, D-036).
3. 대안인 옵션 A(고운 균일 격자)는 같은 인터페이스 뒤에 남아 있다. 옵션 C(원판 군집)는 고르지 않았다 (`DECISIONS.md:19`, `DESIGN.md:208-294`).
4. 고정된 설정은 `qmap-s2c07`이다. `SwitchWithin` 1000, `RHalo` 0.6, `QMap` 0.5, `TRes` 60 (`DECISIONS.md:80`, `prereg/frozen_qmap.json`).
5. 만든 대로의 동작: 지도 목표는 도착지가 아니라 방향이다. 주 세트에서 지도 출발의 97 %가 도착 전에 탐색으로 바뀐다 (`DESIGN.md:15`, `paper_report/main.tex:57`).

### C.4 기준선 대 "ours"

| arm | 뜻 | 출처 |
| --- | --- | --- |
| `vendor` | 교수 코드 그대로. 커밋 `9480f2e`. 수정 금지 | `README.md:4`, `PLAN.md:13` |
| `cpfa` (대조군) | 우리 빌드, 스위치 끔 (`InformedSearch="0"`). S0 통과 뒤 vendor를 대신한다 | `DESIGN.md:545`, `PLAN.md:14` |
| `qmap` (ours) | 우리 빌드, 스위치 켬, 고정 설정 `qmap-s2c07` | `prereg/frozen_qmap.json`, D-071 |

`patches/ours.diff` 요약 (2,207줄. `diffstat`: 15개 파일, 1,976줄 추가, 4줄 삭제):

| 묶음 | 파일 | 변경 줄 (추가 + 삭제) |
| --- | --- | --- |
| 새 라이브러리 `InformedSearch/` | `visit_map.h` 202, `visit_map.cpp` 338 (격자 A와 쿼드트리 B) | 540 |
| | `bench_visit_map.cpp` (비용 시험) | 447 |
| | `run_logger.h` 134, `informed_params.h` 92, `sha256.h` 80, `spiral_path.h` 58, `CMakeLists.txt` 16 | 380 |
| CPFA 제어기 연결 | `CPFA_controller_informed.cpp` (새 파일) | 320 |
| | `CPFA_controller.cpp` 74, `CPFA_controller.h` 51 | 125 |
| 루프 함수 | `CPFA_loop_functions.cpp` 129, `CPFA_loop_functions.h` 34 | 163 |
| 빌드 | `CMakeLists.txt` 1, `CPFA/CMakeLists.txt` 4 | 5 |

- 삭제 4줄은 공백 3줄과 CMake 링크 줄 1개라고 적혀 있다 (`CHANGELOG.md:30`).
- 추가된 난수 줄 3개는 모두 `if(InformedSearch)` 안에 있다고 적혀 있다 (`CHANGELOG.md:30`).
- 코드 버전은 v1에서 v6까지다. S2, S3, S4는 v6으로 돌았다 (`CHANGELOG.md:7-12`).

### C.5 이정표(milestone) M1–M5

| ID | 내용 | 기한 | 저장된 상태 | 게이트 파일 |
| --- | --- | --- | --- | --- |
| M1 | MVP1 모양. 모의 데이터로 끝에서 끝까지 | 2026-11-14 | 닫힘 2026-11-16. 접근 1, cycle 1 PASS. 접근 0은 K1로 중단 (D-042) | `results/reviews/M1_gate.md` |
| M2 | MVP2 기준선 조각. 불변성, 여유(headroom), S1 잡음, 90회 | 2026-11-18 | 닫힘 2026-11-16. cycle 2/2 PASS | `results/reviews/M2_gate.md` |
| M3 | MVP3 지도와 비용 시험, `qmap` 연기 시험(smoke) | 2026-11-21 | 닫힘 2026-11-17. cycle 2/2 PASS | `results/reviews/M3_gate.md` |
| M4 | S2 조정 (630회, D-070), 고정, S3와 S4 사전 등록 | 2026-11-23 | 닫힘 2026-11-17. cycle 2/2 PASS | `results/reviews/M4_gate.md` |
| M5 | S3 (300), S4 (300), S5는 시간이 되면, 판정, 보고서 | 2026-11-27 | **열림**. cycle 1/2, recovery 0/2 | 게이트 로그 없음 (`TASKS.md:279`, E7) |

출처: `PLAN.md:24-31`, `PLAN.md:79-81`.

M5에 대해 확인한 사실:

- `TASKS.md:263`의 M5-05 (S5 제거 실험)는 `[ ]`로 열려 있다.
- `prereg/S5_ablation.json`은 없다 (`prereg/` 목록). `runs/S5`도 없다.
- D-081의 기한 2026-11-27은 지났다. "skipped" 기록은 `STATUS.md`에서 찾지 못했다. **확인 못함**: M5가 닫혔는지.
- 프로젝트 종료 검토는 끝났다. reviewer PASS, blocking 0, non-blocking 17 (`STATUS.md:145`, `results/reviews/project_end_reviewer.md`).
- `PLAN.md`의 현재 상태 줄은 2026-11-17 날짜다. `STATUS.md`는 2026-12-08까지 이어진다 (`STATUS.md:150-154`).
- `README.md:3`은 과제를 `../docs/`로 가리킨다. 실제 위치는 `docs/`다 (D-087 이동 뒤).

## D. 실험 목록

- 실행 수는 `results/real/runs.csv` (2,016줄, 머리줄 포함)의 `set` 열을 세어 얻었다. 합은 2,015회다.
- 모의(mock) 실행은 `results/mock/runs.csv` (429줄, 머리줄 포함)이다.
- "판정 단어"는 파일에 적힌 단어다. 키가 없으면 "판정 단어 없음"이라고 썼다.

### D.1 실행 세트

| ID | 무엇 | 실행 수 | [사전 등록(pre-registration)](#term-prereg) | 실행 폴더 | 판정 파일 | 판정 단어 (파일 그대로) | 결정 행 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M1 mock | 모의 데이터로 전체 흐름 시험 | 428 | `prereg/S3_eval_MOCK.json`, `prereg/S1_headroom_MOCK.json` | `mock/runs/` | `results/mock/S3/verdict_MOCK.json`, `results/mock/mvp1/gate_log.txt` | 게이트 PASS (`results/reviews/M1_gate.md`) | D-038, D-039, D-042 |
| S0det | 결정성(determinism). 같은 실행 2회 | 2 | `prereg/S0_invariance.json` | `runs/S0det/` | `results/real/mvp2/gate_log.txt:170`, `results/real/mvp2/stage_2_determinism.html` | "PASS determinism" (`gate_log.txt:170`). 전용 JSON 판정 파일은 없다 | D-031 |
| S0 | [불변성(invariance)](#term-invariance). 스위치 끔 = vendor | 30 | `prereg/S0_invariance.json` | `runs/S0/` | `results/real/S0/invariance.json` | 판정 단어 없음. `pairs_equal` 15, `pairs_total` 15 | D-031 |
| S1 | 여유(headroom)와 기준선 잡음. `cpfa`만 | 90 | `prereg/S1_headroom.json` | `runs/S1/` | `results/real/S1/headroom.json`, `results/real/S1/headroom_prereg_rule.json` | 판정 단어 없음. `table_8` 규칙 `no_listed_action`. 사전 등록 규칙에서 powerlaw는 `not_evaluated` (`STATUS.md:82`) | D-031, D-043, D-044, D-045 |
| bench (G1) | 질의 비용과 메모리. 합성 입력. 실행 폴더 없음 | `bench.csv` 126행 (127줄, 머리줄 포함) | `prereg/G1_bench.json` | 없음 (`results/real/bench/bench.csv`) | `results/real/bench/G1_verdict.json` | `"G1": "pass"` | D-012, D-028, D-031, D-036, D-059 |
| SMK | `qmap` 연기 시험. 1 seed | 3 | 없음 (D-058) | `runs/SMK/` (2026-12-08 다시 생성. 옛 것은 `runs/x_SMK_oldpath/`) | 없음. `results/reviews/SMK_diagnosis.md` | 판정 없음 ("1 seed, no claim", `STATUS.md:92`) | D-054, D-058 |
| S0v2 | 새 빌드에서 불변성 재확인 (v4, v5, v6) | 30 | `prereg/S0_invariance.json` (재사용) | `runs/S0v2/` | `results/real/S0v2/invariance.json` | 판정 단어 없음. `pairs_equal` 15, `pairs_total` 15 | D-053, D-058 |
| T7 | 이동 중 감지(`SenseOnTravel`) 선별 | 210 | `prereg/T7_screen.json`, `prereg/params_qmap_t7.json` | `runs/T7/` | `results/real/T7/T7_verdict.json` | `"state": "FAIL"` | D-055, D-057, D-060, D-061, D-062, D-074, D-082 |
| SW | 복구 2단계 선별. `qmap-sw`, `sw1`, `arr`, `t7b` | 420 | `prereg/step2_screen.json`, `prereg/params_qmap_{sw,sw1,arr,t7b}.json` | `runs/SW/` | `results/real/SW/SW_verdict.json` | `"state": "PASS"`, `"winner": "qmap-sw"` | D-063, D-064, D-065, D-066, D-067 |
| S2 | 조정. 9개 설정 × 70 | 630 | `prereg/S2_tuning.json`, `prereg/S2_grid.json` | `runs/S2/` | `results/real/S2/S2_verdict.json`, `results/real/S2/S2_config_table.csv` | `"state": "PICKED"`, `"pick": "qmap-s2c07"` | D-046, D-047, D-048, D-049, D-068, D-069, D-070, D-071 |
| S3 | 주 평가. 둥지 XML 0.25. seed 2001–2050 | 300 | `prereg/S3_eval.json`, `prereg/frozen_qmap.json`, `prereg/params_qmap_frozen.json` | `runs/S3/` | `results/real/S3/verdict.json`, `results/real/S3/improvement.csv` | `set_state` "complete". random "improves", powerlaw "improves", clustered "not resolved" | D-072, D-073, D-078, D-084 |
| S4 | 민감도 평가. 둥지 XML 0.137. seed 2001–2050 | 300 | `prereg/S4_eval.json` | `runs/S4/` | `results/real/S4/verdict.json`, `results/real/S4/improvement.csv` | `set_state` "complete". random "not resolved", powerlaw "not resolved", clustered "improves" | D-072, D-073, D-078 |
| S5 | 제거 실험(ablation). RQ3 | 0 | 없음 | 없음 | 없음 | 실행 안 함 | D-081 |

S3와 S4의 개선율 (파일 값 그대로, `improvement.csv`의 `improvement_pct`, `ci_low`, `ci_high`):

| 세트 | 분포 | 개선율 % | 95 % 구간 | 판정 단어 |
| --- | --- | --- | --- | --- |
| S3 | random | 2.64 | 0.19 ~ 6.33 | improves |
| S3 | powerlaw | 12.58 | 2.92 ~ 24.36 | improves |
| S3 | clustered | 6.43 | −3.18 ~ 17.98 | not resolved |
| S4 | random | 0.48 | −4.65 ~ 5.75 | not resolved |
| S4 | powerlaw | −1.14 | −8.55 ~ 7.00 | not resolved |
| S4 | clustered | 11.41 | 3.73 ~ 20.05 | improves |

<span style="color:gray">출처: `results/real/S3/improvement.csv`, `results/real/S4/improvement.csv`. 쌍 수는 칸마다 50이다.</span>

### D.2 아이디어 사전 등록 (탐색용)

| ID | 무엇 | 사전 등록 | 설명 파일 | 저장된 상태 | 결정 행 |
| --- | --- | --- | --- | --- | --- |
| T5 halo | 먹이 주변 후광 `RHalo` 0.6 대 0 | `prereg/idea_halo.json`, `prereg/idea_halo_v2.json` | `research/ideas/halo.md` | v1은 v2로 대체 (`prereg/idea_status.json`). S2 안에서 읽는다. `research/ideas/halo.md` 8–16줄의 "Result first"는 가설 표다. 결과 숫자는 `results/real/S2/S2_effects.csv`, `S2_contrasts.csv`, `S2_memo.md`에서 찾는다. **확인 못함**: halo 전용 판정 파일 | D-024, D-033, D-070 |
| T4 search_mode | 걷기, 나선, 혼합 | `prereg/idea_search_mode.json` | `research/ideas/search_mode.md` | "not run, dropped by D-068" (`prereg/idea_status.json`의 `prereg/idea_search_mode.json` 항목) | D-018, D-025, D-035, D-068 |
| T6 block_tour | 2×2 블록 순회 | `prereg/idea_block_tour.json` | `research/ideas/block_tour.md` | "not run, dropped by D-068" (`prereg/idea_status.json`의 `prereg/idea_block_tour.json` 항목) | D-037, D-068 |

### D.3 실행 없는 분석과 검토

| ID | 무엇 | 파일 | 사전 등록 | 결정 행 |
| --- | --- | --- | --- | --- |
| RQ2 메모 | 질의 비용 대 경기장 크기 | `results/real/final/rq2_query_cost.md`, `rq2_numbers.json`, `rq2_numbers.py` | G1 외 구간은 "reported, not judged" (`RQ.md:9`) | D-012, D-086 |
| S1 여유 메모 | 분기 비율과 붕괴 | `results/real/S1/headroom_memo.md`, `root_cause_powerlaw_incomplete.md` | `prereg/S1_headroom.json` | D-045 |
| T7 원인 | T7 실패의 원인 | `results/real/T7/root_cause.md`, `root_cause_numbers.json`, `T7_memo.md` | 사후(post hoc) | D-062, D-063 |
| SW 메모 | 선별 읽기 | `results/real/SW/SW_memo.md`, `verdict_plan.md` | `prereg/step2_screen.json` | D-067 |
| S2 메모 | 조정 읽기 | `results/real/S2/S2_memo.md`, `verdict_plan.md` | `prereg/S2_tuning.json` | D-071 |
| S3 원인 | clustered 미해결의 원인 | `results/real/S3/root_cause.md`, `root_cause_clustered.md`, `root_cause_numbers.json` | 사후. 붕괴 구분은 post hoc이라고 적혀 있다 (`RQ.md:8`) | D-073 |
| S4 원인 | random, powerlaw 미해결의 원인 | `results/real/S4/root_cause_random.md`, `root_cause_powerlaw.md`, `sensitivity_note.md` | 사후 | D-073 |
| 게이트 검토 | M1–M4 | `results/reviews/M{1,2,3,4}_gate.md` | 해당 없음 | D-042, D-044, D-053, D-075 |
| 종료 검토 | reviewer, architect, analyst | `results/reviews/project_end_{reviewer,architect,analyst}.md` | 해당 없음 | D-084, D-085 |
| 설계 검토 | 진단과 재설계 | `results/reviews/SMK_diagnosis.md`, `step2_design.md`, `S2_design_update.md` | 해당 없음 | D-054, D-064, D-046 |

### D.4 재현성에 대해 파일이 적은 주의 (해석 없음)

- `tools/analyze_figures.py`가 2026-12-08에 바뀌었다. S3, S4 판정 파일의 `analyze_figures_sha256`이 현재 파일과 맞지 않는다 (`STATUS.md:153`).
- S3, S4 판정의 바이트 동일 재현은 커밋 `f5af006`에서 성립한다고 적혀 있다 (`CHANGELOG.md:24`).
- S4 매니페스트 300개는 모두 `tools_dirty` 1이다 (`CHANGELOG.md:23`).
- T7과 S2 사전 등록은 두 번째 커밋에서 고쳐졌다. 모든 수정은 그 세트의 첫 실행 전이라고 적혀 있다 (`DECISIONS.md:83`, `:91`).
- `runs/`와 `vendor/`는 git에서 무시된다 (`PLAN.md:52`, `:60`).

## E. 산출물 목록

| 산출물 | 경로 | 크기 | 출처 |
| --- | --- | --- | --- |
| 보고서 PDF | `paper_report/main.pdf` | **11쪽**, letter, 10pt 2단 | `paper_report/main.log:940`, `pdfinfo`, `main.tex:4` |
| 보고서 원본 | `paper_report/main.tex` | 924줄 | `wc -l` |
| 보고서 그림 | `paper_report/figures/` (`s3_boxplot.png`, `s3_paired_diff.png`, `s4_boxplot.png`, `s4_paired_diff.png`, `cost_vs_arena.png`) | 5개 | `paper_report/make_figures.py`가 `results/real/runs.csv`에서 그린다 (D-089) |
| 슬라이드 | `paper_report/slides/slides.pdf` | 14장 | `paper_report/slides/slides.log:1159` |
| 발표 노트 | `paper_report/slides/slides_notes.pdf` | 14쪽 | `paper_report/slides/slides_notes.log:1192` |
| 최종 결과 페이지 | `results/real/final/index.html`, `method.md` | 1개 | `STATUS.md:141` |
| 사이트 (한국어) | `site/p2_assigned_informed_search/{index,design,progress,results,papers}.html` | 5개 | D-021, D-032 |
| 사이트 (영어) | `site/p2_assigned_informed_search/en/` 같은 이름 | 5개 | D-021 |
| 단계 보고 페이지 | `results/mock/mvp1/index.html`, `results/real/mvp2/index.html`, `results/real/mvp3/index.html` | 3개 | `PLAN.md:63` |
| 코드 | `src/` (추적 사본), `patches/ours.diff`, `tools/` (Python 25개) | 위 C.4 | `PLAN.md:54-58` |

보고서 구조 (`paper_report/main.tex`의 `\section` 줄):

| 번호 | 절 제목 | 줄 |
| --- | --- | --- |
| 초록 | 13문장 | 44–58 |
| 1 | Introduction | 61 |
| 2 | Prior work | 158 |
| 3 | Limits of prior work | 220 |
| 4 | Our method | 267 |
| 5 | Experimental setup | 385 |
| 6 | Results | 462 |
| 7 | Why some cells did not improve | 629 |
| 8 | Attempts that did not help | 767 |
| 9 | Conclusion and limitations | 813 |
| 없음 | References (9개 항목) | 867 |
| 부록 | Statistics for both sets | 888 |

- 제목: "Informed Search with a Region Quadtree Visit Map for Central-Place Foraging Robot Swarms" (`main.tex:37`).
- 날짜: 2026/12/08 (`main.tex:39`).
- 상자 그림(box plot)은 2개다. S3 (`main.tex:506`)와 S4 (`main.tex:533`).
- 보고서는 내부 이름 대신 독자 이름을 쓴다. `cpfa` = "CPFA (control)", `qmap` = "CPFA + visit map", S3 = "primary set", S4 = "small-nest set" (D-089).

## F. Step 2–7이 볼 파일

단계마다 주 파일은 6개 이하다. 나머지는 "더 볼 것" 줄에 모았다.

| Step | 주제 | 주 파일 (6개 이하) | 더 볼 것 |
| --- | --- | --- | --- |
| 2 | 선행 연구 | `research/lu_papers_p2.md`<br>`research/informed_search_survey.md`<br>`research/applied_vs_not.md`<br>`check/access-needed.md`<br>`paper_report/main.tex` 158–219줄, 867–877줄<br>`site/p2_assigned_informed_search/papers.html` | `x_deprecated/research/lu_qi.md`, `x_deprecated/deprecated_01_pheromone/research/lu_lineage.md` (옮겨진 조사) |
| 3 | 한계 | `paper_report/main.tex` 220–266줄, 813–866줄<br>`results/reviews/project_end_architect.md`<br>`results/reviews/project_end_analyst.md`<br>`results/real/S3/root_cause.md`<br>`results/real/S4/sensitivity_note.md`<br>`TASKS.md` 268–292줄 (열린 항목) | `research/lu_papers_p2.md`의 "Stated limits" 칸 |
| 4 | 선택지 | `DESIGN.md` 154–418줄 (옵션 A, B, C와 전술 T1–T7)<br>`DECISIONS.md` (D-010, D-018, D-022 ~ D-029, D-063, D-064, D-068)<br>`research/informed_search_survey.md` 126–145줄 (순위)<br>`research/applied_vs_not.md`<br>`results/reviews/step2_design.md`<br>`results/reviews/S2_design_update.md` | `research/ideas/*.md`, `prereg/idea_status.json` |
| 5 | 연구 과정 감사 | `RQ.md`<br>`prereg/S3_eval.json`<br>`DESIGN.md` 532–777줄 (실험 절차)<br>`results/reviews/M4_gate.md`<br>`results/reviews/project_end_reviewer.md`<br>`CHANGELOG.md` | `PLAN.md` 7–31줄, `prereg/S4_eval.json`, `prereg/S2_tuning.json`, `prereg/S0_invariance.json`, `DECISIONS.md` (D-074, D-077, D-082), `results/real/S3/verdict.json`, `results/real/S3/verdict_plan.md` |
| 6 | 실험 사슬 | `STATUS.md` 72–154줄 (시간순 기록)<br>`results/reviews/SMK_diagnosis.md`<br>`results/real/T7/root_cause.md`<br>`results/real/SW/SW_memo.md`<br>`results/real/S2/S2_memo.md`<br>`results/real/S3/root_cause.md` | 다음 실험 후보 3개는 `TASKS.md` 290–292줄에 있다. 판정 파일은 이 파일 D.1 표의 경로다. `results/real/S1/headroom_memo.md`, `results/real/final/rq2_query_cost.md`, `results/reviews/step2_design.md` |
| 7 | 보고서 대 과제 | `docs/Autonomous_Mobile_Robot_Programming_Final Project 2.pdf`<br>`paper_report/main.tex`<br>`paper_report/main.pdf` (11쪽)<br>`results/real/S3/improvement.csv`<br>`results/real/S4/improvement.csv`<br>`paper_report/slides/slides.pdf` | `paper_report/figures/`, `paper_report/make_figures.py`, 이 파일 A.1 ~ A.4 |

## 확인 못함 (모음)

| 항목 | 이유 |
| --- | --- |
| 교수가 공유한 석사생 논문이 무엇인가 | `docs/`에 파일이 없다. GCFA라는 것은 저장소의 추정이다 (`research/informed_search_survey.md:163`) |
| 보고서 쪽수 제한, 형식, 발표 방식, 마감일 | 과제 PDF에 없다. 다른 과목 공지 파일은 루트에서 찾지 못했다 |
| 과제 p. 1의 참고문헌 [1] | PDF에 문헌 목록이 없다 |
| M5가 닫혔는지, S5가 "skipped"로 기록됐는지 | `TASKS.md:263`이 열려 있다. `STATUS.md`에 기록이 없다 |
| 교수에게 한 질문의 답 (둥지 반지름, 매개변수 세트, 다시 생김) | 질문 목록만 있다 |
| S0det의 전용 JSON 판정 파일 | 없다. 판정 줄은 `results/real/mvp2/gate_log.txt:170`에 있다 |
| halo 아이디어의 전용 판정 파일 | `research/ideas/halo.md`는 가설 표만 확인했다. S2 메모 본문은 읽지 않았다 |
| `x_deprecated/` 안 조사 파일의 내용 | 지시에 따라 열지 않았다 |
| `DESIGN.md` 본문 전체 | 제목과 "As built" 줄만 읽었다 |

## 용어 부록

<a id="terms"></a>

- <a id="term-cpfa"></a>중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA): 로봇이 중앙 둥지에서 나가 자원을 찾고 둥지로 가져오는 개미 모방 알고리즘. 과제의 기준선이다.
- <a id="term-quadtree"></a>영역 쿼드트리(region quadtree): 정사각형을 4등분하며 나누는 나무 구조. 한결같은 영역은 큰 마디 하나로 남는다.
- <a id="term-reservation"></a>예약(reservation): 서버가 한 로봇에게 준 칸을 일정 시간 다른 로봇에게 주지 않는 것.
- <a id="term-prereg"></a>사전 등록(pre-registration): 실행 전에 판정 기준을 파일로 적어 커밋하는 것.
- <a id="term-baseline"></a>기준선(baseline): 비교의 바탕이 되는 원본 방법. 여기서는 교수 코드의 CPFA다.
- <a id="term-arm"></a>arm: 비교하는 한쪽 조건. `vendor`, `cpfa`, `qmap`이 있다.
- <a id="term-seed"></a>seed: 난수 초기값. 같은 seed의 두 arm을 쌍으로 비교한다.
- <a id="term-mock"></a>모의 데이터(mock data): 흐름을 시험하려고 만든 가짜 실행 결과. `MOCK_` 표시가 붙는다.
- <a id="term-invariance"></a>불변성(invariance): 스위치를 끄면 원본 코드와 결과가 같다는 성질.
- <a id="term-headroom"></a>여유(headroom): 기준선에서 개선할 수 있는 몫을 재는 읽기.
- <a id="term-smoke"></a>연기 시험(smoke run): 1 seed로 돌아가는지만 보는 짧은 실행. 주장에는 쓰지 않는다.
- <a id="term-ablation"></a>제거 실험(ablation): 부품 하나를 빼고 효과가 어디서 오는지 보는 실험.
- <a id="term-bootstrap"></a>부트스트랩 구간(bootstrap interval): 표본을 다시 뽑아 얻는 신뢰 구간. S3, S4는 쌍 부트스트랩 95 % 구간으로 판정한다 (D-072).
- <a id="term-gcfa"></a>격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA): 방문 횟수 격자를 쓰는 선행 방법. 저장소가 "석사생 논문"으로 추정한다.
- <a id="term-arpc"></a>적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC): 방문 점을 군집으로 묶어 피하게 하는 선행 방법.
- <a id="term-mdbsa"></a>다중 분산 양방향 나선 알고리즘(Multiple-Distributed Bidirectional Spiral Algorithm, MDBSA): 영역마다 나선 경로를 주는 선행 방법.
- <a id="term-mpfa"></a>다중 장소 채집 알고리즘(multiple-place foraging algorithm, MPFA): 둥지를 여러 개 두는 선행 방법.
- <a id="term-mvp"></a>최소 기능 제품(minimum viable product, MVP): 단계마다 돌아가는 가장 작은 판.
- <a id="term-rq"></a>연구 질문(research question, RQ): 작업이 답해야 하는 질문. `RQ.md`에 있다.
