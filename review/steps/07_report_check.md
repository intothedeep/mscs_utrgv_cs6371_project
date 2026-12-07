# Step 7 of 8: 보고서 점검(report check)

- 작성일: 2026-12-08. 읽기 전용 검토다. LaTeX 빌드, 실행, Python 실행, 기존 파일 수정은 하지 않았다.
- 프로젝트 루트: `/Users/tio/Documents/mscs_utrgv/mscs_utrgv_cs6371_robot/submodule_project`. 아래 경로는 이 루트 기준이다.
- 앞 단계: `review/steps/01_baseline.md`, `02_prior_work.md`, `03_limitations.md`, `05_process_audit.md`, `06_experiment_chain.md`. 인용만 하고 다시 하지 않았다.
- 읽은 것: `paper_report/main.tex` 924줄 전부, `paper_report/main.pdf` 11쪽 전부, `paper_report/slides/slides.tex`와 `slides.pdf` 14장, 과제 PDF 3쪽, `paper_report/make_figures.py`.
- "줄"은 `paper_report/main.tex`의 줄 번호다. "쪽"은 `main.pdf`의 쪽 번호다.
- 고칠 문장은 영어로 적었다. 보고서가 영어이기 때문이다. 문장은 제안이다. 본문 문장의 최종 선택은 소유자의 것이다.
- 용어 풀이는 맨 끝 [용어 부록](#terms)에 있다.

## 결론 먼저

**보고서는 과제 요구 4개를 모두 채우고 숫자도 저장 파일과 맞는다. 그러나 앞머리(제목, [초록(abstract)](#term-abstract), 서론)가 뒤쪽 본문이 인정한 사실보다 세게 말한다. 분량은 "본문 6 ~ 7쪽 + 부록"으로 다시 나누기를 권한다.**

핵심 6줄:

- 요구 충족: 13행 중 충족 10, 일부 3, 없음 0 (A절). 일부 3개는 둥지 반지름의 두 읽기, "원본 [CPFA](#term-cpfa)"의 뜻, 탐색 전략의 개선이다.
- 숫자 대조: 표 3과 표 9의 값 66개를 `results/real/S3/improvement.csv`, `results/real/S4/improvement.csv`와 견줬다. 불일치는 0개다.
- 과장과 불일치는 18개다 (C절). 틀린 문장이 1개 있다. 줄 585의 "Only the quadtree is flat in both cost and memory"다. 줄 805는 [조정(tuning)](#term-tuning) [seed](#term-seed) 10개의 값을 일반 사실처럼 쓴다.
- 가장 큰 문제는 순서다. 초록과 서론은 "지도가 +12.58 %를 냈다"로 연다. "이득은 [페로몬(pheromone)](#term-pheromone) 분기 건너뛰기에서 온 것으로 보인다"는 7쪽과 8쪽에 처음 나온다.
- 핵심 표와 상자 그림이 6쪽에 있다. 본문 설명은 4 ~ 5쪽에 있다. 채점자가 가장 먼저 찾는 것이 가장 늦게 나온다.
- 슬라이드 14장은 판정 단어와 숫자가 보고서와 같다. 그러나 화면 어디에도 "페로몬 건너뛰기"라는 말이 없다.

```
Figure 1. 보고서의 주장 세기: 앞머리 대 본문

 위치            지도가 이득을 냈다고 말하는 세기
 제목 (줄 37)     ██████████  "Informed Search with a ... Visit Map"
 초록 (줄 51)     █████████   "+2.64 %, +12.58 % more items"   (기전은 줄 55에 한 줄)
 서론 (줄 62-72)  █████████   작은 둥지 세트와 기전을 말하지 않는다
 결과 (줄 465)    ███████     판정 단어 그대로. "no distribution was worse"
 원인 (줄 747)    ███         "gain comes mostly from the pheromone skip (inference)"
 결론 (줄 825)    ██          "the gain is not a stable effect of the map"
```

- 캡션: Figure 1은 같은 결과를 말하는 세기를 절마다 견준다. 왜: 고칠 곳은 뒤쪽이 아니라 앞머리다.
- 막대 길이는 검토자의 읽기다. 잰 값이 아니다. 설명용 값(Illustrative values).

## 0. 무엇을 알려고 하나

| 칸 | 내용 |
| --- | --- |
| 질문 | 제출 보고서와 슬라이드가 과제 요구를 채우나. 저장된 판정보다 세게 말하는 곳이 있나. 분량은 얼마가 맞나 |
| 왜 중요한가 | 채점자는 보고서를 본다. 실험이 맞아도 보고서가 세게 말하면 신뢰를 잃는다 |
| 쓴 자료 | 보고서 원본과 PDF, 슬라이드, 과제 PDF, 판정 파일 2개, Step 1 ~ 6 파일, 학회 공고 4곳 |
| 한 일 | (1) 요구 대조 (2) 구조 점검 (3) 문장 대 판정 대조 (4) 사슬 점검 (5) 그림과 표 점검 (6) 슬라이드 점검 (7) 분량 비교 (8) 수정 순위 |

## A. 과제 요구 충족

- 요구 목록은 `review/steps/01_baseline.md:31-62` (A.1, A.2)에서 옮겼다.
- 과제 원문은 이 단계에서도 3쪽을 다시 읽어 확인했다.

| # | 요구 (과제 쪽) | 보고서의 자리 | 판정 | 남은 문제 |
| --- | --- | --- | --- | --- |
| 1 | 위치를 효율적으로 정리하는 알고리즘 구현 (p. 2) | 4절 (3 ~ 4쪽), Figure 2, 줄 325-350. [영역 쿼드트리(region quadtree)](#term-quadtree)다 | 충족 | 없음 |
| 2 | 서버가 안 간 곳을 더 빨리 찾는다 (p. 2) | 6.3절 (5쪽), Table 4, Table 5, Figure 6 | 충족 | 큰 경기장은 합성 입력뿐이다. 보고서가 적는다 (줄 624) |
| 3 | 격자의 한계 (큰 경기장에서 칸이 커진다)를 넘는다 (p. 2) | 3.2절 (2쪽), 줄 229-240 | 충족 | 비교 상대의 선택이 한쪽이다 (C절 4번) |
| 4 | 힌트: 크기가 다른 [군집(cluster)](#term-cluster) (p. 2) | 4.2절. 쿼드트리 칸의 크기가 다르다 (줄 328) | 충족 | 과제 힌트에 답했다는 문장이 없다. 한 줄이면 된다 |
| 5 | 힌트: 기록 수를 줄이되 방문 여부는 가른다 (p. 2) | 줄 335 (형제 칸 병합), Table 4의 바이트 | 충족 | 위와 같다 |
| 6 | "탐색 전략을 개선한다. 이것이 최종 목표다" (p. 2) | 4.4절, 4.5절, 6.1절 | 일부 | 지도 내용이 탐색 위치를 바꾸지 못했다고 보고서가 적는다 (줄 761) |
| 7 | 3개 분포에서 평가 (p. 2) | 6.1절, Table 3 (6쪽), Figure 3 | 충족 | 없음 |
| 8 | Table 1 설정: 10 × 10 m, 자원 256, 로봇 24, 12분 | Table 1 (1쪽), 줄 448 | 충족 | 없음 |
| 9 | Table 1 설정: 수집 구역 반지름 0.25 m | 5.2절 (4쪽), Table 2 | 일부 | 주 세트의 실제 반지름은 0.456 m다 (줄 407). 0.25 m 세트에서는 판정이 다르다 |
| 10 | 분포당 50회 실행 | Table 2, 줄 450. [arm](#term-arm)마다 seed 50개 | 충족 | 없음 |
| 11 | 원본 CPFA와 비교 (p. 3) | 5.1절 (3 ~ 4쪽), Table 3 | 일부 | 대조군은 우리 빌드다. 교수 코드와의 일치는 15쌍, 둥지 값 하나다 (줄 393, 830) |
| 12 | 3개 분포의 [상자 그림(box plot)](#term-boxplot), 상자마다 50회 (p. 3) | Figure 3 (6쪽), Figure 5 (8쪽) | 충족 | 요구는 채웠다. 자리가 본문보다 1 ~ 3쪽 뒤인 것은 E절의 문제다 |
| 13 | 수집량의 % 개선을 보인다 (p. 3) | 초록 줄 51-53, Table 3, Figure 3 위 글자 | 충족 | 군집 분포는 "not resolved"다. 보고서가 그대로 적는다 |

합계: 충족 10, 일부 3, 없음 0.

- 과제에 없는 것: 보고서 양식, 쪽수, 발표, 마감 (`review/steps/01_baseline.md:64-75`). 그래서 양식과 분량은 채점 항목이 아니다.
- 과제의 채점 문장: "I will compare your foraging scores to those of other teams" (p. 3). 점수 표가 가장 먼저 보여야 한다.
- 9번이 가장 위험하다. 교수가 뜻한 반지름이 실효 0.25 m라면 과제 설정의 결과는 작은 둥지 세트다. 그 세트의 개선율은 +0.48 %, −1.14 %, +11.41 %다 (`results/real/S4/improvement.csv`).
- 교수에게 물은 기록은 없다 (`review/steps/01_baseline.md:85`).

## B. 연구 보고서 구조

| 부분 | 있나 | 자리 | 품질 | 고칠 것 (줄) |
| --- | --- | --- | --- | --- |
| 초록(abstract) | 있다 | 줄 44-58 | 보통 | 숫자는 맞다. 기전 문장을 위로 올린다. 둥지 반지름 두 읽기를 한 줄로 푼다 (줄 54). C절 1, 2번 |
| 서론: 문제 | 있다 | 1.1, 1.2절 (줄 74-107) | 잘함 | 과제 문장을 충실히 옮겼다. 고칠 것 없음 |
| 서론: 기여 | 약하다 | 줄 62-72 | 부족 | 기여 목록이 없다. 3줄 목록을 넣는다: 자료 구조, 사전 등록 평가, 원인 분석. 작은 둥지 결과와 기전을 넣는다 (줄 71 뒤) |
| 서론: 목차 | 있다 | 1.3절 (줄 132-140) | 보통 | 9줄이다. 분량을 줄일 때 가장 먼저 뺄 후보다. 삭제는 소유자 결정이다 |
| 관련 연구 | 있다 | 2절, 3절 (줄 158-264) | 보통 | 숫자는 원문과 맞다 (`review/steps/02_prior_work.md:259-270`). 서술 8곳을 고친다 (C.3절). Lu 연구실 밖 문헌은 0편이다 |
| 방법 | 있다 | 4절 (줄 267-382) | 잘함 | 4.5절이 "만든 대로의 동작"을 숨기지 않는다. 줄 272 뒤에 4.5절을 가리키는 한 줄을 더한다. 조정 안 한 값 4개를 적는다 (줄 359 뒤) |
| 실험 설정 | 있다 | 5절 (줄 385-459) | 잘함 | 판정 규칙이 결과보다 먼저 나온다. 기준선 매개변수 세트의 출처를 더한다 (줄 261) |
| 결과 | 있다 | 6절 (줄 462-626) | 잘함 | 표 3이 좋다. Holm 값 0.201을 줄 470에 올린다. 줄 585를 고친다 |
| 논의 (왜) | 있다 | 7절 (줄 629-763) | 보통 | 내용은 강하다. 숫자가 문단에 몰려 있다. 7.5절이 사실상 논의다. 맨 앞으로 올린다 |
| 한계 | 있다 | 9.2, 9.3절 (줄 823-843) | 보통 | 6개 항목이다. 빠진 5개를 더한다 (C.2절). `review/steps/03_limitations.md:226-230`은 42개 중 15개가 없다고 센다 |
| 향후 연구 | 있다 | 9.4절 (줄 846-857) | 보통 | 다음 실험 3개를 이름만 적는다. 각 실험이 무엇을 가르는지 한 줄씩 더한다. S5를 왜 안 돌렸는지 적는다 |
| 결론 | 있다 | 9.1, 9.2절 | 잘함 | "성립한다"와 "성립하지 않는다"를 나눈 것이 좋다. 줄 819-821만 고친다 |
| 참고문헌 | 있다 | 줄 867-879 | 부족 | 9편이다. 그중 1편은 과제 문서, 1편은 Wikipedia, 1편은 못 읽은 글이다. 서지 4곳을 고친다 (C.3절) |
| 재현성, 부록 | 일부 | 부록 A (줄 888-922) | 부족 | 통계 표 하나뿐이다. 코드 위치, seed, 커밋, 실행 방법이 없다. 3줄 "Reproducibility" 문단을 더한다 |

합계: 잘함 5, 보통 6, 부족 3.

- 구조에서 가장 잘한 것: [사전 등록(pre-registration)](#term-prereg)한 판정 규칙을 먼저 적고 불리한 결과를 같은 표에 놓았다 (줄 452-458, Table 3).
- 구조에서 가장 약한 것: 서론이 기여와 한계를 요약하지 않는다. 독자는 8쪽까지 가야 "성립하지 않는 것"을 본다.
- 문장 길이: 거의 모든 문장이 15단어 이하다. 대신 문단이 숫자 나열이 된 곳이 있다 (7.1 ~ 7.3절). 표로 옮기면 읽기 쉽다.

## C. 정직성과 일관성

### C.0 저장된 판정과 숫자 대조

| 대조한 것 | 출처 | 결과 |
| --- | --- | --- |
| Table 3의 30칸 (평균 2개, 개선율, 구간 양끝) | `results/real/S3/improvement.csv`, `results/real/S4/improvement.csv` | 30칸 모두 같다 |
| Table 9의 36칸 (중앙값 2개, 평균 차, Wilcoxon, Holm, 검출 크기) | 같은 두 파일 | 36칸 모두 같다 |
| 판정 단어 6개 | 같은 두 파일의 `verdict` 열 | 6개 모두 같다 |
| 초록과 서론의 개선율 3개 | `results/real/S3/improvement.csv` | 같다 |
| 지도 확률의 주 효과 (줄 803-805) | `results/real/S2/S2_effects.csv:3`, `:9`, `:15` | 같다. random 0.0, powerlaw 7.01, 군집 16.45 |
| Table 4의 flat, n = 12 행 | `results/real/bench/bench.csv:56-57` | 같다. 나머지 3행은 견주지 않았다 |
| 줄 793의 1.6 ~ 4.0 % | `results/real/SW/SW_verdict.json:2020`, `:2077`, `:2134` | 같다. 0.0159, 0.0231, 0.0397 |

- 결론: 숫자를 잘못 옮긴 곳은 찾지 못했다. 문제는 숫자가 아니라 문장이다.

### C.1 과장과 불일치 (무게 순)

- "저장된 사실" 칸의 판정과 기전은 과제가 준 요약과 `review/steps/03_limitations.md` B3절 (K1 ~ K7)에서 왔다.

| # | 줄 | 보고서의 말 | 저장된 사실 | 고칠 문장 (제안) |
| --- | --- | --- | --- | --- |
| 1 | 51-57 | 초록이 이득 숫자로 연다. 기전은 줄 55에 "gain sits on seeds where the control arm collapses"뿐이다 | 이득은 페로몬 분기 건너뛰기에서 온 것으로 보인다. 시험하지 않았다 (D-085, `DECISIONS.md:94`) | 줄 55 뒤에 더한다: `The gain likely comes from skipping the pheromone branch, not from the map content.` `We did not run the ablation that would test this.` |
| 2 | 54 | "With a nest of 0.25 m radius, only clustered food improved." | 주 세트도 파일 값은 0.25다. 실효 반지름이 0.456 m다 (줄 407). 초록만 읽으면 줄 51-53과 줄 54가 서로 어긋나 보인다 | 줄 54를 바꾼다: `The code scales the nest radius, so 0.25 m has two readings.` `Under the smaller reading, only clustered food improved.` |
| 3 | 62-72 | 서론 첫 문단이 주 세트의 두 개선만 든다 | 작은 둥지 세트에서는 군집 분포만 개선됐다. 세 단어가 모두 바뀐다 (줄 525) | 줄 71 뒤에 더한다: `With the smaller nest reading, only clustered food improved.` `We did not show that the map content causes the gain.` |
| 4 | 56, 65, 817 | "133 against 582,088 for a grid at the same cell size" | 같은 칸 크기의 격자가 둘이다. 가까운 칸 질의 격자는 12,321이다 (Table 4). 가정한 학생 격자는 1,156이다. 582,088은 3 × 3 최소 합 규칙으로 전부 훑은 값이다 (`review/steps/03_limitations.md:197`, K2) | 세 곳 모두 뒤에 더한다: `A nearest-cell query on a fine grid takes 12,321 operations.` `The assumed 12 by 12 student grid takes 1,156 with 6.65 m cells.` |
| 5 | 564, 566 | Table 4에 "Student grid, equal resolution"과 "Fine grid, 0.3125 m cells"가 나란히 있다 | 왜 같은 칸 크기에서 582,088과 12,321로 갈리는지 본문에 없다 | 줄 545 뒤에 더한다: `That grid sums every 3 by 3 block, as the grid paper describes.` `The fine grid answers the same nearest-cell query as the quadtree.` |
| 6 | 585 | "Only the quadtree is flat in both cost and memory." | **틀렸다.** n = 12 격자도 둘 다 평평하다. 80 m와 320 m에서 1,156회, 576바이트로 같다 (`results/real/bench/bench.csv:57`, `:93`). flat list도 둘 다 평평하다 (`:56`, `:92`). 보고서의 줄 226과 줄 584도 그렇게 적는다. Figure 6의 1번, 2번 선도 수평이다 | 바꾼다: `Among structures with 0.3125 m cells, only the quadtree is flat in both.` |
| 7 | 805 | "On random food it is 0, since random food leaves no pheromone to skip." | **너무 넓게 말한다.** 조정 seed 10개에서는 맞다. 값이 0.0이고 구간도 0.0 ~ 0.0이다 (`results/real/S2/S2_effects.csv:3`). 그러나 줄 680은 평가 seed 2014가 random에서 페로몬을 따랐다고 적는다. "random에는 페로몬이 없다"는 일반 문장은 성립하지 않는다 | 바꾼다: `On random food it is 0 on all 10 tuning seeds.` `This holds for those seeds only, since one evaluation run did follow pheromone.` |
| 8 | 821 | "Each non-improving cell has a cause that we traced to saved data." | 원인은 [사후(post hoc)](#term-posthoc) 분할과 추론에 기댄다. 한 칸은 "not shown"이다 (`review/steps/03_limitations.md:200`, K5) | 바꾼다: `Each non-improving cell has a post hoc analysis.` `Its last causal link is an inference.` |
| 9 | 466, 819, 820 | "No distribution was worse." | 규칙의 단어다. 구간 하단은 −3.18 %와 −8.55 %다. 작은 둥지 powerlaw의 점 추정은 −1.14 %다 (K4) | 줄 466을 바꾼다: `No interval lay fully below 0.` 줄 820 뒤에 더한다: `Powerlaw food had a point value of -1.14 % there.` |
| 10 | 69 | "compared with the original CPFA" | 대조군은 우리 빌드에서 스위치를 끈 것이다. 교수 코드와의 일치는 15쌍이다 (줄 393) | 바꾼다: `Each figure is a mean over 50 paired seeds against the control arm.` `The control arm matched the original code in 15 of 15 checked pairs.` |
| 11 | 128 | Table 1 캡션: "every run in this report uses it" | 작은 둥지 세트는 파일 값 0.137을 쓴다 (줄 422) | 바꾼다: `Why: the primary set uses these values as written.` |
| 12 | 261 | "the vendor repository ships one 10 m parameter set, for random food" | 그 세트는 5 × 5 m, 자원 64개, 로봇 2대에 맞춰 진화한 것이다 (`DESIGN.md:123`). 과제 설정과 다르다 (`review/steps/03_limitations.md:181`, E6) | 줄 261 뒤에 더한다: `That set was evolved for a 5 m arena, 64 resources, and 2 robots.` `Control collapses may be a side effect of this set (inference).` |
| 13 | 626 | "we leave those rows out" | Table 5는 뺐다. Figure 6과 슬라이드 11은 10 m와 20 m를 0으로 그린다 | 바꾼다: `Table 5 leaves those rows out, and Figure 6 draws them at 0.` |
| 14 | 793 대 376 | 도착 비율이 "1.6 % to 4.0 %"와 "0.26 % to 1.10 %"로 둘이다 | 분모와 세트가 다르다. 앞은 조정 seed의 도착 수 / 지도 출발 수다. 뒤는 평가 세트의 행 기준이다. 독자에게는 모순으로 보인다 | 줄 793의 칸을 바꾼다: `On tuning seeds, 1.6 to 4.0 % of map trips arrive.` `These tactics start too rarely.` |
| 15 | 684, 727 | 본문은 작은 둥지 random을 "+0.76" (49 seed)로, Table 7은 "+0.30" (50 seed)로 적는다 | 둘 다 맞다. 뺀 seed가 다르다 (`results/real/S4/root_cause_random.md:91`, `results/real/S4/sensitivity_note.md:27`). 설명이 없다 | 줄 684 뒤에 더한다: `Table 7 keeps that seed in the small-nest column, which gives +0.30.` |
| 16 | 829, 857 | "The ablation ... was not run." "None has run." | 이유가 없다. 계획은 있었고 기한 2026-11-27이 지났다 (`review/steps/05_process_audit.md:20`) | 줄 829 뒤에 더한다: `It was planned and was not run before the deadline.` (사실 확인은 소유자) |
| 17 | 148 | Figure 1: "300 paired runs per set" | 300회는 150쌍이다 (Table 2) | 바꾼다: `300 runs (150 pairs) per set` |
| 18 | 37, 147 | 제목과 Figure 1의 틀이 "지도로 하는 정보 탐색"이다 | 측정된 이득 경로와 다르다. [임무(mission)](#term-mission) 문장과 어긋난다 (K1). 임무 문장은 소유자만 고친다 | 제목은 소유자 결정이다. 최소 수정: Figure 1의 "Causes" 상자를 `Causes: gain follows the pheromone skip (inference)`로 바꾼다 |

- 틀린 문장은 6번 1개다. 7번은 좁은 근거를 넓게 말한 문장이다. 나머지 16개는 빠진 단서나 한쪽으로 고른 숫자다.
- 뒤쪽 본문은 정직하다. 줄 711, 747-763, 825-832가 불리한 사실을 그대로 적는다. 고칠 곳은 앞머리와 결론의 "성립한다" 문단이다.

### C.2 한계 목록에 더할 것

- 출처: `review/steps/03_limitations.md` B절에서 "no" 또는 "partly"인 높음과 중간 항목.

| # | 더할 한계 (ID) | 넣을 자리 | 문장 (제안) |
| --- | --- | --- | --- |
| 1 | 모의실험만, 위치 잡음 0 (E13, M4) | 줄 842 뒤 | `All runs are simulations with zero position noise.` |
| 2 | 작은 둥지 세트는 독립 재현이 아니다 (E11) | 줄 842 뒤 | `The small-nest set reuses the seeds and settings, so it is not a replication.` |
| 3 | 다중 비교와 [Holm 보정(Holm adjustment)](#term-holm) (E3, E4) | 줄 470 | `The Holm-adjusted p is 0.201.` |
| 4 | 쌍 비교가 부분적이다 (E8) | 줄 450 뒤 | `Paired seeds share the first layout only, because respawn positions diverge.` |
| 5 | 다시 생김으로 분포가 흐려진다 (E9) | 줄 256 뒤 | `Respawn moves clustered and powerlaw layouts toward random over a run (not measured).` |
| 6 | 조정 안 한 구조 값 4개 (M6) | 줄 359 뒤 | `Cell size, logging period, reservation radius, and stale time were not tuned.` |

### C.3 Step 2 G절의 인용 수정 (적용 목록)

- 출처: `review/steps/02_prior_work.md:272-283`. 여기서는 적용할 문장만 적는다.

| ID | 줄 | 고칠 것 | 문장 (제안) |
| --- | --- | --- | --- |
| M1 | 176-181 | "추정"을 지운다. 받은 논문이 GCFA다 | `The professor shared the GCFA paper with the class.` `The handout itself names no title.` |
| M2 | 180, 874 | "workshop"을 지운다. 학회 이름을 적는다 | `An earlier paper is cited at the ANT 2025 conference.` `We did not find it, so the link to GCFA is an inference.` |
| M3 | 257-258 | 숫자 하나로 쓰지 않는다. 원 출처를 넣는다 | `The lab papers cite half to 75 % of the time for the last 12 %.` 참고문헌에 Hecker 외 IROS 2015를 더한다 |
| M4 | 250 | 진 상대와 구간을 좁힌다 | `On the last 10 % of powerlaw food, ARPC is slower than the grid method.` |
| M5 | 873 | 학회 출판본을 적는다 | `In Proc. UR 2026, pp. 321 to 328, DOI 10.1109/UR69537.2026.11626681.` 학회의 전체 이름은 Crossref 기록에서 옮긴다. 이 단계에서 확인하지 않았다. arXiv 번호는 함께 둔다 |
| M6 | 875 | "Submitted to DARS"를 지운다 | arXiv comment 그대로: `14 pages, 5 figures, 18th Int. Symp. on Distributed Autonomous Robotic Systems.` |
| M7 | 871 | MPFA의 단검표(†)를 뗀다. Step 2가 7쪽을 다 읽었다 | 줄 171의 주석 "numbers not read in place"도 지운다 |
| M8 | 172 | 둥지가 아니라 여러 depot이 움직인다 | `Dynamic depots move to the centroids of recent finds.` |

- M5의 쪽 범위는 참고문헌이라서 줄표(en dash)를 써도 된다 (`.claude/rules/writing/paper.md` §3.3).
- 더할 문헌 후보는 `review/steps/02_prior_work.md:308-314`의 5편이다. 이 단계에서 서지를 다시 확인하지 않았다.
- 쿼드트리 인용은 Wikipedia다 (줄 877). 1차 문헌으로 바꾸는 것이 좋다. 어느 문헌인지는 이 단계에서 확인하지 않았다.

## D. 실험 사슬이 보고서에 보이나

- 사슬: 예상 → 실행 → 결과 → 왜 → 다음.
- `review/steps/06_experiment_chain.md:41-54`의 표는 프로젝트 기록을 채점한다. 아래 표는 보고서 본문만 본다.
- 표시: O = 본문에 있다. △ = 일부만 있다. X = 없다.

| 실험 | 보고서 자리 | 예상 | 실행 | 결과 | 왜 | 다음 | 빠진 것 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S0 [불변성(invariance)](#term-invariance) | 5.1절 (줄 392-399) | O (줄 363) | O | O | 해당 없음 | 해당 없음 | 없음 |
| S1 여유(headroom) | 없음 | X | X | X | X | X | 전부. 대조군 붕괴를 처음 본 실험이다 (`review/steps/06_experiment_chain.md:15`) |
| G1 [비용 시험(benchmark)](#term-bench) | 6.3절 (줄 538-552) | O (줄 542-546) | O | O | O (줄 582, 621) | △ | 거의 완전하다. 가장 잘 쓴 사슬이다 |
| T7 이동 중 감지 | 7.4절 (줄 734-745) | △ ("the line was +7.77") | O | O | O (줄 744) | X | 기준선 +7.77이 어디서 왔는지 없다. 다음 걸음이 없다 |
| SW 전환 범위 선별 | 8절 (줄 770-772) | X | O | O | X | △ | powerlaw −11.7, 군집 −5.8인데 왜 통과인지 없다. 통과 기준은 "해 없음"이었다 (`review/steps/06_experiment_chain.md:17`) |
| S2 [조정(tuning)](#term-tuning) | 5.3절, 8절 (줄 802-810) | X | O | O | △ | O | 지도 확률만 효과가 있었던 이유가 추론 표시 없이 한 줄이다 (C.1절 7번) |
| S3 주 평가 | 6.1절, 7.1절 | X | O | O | O | △ (줄 855) | 실행 전 예상이 없다. 조정의 예측 +17.03은 원인 절에만 있다 (줄 651) |
| S4 [민감도(sensitivity)](#term-sensitivity) | 6.2절, 7.2절, 7.3절 | X | O | O | O | X | 무엇을 예상했는지 없다. 다음 걸음이 없다 |
| S5 [제거 실험(ablation)](#term-ablation) | 9.2절, 9.4절 | X | X | X | X | △ | 안 돌린 이유가 없다 (C.1절 16번) |

- 가장 자주 빠진 고리는 "예상"이다. 9개 중 6개에서 없다.
- 고치는 법: 실험마다 결과 앞에 한 줄을 둔다. 형식은 `We expected X because Y.`다. 예상을 적지 않았던 실험은 `No expectation was written before this run.`이라고 적는다.
- S1을 넣는 것이 가장 값지다. "대조군이 페로몬 때문에 무너진다"가 평가 전에 보였다는 사실이 7절의 사후 분석을 받쳐 준다.
- 문장 (제안, 5.3절 앞): `A control-only set of 90 runs came first.` `It showed control runs that collapse when they follow pheromone.` 숫자는 `results/real/S1/headroom_memo.md`에서 옮긴다.
- 전체 이야기의 "다음"은 9.4절에 있다. 각 실험이 무엇을 가르는지는 없다. `review/steps/06_experiment_chain.md:274-283`의 표를 3줄로 옮기면 된다.

## E. 그림과 표

### E.1 하나씩

| 번호 | 쪽 | 읽히나 | 숫자의 출처 | 문제 |
| --- | --- | --- | --- | --- |
| Table 1 과제 설정 | 1 | 읽힌다 | 과제 PDF p. 3과 7행 모두 같다 | 초록 옆 오른쪽 단 맨 위에 떠 있다. 본문 언급은 줄 106이다. 캡션은 C.1절 11번 |
| Figure 1 핵심 흐름 | 3 | 읽힌다 | 해당 없음 | "300 paired runs" (C.1절 17번). 본문이 이 그림을 한 번도 가리키지 않는다. `fig:flow`는 줄 154의 라벨에만 나온다 |
| Figure 2 쿼드트리와 한 번의 출발 | 4 | 읽힌다 | 해당 없음 (도식) | (a)에 "2.5 m" 라벨이 하나뿐이다. 가장 작은 칸의 크기가 그림에 없다. 3단계만 그렸다고 적은 것은 좋다 |
| Table 2 평가 세트 | 4 | 읽힌다 | 줄 405-408 | 없음 |
| Table 3 수집량과 개선율 | 6 | 읽힌다. 가장 중요한 표다 | `improvement.csv` 2개와 30칸 일치 | 본문 (4 ~ 5쪽)보다 뒤에 있다 |
| Figure 3 주 세트 상자 그림 | 6 | 읽힌다 | `make_figures.py`가 `results/real/runs.csv`에서 그린다 | 그림 안 제목이 캡션과 겹친다. 축 글자가 작다. powerlaw 대조군 상자가 약 108 ~ 205로 길다 (눈으로 읽은 값). 이것이 [붕괴(collapse)](#term-collapse)다. 캡션이나 본문이 그렇게 말하지 않는다. 수염의 정의가 없다 |
| Figure 4 쌍 차이 | 7 | 읽힌다 | 같다. 값이 Table 9와 맞는다 (+5.46, +21.02, +7.98) | Table 3과 같은 정보다. 부록으로 옮길 1순위다 |
| Table 4 80 m의 비용 | 6 | 읽힌다 | `bench.csv`. 2행 확인 | 두 격자의 차이 설명이 없다 (C.1절 5번) |
| Table 5 경기장 크기별 비용 | 6 | 읽힌다 | `bench.csv`. 견주지 않았다 | Figure 6과 같은 정보다 |
| Figure 5 작은 둥지 상자 그림 | 8 | 읽힌다 | Figure 3과 같은 스크립트 | 본문 (5쪽)보다 3쪽 뒤다. 캡션은 "beside Figure 3"인데 2쪽 떨어져 있다. 세로축 범위가 Figure 3과 다르다. 캡션에 한 줄이 필요하다 |
| Figure 6 비용과 메모리 | 9 | 겨우 읽힌다 | `results/real/bench/fig_cost_vs_arena.png`의 복사본 | 범례가 8개 항목, 두 줄이다. "quadtree, merge off"가 본문에 한 번도 안 나온다. 글자가 가장 작다. 본문 (5쪽)보다 4쪽 뒤다 |
| Table 6 붕괴 묶음별 기여 | 7 | 읽힌다 | 합이 맞는다 (+14.84 − 6.86 = +7.98) | 없음. 7절에서 가장 설득력 있는 표다 |
| Table 7 이득의 출처 | 7 | 겨우 읽힌다 | `results/real/S4/sensitivity_note.md:25-27`과 2행 일치 | 머리말이 "Reading (items)"인데 3행은 seed 수다. 첫 칸이 3줄로 접힌다. +0.30 대 +0.76 (C.1절 15번) |
| Table 8 도움이 안 된 시도 | 9 | 읽힌다 | 여러 파일. 1.6 ~ 4.0 %만 확인 | 본문 (8쪽) 뒤다. 8행이 빽빽하다. 부록으로 옮길 후보다 |
| Table 9 통계 | 11 | 읽힌다 | `improvement.csv` 2개와 36칸 일치 | 없음 |
| Figure 7 작은 둥지 쌍 차이 | 11 | 읽힌다 | Figure 4와 같은 스크립트 | 없음 |

- 축 라벨: 그림 5장 모두 양과 단위가 있다. 빠진 축 라벨은 없다.
- 범례: 모두 축 위에 있다. Figure 6만 길다.
- 글자 크기: 쪽 이미지로 볼 때 Figure 3, 5, 6의 축 글자가 본문보다 뚜렷이 작다. 인쇄 크기 pt는 재지 못했다 (확인 못함).

### E.2 자리 문제

```
Figure 2. 본문 언급과 그림 자리의 거리 (쪽)

 Table 3, Figure 3   본문 4-5쪽 ───────► 그림 6쪽   (+1 ~ 2)
 Figure 5            본문 5쪽   ───────────────► 그림 8쪽   (+3)
 Figure 6            본문 5쪽   ───────────────────► 그림 9쪽   (+4)
 Table 8             본문 8쪽   ───► 표 9쪽   (+1)
 References          10쪽: 약 1/3만 참
 Appendix A          11쪽: 약 1/2만 참
```

- 캡션: Figure 2는 그림이 본문보다 몇 쪽 뒤에 있는지 보인다. 왜: 독자가 결과 문단을 읽을 때 그림이 없다.
- 원인: 두 단에 걸친 그림 6개가 `[t]`로 줄을 선다. 한 쪽에 위쪽 그림이 하나씩만 들어간다.
- 고치는 법: 두 단 그림을 줄인다. Figure 4를 부록으로 옮긴다. Figure 3과 5를 한 그림의 (a), (b)로 묶는다. Table 5를 부록으로 옮긴다.
- "11쪽"의 실제: 본문 9쪽 + 참고문헌 1쪽 + 부록 1쪽이다. 뒤 2쪽은 반 이상 비어 있다.

### E.3 출처 추적

| 항목 | 상태 |
| --- | --- |
| Figure 3, 4, 5, 7 | `paper_report/make_figures.py`가 `results/real/runs.csv`와 `prereg/S3_eval.json`, `S4_eval.json`만 읽는다. `tools/analyze.py`의 비교 함수를 그대로 쓴다. 추적된다 |
| Figure 6 | 스크립트의 `main()`이 만들지 않는다. `results/real/bench/fig_cost_vs_arena.png`를 복사한 것이다. 세 파일의 크기가 100,660바이트로 같다. 해시는 견주지 않았다 |
| 소스 주석 | 줄 508, 515, 535, 921의 `% src:`가 옛 그림 경로를 가리킨다. 지금 그림은 `paper_report/figures/`의 새 그림이다. 주석이 낡았다 |
| 판정 코드 해시 | `tools/analyze_figures.py`가 2026-12-08에 바뀌었다. 판정 파일의 해시와 맞지 않는다 (`review/steps/01_baseline.md:263`) |
| 스크립트 재실행 | 하지 않았다. 스크립트가 지금 같은 그림을 내는지는 확인하지 못했다 |

## F. 슬라이드

### F.1 보고서와 판정에 맞나

| 장 | 내용 | 판정과 맞나 | 문제 |
| --- | --- | --- | --- |
| 1 | 제목 | 해당 없음 | 없음 |
| 2 | 과제와 설정 표 | 맞다 | 없음. 그림이 좋다 |
| 3 | 문제: 400,000개 | 맞다 | 없음 |
| 4 | 선행 연구 표 | 맞다 | 발표 노트가 "we treat this match as an inference"라고 한다. Step 2의 M1과 어긋난다. 교수 앞에서 교수의 논문을 "추정"이라고 말하게 된다 |
| 5 | 선행 연구의 한계 | 일부 | "Equal cell size: 582,088"만 크게 있다 (C.1절 4번) |
| 6 | 방법 | 맞다 | 없음 |
| 7 | 조정 값과 "방향이지 목적지가 아니다" | 맞다 | 가장 정직한 장이다. 아래 반이 비어 있다. 여기에 "지도 확률 추첨이 페로몬 분기를 건너뛴다"를 넣을 수 있다 |
| 8 | 두 세트와 판정 규칙 | 맞다 | 없음. "Illustrative values" 표시가 있다 |
| 9 | 주 세트 상자 그림 | 맞다 | 제목이 "random and powerlaw improve"다. 군집 미해결은 아래 글자에만 있다 |
| 10 | 두 세트의 표 | 맞다 | 6개 단어가 파일과 같다 |
| 11 | 서버 비용 | 일부 | 제목이 "133 against 582,088"이다 (C.1절 4번). 범례 8개 중 "merge off" 선은 따로 보이지 않는다. 5번 선과 겹친 것으로 보인다 |
| 12 | 원인 | 일부 | 화면에 "pheromone skip"이 없다. "the gain sits on seeds where the control collapses"까지만 있다 |
| 13 | 도움이 안 된 시도 | 맞다 | 8행이다. 1분 안에 읽기 어렵다 |
| 14 | 결론 | 일부 | "What holds"에 이득 숫자가 단서 없이 있다. "Open"의 "departure rule?"이 페로몬 건너뛰기를 뜻한다는 것을 청중은 모른다 |

- 숫자: 슬라이드의 숫자는 모두 보고서에서 왔다. 보고서와 다른 숫자는 찾지 못했다.
- 가장 큰 차이: D-085의 발견이 화면에 없다. 발표 노트 13장에 "map probability is the one tuning factor with a resolved effect"로만 있다.
- 과제 요구: 상자 그림 (9장), % 개선 (9, 10장), 원본 대비 (8장). 모두 있다.

### F.2 10 ~ 12분에 맞나

| 항목 | 값 | 근거 |
| --- | --- | --- |
| 슬라이드 수 | 14 | `slides.pdf` |
| 발표 노트 단어 수 | 약 940 (LaTeX 명령 포함) | `slides.tex`의 `\note{}` 줄을 `wc -w`로 셌다 |
| 읽는 시간 | 약 6.3 ~ 7.2분 | 분당 130 ~ 150단어로 나눈 손 계산이다 |
| 장당 평균 | 10분이면 43초, 12분이면 51초 | 손 계산 |

- 판정: 맞는다. 노트를 그대로 읽으면 7분쯤이다. 그림 설명과 숨을 더하면 9 ~ 11분이다.
- 위험한 장: 4, 12, 13장은 글자 표다. 표를 읽으면 시간이 넘친다. 한 행만 짚는다.
- 발표 시간 "10 to 12 minute"은 과제 PDF가 아니라 `DECISIONS.md:99` (D-090)에서 왔다 (`review/steps/01_baseline.md:71`). 실제 배정 시간은 확인하지 못했다.

### F.3 슬라이드 수정 (새 실행 없음)

| # | 장 | 수정 |
| --- | --- | --- |
| 1 | 12 또는 7 | 화면에 한 줄을 더한다: `Likely source of the gain: the map draw skips the pheromone branch (untested).` |
| 2 | 14 | "What holds"의 이득 두 줄 뒤에 `(by the pre-registered rule)`을 붙인다. "Open"을 `Map content or pheromone skip?`으로 바꾼다 |
| 3 | 4 | 노트의 추정 문장을 지운다. `The professor shared this paper.`로 바꾼다 |
| 4 | 11, 5 | 제목을 `Server cost at 80 m: 133 operations, flat as the arena grows`로 바꾼다. 12,321을 아래 줄에 적는다 |
| 5 | 9 | 제목을 `Primary set: two improve, clustered not resolved`로 바꾼다 |
| 6 | 13 | 5행으로 줄이거나 예비 슬라이드로 뺀다 |
| 7 | 끝 | 예비 슬라이드 1장: 다음 실험 S5의 arm 표 (`review/steps/06_experiment_chain.md:301-384`). 질문 "그래서 지도 덕인가"에 답할 때 쓴다 |

## G. 분량 권고

### G.1 무엇을 알려고 하나

- 질문: 9쪽 본문 + 2쪽 뒷부분인 지금 보고서를 몇 쪽으로 내야 하나.
- 과제는 쪽수를 말하지 않는다 (`review/steps/01_baseline.md:68`). 그래서 기준은 "채점자가 읽기 쉬운가"다.
- 채점자는 Lu 교수다. 떼 로봇(swarm robotics) 연구자다. 연구실의 [GCFA](#term-gcfa) 논문은 UR 2026에 8쪽으로 실렸다. [ARPC](#term-arpc) 원고는 14쪽이고 arXiv comment가 [DARS](#term-venues)를 적는다. 채택 여부는 확인되지 않았다 (`review/steps/02_prior_work.md:282-283`).

### G.2 학회와 수업의 쪽수 기준

| 곳 | 쪽수 | 참고문헌 포함 | 양식 | 상태 | 출처 |
| --- | --- | --- | --- | --- | --- |
| [ICRA](#term-venues) 2026 | 8 | 포함 | IEEE 2단 | 검증됨 (공고 원문) | https://2026.ieee-icra.org/contribute/call-for-icra-2026-papers-now-accepting-submissions/ |
| ICRA 2027 | 8 | 포함 | IEEE 2단 | 검색 요약만 | https://2027.ieee-icra.org/?p=1964 |
| IROS 2026 | 확인 못함 | 확인 못함 | 확인 못함 | 공식 공고를 찾지 못했다. ICRA 값으로 대신하지 않는다 | 없음 |
| DARS 2026 | 12 (돈을 내면 +2) | 제외 | Springer `llncs.cls` | 검증됨 (공고 원문) | https://kuralab.github.io/dars2026/cfp.html |
| ANTS 2026 | 7 ~ 11 | 제외 | Springer [LNCS](#term-lncs) | 검증됨 (공고 원문) | https://easychair.org/cfp/ants2026 |
| 수업 예 1 (George Mason CS 485) | 6 | 확인 못함 | IEEE RAS 양식 | 검색 요약만 | https://people.cs.gmu.edu/~xxiao2/Teaching/CS485_Spring2025/logistics.html |
| 수업 예 2 (Berkeley EECS 106) | 4 + n ~ 6 + n | 확인 못함 | 논문 형식 | 검색 요약만 | https://pages.github.berkeley.edu/EECS-106/sp22-site/assets/proj/finalproject.pdf |

- 주의 1: DARS와 ANTS의 쪽은 Springer 1단 쪽이다. 1단인지는 공고에 적혀 있지 않다. LNCS 양식이 1단이라는 것은 검토자의 지식이다. IEEE 2단 한 쪽은 LNCS 한 쪽보다 글이 훨씬 많다.
- 주의 2: 그래서 쪽수끼리 견주면 안 된다. "LNCS 12쪽"과 "IEEE 2단 6 ~ 8쪽"은 비슷한 분량대다 (검토자 추정, 재지 않았다).
- 주의 3: 수업 예 2개는 다른 대학의 것이다. 이 수업의 규범이 아니다. "6쪽 안팎이 흔하다"는 정도의 근거다.

### G.3 선택지 비교

- 저장소 규칙: 길이는 내용을 부록으로 옮겨서 맞춘다. 글과 숫자를 지우지 않는다. 지우는 것은 저자의 일이다 (`.claude/rules/writing/paper.md` §3.1).

| 선택지 | 본문 | 옮기거나 지울 것 | 장점 | 단점 | 규칙 통과 |
| --- | --- | --- | --- | --- | --- |
| (a) 4쪽 워크숍 논문 | 4쪽 | 5쪽 이상을 옮긴다. 두 세트, 원인, 비용을 본문에 다 둘 수 없다 | 가장 빨리 읽힌다 | 본문만으로 핵심 흐름이 서지 않는다. 한계가 부록으로 숨는다 | 통과 못함 (본문이 흐름을 못 싣는다) |
| (b) 6 ~ 8쪽 학회 형식, 부록 없음 | 6 ~ 8쪽 | 1 ~ 3쪽을 **지워야** 한다 | ICRA 형식과 같다. 교수에게 익숙하다 | 실패한 시도와 원인 분석을 지우게 된다. 소유자 규칙 "실패마다 원인"과 어긋난다 | 통과 못함 (삭제가 필요하다) |
| (c) 지금 그대로 11쪽 | 9쪽 | 없음 | 일이 없다 | 핵심 표가 6쪽에 있다. 그림이 본문보다 최대 4쪽 뒤다. 주된 이야기와 곁가지가 섞여 있다 | 통과 |
| (d) 짧은 본문 + 부록 | 6 ~ 7쪽 | 2 ~ 3쪽을 부록으로 **옮긴다**. 지우는 것은 없다 | 본문이 (b)와 같은 길이다. 내용은 (c)와 같다. 결과가 3 ~ 4쪽에 온다 | 재배치에 1.5 ~ 2시간이 든다. 다시 빌드해야 한다 | 통과 |

### G.4 권고: (d) 본문 6 ~ 7쪽 + 부록

**권고는 (d)다. 2단 본문을 6 ~ 7쪽으로 맞추고, 참고문헌과 부록 A ~ D를 뒤에 둔다. 전체 쪽수는 약 12쪽으로 지금 (11쪽)과 비슷하다.**

이유 5개:

1. 과제의 채점 문장은 점수 비교다. 교수는 % 개선 표와 상자 그림을 먼저 찾는다. (d)에서는 그것이 3 ~ 4쪽에 온다. 지금은 6쪽이다.
2. 본문 6 ~ 7쪽은 ICRA의 8쪽 안이다. 교수 연구실의 UR 논문 8쪽과도 같은 크기다. 익숙한 길이다.
3. 아무것도 지우지 않는다. 실패한 시도와 원인 분석이 부록에 남는다. 엄밀한 절차의 증거가 그대로 있다.
4. 한계와 "성립하지 않는 것"은 본문에 남는다. (a)처럼 부록으로 숨지 않는다.
5. 지금 본문 9쪽 중 약 2.3쪽은 곁가지다 (선행 논문의 세부 숫자, 7.2 ~ 7.4절의 세부, Table 8). 옮겨도 핵심 흐름이 끊기지 않는다.

- 분량을 줄여도 C절의 수정은 따로 해야 한다. 재배치는 과장을 고치지 않는다.
- 시간이 없으면 (c)를 유지하고 C절만 고친다. 정직성 수정이 분량보다 먼저다.

### G.5 이동 목록 (절 → 목표 길이)

- 길이 단위는 2단 쪽이다. "지금" 값은 쪽 이미지에서 눈으로 잰 것이다. 재지 않았다.
- "옮김"은 부록으로 간다는 뜻이다. 옮긴 자리에는 한두 문장의 다리와 핵심 숫자를 남긴다.

| 절 (줄) | 지금 | 목표 | 본문에 남길 것 | 부록으로 옮길 것 |
| --- | --- | --- | --- | --- |
| 제목 묶음 (37-42) | 0.25 | 0.25 | 그대로 | 없음 |
| 초록 (44-58) | 0.20 | 0.20 | 전부. C.1절 1, 2번대로 고친다 | 없음 |
| 1 서론, Table 1 (61-140) | 0.60 | 0.55 | 문제, 과제, 기여 3줄, Table 1 | 없음. 1.3 목차 9줄은 지울 후보다 (소유자 결정) |
| Figure 1 (142-155) | 0.15 | 0.15 | 그대로. 본문에서 한 번 가리킨다 | 없음 |
| 2 선행 연구 + 3 한계 (158-264) | 1.05 | 0.55 | 방법마다 2 ~ 3문장. 3.2절 (격자 한계), 3.4절 (과제와의 차이) | 부록 B: 논문별 세부 숫자 (줄 184-196, 199-216, 244-251) |
| 4 방법, Figure 2 (267-382) | 0.95 | 0.95 | 전부 | 없음 |
| 5 설정, Table 2 (385-459) | 0.65 | 0.50 | arm 정의, Table 2, 판정 규칙, 조정 요약 3문장 | 부록 C: 조정의 요인과 seed (줄 437-442), diff 설명 (줄 396-398) |
| 6.1 + 6.2 수집량, 글 (464-529) | 0.43 | 0.40 | 거의 전부 | 없음 |
| 6.1 + 6.2 수집량, 표와 그림 | 1.28 | 0.65 | Table 3. Figure 3과 5를 한 그림 (a), (b)로 | 부록 A: Figure 4 (쌍 차이). Figure 7과 함께 둔다 |
| 6.3 비용, 글 (538-626) | 0.45 | 0.30 | 판정 3줄, 16배 문장, 한계 3개 | 부록 A: 실제 실행의 상관 문단 (줄 615-622) |
| 6.3 비용, 표와 그림 | 0.49 | 0.41 | Table 4, Figure 6 | 부록 A: Table 5 |
| 7 원인, 글 (629-763) | 1.10 | 0.55 | 7.5절을 맨 앞으로. 7.1절 요약 4문장. 7.2, 7.3절은 다리 2문장씩 | 부록 D: 7.2, 7.3절의 세부 숫자, 7.4절 전부 |
| 7 원인, 표 | 0.20 | 0.20 | Table 6, Table 7 | 없음 |
| 8 시도, 글 (767-810) | 0.20 | 0.12 | 지도 확률 주 효과 문단 (줄 802-810). 다리 2문장 | 부록 D: 선별 설명 (줄 768-772) |
| 8 시도, Table 8 | 0.33 | 0 | 없음 | 부록 D: Table 8 |
| 9 결론과 한계 (813-857) | 0.65 | 0.80 | 전부. C.2절의 한계 6개와 재현성 3줄을 더한다 | 없음 |
| 점검 요약 표 (새로) | 0 | 0.15 | 실험 9개에 한 행씩 | 없음 |
| **본문 합** | **약 9.0** | **약 6.7** | | |
| 참고문헌 | 1쪽 (약 1/3 참) | 1쪽 | Hecker 외 IROS 2015 등 추가 | |
| 부록 | 1쪽 (약 1/2 참) | 약 4쪽 | 부록 A ~ D. 부록마다 새 쪽에서 시작한다 (`paper.md` §3.2) | |
| **전체** | **11쪽** | **약 12쪽** | | |

- 옮긴 뒤 본문에 "모든 점검의 요약 표" 하나를 둔다 (`paper.md` §3.1). 행은 불변성, 비용 시험, 선별 2개, 조정, 주 평가, 민감도, 제거 실험 (안 돌림)이다. D절의 사슬 표를 영어로 옮기면 된다.
- Figure 3과 5를 묶으려면 그림을 다시 그려야 한다. 저장된 `runs.csv`만 읽는 가벼운 그림 실행이다. 새 실험이 아니다. 실행 여부는 메인 세션과 소유자가 정한다.
- 묶지 않아도 된다. Figure 5를 한 단 폭으로 줄여도 같은 효과가 난다.

## H. 제출 전 수정 10개

- 순위 기준: 채점자가 오해할 위험이 먼저다. 그다음이 읽기 쉬움이다.
- 시간은 검토자의 어림이다. 재지 않았다. 빌드 시간은 넣지 않았다.

| 순위 | 수정 | 자리 | 시간 (분) | 효과 | 새 실행 |
| --- | --- | --- | --- | --- | --- |
| 1 | 초록과 서론에 기전, 작은 둥지 결과, 반지름의 두 읽기를 올린다 | 줄 51-57, 62-72 (C.1절 1, 2, 3, 10번) | 30 | 높음. 앞머리와 본문의 세기가 맞는다. 임무 문장과의 차이를 스스로 밝힌다 | 없음 |
| 2 | 틀린 문장 1개와 너무 넓은 문장 1개를 고친다 | 줄 585, 805 (C.1절 6, 7번) | 10 | 높음. 줄 585는 교수가 Figure 6에서 바로 볼 수 있는 오류다 | 없음 |
| 3 | 인용 수정 8개 (M1 ~ M8) | 줄 172, 176-181, 250, 257, 871-875 (C.3절) | 30 | 높음. 채점자가 그 논문들의 저자다. "추정"과 "workshop"은 바로 눈에 띈다 | 없음 |
| 4 | 비용 비교에 12,321과 1,156을 함께 적는다. 두 격자의 차이를 설명한다 | 줄 56, 65, 545, 817 (C.1절 4, 5번) | 15 | 중간. 유리한 상대만 골랐다는 지적을 막는다 | 없음 |
| 5 | 결론의 "성립한다" 문단을 고친다 | 줄 466, 819-821 (C.1절 8, 9번) | 10 | 중간 | 없음 |
| 6 | 한계 6개와 S5를 안 돌린 이유를 더한다. 기준선 세트의 출처를 적는다 | 줄 261, 829, 842 (C.1절 12, 16번, C.2절) | 25 | 높음. 대조군 붕괴가 세트 탓일 수 있다는 점은 주 결과의 해석을 바꾼다 | 없음 |
| 7 | 본문 6 ~ 7쪽 + 부록 A ~ D로 다시 나눈다. 결과 표와 상자 그림을 3 ~ 4쪽으로 당긴다 | G.5절 | 90 ~ 120 | 높음. 채점 항목이 먼저 보인다 | 없음. 빌드만 |
| 8 | 실험마다 예상 한 줄을 넣는다. S1을 본문에 넣는다. 점검 요약 표를 둔다 | 5.3절 앞, 6 ~ 8절 (D절) | 40 | 중간. 소유자의 핵심 사슬이 보인다 | 없음 |
| 9 | 그림과 표를 다듬는다 | Figure 3 캡션에 붕괴 한 줄, Figure 6의 "merge off" 설명, Table 7 머리말, 낡은 `% src:` 4곳, Figure 1 문구 (E절) | 30 | 낮음 ~ 중간 | 그림을 다시 그리면 가벼운 그림 실행 1회 |
| 10 | 슬라이드 7개 수정과 예비 슬라이드 1장 | F.3절 | 30 | 중간. 발표에서 "지도 덕인가"라는 질문이 나올 것이다 | 없음 |

- 합: 310 ~ 340분, 곧 약 5.2 ~ 5.7시간이다. 7번을 빼면 220분, 곧 약 3.7시간이다.
- 시간이 2시간뿐이면 1, 2, 3, 5, 6번을 한다. 모두 새 실행이 없다.
- 순위 밖 1: 재현성 문단 3줄 (코드 위치, seed 블록, 커밋). 10분, 새 실행 없음.
- 순위 밖 2: 교수에게 둥지 반지름의 뜻을 묻는다. 답에 따라 "주 세트"가 바뀔 수 있다 (A절 9번). 판정을 바꾸는 것은 아니다. 어느 세트가 과제 설정인지가 바뀐다.
- 순위 밖 3: S5 제거 실험. 보고서의 가장 큰 구멍을 닫는다. 새 실행이 필요하다. 약 3.4시간, 2,550회다 (`review/steps/06_experiment_chain.md:278`). 소유자의 명령이 먼저다. 이 단계에서는 권고만 한다.

## 확인 못함 (모음)

| # | 항목 | 왜 |
| --- | --- | --- |
| 1 | IROS의 쪽수 제한 | 공식 공고를 찾지 못했다. 검색 2회 |
| 2 | DARS, ANTS 양식이 1단인지 | 공고에 적혀 있지 않다. 검토자의 지식으로만 적었다 |
| 3 | 수업 예 2개의 원문 | 검색 요약만 봤다. 원문을 열지 않았다 |
| 4 | 이 수업의 보고서 규범과 발표 시간 | 과제 PDF에 없다. 교수에게 물은 기록이 없다 |
| 5 | 그림 글자의 인쇄 크기 (pt) | 쪽 이미지로만 봤다. 재지 않았다 |
| 6 | `make_figures.py`가 지금 같은 그림을 내는지 | 실행하지 않았다 |
| 7 | Figure 6이 원본과 바이트까지 같은지 | 파일 크기만 견줬다. 해시는 보지 않았다 |
| 8 | Table 4의 3행, Table 5, Table 6, Table 8의 숫자 | 일부만 원본과 견줬다 (C.0절) |
| 9 | 절별 "지금" 길이와 목표 길이 | 눈으로 어림했다. 빌드해 봐야 안다 |
| 10 | S5를 안 돌린 실제 이유 | 기록이 없다 (`review/steps/06_experiment_chain.md:266`). 소유자만 안다 |
| 11 | 발표 노트의 정확한 단어 수 | LaTeX 명령이 섞인 채로 셌다 |
| 12 | 줄 257, 874의 원 논문 | Step 2가 못 찾은 그대로다 |
| 13 | 본문과 표의 단어 수로 본 분량 비교 | `main.tex` 전체가 7,512토큰이다 (`wc -w`, 명령 포함). 본문만 따로 세지 않았다 |

## 출처

| ID | 출처 | 쓴 곳 |
| --- | --- | --- |
| W1 | ICRA 2026 Call for Papers. https://2026.ieee-icra.org/contribute/call-for-icra-2026-papers-now-accepting-submissions/ (2026-12-08 열람) | G.2절 |
| W2 | ICRA 2027 Important Information on Technical Papers. https://2027.ieee-icra.org/?p=1964 (검색 요약) | G.2절 |
| W3 | DARS 2026 Call for Papers. https://kuralab.github.io/dars2026/cfp.html (2026-12-08 열람) | G.2절 |
| W4 | ANTS 2026 Call for Papers. https://easychair.org/cfp/ants2026 (2026-12-08 열람) | G.2절 |
| W5 | George Mason CS 485 Spring 2025 logistics. https://people.cs.gmu.edu/~xxiao2/Teaching/CS485_Spring2025/logistics.html (검색 요약) | G.2절 |
| W6 | Berkeley EECS 106 final project. https://pages.github.berkeley.edu/EECS-106/sp22-site/assets/proj/finalproject.pdf (검색 요약) | G.2절 |
| L1 | `paper_report/main.tex`, `paper_report/main.pdf` | 전체 |
| L2 | `paper_report/slides/slides.tex`, `slides.pdf` | F절 |
| L3 | `docs/Autonomous_Mobile_Robot_Programming_Final Project 2.pdf` | A절 |
| L4 | `results/real/S3/improvement.csv`, `results/real/S4/improvement.csv` | C.0절 |
| L5 | `results/real/S2/S2_effects.csv`, `results/real/SW/SW_verdict.json`, `results/real/bench/bench.csv`, `results/real/S4/sensitivity_note.md`, `results/real/S4/root_cause_random.md` | C.0절, C.1절 |
| L6 | `DESIGN.md:123`, `DECISIONS.md:94`, `:97-99` | C.1절, F절 |
| L7 | `review/steps/01_baseline.md`, `02_prior_work.md`, `03_limitations.md`, `05_process_audit.md`, `06_experiment_chain.md` | 전체 |

<a id="terms"></a>

## 용어 부록

- <a id="term-abstract"></a>초록(abstract): 보고서 맨 앞의 요약 문단. 많은 독자가 이것만 읽는다.
- <a id="term-ablation"></a>제거 실험(ablation): 방법의 한 부품을 끄고 다시 재는 실험. 어느 부품이 효과를 냈는지 가른다. 이 프로젝트의 S5다.
- <a id="term-arm"></a>arm: 비교하는 한쪽 조건. 여기서는 대조군(control arm)과 지도 arm(map arm)이다.
- <a id="term-bench"></a>비용 시험(benchmark): 서버 자료 구조의 질의 연산 수와 메모리를 합성 입력으로 잰 시험. 저장소 이름은 G1이다.
- <a id="term-boxplot"></a>상자 그림(box plot): 값의 중앙값, 사분위, 범위를 상자와 수염으로 그린 그림.
- <a id="term-cluster"></a>군집(cluster): 가까이 모인 점들의 묶음. 과제의 "clustered"는 자원이 덩어리로 놓인 분포다.
- <a id="term-collapse"></a>붕괴(collapse): 한 실행의 수집량이 크게 떨어지는 일. 보고서는 기준 평균의 0.6배 아래를 붕괴로 표시한다.
- <a id="term-cpfa"></a>중앙 집결 채집 알고리즘(central-place foraging algorithm, CPFA): 로봇이 둥지에서 나가 자원을 찾아 돌아오는 개미 모방 알고리즘. 과제의 기준선이다.
- <a id="term-gcfa"></a>격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA): 방문 횟수를 격자 칸에 세는 선행 방법. 교수가 나눠 준 논문이다.
- <a id="term-holm"></a>Holm 보정(Holm adjustment): 여러 검정을 함께 볼 때 p 값을 키워 우연한 통과를 줄이는 방법.
- <a id="term-invariance"></a>불변성(invariance): 새 기능을 껐을 때 결과가 원본 코드와 같은 성질.
- <a id="term-mission"></a>임무(mission): 프로젝트가 있는 이유를 적은 한 문장. 소유자만 고친다.
- <a id="term-pheromone"></a>페로몬(pheromone): 자원을 찾은 자리를 서버에 남기는 가상의 표시. 다른 로봇이 그 자리로 간다.
- <a id="term-posthoc"></a>사후(post hoc): 결과를 본 뒤에 정한 분석. 미리 정한 분석보다 증거가 약하다.
- <a id="term-prereg"></a>사전 등록(pre-registration): 실행 전에 판정 기준을 파일로 고정하는 일.
- <a id="term-quadtree"></a>영역 쿼드트리(region quadtree): 정사각형을 네 개로 거듭 나누는 나무 구조. 이 프로젝트의 방문 지도다.
- <a id="term-seed"></a>seed: 난수의 시작값. seed가 같으면 처음 자원 배치가 같다.
- <a id="term-sensitivity"></a>민감도 평가(sensitivity): 설정 하나를 바꿔 결론이 버티는지 보는 평가. 여기서는 작은 둥지 세트(S4)다.
- <a id="term-tuning"></a>조정(tuning): 평가와 다른 seed에서 방법의 설정값을 고르는 일.
- <a id="term-arpc"></a>적응형 반발 페로몬 군집화(Adaptive Repulsive Pheromone Clustering, ARPC): 방문 점을 군집으로 묶어 그 밖으로 로봇을 보내는 선행 방법. 같은 연구실의 2026년 원고다.
- <a id="term-venues"></a>학회 이름: ICRA (IEEE International Conference on Robotics and Automation), IROS (IEEE/RSJ International Conference on Intelligent Robots and Systems), DARS (International Symposium on Distributed Autonomous Robotic Systems), ANTS (International Conference on Swarm Intelligence), UR (International Conference on Ubiquitous Robots). 앞의 둘은 로봇 분야의 큰 학회다. DARS와 ANTS는 떼 로봇 분야의 학회다.
- <a id="term-lncs"></a>LNCS (Lecture Notes in Computer Science): Springer의 학회 논문집 총서. 그 양식은 한 쪽에 글이 적게 들어간다.
