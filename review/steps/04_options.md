# Step 4 of 8: 선택지(options)

- 작성일: 2026-12-08. 읽기 전용 검토다. 빌드, 실행, Python 실행, 기존 파일 수정은 하지 않았다.
- 프로젝트 루트: `/Users/tio/Documents/mscs_utrgv/mscs_utrgv_cs6371_robot/submodule_project`. 아래 경로는 이 루트 기준이다.
- 앞 단계: `review/steps/01_baseline.md`, `review/steps/02_prior_work.md`, `review/steps/03_limitations.md`.
- 숫자는 저장된 파일이나 논문 쪽에서 옮겼다. 손 계산은 "손 계산, 추론"이라고 적었다.
- `runs/`와 `vendor/`는 git에서 무시되는 폴더다. 그 안의 파일을 근거로 든 곳은 그렇게 적었다.
- 용어 풀이는 맨 끝 [용어 부록](#terms)에 있다.

## 결론 먼저

**프로젝트의 선택(쿼드트리 지도)은 과제 1번 "위치를 효율적으로 정리하라"에는 맞았다. 점수에는 약한 선택이었다. 측정된 이득 경로에 가장 가까운 선택지(모집 조절, 기준선 재조정)는 실행 없이 빠지거나 미뤄졌다.**

핵심 6줄:

- 프로젝트가 스스로 적은 선택지는 30개쯤이다. 고른 것 6개, 데이터로 걸러진 것 5개, 실행 없이 빠진 것 12개, 미룬 뒤 돌리지 않은 것 6개다 (A절 표).
- 군집과 powerlaw에서 구간이 0을 벗어난 조정 요인은 `q_map` 추첨 하나다. 조정 seed에서 군집 +16.45개, powerlaw +7.01개다 (`results/real/S2/S2_effects.csv:15`, `:9`, 보고 전용).
- random은 다르다. `q_map` 효과가 정확히 0.00이다 (`:3`). 그런데도 지도 설정 8개가 모두 대조군보다 높다 (+0.9 ~ +3.4 %, `results/real/S2/S2_config_table.csv:3-10`). random의 이득은 페로몬 건너뛰기로 설명되지 않는다.
- 프로젝트 자신의 조사는 2026-11-12에 이미 "매개변수가 가장 큰 손잡이일 것"이라고 적었다 (`research/informed_search_survey.md:98`). 그 길은 공정성 이유로 닫혔다 (`DECISIONS.md:18`, D-009).
- 문헌의 넓은 선택지 8개 가운데 이 과제 조건(12분, 다시 생김, 3분포)에서 잰 결과를 가진 것은 하나도 없다 (`research/informed_search_survey.md:72`, `:89`).
- 가장 좋은 다음 수는 둘이다. (1) 지도 없는 우회 arm으로 이득 경로를 가른다. (2) 두 arm에 같은 예산으로 CPFA 페로몬 매개변수를 이 경기장에 다시 맞춘다.

```
Figure 1. 선택지의 갈래와 프로젝트가 간 길

 과제: 12분, 자원 256개 (다시 생김), 3분포 × 50회, 점수 = 모은 수
   │
   ├─ 갈래 1: 어디로 갈까 (탐색 목표)
   │     격자 A ─ 쿼드트리 B [고름] ─ 원판 C ─ 프런티어 ─ 구역 나누기 ─ 나선·훑기
   │                  │
   │                  └─ 목표의 97 %가 도착 전에 탐색으로 바뀐다  →  내용이 점수에 닿지 못함
   │
   ├─ 갈래 2: 누구를 따라갈까 (모집)
   │     q_map 0.5 [곁가지로 들어감. 군집과 powerlaw에서 작용] ─ q_map 1.0 [논증으로 빠짐]
   │     ─ 페로몬 수 제한 [논증으로 빠짐] ─ 지도 없는 우회 arm [제안만, 실행 없음]
   │
   └─ 갈래 3: CPFA 값 7개 (기준선 자체)
         한 세트 고정 [고름, 5 × 5 m용] ─ 분포별 GA 진화 [논증으로 빠짐]
         ─ 같은 예산 재조정 [적어 두고 쓰지 않음]
```

- 캡션: Figure 1은 선택지를 세 갈래로 나눈다. 왜: 프로젝트의 노력은 갈래 1에 갔고, 군집과 powerlaw의 측정된 이득은 갈래 2에서 나온 것으로 보인다.
- 출처: `DESIGN.md:294-313`, `:142-146`, `results/reviews/S2_design_update.md:279-281`, `results/reviews/project_end_architect.md:155-157`, `paper_report/main.tex:371-373` (Step 3이 옮긴 줄, `review/steps/03_limitations.md:16`).

## 0. 무엇을 알려고 하나

| 칸 | 내용 |
| --- | --- |
| 질문 | 어떤 선택지가 있었고, 각각 왜 고려할 만한가. 프로젝트의 선택은 옳았나 |
| 왜 중요한가 | Step 3은 "이득이 지도가 아니라 페로몬 분기 건너뛰기에서 나온 것으로 보인다"고 했다. 그렇다면 다른 선택지가 더 나았을 수 있다 |
| 쓴 자료 | 앞 단계 파일 3개, `DECISIONS.md` 전체 (D-001 ~ D-090), `DESIGN.md` 76 ~ 155줄, 204 ~ 332줄, 822 ~ 842줄, `research/` 3개 파일의 선택지 절, `prereg/idea_*.json` 5개, 검토 메모 3개, 저장된 판정 파일 3개, 웹 검색 16회, CPFA 논문 pp. 50 ~ 52, 59 ~ 61 (쪽 이미지) |
| 한 일 | (1) 프로젝트가 적은 선택지를 결과별로 4묶음으로 나눔 (2) 문헌의 8갈래를 과제 조건에 견줌 (3) 비교 표 (4) 선택 시점 2개에서 판정 |
| 구분 | "저장된 값" = 저장소 파일의 숫자. "논문 진술" = 이 단계나 Step 2가 본문을 읽은 것. "추론" = 이 검토가 끌어낸 것 |

- 이 절의 용어: [중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA)](#term-cpfa), [영역 쿼드트리(region quadtree)](#term-quadtree), [페로몬(pheromone)](#term-pheromone), [유전 알고리즘(genetic algorithm, GA)](#term-ga), [seed](#term-seed), [arm](#term-arm).

## A. 프로젝트가 스스로 적은 선택지

- 이 절의 용어: [격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA)](#term-gcfa), [적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC)](#term-arpc), [다중 장소 채집 알고리즘(multiple-place foraging algorithm, MPFA)](#term-mpfa), [유전 알고리즘(genetic algorithm, GA)](#term-ga), [불변성(invariance)](#term-invariance). 표 안의 CPFA, GCFA, ARPC, GA는 이 이름들의 약어다.

- 결과 칸의 네 묶음:
  - 고름 = D-행이 골랐다.
  - 데이터로 걸러짐 = [사전 등록(pre-registration)](#term-prereg)한 선별 실행에서 졌다.
  - 논증으로 빠짐 = 실행 없이 글로만 뺐다.
  - 미룸 = 뒤로 미뤘고, 돌린 기록이 없다.

### A.1 서버 자료 구조 (갈래 1)

| ID | 무엇 | 왜 고려했나 | 결과 | 근거 |
| --- | --- | --- | --- | --- |
| 격자 A | 감지 크기 칸의 고른 격자. 로봇 칸에서 고리 모양으로 찾는다 | 가장 단순하다. 방문과 미방문을 감지 크기로 가른다 | 대체 수단으로 남김. 10 m에서는 B와 답이 같다 | `DESIGN.md:208-225`, `:269-270` |
| 쿼드트리 B | [영역 쿼드트리(region quadtree)](#term-quadtree) + 가용 시각 요약 + [예약(reservation)](#term-reservation) | 칸 크기가 로봇 경로를 따라간다. 과제가 든 "큰 경기장에서 칸이 커진다"에 답한다 | **고름** (D-010). 비용 시험 통과 | `DECISIONS.md:19`, `DESIGN.md:311-312`, `PLAN.md:16` |
| 원판 C | 방문 점을 크기가 다른 원판으로 묶고, 수확 점수로 목표를 고른다 | 과제 힌트 "크기가 다른 군집"에 가장 가깝다 | 논증으로 빠짐. 완전성 한계가 없고, 닮은 [ARPC](#term-arpc)가 powerlaw에서 졌다 | `DESIGN.md:272-292`, `:313` |
| 조사 D1 ~ D10 | 평면 목록, 방문 격자, 비트맵, 쿼드트리, k-d 트리, [DBSCAN](#term-dbscan) 원판, 온라인 원판, [프런티어(frontier)](#term-frontier), 보로노이 나누기, 지오해시 | 설계 전에 넓게 훑었다 | D4가 B가 됐다. D8의 "가장 가까운 미방문 칸"은 B의 질의 규칙에 들어갔다. D7, D9, D10은 출처를 못 읽었다 | `research/informed_search_survey.md:76-85`, `DESIGN.md:205` |

### A.2 지도 위의 행동 전술 (갈래 1)

| ID | 무엇 | 왜 고려했나 | 결과 | 근거 |
| --- | --- | --- | --- | --- |
| T1 | 지도 목표까지 중간 전환 없이 간다 | 전환이 있으면 목표에 못 닿는다 | 1-seed [연기 시험(smoke run)](#term-smoke)에서 졌다. 탐색 시간은 반이 됐고 왕복 이동은 두 배가 됐다. 판정은 아니다 | `DECISIONS.md:63` (D-054), `DESIGN.md:321` |
| T7 | 지도 목표로 가는 길에 0.5초마다 먹이를 감지한다 | T1의 손해가 "가는 길에 못 본다"에서 나왔다 | 데이터로 걸러짐. random Δ −5.2 (T7을 끈 같은 설정 대비), powerlaw Δ −42.2 (대조군 대비) | `DECISIONS.md:64`, `:70` (D-055, D-061) |
| T7b | T7에 "집으면 멈추고 돌아온다"를 고친 것 | T7 코드에 멈춤이 빠진 결함이 있었다 | 데이터로 걸러짐 | `DECISIONS.md:74`, `:76` (D-065, D-067) |
| SW | 기준 코드의 탐색 전환 검사를 지도 가는 길에도 돌린다 (`SwitchWithin` 1000) | 지도 목표를 방향으로만 쓴다 | **고름**. 선별에서 유일하게 세 기준을 통과 | `DECISIONS.md:73`, `:76` (D-064, D-067) |
| `qmap-sw1`, `qmap-arr` | 전환을 1.0 m 안에서만, 또는 도착 반지름을 넓힘 | SW의 변형 | 데이터로 걸러짐 | `DECISIONS.md:76` |
| DistCap, q_rand | 먼 칸을 질의에서 빼기, 무작위 출발 일부만 지도 쓰기 | 먼 목표가 12분 점수를 깎을 수 있다 | 논증으로 빠짐. 선형 추정이 −17.3, −27.4였다 | `DECISIONS.md:72` (D-063) |
| T4 | 목표에서 나선 탐색, 또는 붐비면 걷기로 바꾸는 혼합 | 나선은 겹침 없이 덮는다. 소유자가 혼합을 요청했다 | 논증으로 빠짐. 지도 출발의 96 ~ 98 %가 도착 전에 전환해서 작동하지 않는다 | `DECISIONS.md:27`, `:77` (D-018, D-068), `prereg/idea_status.json:7-11` |
| T6 | 한 번에 2 × 2 칸을 정해진 순서로 돈다 | GCFA의 3 × 3 묶음 순회를 줄인 것 | 논증으로 빠짐. T4와 같은 이유다 | `DECISIONS.md:46`, `:77` (D-037, D-068), `prereg/idea_status.json:12-16` |
| T5 [후광(halo)](#term-halo) | 먹이를 집은 곳 0.6 m 안의 방문 점을 지운다 | [GCFA](#term-gcfa)와 ARPC가 군집 배치에서 진 원인을 막는다 | **고름** (고정 설정에 0.6 m). 다만 주효과 구간이 세 분포 모두 0을 포함한다 | `DECISIONS.md:33`, `:80` (D-024, D-071), `results/real/S2/S2_effects.csv:2`, `:8`, `:14` |
| T3 예약 시간 | 60초 또는 120초 | 로봇 24대를 흩는다 | 60초 고름. 주효과 구간이 세 분포 모두 0을 포함한다 | `DESIGN.md:323`, `results/real/S2/S2_effects.csv:4`, `:10`, `:16` |
| 프런티어 묶음 질의 | 질의가 칸 하나가 아니라 경계 묶음을 준다 | 목표를 넓힌다 | 논증으로 빠짐. 지도 인터페이스를 바꾼다 | `DECISIONS.md:73` (D-064 Rejected 칸) |

### A.3 모집 조절 (갈래 2)

| ID | 무엇 | 왜 고려했나 | 결과 | 근거 |
| --- | --- | --- | --- | --- |
| T2 `q_map` 0.5 | 둥지에서 확률 0.5로 페로몬보다 지도를 먼저 쓴다 | 페로몬 목록이 비어 있지 않으면 지도가 한 번도 안 불린다 (위험 R3) | **고름**. 조정 seed에서 유일하게 구간이 0을 벗어난 요인이다. 군집 +16.45 [9.77, 23.46], powerlaw +7.01 [2.99, 11.68], random 0.00 | `DESIGN.md:322`, `:830`, `results/real/S2/S2_effects.csv:3`, `:9`, `:15` |
| `q_map` 1.0 | 정착 기억 없는 로봇은 페로몬을 아예 따르지 않는다 | [붕괴(collapse)](#term-collapse)를 직접 줄인다 | 논증으로 빠짐. 실행 수가 상한을 넘고, "이득이 모집을 끄는 데서 나온다"가 이유였다 | `results/reviews/S2_design_update.md:280`, `DECISIONS.md:58` (D-049) |
| 페로몬 수 제한 | 페로몬 하나에 로봇 k대까지만 | 붕괴의 직접 처방이다 | 논증으로 빠짐. 전략 변경이고, 스키마가 모의 단계로 돌아가며, 공정성 질문이 생긴다 | `results/reviews/S2_design_update.md:281-292`, `DECISIONS.md:58` |
| 지도 없는 우회 arm | 추첨은 페로몬을 건너뛰되 목표는 기준 코드의 무작위 벽 점 | 이득이 우회뿐인지 가른다 | 미룸. 종료 검토의 후보 2다. 코드 약 10줄. 돌린 기록 없음 | `results/reviews/project_end_architect.md:156`, `:176-190` |
| S5 [제거 실험(ablation)](#term-ablation) | 지도 기억을 끈 arm, 예약을 줄인 arm | 어느 부품이 효과를 내는지 가른다 (RQ3) | 미룸. 2026-11-27까지 사전 등록이 없으면 건너뜀으로 적기로 했다. 그 기록도 없다 | `DECISIONS.md:90` (D-081), `review/steps/03_limitations.md:177`, `:216` |

### A.4 기준선과 실험 틀 (갈래 3)

| ID | 무엇 | 왜 고려했나 | 결과 | 근거 |
| --- | --- | --- | --- | --- |
| F1-a, F1-b, F1-c | 둥지 반지름의 세 읽기. XML 값 0.25, 실효 0.25 m, 코드 수정 | 과제의 0.25 m가 코드에서 0.456 m가 된다 | F1-a를 주 세트로 **고름**. F1-b는 민감도 세트 S4로 전부 실행. F1-c는 논증으로 빠짐 | `DECISIONS.md:15` (D-006), `DESIGN.md:92-94` |
| F3-a | 10 × 10 XML의 한 세트를 세 분포와 두 arm에 쓴다 | 저장소에 있는 유일한 10 × 10 m 파일이다 | **고름** (D-008) | `DECISIONS.md:17`, `DESIGN.md:129`, `:133-134` |
| F3-b | 군집 분포만 16 × 16 m 세트를 쓴다 | 군집용으로 진화한 값이다 | 미룸. "시간이 남으면 100회"였다. 돌린 기록 없음 | `DESIGN.md:130`, `:135` |
| F3-c | 과제 설정에서 분포별로 [GA](#term-ga) 진화 | CPFA 원 논문의 방식이다 | 논증으로 빠짐. "GA 예산이 든다. '원본'이 아니다" | `DESIGN.md:131` |
| F4-a | 새 매개변수만 조정한다. CPFA 값 7개는 고정 | 기준선에는 그 손잡이가 없다 | **고름** (D-009) | `DECISIONS.md:18`, `DESIGN.md:144` |
| F4-b + F4-c | CPFA 값 7개도 조정하되, 기준선에도 같은 예산을 준다 | 조정 효과와 방법 효과를 가른다 | 적어 두고 쓰지 않음 | `DESIGN.md:145-146`, `:152` |
| 조사 B6, C3 | 포기 확률과 정착 기억의 GA 조정. 두 arm을 공정하게 다시 맞춘다 | "밀도 높은 12분 실행에서 가장 큰 손잡이일 것" | 3순위 후보로 적고 쓰지 않음. D-009와 충돌한다고 적었다 | `research/informed_search_survey.md:98`, `:142`, `research/lu_papers_p2.md:176` |
| F2-b | [다시 생김(respawn)](#term-respawn)을 끈 세트 | 논문들의 "전부 모으기" 조건에 가깝다 | 미룸 (제안 P8). 돌린 기록 없음 | `DESIGN.md:114`, `:118`, `research/applied_vs_not.md:141` |
| 경기장 14 m, 16 m 세트 | 같은 밀도로 경기장을 키운다 | 두 연구실 논문 모두 큰 경기장에서 이득이 크다 | 미룸 (P8). 돌린 기록 없음 | `research/lu_papers_p2.md:171`, `research/applied_vs_not.md:141` |
| 재탐색 비율 측정 | 대조군이 간 곳을 얼마나 다시 가는지 잰다 | 임무 문장의 전제다 | 미룸. 종료 검토의 후보 3 | `results/reviews/project_end_architect.md:157`, `:192-199` |
| 둥지 여러 개 | [MPFA](#term-mpfa) 계열 | 중앙 혼잡을 줄인다 | 논증으로 빠짐. 과제가 수집 구역 하나를 정한다 | `research/lu_papers_p2.md:177` |

### A.5 이 표가 말하는 것

| 묶음 | 개수 | 어떤 것 |
| --- | --- | --- |
| 고름 | 6 | 쿼드트리 B, SW, `q_map` 0.5, 후광 0.6 m, F3-a, F4-a |
| 데이터로 걸러짐 | 5 | T1 (연기 시험), T7, T7b, `qmap-sw1`, `qmap-arr` |
| 논증으로 빠짐 | 12 | 원판 C, DistCap, q_rand, 나선, 혼합, T6, 프런티어 묶음, `q_map` 1.0, 페로몬 수 제한, F3-c, 둥지 여러 개, F4-b + F4-c |
| 미룸, 실행 없음 | 6 | 우회 arm, S5, F3-b, F2-b, 큰 경기장, 재탐색 측정 |

- 개수는 A.1 ~ A.4 표의 선택지를 손으로 센 것이다. 격자 A (대체 수단), 예약 시간 수준, 조사 D1 ~ D10, 조사 B6과 C3 (F4-b와 같은 생각)은 세지 않았다.
- 읽는 법 1: 데이터로 걸러진 5개는 모두 갈래 1 (지도 목표를 어떻게 쓸까)이다.
- 둥지 반지름 (F1)은 선택지라기보다 과제 문구의 읽기라서 세지 않았다.
- 읽는 법 2: 갈래 2에서 실행된 것은 `q_map` 0.5 하나다. 갈래 3에서 실행된 것은 고른 기본값 (F3-a, F4-a)과 둥지 민감도 세트 (F1-b)뿐이다. CPFA 값을 바꾼 실행은 없다.
- 읽는 법 3: Step 3의 핵심 발견 (이득은 페로몬 분기 건너뛰기)에 가장 가까운 선택지 4개가 "논증으로 빠짐"과 "미룸"에 있다. `q_map` 1.0, 페로몬 수 제한, 우회 arm, F4-b + F4-c다.
- 빠진 이유는 모두 기록돼 있다. 공정성 (D-009), 실행 예산 (D-049), 임무 문장 (`results/reviews/S2_design_update.md:291`)이다. 이유 없이 빠진 것은 없다.

## B. 문헌의 넓은 선택지

- 이 절의 용어: [중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA)](#term-cpfa), [격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA)](#term-gcfa), [적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC)](#term-arpc), [분산 결정적 나선 알고리즘(distributed deterministic spiral algorithm, DDSA)](#term-ddsa), [다중 분산 양방향 나선 알고리즘(Multiple-Distributed Bidirectional Spiral Algorithm, MDBSA)](#term-mdbsa), [효용(utility)](#term-utility), [과밀(overcrowding)](#term-overcrowding). 표 안의 약어는 이 이름들을 가리킨다.

- 과제 조건: 12분, 자원 256개, 집으면 다시 생김, 3분포 × 50회, 로봇 24대, 10 × 10 m (`review/steps/01_baseline.md:52-62`).
- 어떤 출처도 이 조건의 12분 수집량을 보고하지 않는다 (`research/informed_search_survey.md:72`, `:89`). 그래서 "기대 효과"는 모두 **추론**이다. 부호와 크기 등급만 적는다.
- 확인 등급: 본문 = 본문 쪽을 읽었다. 초록 = 초록이나 검색 요약만 봤다. 서지 = 제목, 저자, 연도만 확인했다.
- 과제에 주는 공통 제약 3개 (저장된 값):
  - 탐색은 이미 짧다. 연기 시험에서 자원 하나당 탐색 21 ~ 45초, 왕복 이동 40 ~ 80초다 (`DECISIONS.md:63`, D-054). 탐색만 고쳐서는 얻을 것이 적다 (추론).
  - 자원이 다시 생긴다. "한 번 훑은 땅은 비었다"가 성립하지 않는다 (`DESIGN.md:113`, `:119`).
  - 대조군이 일부 seed에서 붕괴한다. 주 세트 군집 50회 중 11회, powerlaw 50회 중 14회다 (`results/real/S3/root_cause.md:104`, `:180`).

### B.1 이 경기장에 맞춘 CPFA 매개변수 재조정 (GA)

| 칸 | 내용 |
| --- | --- |
| 생각 | CPFA 값 7개를 과제 설정 (10 × 10 m, 256개, 24대, 12분)에서 [유전 알고리즘(genetic algorithm, GA)](#term-ga)으로 다시 진화시킨다. 원 논문의 방식 그대로다 |
| 왜 이 과제에 | 기준 세트는 5 × 5 m, 자원 64개, 로봇 2대용이다 (`vendor/Collision_Free_CPFA/evolved_parameters.txt:1`, git 무시 폴더, 이 단계에서 읽음). 과제 설정과 세 값이 모두 다르다 |
| 논문 진술 | GA는 값 7개를 진화시킨다 (p. 50 Table 1). 개체 100, 세대 100, 개체당 평가 8회다 (p. 52). 군집 분포에서 군집에 맞춘 전략은 무작위에 맞춘 전략의 2배 효율이다 (p. 59). 조건은 로봇 6대, 한 시간, 오류 포함 모의실험이다 (p. 59 Fig. 8) |
| 기대 효과 (추론) | random 0 또는 작은 +. powerlaw +. 군집 + 에서 큰 +. 위 "2배"는 조건이 달라 기대 이득으로 쓸 수 없다 |
| 비용 | 원 논문 예산은 100 × 100 × 8 = 80,000회 평가다. 실행당 약 6초 (`DESIGN.md:82`)면 약 133시간이다 (손 계산, 추론). 한 코어 순차로는 불가능하다. 기준 코드에 `ga.py`가 있고 기본값이 로봇 24대, 자원 256개, 720초다 (`research/baseline_code_map.md:223`). 다만 기본이 병렬 실행이라 로컬 한 코어 규칙과 어긋난다 (`:403`) |
| 위험 | 과제는 "original CPFA"와 견주라고 한다 (`review/steps/01_baseline.md:45`). 재조정한 CPFA를 "우리 방법"이라 부르면 공정성 질문이 생긴다 (`research/informed_search_survey.md:121`). 과제 주제 "정보 탐색"과도 멀다 |
| 핵심 인용 | Hecker, Moses. Beyond pheromones: evolving error-tolerant, flexible, and scalable ant-inspired robot swarms. Swarm Intelligence 9:43 ~ 70, 2015. https://cs.unm.edu/~joel/cs351/paper/BeyondPheromones.pdf . 확인 등급: 본문 (pp. 50 ~ 52, 59 ~ 61) |

- 원 논문의 GA는 격자로 단순화한 모의실험에서 한 시간짜리 실험을 평가했다 (p. 52). ARGoS 12분 실행이 아니다.
- 원 논문은 무작위에 맞춘 전략에서 정착 기억과 페로몬이 "사실상 없다"고 적는다 (p. 60). 기준 세트에서도 페로몬은 드물게 놓인다 (random 30회 중 0회, `results/real/S1/headroom_memo.md:184`). 놓이면 정착 기억 없는 로봇이 모두 따라간다 (`:166-167`).

### B.2 방문 격자와 덮기 기억 (GCFA)

| 칸 | 내용 |
| --- | --- |
| 생각 | 서버가 칸마다 방문 횟수를 둔다. 방문이 가장 적은 3 × 3 묶음으로 로봇을 보낸다 |
| 왜 이 과제에 | 교수가 준 논문이다. 과제가 "이 방법의 한계를 넘어라"고 한다 (`review/steps/01_baseline.md:39`) |
| 논문 진술 | 자원 48개에서 무작위 33 %, powerlaw 14 % 개선, 군집은 차이 없음 (`review/steps/02_prior_work.md:170`). 지표는 전부 모으는 시간이다. 이득은 임무 끝에 몰린다 (`review/steps/03_limitations.md:100`) |
| 기대 효과 (추론) | random 0 또는 작은 +. powerlaw 0. 군집 0 또는 −. 다시 생김 때문에 "마지막 구간"이 없다 |
| 비용 | 낮음. 프로젝트의 격자 A가 같은 급이다 (`DESIGN.md:208`) |
| 위험 | 군집 근처 칸이 닫혀 로봇이 빈 구석으로 간다 (`review/steps/03_limitations.md:94`) |
| 핵심 인용 | Gonzalez, Gao, Zhang, Lu. A Visitation Grid for Complete Coverage Foraging in Robot Swarms. arXiv 2605.21947, 2026. https://arxiv.org/abs/2605.21947 . 확인 등급: 본문 (Step 2와 3이 읽음). 이 단계는 검색으로 목록만 다시 확인했다 |

- 프로젝트 안의 증거: 지도를 목적지로 쓴 형태 (T1)는 1-seed에서 졌다. 방향으로 쓴 형태는 조용한 seed에서 대조군과 비긴다 (`results/reviews/project_end_architect.md:110`).

### B.3 반발과 반(反)페로몬 (ARPC)

| 칸 | 내용 |
| --- | --- |
| 생각 | 로봇이 지나간 자리에 "오지 마라" 표시를 남긴다. 표시를 군집으로 묶어 그 밖으로 보낸다 |
| 왜 이 과제에 | 과제 힌트 "크기가 다른 군집"에 가장 가깝다 (`review/steps/01_baseline.md:40`) |
| 논문 진술 | 마지막 10 % 구간에서 격자 방법보다 무작위 +21.89 %, 군집 +12.78 %, powerlaw −31.79 % (`review/steps/02_prior_work.md:182`). 증발하는 흔적으로 덮는 선례는 Wagner 외 1999다 |
| 기대 효과 (추론) | random 0 또는 작은 +. powerlaw − 위험. 군집 0 |
| 비용 | 높음. DBSCAN 묶기, 흡수, 합치기, 후보 추첨의 4단계다 |
| 위험 | 다시 생긴 자원이 반발 구역 안에 놓인다. 프로젝트의 원판 C가 이 이유로 빠졌다 (`DESIGN.md:313`) |
| 핵심 인용 | Pena-Caballero, Tarawneh, Lu. Adaptive Repulsive Pheromone Clustering for Foraging Robot Swarms. arXiv 2608.16822, 2026. https://arxiv.org/pdf/2608.16822 . 확인 등급: 본문 (Step 2가 읽음). Wagner, Lindenbaum, Bruckstein. Distributed covering by ant-robots using evaporating traces. IEEE Trans. Robotics and Automation 15(5):918 ~ 933, 1999. https://mic.net.technion.ac.il/files/2022/02/WagnerLB-graph-RAt99.pdf . 확인 등급: 초록 |

### B.4 프런티어 탐사와 효용 배정

| 칸 | 내용 |
| --- | --- |
| 생각 | 탐사한 땅과 안 한 땅의 경계 ([프런티어(frontier)](#term-frontier))로 간다. 여러 로봇이면 이미 배정된 목표 근처의 효용을 깎아 서로 다른 곳으로 보낸다 |
| 왜 이 과제에 | CPFA의 "무작위 벽 점" 대신 가까운 미방문 경계를 주면 이동이 짧아진다 |
| 논문 진술 | Burgard 외 2005는 목표의 비용 (거리)과 효용을 함께 본다. 목표가 배정되면 그 주변의 효용이 줄어든다 (검색 요약). 효용의 정확한 정의는 판본마다 다르게 요약돼 있다 |
| 기대 효과 (추론) | random 0. powerlaw 0. 군집 0 |
| 비용 | 낮음. 프로젝트가 이미 한 것이다. "가장 가까운 가용 칸"이 프런티어 칸이고 (`DESIGN.md:205`), 예약이 효용 깎기다 (`DESIGN.md:323`) |
| 위험 | 프런티어 탐사는 "한 번 보면 끝"인 지도 만들기용이다. 자원이 다시 생기면 본 땅도 다시 볼 값이 있다. 그리고 로봇이 목표에 닿지 못한다 (도착 0.26 ~ 1.10 %, `results/reviews/project_end_architect.md:111`) |
| 핵심 인용 | Burgard, Moors, Stachniss, Schneider. Coordinated multi-robot exploration. IEEE Trans. Robotics 21(3):376 ~ 386, 2005. https://www.ipb.uni-bonn.de/wp-content/papercite-data/pdf/burgard05tro.pdf . 확인 등급: 초록. Yamauchi. Frontier-based exploration using multiple robots. Autonomous Agents 1998, pp. 47 ~ 53. 확인 등급: 서지 (출판사 쪽 못 찾음) |

### B.5 체계적 훑기: 왕복 훑기, 나선, 걸음 방식

| 칸 | 내용 |
| --- | --- |
| 생각 | 무작위 걷기 대신 정해진 경로로 덮는다. [왕복 훑기(boustrophedon)](#term-boustrophedon), 나선 ([DDSA](#term-ddsa)), 또는 걸음 분포를 바꾼다 ([레비 걸음(Lévy walk)](#term-levy) 대 [상관 무작위 걸음(correlated random walk, CRW)](#term-crw)) |
| 왜 이 과제에 | 겹침 없이 덮으면 같은 시간에 더 넓게 본다 |
| 논문 진술 | DDSA는 모의실험에서 CPFA를 이긴다. 야외에서는 CPFA가 같거나 낫다 (`review/steps/02_prior_work.md:145`). 나선을 영역별로 나눈 [MDBSA](#term-mdbsa)의 중앙 배달판은 12분 또는 16분 실험에서 DDSA보다 약 25 ~ 44 % 적게 모은다 (`:156-157`). 저자는 "delivering to the center is a major issue"라고 적는다 (`:158`). 레비 걸음은 군집에서 개체마다 그대로 쓰면 최적이 아니라는 주장이 있다 (Nauta 외 2020, 검색 요약) |
| 기대 효과 (추론) | random 작은 +. powerlaw 알 수 없음. 군집 0 또는 −. 과제는 중앙 배달이라 MDBSA의 손해 조건과 같다 |
| 비용 | 중간. 경로 생성과 충돌 처리가 든다 |
| 위험 | 10 m 경기장에서는 레비 걸음의 긴 걸음이 벽에 막힌다 (`research/informed_search_survey.md:96`). 탐색이 이미 짧아서 얻을 것이 적다 (B절 공통 제약 1). 프로젝트 안에서 나선은 도착이 없어 작동하지 않았다 (D-068) |
| 핵심 인용 | Fricke, Hecker, Griego, Tran, Moses. A distributed deterministic spiral search algorithm for swarms. IROS 2016, pp. 4430 ~ 4436. https://researchr.org/publication/FrickeHGTM16 . 확인 등급: 초록. Choset. Coverage for robotics: a survey of recent results. Annals of Mathematics and Artificial Intelligence 31:113 ~ 126, 2001. https://www.doi.org/10.1023/A:1016639210559 . 확인 등급: 초록. Nauta 외. Enhanced Foraging in Robot Swarms Using Collective Lévy Walks. ECAI 2020. https://ebooks.iospress.nl/pdf/doi/10.3233/FAIA200090 . 확인 등급: 초록 |

- 레비 걸음과 상관 무작위 걸음을 한 모형으로 견준 2026년 논문 (Feola, "Lévy-modulated Correlated Random Walks in Swarm Robotics")이 Crossref에 있다. 저자 전체와 학술지 이름을 확인하지 못했다. 인용하지 않는다.

### B.6 과업 나누기와 구역 배정

| 칸 | 내용 |
| --- | --- |
| 생각 | 경기장을 로봇 수만큼 구역 (예: 부채꼴)으로 나눈다. 로봇은 자기 구역만 뒤진다. 또는 일을 "찾기"와 "나르기"로 나눈다 ([과업 나누기(task partitioning)](#term-partition)) |
| 왜 이 과제에 | 로봇끼리의 간섭과 겹침을 줄인다. 한 페로몬에 모두 몰리는 붕괴도 구조적으로 막는다 (추론) |
| 논문 진술 | Pini 외 2011은 과업 나누기의 이점으로 간섭 감소를 든다. 로봇이 나눌지 말지를 스스로 고른다 (초록). DARP는 영역을 로봇 수만큼 같은 크기로 나눈다 (초록). MDBSA는 4^k개 영역으로 나눴고 64 영역에서 둥지 주변 충돌로 졌다 (`review/steps/03_limitations.md:79`) |
| 기대 효과 (추론) | random 작은 +. powerlaw 알 수 없음. 군집 − 위험 (군집이 한 구역에 있으면 그 구역 로봇만 캔다) |
| 비용 | 중간. 구역 배정은 쉽다. 구역 사이의 재배정 규칙이 어렵다 |
| 위험 | 둥지는 하나라서 둥지 앞 혼잡은 그대로다 (`review/steps/03_limitations.md:71`). CPFA의 모집과 정면으로 부딪친다 |
| 핵심 인용 | Pini, Brutschy, Frison, Roli, Dorigo, Birattari. Task partitioning in swarms of robots: an adaptive method for strategy selection. Swarm Intelligence 5(3-4):283 ~ 304, 2011. https://link.springer.com/doi/10.1007/s11721-011-0060-1 . 확인 등급: 초록. Kapoutsis, Chatzichristofis, Kosmatopoulos. DARP: Divide Areas Algorithm for Optimal Multi-Robot Coverage Path Planning. J. Intelligent and Robotic Systems 86:663 ~ 680, 2017. https://zenodo.org/records/2591050 . 확인 등급: 초록 |

- 프로젝트는 구역 배정을 선택지로 적지 않았다. 조사 D9 (보로노이 나누기)가 가장 가깝고, 출처를 못 읽은 행이다 (`research/informed_search_survey.md:84`).

### B.7 스티그머지 변형: 페로몬 조정과 모집 조절

| 칸 | 내용 |
| --- | --- |
| 생각 | [스티그머지(stigmergy)](#term-stigmergy)의 세기를 바꾼다. 페로몬 놓는 비율, 증발 속도, 따라갈 확률, 한 페로몬에 붙는 로봇 수, [정착 기억(site fidelity)](#term-fidelity) 비율이다 |
| 왜 이 과제에 | 측정된 이득 경로가 바로 이것이다. 한 번 놓인 페로몬이 약 282초 동안 정착 기억 없는 로봇을 모두 끈다 (`results/real/S1/headroom_memo.md:166-168`). 그 seed에서 점수가 무너진다 (`:185-186`) |
| 논문 진술 | Talamali 외 2020은 가상 페로몬 채집의 최적 모형에 과밀 (overcrowding)을 넣는다. 최적 전략이 군집 크기에 따라 달라진다 (초록). CPFA 원 논문은 군집에 맞춘 전략이 페로몬을 훨씬 자주 쓴다고 적는다 (p. 60) |
| 프로젝트 안의 증거 | `q_map` 0.5 대 0의 주효과 (조정 seed, 보고 전용): 군집 +16.45 [9.77, 23.46], powerlaw +7.01 [2.99, 11.68], random 0.00 (`results/real/S2/S2_effects.csv:15`, `:9`, `:3`). 군집 붕괴 수는 `q_map` 0인 설정 4개에서 12, 12, 11, 13회, 0.5인 설정 4개에서 3, 8, 5, 8회다. 대조군은 12회다 (`results/real/S2/S2_verdict.json:2365-2374`). powerlaw는 엇갈린다. 붕괴는 대조군 3회, 지도 설정 3 ~ 6회다 (`:2354-2363`). 지도 설정 8개가 모두 대조군보다 낮다 (−0.6 ~ −6.7 %, `results/real/S2/S2_config_table.csv:3-10`). 평가 seed에서는 +12.58 %다 (`results/real/S3/improvement.csv`). random은 `q_map` 효과가 0인데도 8개 모두 대조군보다 높다 (같은 파일) |
| 기대 효과 (추론) | random 0 (페로몬이 놓이지 않는다). powerlaw + (대조군이 붕괴하는 seed에서만). 군집 + 에서 큰 + |
| 비용 | 가장 낮다. `q_map` 수준 추가는 코드 0줄, 우회 arm은 약 10줄 (`results/reviews/project_end_architect.md:156`), 페로몬 수 제한은 C++ 약 60줄이다 (`results/reviews/S2_design_update.md:288`) |
| 위험 | (1) "페로몬 → 혼잡 → 낮은 점수"는 아직 추론이다 (`results/real/S1/headroom_memo.md:207`). (2) 둥지 설정에 달려 있다. 작은 둥지 세트의 powerlaw에서는 붕괴가 0회고 이득도 없다 (`results/real/S3/root_cause.md:181`). (3) 군집 분포에서 모집을 줄이면 조용한 seed에서 손해일 수 있다 (붕괴 없는 38개 seed 평균 −6.6개, `:97`). (4) 임무 문장 "아무도 안 간 땅을 찾는다"와 맞지 않는다. 그 문장은 소유자만 고친다 (`DECISIONS.md:94`, D-085) |
| 핵심 인용 | Talamali, Bose, Haire, Xu, Marshall, Reina. Sophisticated collective foraging with minimalist agents: a swarm robotics test. Swarm Intelligence 14(1):25 ~ 56, 2020. https://link.springer.com/article/10.1007/s11721-019-00176-9 . 확인 등급: 초록. Hecker, Moses 2015 (B.1과 같다). 확인 등급: 본문 |

### B.8 학습한 정책 (강화 학습)

| 칸 | 내용 |
| --- | --- |
| 생각 | 로봇의 결정 규칙을 [강화 학습(reinforcement learning, RL)](#term-rl)으로 배운다 |
| 왜 이 과제에 | 분포마다 다른 전략을 손으로 짜지 않아도 된다 |
| 논문 진술 | Yang, Lu 외 2021은 다중 행위자 주의 비평가 (multi-actor-attention-critic) 방법을 중앙 장소 채집에 썼다. 비교 대상은 CPFA와 DDSA다. 학습 환경은 입자 환경 (multi-agent particle environment)이다 (초록). 결과 숫자는 읽지 못했다. ForMIC은 페로몬을 암묵 통신으로 쓰는 분산 강화 학습이다 (arXiv 2006.08152, 초록) |
| 기대 효과 (추론) | 세 분포 모두 알 수 없음 |
| 비용 | 가장 높다. 학습 환경, 보상 설계, ARGoS 연결이 든다 |
| 위험 | 저장소 규칙상 학습은 로컬에서 못 돌린다. Cradle 클러스터에 작업으로 내야 한다 (상위 저장소 `CLAUDE.md` Execution 절). ARGoS가 Cradle에서 도는지는 확인하지 못했다. 입자 환경에서 배운 정책이 ARGoS 물리로 옮겨 가는지도 근거가 없다. 3일 안에는 맞지 않는다 |
| 핵심 인용 | Yang, Lu, Xu, Ding, Gao. Multi-Actor-Attention-Critic Reinforcement Learning for Central Place Foraging Swarms. IJCNN 2021. https://www.cs.unm.edu/~lukey11/2021IJCNN_final.pdf . 확인 등급: 초록. 이 논문의 Qi Lu가 과제 교수와 같은 사람인지는 확인하지 않았다 |

## C. 비교 표

- 이 절의 용어: [유전 알고리즘(genetic algorithm, GA)](#term-ga), [격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA)](#term-gcfa), [적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC)](#term-arpc), [다중 분산 양방향 나선 알고리즘(Multiple-Distributed Bidirectional Spiral Algorithm, MDBSA)](#term-mdbsa), [프런티어(frontier)](#term-frontier), [레비 걸음(Lévy walk)](#term-levy), [강화 학습(reinforcement learning, RL)](#term-rl).

- 기대 이득 기호: `++` 큼, `+` 작음, `0` 없음, `−` 손해 위험, `?` 알 수 없음. **모두 추론이다.** 어떤 출처도 이 과제 조건에서 재지 않았다.
- 증거 세기: 강 = 이 저장소의 저장된 값이 직접 가리킨다. 중 = 다른 조건의 논문 본문 값이 있다. 약 = 초록이나 추론뿐이다.
- "마감에 맞나"의 뜻: 오늘은 2026-12-08이다. 마감 2026-12-11까지 3일이다. 실행은 한 코어 순차, 실행당 약 6초다 (`DESIGN.md:82`). 630회가 약 50분이다 (`DESIGN.md:149`). 실행은 소유자나 메인 세션이 정한다.

| # | 선택지 | random | powerlaw | 군집 | 구현 비용 | 증거 세기 | 마감에 맞나 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 프로젝트의 선택: 쿼드트리 지도 + 예약 + `q_map` 0.5 | 저장된 값 +2.64 % | 저장된 값 +12.58 % | 저장된 값 +6.43 % (not resolved) | 이미 끝남 | 강 (주 세트). 단 둥지 설정에 따라 단어가 바뀐다 | 끝남 |
| 1 | 이 경기장에 맞춘 CPFA 재조정 (GA 전체 예산) | 0 / + | + | + / ++ | 높음 (약 133시간, 손 계산) | 중 (원 논문 p. 59, 조건 다름) | 아니다 |
| 1' | 같은 것의 축소판: 페로몬 값 2개만 작은 격자로, 두 arm 같은 예산 | 0 | + | + | 낮음 (코드 0줄, XML 값만) | 중 | 맞는다 (수백 회 규모일 때) |
| 2 | 방문 격자 (GCFA) | 0 / + | 0 | 0 / − | 낮음 | 중 (다른 지표) | 맞지만 새로 얻을 것이 없다 |
| 3 | 반발 군집 (ARPC) | 0 / + | − | 0 | 높음 | 중 (다른 지표) | 아니다 |
| 4 | 프런티어 + 효용 깎기 | 0 | 0 | 0 | 이미 들어 있음 | 강 (프로젝트가 잼. 목표에 못 닿음) | 해당 없음 |
| 5 | 체계적 훑기 (나선, 왕복, 레비) | + | ? | 0 / − | 중간 | 중 (MDBSA 12분, CPFA 대조 없음) | 아니다 |
| 6 | 구역 배정, 과업 나누기 | + | ? | − | 중간 | 약 | 아니다 |
| 7a | 모집 조절: 지도 없는 우회 arm + `q_map` 1.0 | 0 | ? / + | + / ++ | 가장 낮음 (약 10줄) | 분포마다 다르다. 군집 = 중 (조정 seed와 사후 분할이 같은 쪽). powerlaw = 엇갈림. random = 없음 | 맞는다 |
| 7b | 모집 조절: 페로몬 수 제한 | 0 | + | + / ++ | 낮음 (약 60줄 + 스키마 변경) | 중 (직접 잰 값 없음) | 빠듯하다 |
| 8 | 강화 학습 | ? | ? | ? | 가장 높음 | 약 | 아니다 |

- 행 0의 출처: `results/real/S3/improvement.csv` (`improvement_pct`, `verdict` 열). 작은 둥지 세트에서는 세 분포의 판정 단어가 모두 바뀐다 (`DECISIONS.md:82`, D-073).
- 행 1'의 "수백 회"는 가정한 예산이다. 저장된 계획이 아니다 (추론).
- 행 7a의 실행 규모: 새 seed 블록이면 arm 4개 (대조군, 고정 지도 arm, 우회 arm, `q_map` 1.0)가 든다. 4 × 분포 3개 × seed 50개 = 600회, 약 60분이다 (손 계산, 추론).
- 행 7a의 증거는 "강"이 아니다. 조정 seed의 대비는 보고 전용이고 (D-022), 주 세트의 분할은 사후다 (`review/steps/03_limitations.md:188`).
- 읽는 법: 저장소 안의 값이 가리키고 마감에도 맞는 새 선택지는 7a뿐이다. 1'이 그다음이다. 7a의 값은 이득을 늘리는 데보다 원인을 가르는 데 있다.

## D. 판정

- 이 절의 용어: [중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA)](#term-cpfa), [유전 알고리즘(genetic algorithm, GA)](#term-ga), [영역 쿼드트리(region quadtree)](#term-quadtree), [페로몬(pheromone)](#term-pheromone), [붕괴(collapse)](#term-collapse), [제거 실험(ablation)](#term-ablation), [사전 등록(pre-registration)](#term-prereg), [seed](#term-seed), [arm](#term-arm).

### D.1 프로젝트의 선택은 옳았나

두 축과 두 시점으로 나눠 본다.

| 시점 | 결정 | 과제 1번 (위치 정리, 큰 경기장) | 점수 (12분 수집량) | 판정 |
| --- | --- | --- | --- | --- |
| 2026-11-12 | D-010. 쿼드트리 B를 고름 | 맞다. 과제가 "ultimate goal"이라 부른 일이다 (`review/steps/01_baseline.md:42`). 비용 시험을 통과했다 | 약하다. 같은 날의 조사가 "이득이 작을 수 있다" (`research/informed_search_survey.md:140`)와 "매개변수가 가장 큰 손잡이" (`:98`)를 적었다. 위험 R5도 같은 말을 한다 (`DESIGN.md:832`) | 그때 아는 것으로는 **타당하다**. 과제가 자료 구조를 요구하기 때문이다. 다만 점수 위험은 알고 들어갔다 |
| 2026-11-12 | D-008, D-009. 한 세트 고정, CPFA 값은 안 건드림 | 해당 없음 | 공정성에는 맞다. 그러나 5 × 5 m용 세트를 그대로 썼다 (`DESIGN.md:123`). 같은 예산 재조정 (F4-c)을 적어 두고 쓰지 않았다 | **절반만 타당하다**. 규칙은 맞고, 민감도 세트 하나가 빠졌다 |
| 2026-11-16 | D-049. `q_map`을 0과 0.5로 두고 1.0과 페로몬 수 제한을 뺌 | 해당 없음 | 붕괴는 이미 알려져 있었다 (`results/real/S1/headroom_memo.md:182-186`). 뺀 이유는 실행 상한과 사전에 정한 조치였다 (`results/reviews/S2_design_update.md:280`) | **방어할 수 있다**. 사전 등록 규칙을 지킨 선택이다 |
| 2026-11-17 | D-081. S5를 보고서 뒤로 미룸 | 해당 없음 | 조정 결과에서 `q_map`만 구간이 0을 벗어났다 (`results/real/S2/S2_effects.csv`). 종료 검토가 우회 arm을 약 10줄로 제안했다 (`results/reviews/project_end_architect.md:156`). 그 뒤 돌린 기록이 없다 | **여기가 약한 고리다**. 가장 싼 실험이 가장 큰 질문을 닫는데 돌지 않았다 |

- 한 줄 판정: 선택 자체는 그때의 정보로 타당했다. 약한 곳은 선택이 아니라 후속이다. 이득 경로가 드러난 뒤 (2026-11-17) 그 경로를 시험하는 실행이 없다.
- 후속이 멈춘 이유는 기록에서 찾지 못했다. `PLAN.md:80-81`은 M5가 두 가지를 기다린다고 적는다. S5 후보를 고르거나 건너뜀을 적는 일, 그리고 임무 문장에 대한 소유자의 답이다. `STATUS.md`에는 2026-11-17과 2026-12-08 사이의 줄이 없다. 그래서 이것을 누구의 잘못으로 읽지 않는다.
- 2026-11-16의 소유자 중단 기록 (`STATUS.md:34`)은 M2 도중의 것이다. 그 뒤 작업이 이어졌으므로 이 공백의 이유가 아니다.
- 한 가지 더: 데이터로 걸러진 5개가 모두 "지도 목표를 어떻게 쓸까"에 쓰였다 (A.5 읽는 법 1). 붕괴가 알려진 2026-11-16 뒤에도 그랬다.

### D.2 가장 좋은 선택지 1 ~ 2개

네 가지 제약으로 걸렀다.

| 제약 | 7a 우회 arm + `q_map` 1.0 | 1' 같은 예산 페로몬 재조정 | 7b 페로몬 수 제한 | 1 GA 전체 |
| --- | --- | --- | --- | --- |
| 기전 증거 (페로몬 → 붕괴는 추론, `review/steps/03_limitations.md:190`) | 이 실험이 바로 그 증거를 만든다 | 간접 증거를 만든다 | 직접 처방이나 먼저 7a가 필요하다 | 간접 |
| 공정성 ("original CPFA", D-009) | 지킨다. 대조군은 그대로다 | 지킨다. 두 arm에 같은 예산이고, 원본 대비 숫자는 그대로 둔다 (`DESIGN.md:152`) | 질문이 생긴다 (`results/reviews/S2_design_update.md:290`) | "원본이 아니다" (`DESIGN.md:131`) |
| 실행 예산 (3일, 한 코어) | 약 600회 | 수백 회 | 코드 + 스키마 + 모의 단계 재실행 | 약 133시간 |
| 임무 문장 (소유자만 고침, D-085) | 문장을 시험한다. 고치지 않는다 | 닿지 않는다 | 문장과 어긋난다 | 문장과 어긋난다 |
| 통과 | **통과** | **통과** | 조건부 | 탈락 |

**1순위: 7a. 지도 없는 우회 arm과 `q_map` 1.0 수준.**

- 무엇: 추첨은 페로몬을 건너뛰되 목표는 기준 코드의 무작위 벽 점인 arm을 더한다 (`results/reviews/project_end_architect.md:156`). `q_map` 1.0 arm도 함께 둔다.
- 왜: Step 3의 1위 한계 (이득의 원인이 갈리지 않았다)를 직접 닫는다 (`review/steps/03_limitations.md:236`).
- 그때 가장 좋았을 것: 2026-11-17에 S2 결과가 나온 직후다. 조정 seed가 이미 `q_map`만 가리켰다.
- 지금도 되나: 된다. 코드 약 10줄, [불변성(invariance)](#term-invariance) 검사 재실행, 사전 등록 파일, 약 600회다. 다만 소유자가 실행을 명령해야 한다.
- random에서의 쓸모: random은 페로몬이 놓이지 않는다. 그래서 우회 arm은 대조군과 거의 같아진다 (추론). 고정 지도 arm과 우회 arm의 차이가 곧 "지도 방향"의 몫이다. random이 지도 효과를 가장 깨끗하게 재는 분포다.
- 조건 1: 군집과 powerlaw에서 우회 arm이 지도 arm과 구간 안에서 같으면, 그 두 분포에서 방법은 "모집 조절기"다. 그러면 다음 수는 `q_map` 수준 조정이나 7b다. 임무 문장은 소유자에게 간다 (`results/reviews/project_end_architect.md:190`).
- 조건 2: 우회 arm이 지도 arm보다 낮으면, 지도의 방향이 이득을 더한다. 그러면 지도를 지키고 재탐색 비율 측정 (후보 3)으로 간다.
- seed: 2001 ~ 2050을 다시 쓰지 않는다. 새 블록을 쓴다 (`review/steps/03_limitations.md:262-263`).

**2순위: 1'. 두 arm에 같은 예산으로 페로몬 매개변수를 이 경기장에 맞춘다.**

- 무엇: CPFA의 페로몬 놓는 비율과 증발 속도를 작은 격자로 조정한다. 대조군과 지도 arm에 같은 후보, 같은 seed를 준다 (F4-c, `DESIGN.md:146`).
- 왜: Step 3의 4위 한계 (대조군 세트가 과제 설정용이 아니다)를 닫는다 (`review/steps/03_limitations.md:239`). "이득이 잘못 맞춘 기준선을 고친 것뿐인가"에 답한다.
- 그때 가장 좋았을 것: 2026-11-12에 F4-a와 함께 민감도 세트로 사전 등록했다면 좋았다. 조사가 이미 권했다 (`research/informed_search_survey.md:121`).
- 지금도 되나: 축소판만 된다. GA 전체 예산은 안 된다. 더 싼 대안은 F3-b다. 군집 분포에 16 × 16 m 세트를 쓴 100회 세트다 (`DESIGN.md:135`).
- 주의: 머리 숫자는 "원본 CPFA 대비"로 둔다. 재조정 비교는 옆에 둔다 (`DESIGN.md:152`).
- 7a가 조건 1로 끝나면 이 선택지의 값이 커진다. `q_map` 추첨이 "따라갈 확률"을 거칠게 조정한 것과 같아지기 때문이다 (추론).

### D.3 Step 3의 발견과의 연결

```
Figure 2. Step 3의 발견에서 다음 선택지까지

 발견: 군집과 powerlaw의 이득은 페로몬 분기 건너뛰기에서 나온 것으로 보인다 (추론 포함)
       random의 이득은 그 경로가 아니다 (q_map 효과 0.00)
   │
   ├─ 먼저 가른다 ──► 7a 우회 arm ──┬─ 같다  ──► 모집 조절이 방법이다 ──► q_map 수준, 7b, 1'
   │                                └─ 낮다  ──► 지도가 더한다 ──► 재탐색 측정 (후보 3)
   │
   └─ 기준선을 의심한다 ──► 1' 같은 예산 재조정 또는 F3-b ──► 붕괴가 세트 탓인지 답한다
```

- 캡션: Figure 2는 발견에서 두 선택지로 가는 길을 보인다. 왜: 두 선택지 모두 지도를 더 고치는 일이 아니다.
- 갈래 1의 선택지 (B.2 ~ B.6)는 다음 수가 아니다. 지도 목표가 도착지가 아닌 한 지도의 내용은 점수에 거의 닿지 못한다 (`results/reviews/project_end_architect.md:134`, 추론).
- 단서: random의 작은 이득 (+2.64 %, 구간 하단 0.19 %)은 갈래 1에서 나왔을 수 있다. 7a의 random 결과가 그것을 가른다.
- 보고서만 고칠 때의 최소 조치: 7a와 1'을 "하지 않은 선택지"로 적고 이유 (공정성, 예산, 임무 문장)를 한 줄씩 붙인다.

## 확인 못함 (모음)

| 항목 | 이유 |
| --- | --- |
| 어느 선택지든 이 과제 조건에서의 이득 크기 | 출처가 없다. C절의 기호는 모두 추론이다 |
| CPFA 원 논문의 나머지 쪽 | pp. 50 ~ 52, 59 ~ 61만 읽었다. 확장성 절 (4.3)은 읽지 않았다 |
| Burgard 외 2005의 효용 정의 | 검색 요약이 판본마다 다르다. 본문을 읽지 않았다 |
| Yamauchi 1998 | 출판사 쪽을 찾지 못했다. 서지 목록과 비공식 사본 요약뿐이다 |
| Feola 2026 (레비 조절 상관 무작위 걸음) | Crossref 기록뿐이다. 저자 전체와 학술지 이름 미확인. 인용하지 않았다 |
| Yang, Lu 외 2021의 결과 숫자 | 검색이 결과 문장을 잘랐다. 본문을 읽지 않았다 |
| 모집의 간섭을 다룬 Pitonakova 외 논문 | 검색 요약에 저자와 내용은 있으나 제목을 확인하지 못했다. 인용하지 않았다 |
| 간섭과 군집 크기를 다룬 Lerman, Galstyan 논문 | 못 찾음 |
| ARGoS가 Cradle 클러스터에서 도는가 | 확인한 기록이 없다 |
| GA 133시간 | 손 계산이다 (80,000 × 6초). 원 논문의 평가는 ARGoS가 아니라 단순화한 격자 모의실험이다 |
| 1'의 실행 규모 | 가정이다. 저장된 계획이 없다 |
| 붕괴가 기준 세트 탓인가 | 다른 세트로 돈 실행이 없다 (`review/steps/03_limitations.md:270`) |
| A.5의 개수 | 표의 행을 손으로 셌다. 행을 나누는 법에 따라 달라진다 |
| `results/real/S2/S2_effects.csv`의 값 | 보고 전용이고 조정 seed다. 주장의 근거가 아니다 (D-022) |
| 2026-11-17 뒤 후속 실행이 멈춘 이유 | `PLAN.md:80-81`은 기다리는 두 항목만 적는다. `STATUS.md`에 그 사이의 줄이 없다 |
| random 이득의 경로 | `q_map` 효과가 0.00이라 페로몬 건너뛰기는 아니다. 지도 방향인지 전환 규칙인지 가른 실행이 없다 |
| D-081 뒤 S5나 우회 arm을 돌렸는가 | `prereg/`에 해당 파일이 없다 (Step 3이 확인). `runs/`를 이 단계에서 직접 세지 않았다 |

## 출처

| ID | 출처 | 읽은 방식 |
| --- | --- | --- |
| W-1 | Hecker, Moses 2015. https://cs.unm.edu/~joel/cs351/paper/BeyondPheromones.pdf | pp. 50 ~ 52, 59 ~ 61 쪽 이미지 |
| W-2 | Gonzalez 외 2026. https://arxiv.org/abs/2605.21947 | 검색 요약. 본문은 Step 2 |
| W-3 | Pena-Caballero 외 2026. https://arxiv.org/pdf/2608.16822 | 검색 요약. 본문은 Step 2 |
| W-4 | Wagner 외 1999. https://mic.net.technion.ac.il/files/2022/02/WagnerLB-graph-RAt99.pdf | 검색 요약 |
| W-5 | Burgard 외 2005. https://www.ipb.uni-bonn.de/wp-content/papercite-data/pdf/burgard05tro.pdf | 검색 요약 |
| W-6 | Yamauchi 1998. https://sfbtr8.spatial-cognition.de/aigaion/index.php/publications/show/2391.html | 서지 목록 |
| W-7 | Fricke 외 2016. https://researchr.org/publication/FrickeHGTM16 | 검색 요약 |
| W-8 | Choset 2001. https://www.doi.org/10.1023/A:1016639210559 | 검색 요약 |
| W-9 | Nauta 외 2020. https://ebooks.iospress.nl/pdf/doi/10.3233/FAIA200090 | 검색 요약 |
| W-10 | Pini 외 2011. https://link.springer.com/doi/10.1007/s11721-011-0060-1 | 검색 요약 |
| W-11 | Kapoutsis 외 2017. https://zenodo.org/records/2591050 | 검색 요약 |
| W-12 | Talamali 외 2020. https://link.springer.com/article/10.1007/s11721-019-00176-9 , https://shura.shu.ac.uk/25216 | 검색 요약 |
| W-13 | Yang 외 2021. https://www.cs.unm.edu/~lukey11/2021IJCNN_final.pdf | 검색 요약 |
| W-14 | ForMIC. https://arxiv.org/abs/2006.08152v1 | 검색 요약 |
| L-1 | `DECISIONS.md`, `DESIGN.md`, `PLAN.md` 1 ~ 45줄, `research/informed_search_survey.md` 67 ~ 198줄, `research/lu_papers_p2.md` 127 ~ 178줄, `research/applied_vs_not.md` 113 ~ 145줄, `prereg/idea_status.json`, `prereg/idea_*.json` 일부 줄 | 직접 읽음 |
| L-2 | `results/reviews/project_end_architect.md` 104 ~ 200줄, `results/reviews/S2_design_update.md` 242 ~ 293줄, `results/real/S1/headroom_memo.md` 164 ~ 209줄, `results/real/S2/S2_effects.csv`, `results/real/S2/S2_verdict.json` 2338 ~ 2400줄, `results/real/S3/root_cause.md` 85 ~ 110줄과 172 ~ 184줄, `results/real/S3/improvement.csv` | 직접 읽음 |
| L-3 | `vendor/Collision_Free_CPFA/evolved_parameters.txt` (git 무시 폴더) | 직접 읽음 |

<a id="terms"></a>

## 용어 부록

- <a id="term-ablation"></a>제거 실험(ablation): 부품 하나를 끄고 돌려서 그 부품의 몫을 재는 실험.
- <a id="term-arm"></a>arm: 비교 실험의 한 갈래. 여기서는 대조군 `cpfa`와 지도 arm `qmap`.
- <a id="term-arpc"></a>적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC): 지나간 자리의 반발 표시를 군집으로 묶어 그 밖으로 로봇을 보내는 방법.
- <a id="term-boustrophedon"></a>왕복 훑기(boustrophedon): 밭을 갈듯 줄을 바꿔 가며 왔다 갔다 덮는 경로.
- <a id="term-collapse"></a>붕괴(collapse): 한 실행의 수집량이 정한 선 아래로 떨어진 경우. 선은 페로몬 없는 대조군 평균의 0.6배다 (D-047).
- <a id="term-cpfa"></a>중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA): 개미를 본뜬 채집 알고리즘. 과제의 기준선이다.
- <a id="term-crw"></a>상관 무작위 걸음(correlated random walk, CRW): 다음 걸음의 방향이 앞 걸음의 방향과 닮은 무작위 걷기. CPFA의 기본 탐색이다.
- <a id="term-dbscan"></a>DBSCAN (Density-Based Spatial Clustering of Applications with Noise): 점이 빽빽한 곳을 군집으로 묶는 방법.
- <a id="term-ddsa"></a>분산 결정적 나선 알고리즘(distributed deterministic spiral algorithm, DDSA): 로봇들이 겹치지 않는 나선 경로로 덮는 방법.
- <a id="term-fidelity"></a>정착 기억(site fidelity): 로봇이 방금 먹이를 찾은 자리로 스스로 돌아가는 행동.
- <a id="term-frontier"></a>프런티어(frontier): 탐사한 땅과 안 한 땅의 경계.
- <a id="term-ga"></a>유전 알고리즘(genetic algorithm, GA): 후보 값 묶음을 여러 세대에 걸쳐 고르고 섞어 좋은 값을 찾는 방법.
- <a id="term-gcfa"></a>격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA): 방문 횟수 격자로 덜 간 곳에 로봇을 보내는 방법. 교수가 준 논문이다.
- <a id="term-halo"></a>후광(halo): 먹이를 집은 자리 둘레. 그 안의 방문 점을 지워 칸을 열어 둔다.
- <a id="term-invariance"></a>불변성(invariance): 새 기능을 껐을 때 실행 결과가 기준 코드와 똑같은 성질. 대조군이 원본과 같다는 근거다.
- <a id="term-levy"></a>레비 걸음(Lévy walk): 짧은 걸음이 많고 아주 긴 걸음이 가끔 섞이는 무작위 걷기.
- <a id="term-mdbsa"></a>다중 분산 양방향 나선 알고리즘(Multiple-Distributed Bidirectional Spiral Algorithm, MDBSA): 경기장을 영역으로 나누고 영역마다 나선으로 덮는 방법.
- <a id="term-mpfa"></a>다중 장소 채집 알고리즘(multiple-place foraging algorithm, MPFA): 둥지를 여러 개 두는 CPFA 변형.
- <a id="term-overcrowding"></a>과밀(overcrowding): 한곳에 로봇이 너무 몰려 서로 길을 막는 상태.
- <a id="term-partition"></a>과업 나누기(task partitioning): 한 일을 하위 일로 쪼개 로봇들이 나눠 맡는 것.
- <a id="term-pheromone"></a>페로몬(pheromone): 먹이 자리를 서버에 올린 표시. 다른 로봇이 그 자리로 간다. 시간이 지나면 약해진다.
- <a id="term-prereg"></a>사전 등록(pre-registration): 실행 전에 판정 기준을 파일로 적어 두는 것.
- <a id="term-quadtree"></a>영역 쿼드트리(region quadtree): 정사각형을 네 조각으로 거듭 나누는 나무 구조. 필요한 곳만 잘게 나눈다.
- <a id="term-reservation"></a>예약(reservation): 한 로봇에게 준 목표 둘레를 잠시 다른 로봇에게 주지 않는 것.
- <a id="term-respawn"></a>다시 생김(respawn): 자원을 집으면 새 자원이 다른 자리에 놓이는 것.
- <a id="term-rl"></a>강화 학습(reinforcement learning, RL): 보상을 받으며 시행착오로 행동 규칙을 배우는 방법.
- <a id="term-seed"></a>seed: 무작위 수의 시작값. 같은 seed면 같은 초기 배치가 나온다.
- <a id="term-smoke"></a>연기 시험(smoke run): 돌아가는지만 보는 짧은 시험 실행.
- <a id="term-stigmergy"></a>스티그머지(stigmergy): 환경에 남긴 표시를 통해 간접으로 협력하는 방식. 페로몬이 그 예다.
- <a id="term-utility"></a>효용(utility): 한 목표로 갔을 때 새로 얻을 것으로 기대하는 값. 다른 로봇이 이미 가는 곳은 효용이 낮다.
