# Step 2 of 8: 선행 연구(prior work)

- 작성일: 2026-12-08. 읽기 전용 검토다. 빌드, 실행, 기존 파일 수정은 하지 않았다.
- 프로젝트 루트: `/Users/tio/Documents/mscs_utrgv/mscs_utrgv_cs6371_robot/submodule_project`. 아래 경로는 이 루트 기준이다.
- 앞 단계: `review/steps/01_baseline.md` B절과 F절.
- 용어 풀이는 맨 끝 [용어 부록](#terms)에 있다.

**결론: 이 프로젝트는 Qi (Luki) Lu 교수 연구실의 "탐색 기억" 계열 위에 서 있고, 소유자가 받은 논문은 [GCFA](#term-gcfa) (Gonzalez, Gao, Zhang, Lu. UR 2026, arXiv 2605.21947)와 바이트까지 같은 파일이다.**

핵심 5줄:

- 저장소가 적은 Lu 계열 논문 12편 중 11편의 서지가 확인됐다. "ANT-2025" 격자 논문 1편만 못 찾았다.
- 잘못된 arXiv 번호, 저자, 연도는 없다. 고칠 곳은 발표처 표기 3곳이다 (G절 M2, M5, M6).
- 이 단계에서 논문 5편을 쪽 이미지로 직접 읽었다. GCFA 8쪽, [ARPC](#term-arpc) 14쪽, [MPFA](#term-mpfa) arXiv 7쪽, [MDBSA](#term-mdbsa) 8쪽, [CPFA](#term-cpfa) 5쪽.
- 직접 읽은 5편에서 보고서가 옮긴 숫자는 인용한 쪽과 맞았다 (G.1절). 예외는 "마지막 12 %" 숫자 하나다 (G절 M3). dynamic depots 본문은 읽지 못했다.
- 보고서의 서술 문제는 8개다. 가장 큰 것은 "석사생 논문은 추정"이라는 문장이다. 이제 파일이 있어서 추정이 아니다.

## 0. 무엇을 알려고 하나

| 칸 | 내용 |
| --- | --- |
| 질문 | 이 프로젝트가 딛고 선 선행 연구, 곧 Lu 교수의 연구는 무엇인가 |
| 왜 중요한가 | 보고서 2절과 3절이 이 논문들을 근거로 "기존 방법의 한계"를 말한다. 인용이 틀리면 기여 주장도 흔들린다 |
| 쓴 자료 | 저장소 파일 5개, 소유자가 넣은 PDF 1개, 웹에서 받은 PDF 4개, 서지 기록(Crossref, OpenAlex, arXiv API) |
| 한 일 | (1) 교수 확인 (2) 논문마다 서지 확인 (3) 원문 읽기 (4) 계보 그리기 (5) 보고서 문장과 대조 |

## A. 지도 교수 확인

| 항목 | 확인한 값 | 상태 | 출처 |
| --- | --- | --- | --- |
| 이름 | Qi (Luki) Lu | 검증됨 | https://sites.google.com/view/qilu/ |
| 직위 | Assistant Professor, Department of Computer Science, UTRGV. 2022년 9월 부임 | 검증됨 | https://sites.google.com/view/qilu/ |
| 연구실 | MARS (Multiple Autonomous Robot Systems) Research Lab. 2022년 가을 설립 | 검증됨 | https://sites.google.com/view/qilu/ |
| 박사 | University of New Mexico, 2019-07-15. 위원장 Melanie E. Moses. 위원에 Joshua P. Hecker | 검증됨 | https://digitalrepository.unm.edu/cs_etds/100 |
| Google Scholar | "Qi Lu, Computer Science, Univ. of Texas Rio Grande Valley" | 검증됨 | https://scholar.google.com/citations?user=5471pIYAAAAJ&hl=en |
| 이 과목(CSCI 6371)과의 연결 | 부분. 교수의 Teaching 쪽에는 "CS6370 Topics: Robotics and Programming (Spring 2023)"과 "CS4341 Autonomous Mobile Robots and Programming"만 있다. CSCI 6371은 없다 | 부분 | https://sites.google.com/view/qilu/teaching |
| 과제와의 연결 | 과제가 기준 코드로 `MARSLab-UTRGV/Collision_Free_CPFA`를 준다. 과제는 교수 이름을 적지 않는다 | 검증됨 (간접) | `review/steps/01_baseline.md:89`, `:97`, https://github.com/MARSLab-UTRGV/Collision_Free_CPFA |
| 석사생 | Arturo Gonzalez. Master's, Fall 2024 ~ Spring 2026. Ryan Luna도 Master's, Fall 2022 ~ Spring 2024 | 검증됨 | https://sites.google.com/view/qilu/students |
| DBLP | 못 찾음. 봇 차단 쪽이 돌아왔다 (2회 시도) | 못 찾음 | https://dblp.org/search/publ/api?q=Qi%20Lu%20foraging&format=json |

- DBLP 대신 Crossref, OpenAlex, arXiv API의 기록을 썼다.
- 웹 쪽의 내용은 가져오기 도구의 요약으로 읽었다. 이름, 연구실, 학생 표는 요약에서 옮겼다.

## B. 소유자가 받은 논문: 격자 논문의 정체

**결론: 받은 논문은 GCFA다. "ANT-2025" 논문이 아니다. 다른 논문도 아니다.**

### B.1 파일 대조

| 항목 | 값 | 출처 |
| --- | --- | --- |
| 받은 파일 | `docs/A Visitation Grid for Complete Coverage Foraging in Robot Swarms.pdf`, 8쪽, 2,001,529 바이트 | `ls`, `pdfinfo` |
| 왼쪽 여백 표시 | "arXiv:2605.21947v1 [cs.RO] 21 May 2026" | 받은 PDF p. 1 |
| SHA-256 | `fa08556600c609e6b837a624a98cc25682e5da8ae186ac40ba969ced1ea4bcfe` | `shasum -a 256` |
| arXiv에서 이 단계에 받은 PDF의 SHA-256 | 같은 값 | https://arxiv.org/pdf/2605.21947 |
| 제목 (PDF p. 1) | A Visitation Grid for Complete Coverage Foraging in Robot Swarms | 받은 PDF p. 1 |
| 저자 (PDF p. 1) | Arturo Gonzalez, Yifeng Gao, Li Zhang, Qi Lu. Department of Computer Science, UTRGV | 받은 PDF p. 1 |
| 발표처 (PDF 안) | 적혀 있지 않다. arXiv 표시만 있다 | 받은 PDF p. 1 ~ 8 |
| 발표처 (서지 기록) | 2026 23rd International Conference on Ubiquitous Robots (UR), 2026-07-15 ~ 18, pp. 321 ~ 328, DOI 10.1109/UR69537.2026.11626681 | https://api.crossref.org/works/10.1109/ur69537.2026.11626681 |
| arXiv comment | "The 23rd International Conference on Ubiquitous Robots, 10 figures, 3 tables" | https://export.arxiv.org/api/query?id_list=2605.21947 |
| 연도 | 2026 | 위 두 줄 |

- arXiv 메타데이터의 첫 저자는 "Qi Arturo Gonzalez"로 찍혀 있다. PDF 본문과 Crossref는 "Arturo Gonzalez"다. 본문 쪽을 따랐다.
- 과제는 "one of my MS students' papers"라고 적는다 (`review/steps/01_baseline.md:96`). 첫 저자는 그 연구실의 석사생이었다 (A절). 두 사실이 맞는다.
- 한 가지 한계: 이 파일이 교수가 준 바로 그 파일인지는 소유자의 말에 달려 있다. 과제 PDF는 논문 제목을 적지 않는다.

### B.2 "ANT-2025" 논문과의 관계

| 사실 | 출처 |
| --- | --- |
| ARPC 참고문헌 [10]: "Gonzalez, A., Lu, Q.: Grid-based complete resource foraging for robot swarms. In: 16th International Conference on Ambient Systems, Networks and Technologies (ANT-2025) (2025)" | ARPC PDF p. 13, https://arxiv.org/pdf/2608.16822 |
| ARPC는 [10]의 방법을 "Grid-Based CPFA (GPFA)"라고 부른다 | ARPC PDF p. 1, p. 3 |
| ARPC Table 2의 GPFA 값 (394.0, 680.7, 313.7, 774.8, 298.6, 900.8)은 GCFA Table III의 GCFA 값과 같다 | ARPC PDF p. 10, 받은 PDF p. 6 |
| ARPC는 [10]이 마지막 두 구간에서 "49% and 35%" 개선을 보고했다고 쓴다. GCFA Fig. 8과 Fig. 9의 캡션이 49 %와 35 %다 | ARPC PDF p. 10, 받은 PDF p. 6 |
| ARPC Fig. 3 ~ 5의 범례는 "GCFA"라고 찍혀 있다. 본문은 "GPFA"다 | ARPC PDF p. 9, p. 10, p. 12 |
| 그 제목의 논문은 Crossref에 없다. 웹 검색 3회에서도 나오지 않았다 | 아래 "확인 못함 (모음)" 표의 첫 행 |

- 읽는 법: ARPC가 [10]으로 가리키는 방법과 숫자는 GCFA와 같다.
- [10]이 따로 출판된 논문인지는 못 찾았다. ARPC의 참고문헌 표기가 GCFA의 옛 제목이나 옛 투고처일 수 있다(may). 근거는 같은 숫자뿐이다. 확인된 사실이 아니다.

## C. 논문별 검증 표

- "서지" 칸: 제목, 저자, 발표처, 연도가 외부 기록에 있는가.
- "이 단계에서 읽은 것" 칸: 쪽 이미지로 직접 읽음, 초록만, 서지만.

| # | 논문 | 저장소 인용 | 서지 | 이 단계에서 읽은 것 | 저장소 인용의 문제 | 출처 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hecker, Moses. Beyond pheromones: evolving error-tolerant, flexible, and scalable ant-inspired robot swarms. Swarm Intelligence 9:43 ~ 70, 2015. DOI 10.1007/s11721-015-0104-z | `paper_report/main.tex:870` | 검증됨 | pp. 43, 44, 59, 60, 61 직접 읽음 | 없음 | https://cs.unm.edu/~joel/cs351/paper/BeyondPheromones.pdf |
| 2 | Lu, Moses, Hecker. A Scalable and Adaptable Multiple-Place Foraging Algorithm for Ant-Inspired Robot Swarms. arXiv 1612.00480, 2016-12-01 | `paper_report/main.tex:871` | 검증됨 | 7쪽 전부 직접 읽음. Google Scholar 요약은 발표처를 "RSS 2016 workshop"으로 적는다 | 단검표(†)를 뗄 수 있다. IROS 2016 논문과 같은 논문이 아니다 (3번) | https://arxiv.org/pdf/1612.00480 |
| 3 | Lu, Hecker, Moses. The MPFA: A multiple-place foraging algorithm for biologically-inspired robot swarms. IROS 2016, pp. 3815 ~ 3821. DOI 10.1109/IROS.2016.7759561 | 보고서에 없음. `research/lu_papers_p2.md:106`이 2번과 "같은 일"로 추정 | 검증됨 | 서지만 | 추정이 틀렸다. 2번이 3번을 참고문헌 [13] "(In review)"로 인용한다 | https://doi.org/10.1109/IROS.2016.7759561, MPFA arXiv PDF p. 1, p. 6 |
| 4 | Lu, Hecker, Moses. Multiple-place swarm foraging with dynamic depots. Autonomous Robots 42(4):909 ~ 926, 2018. DOI 10.1007/s10514-017-9693-2 | `paper_report/main.tex:872` | 검증됨 | 서지만. 본문은 로그인 벽 | 없음 | https://api.openalex.org/works/doi:10.1007/s10514-017-9693-2 |
| 5 | Lu, Griego, Fricke, Moses. Comparing Physical and Simulated Performance of a Deterministic and a Bio-inspired Stochastic Foraging Strategy for Robot Swarms. ICRA 2019, pp. 9285 ~ 9291. DOI 10.1109/ICRA.2019.8794240 | `check/access-needed.md:8` | 검증됨 | 초록만 | 없음 | https://api.openalex.org/works/doi:10.1109/ICRA.2019.8794240 |
| 6 | Lu. An Efficient Multiple-Place Foraging Algorithm for Scalable Robot Swarms. 박사 논문, University of New Mexico, 2019 | `check/access-needed.md:9` | 검증됨 | 기록 쪽의 초록만 | 없음 | https://digitalrepository.unm.edu/cs_etds/100 |
| 7 | Lu, Fricke, Tsuno, Moses. A Bio-Inspired Transportation Network for Scalable Swarm Foraging. ICRA 2020, pp. 6120 ~ 6126. DOI 10.1109/ICRA40945.2020.9196762 | `research/lu_papers_p2.md:121` | 검증됨 | 서지만 | 없음 | https://doi.org/10.1109/ICRA40945.2020.9196762 |
| 8 | Lu, Fricke, Ericksen, Moses. Swarm Foraging Review: Closing the Gap Between Proof and Practice. Current Robotics Reports 1:215 ~ 225, 2020. DOI 10.1007/s43154-020-00018-1 | `research/lu_papers_p2.md:125` | 검증됨 | 서지만 | 없음 | https://doi.org/10.1007/s43154-020-00018-1 |
| 9 | Lu, Luna. Adaptive Multiple Distributed Bidirectional Spiral Path Planning for Foraging Robot Swarms. CRV 2023, pp. 225 ~ 232. DOI 10.1109/CRV60082.2023.00036 | `paper_report/main.tex:876` | 검증됨 | 저자 원고 8쪽 전부 직접 읽음 | 없음. 저자 순서 "Lu, Luna"가 맞다. ARPC의 [20]이 "Luna, Lu"로 거꾸로 적었다 | https://par.nsf.gov/servlets/purl/10591790, https://par.nsf.gov/biblio/10591790 |
| 10 | Gonzalez, Gao, Zhang, Lu. A Visitation Grid for Complete Coverage Foraging in Robot Swarms (GCFA). UR 2026, pp. 321 ~ 328. arXiv 2605.21947 | `paper_report/main.tex:873` | **검증됨 (PDF가 `docs/`에 있다)** | 8쪽 전부 직접 읽음 | arXiv만 적었다. 학회 출판본이 있다 | B절 |
| 11 | Gonzalez, Lu. Grid-based complete resource foraging for robot swarms. "ANT-2025" | `paper_report/main.tex:874` | **못 찾음** | ARPC의 참고문헌 한 줄만 | 본문이 "workshop paper"라고 부른다. ARPC는 학회(conference)로 적는다 | B.2절 |
| 12 | Pena-Caballero, Tarawneh, Lu. Adaptive Repulsive Pheromone Clustering for Foraging Robot Swarms (ARPC). arXiv 2608.16822, 2026-08-17 | `paper_report/main.tex:875` | 검증됨 | 14쪽 전부 직접 읽음 | "Submitted to DARS"의 "Submitted"는 근거를 못 찾았다 | https://arxiv.org/pdf/2608.16822 |
| 13 | Hecker, Carmichael, Moses. Exploiting clusters for complete resource collection in biologically-inspired robot swarms. IROS 2015, pp. 434 ~ 440. DOI 10.1109/IROS.2015.7353409 | `research/lu_papers_p2.md:124`. 보고서 참고문헌에는 없다 | 검증됨 | 초록만 | 보고서가 이 논문의 숫자를 ARPC를 거쳐 인용한다 (G절 M3) | https://api.openalex.org/works/doi:10.1109/IROS.2015.7353409 |

저장소에 없는데 이 단계에서 나온 Lu 연구실 논문:

| 논문 | 왜 적나 | 출처 |
| --- | --- | --- |
| Gonzalez, Lu. Congestion Mitigation for Foraging Robot Swarms Using Spiral Path Strategies. IRCE 2025, pp. 14 ~ 19. DOI 10.1109/IRCE66030.2025.11203171 | 같은 석사생의 2025년 논문이다. 초록은 수집 구역 근처의 혼잡과 충돌을 다룬다. 기준 코드 이름 `Collision_Free_CPFA`와 주제가 가깝다. 같은 코드인지는 확인하지 못했다 | https://api.openalex.org/works/doi:10.1109/irce66030.2025.11203171 |
| Lee, Lu, Au. Multiple-Place Swarm Foraging with Dynamic Robot Chains. ICRA 2021, pp. 11337 ~ 11342 | GCFA 참고문헌 [11]. 배달 계열이다 | 받은 PDF p. 8 |

## D. 논문별 내용

칸: 문제, 방법, 주요 결과, 이 프로젝트와의 관계. 숫자 옆에 쪽을 적었다.

### D.1 CPFA (Hecker, Moses 2015)

| 칸 | 내용 |
| --- | --- |
| 문제 | 로봇 [군집(swarm)](#term-swarm)이 오류 내성, 유연성, 확장성을 한 틀에서 갖추지 못했다 (p. 43 초록) |
| 방법 | 씨앗 수확 개미의 행동을 본뜬 [중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA)](#term-cpfa). [유전 알고리즘(genetic algorithm, GA)](#term-ga)이 매개변수를 조정한다. 실험은 iAnt 로봇 최대 6대와 모의실험이다 (p. 44) |
| 주요 결과 | 군집 분포에서 평가하면, 군집에 맞춘 전략이 무작위에 맞춘 전략보다 2배 효율적이다 (p. 59, 로봇 6대, 오류 포함). powerlaw에 맞춘 전략은 군집 분포에서 82 %, 무작위 분포에서 86 %의 효율을 낸다 (p. 59, 모의실험) |
| 이 프로젝트와의 관계 | 과제의 기준선이다. 프로젝트는 CPFA 매개변수 7개를 고정하고 탐색 목표만 바꾼다 (`review/steps/01_baseline.md:84`) |

### D.2 MPFA (Lu, Moses, Hecker 2016, arXiv)

| 칸 | 내용 |
| --- | --- |
| 문제 | 둥지가 하나면 로봇이 늘 때 충돌이 늘고, 경기장이 클 때 이동이 길어진다 (p. 1 초록) |
| 방법 | 둥지 4개를 고르게 둔다. 로봇은 가장 가까운 둥지로 돌아간다. 페로몬 지점은 둥지마다 따로 둔다. GA가 CPFA와 같은 매개변수 7개를 조정한다 (pp. 1 ~ 3) |
| 실험 | ARGoS, 15 × 15 m, 부분 군집 분포, 100회 반복. 로봇 4 ~ 64대, 목표물 128 ~ 2048개 (p. 3, Table I) |
| 주요 결과 | [채집(foraging)](#term-foraging) 속도 최대 66 % 높음 (로봇 64대, p. 4). 탐색 시간 최대 34 % 낮음 (로봇 4대, p. 5). 로봇 64대에서는 19 %다 (p. 5) |
| 한계 (저자) | 둥지가 나뉘면 통신이 줄고 탐색 시간과 맞바뀐다 (p. 6) |
| 이 프로젝트와의 관계 | 쓰지 않는다. 과제가 수집 구역 하나를 정한다 (`paper_report/main.tex:173`) |

### D.3 Dynamic depots (Lu, Hecker, Moses 2018)

| 칸 | 내용 |
| --- | --- |
| 방법 (간접) | 수집 구역 여러 개 또는 움직이는 depot 여러 개. depot은 로봇이 자원을 찾은 위치들의 중심으로 옮겨 간다 (GCFA가 "our previous work [8], [14]"로 요약, 받은 PDF p. 2) |
| 주요 결과 | 이 단계에서 본문을 읽지 못했다. "50 × 50 m에서 이득이 더 크다"는 `research/lu_papers_p2.md:120`의 값이다. 다시 읽지 않았다 |
| 이 프로젝트와의 관계 | 쓰지 않는다 (둥지 하나) |

### D.4 ICRA 2019, 박사 논문 2019, ICRA 2020, 리뷰 2020

| 논문 | 알려진 것 | 출처 | 이 프로젝트와의 관계 |
| --- | --- | --- | --- |
| ICRA 2019 | Gazebo 모의실험에서는 [DDSA](#term-ddsa)가 CPFA를 이긴다. 실제 야외 실험에서는 CPFA가 같거나 낫다 | OpenAlex 초록 | 나선 탐색의 이득은 모의실험에 한정될 수 있다. 보고서는 인용하지 않는다 |
| 박사 논문 2019 | MPFA, dynamic depots, 가지치는 수송망, CPFA 대 DDSA 야외 비교를 묶는다. 야외 MPFA 구현이 다음 일이다 | UNM 기록 초록 | 보고서는 인용하지 않는다 |
| ICRA 2020 | 수송망 논문. 서지만 확인했다 | Crossref | 범위 밖 (배달 과제) |
| 리뷰 2020 | 서지만 확인했다 | Crossref | 보고서는 인용하지 않는다 |

### D.5 MDBSA (Lu, Luna, CRV 2023)

| 칸 | 내용 |
| --- | --- |
| 문제 | DDSA는 로봇이 늘면 중앙 구역이 혼잡해진다. 로봇이 많으면 나선 경로를 짤 수 없다 (p. 225) |
| 방법 | 정사각 경기장을 같은 크기의 영역 4^k개로 나눈다. 영역마다 나선 경로가 하나다. 중앙이 로봇을 빈 영역에 보낸다. 빈 영역이 없으면 남은 나선이 가장 긴 영역에 보낸다. 두 번째 로봇은 나선의 반대쪽 끝에서 시작한다. 감지 반지름 0.13 m, 나선 간격 0.18 m (pp. 227 ~ 228) |
| 실험 | ARGoS, 8 × 8 m, 크기가 다른 군집, 100회. 실험 1과 3은 12분, 실험 2는 16분 (p. 229) |
| 주요 결과 | 중앙 배달판은 64 영역에서 DDSA보다 약 25 % 적게 모은다 (p. 229). 로봇 14 ~ 32대에서 약 44 % 적다 (p. 230). 실험 3에서 약 30.4 % 적다 (p. 231). 영역 배달판은 DDSA보다 약 101 % 많이 모은다 (p. 229) |
| 한계 (저자) | "delivering to the center is a major issue" (p. 231). 모의실험만 했다 (p. 232) |
| 이 프로젝트와의 관계 | 프로젝트는 "중앙 배달" 경우다. 서버가 영역을 나눠 주는 생각은 [예약(reservation)](#term-reservation)과 닮았다. CPFA와 비교한 실험은 이 논문에 없다 |

### D.6 GCFA (받은 논문)

| 칸 | 내용 |
| --- | --- |
| 문제 | 마지막 남은 자원을 모으는 데 시간이 가장 많이 든다. 로봇이 방문한 점을 모두 기억하면 서버 메모리가 O(mcr)이다. m은 로봇 수, c는 귀환 횟수, r은 로봇당 점 수다 (p. 1, p. 3) |
| 방법 1: 로봇 | 탐색 중 25초마다 위치를 적는다. 선입선출(first-in first-out) 큐에 최대 20개를 둔다. 둥지에 돌아와 서버에 올린다 (p. 3, Algorithm 1) |
| 방법 2: 서버 | 경기장을 n × n 격자로 나눈다. 칸마다 방문 횟수 하나를 둔다. 메모리 O(n²) (p. 1, pp. 3 ~ 4) |
| 방법 3: 목표 | 로봇이 정보 없는 탐색 상태였을 때만 쓴다. 서버가 방문 횟수 합이 가장 작은 3 × 3 묶음을 준다. 로봇은 9칸을 반시계 방향으로 돈다. 칸마다 무작위 점으로 가서 나선 탐색을 한다. 못 찾으면 무작위 걷기를 한다 (p. 3 Algorithm 1의 14 ~ 16행, p. 4) |
| 실험 | ARGoS, 로봇 16대. 실험 I과 II는 14 × 14 m. 실험 III은 8 ~ 16 m. 자원 16 ~ 80개. 지표는 전부 모으는 시간 (p. 4 Table I) |
| 주요 결과 | 자원 48개에서 무작위 33 %, powerlaw 14 % 개선. 군집은 차이 없음 (p. 5). 10 × 10 m 무작위에서 1541 s 대 2165 s (p. 5 Table II). 절약 시간은 8 m의 581 s에서 16 m의 1267 s로 는다 (p. 5 Table II). 마지막 10 % 구간은 무작위 900.8 s 대 1755.2 s, powerlaw 774.8 s 대 1199.2 s, 군집 680.7 s 대 593.5 s (p. 6 Table III) |
| 한계 (저자) | 군집 분포에서는 CPFA가 같거나 낫다. 군집 근처 칸의 방문 횟수가 높아져 덜 뽑힌다. 로봇이 빈 구석으로 간다 (pp. 6 ~ 7). 영역 선택은 O(n²) 시간이다. 칸 수와 계산 비용의 관계는 다음 연구로 남긴다 (p. 7). 큐 크기와 기록 간격의 조정도 다음 연구다 (p. 3) |
| 논문 안의 불일치 | 실행 수가 Table I에서는 30, 본문에서는 50이다 (p. 4, p. 5). 초록은 "probabilistically"라고 쓰고 Algorithm 1은 최솟값을 고른다 (p. 1, p. 3). n의 값은 본문에 없다. Fig. 3a는 12 × 12 m 경기장의 격자 그림이다. 칸 수는 그림에서 확실히 세지 못했다 (p. 4) |
| 이 프로젝트와의 관계 | F절 |

### D.7 ARPC (Pena-Caballero, Tarawneh, Lu 2026)

| 칸 | 내용 |
| --- | --- |
| 문제 | CPFA는 간 곳을 다시 간다. 격자 방법(GPFA)은 고정된 3 × 3 격자의 방문 횟수만 본다 (p. 1, p. 4) |
| 방법 | 로봇이 2초마다 "반발 페로몬" 점을 적는다. 최대 50개다. 둥지가 5초마다 점을 묶는다. 먼저 기존 [군집(cluster)](#term-cluster)에 흡수하고, 남은 점에 [DBSCAN](#term-dbscan) (minPts = 2)을 돌리고, 겹치는 군집을 합친다. 목표는 무작위 후보 최대 1000개 중 모든 군집 밖에 있는 첫 점이다. 도착하면 나선 탐색을 한다 (pp. 5 ~ 6, p. 8) |
| 실험 | ARGoS, 로봇 16대, 14 × 14 m, 자원 16 ~ 80개, 50회 (p. 8 Table 1) |
| 주요 결과 | 마지막 10 % 구간에서 무작위 703.7 s 대 GPFA 900.8 s (+21.89 %), 군집 593.8 s 대 680.7 s (+12.78 %), powerlaw 1021.1 s 대 774.8 s (−31.79 %) (p. 10 Table 2). powerlaw 마지막 구간에서도 CPFA보다는 15 % 낫다 (p. 11). 경기장 한 변 2 m 증가마다 404 s 대 GPFA 519 s (p. 12) |
| 한계 (저자) | powerlaw에서 군집 근처의 외딴 자원이 반발 구역 안에 들어간다 (p. 11). 군집에 안 든 점은 계산 시간을 줄이려고 건너뛴다 (pp. 6 ~ 7). 서버 계산 시간은 재지 않았다 (14쪽 전체에서 찾지 못함) |
| 논문 안의 불일치 | 이득이 60 % 또는 80 % 이후에 나온다는 문장 (p. 9)과 "초반 발견도 빠르다"는 결론 (p. 12). τ가 1 % (p. 6)와 0.5 % (p. 8). CPFA가 마지막 12 %에 쓰는 시간이 "63% and 75%" (p. 2)와 "approximately 50%" (p. 9) |
| 이 프로젝트와의 관계 | 과제의 힌트 "크기가 다른 군집"을 이미 한 방법이다. 프로젝트는 이 방식을 만들지 않았다 (`paper_report/main.tex:795`). 프로젝트의 2초 기록 간격은 ARPC와 같다 (`paper_report/main.tex:337`) |

## E. 계보(lineage) 그림

```
Figure 1. Lu 연구실 계보. 화살표 옆은 그 연결을 적은 쪽이다.

                 CPFA  (Hecker, Moses 2015, UNM Moses 연구실)
                 둥지 1개 · 페로몬 · 장소 충실도 · GA 조정
                   │
       ┌───────────┴──────────────────────────────┐
       │ 배달(delivery) 가지                       │ 탐색 기억(search memory) 가지
       ▼                                          ▼
  MPFA  (IROS 2016, arXiv 2016)            DDSA  (Fricke 외, IROS 2016)
  둥지 4개                                  나선 경로. Lu는 저자가 아니다
       │ GCFA p. 2 "our previous work"            │ MDBSA p. 225
       ▼                                          ▼
  Dynamic depots  (2018)                   ICRA 2019  CPFA 대 DDSA 야외 비교
  움직이는 depot                                   │
       │                                          ▼
       ▼                                   MDBSA  (Lu, Luna, CRV 2023)
  박사 논문 (2019)                          영역 4^k개 · 영역마다 나선 · 서버가 배정
  수송망 (ICRA 2020)                              │ ARPC p. 2 ~ 3 [20]
       │                                          ▼
       ▼                                   GCFA  (Gonzalez 외, UR 2026)  ◄── 받은 논문
  이 프로젝트는 쓰지 않는다                  방문 횟수 격자 · 3 × 3 최소 묶음
  (main.tex:173, 둥지 1개)                        │ ARPC p. 3 [10], p. 7 ~ 8 "Arturo et al."
                                                  ▼
                                           ARPC  (Pena-Caballero 외, arXiv 2026-08)
                                           방문 점 군집 · 군집 밖 목표
                                                  │ 과제 p. 2 (격자의 한계, 군집 힌트)
                                                  ▼
                                           이 프로젝트 (2026-11 ~ 12)
                                           영역 쿼드트리 방문 지도 + 예약
```

- 캡션: Figure 1은 CPFA에서 두 가지가 갈라지는 [계보(lineage)](#term-lineage)다.
- 왜 그렸나. 프로젝트는 오른쪽 가지에만 서 있고, 보고서도 왼쪽 가지를 쓰지 않는다고 적는다.
- UNM 시기 (2015 ~ 2020)의 논문은 Moses 연구실의 것이다. UTRGV MARS 연구실 논문은 MDBSA (2023)부터다.
- GCFA와 ARPC는 둘 다 CPFA 제어기 위에 얹는다. [장소 충실도(site fidelity)](#term-site-fidelity)와 [페로몬 지점(pheromone waypoint)](#term-pheromone)은 그대로 둔다 (받은 PDF p. 3, ARPC PDF p. 5).

## F. 받은 논문 대 이 프로젝트

- 왼쪽은 받은 PDF의 쪽이다. 오른쪽은 보고서, Step 1 파일, `patches/ours.diff`의 줄이다.
- 코드는 3, 4, 6, 7, 9, 10행의 값만 `patches/ours.diff`와 `prereg/params_qmap_frozen.json`에서 확인했다. 질의 함수의 본문은 읽지 않았다.
- 코드와 보고서 4절 사이에 어긋난 값은 찾지 못했다.

| # | 항목 | GCFA (받은 논문) | 이 프로젝트 | 판정 |
| --- | --- | --- | --- | --- |
| 1 | 큰 구조 | 로봇이 방문 점을 적고 둥지에서 서버에 올린다. 서버가 다음 탐색 영역을 준다 (p. 3) | 같다 (`paper_report/main.tex:311-315`) | 재사용 |
| 2 | 기준 제어기 | CPFA. 장소 충실도와 페로몬 유지 (p. 3) | CPFA. 매개변수 7개 고정 (`review/steps/01_baseline.md:84`) | 재사용 |
| 3 | 로봇 기록 | 25초마다, 최대 20개 (p. 3) | 2초마다, 최대 100개 (`paper_report/main.tex:311`, `:337`, `patches/ours.diff:216`, `:1306`). 직전 점과 같은 최소 칸이면 적지 않는다 (`patches/ours.diff:282-283`) | 다름. 과제 예시는 5초, 100개다 (`paper_report/main.tex:94`) |
| 4 | 서버 자료 구조 | 고정 n × n 격자. 칸마다 방문 횟수 (pp. 3 ~ 4) | [영역 쿼드트리(region quadtree)](#term-quadtree). 10 m 뿌리에서 0.3125 m 잎까지. 마디마다 마지막 방문 시각, 예약 끝 시각, 가용 요약 (`paper_report/main.tex:326-334`). 마디는 16바이트, 필드 4개다 (`patches/ours.diff:2176-2183`). 최소 칸 0.3125 m (`patches/ours.diff:1305`) | 새로움 |
| 5 | 칸이 담는 뜻 | 몇 번 갔나 (횟수) | 갔나 안 갔나, 그리고 언제부터 다시 쓸 수 있나 (`paper_report/main.tex:340-343`) | 다름 |
| 6 | 목표 고르기 | 전체에서 횟수 합이 가장 작은 3 × 3 묶음 (p. 3 15행, p. 4) | 로봇에서 가장 가까운 가용 칸. 가용 칸이 없는 가지는 건너뛴다 (`paper_report/main.tex:346-348`). 동점 규칙은 상자 거리, 낮은 행, 낮은 열 순이다 (`patches/ours.diff:2018`, `:2108-2110`) | 새로움 |
| 7 | 로봇끼리 겹침 막기 | 적혀 있지 않다 | 답 주변 1.0 m의 칸을 60초 예약한다 (`paper_report/main.tex:349`). 기본값 `r_res` 1.0, `t_res` 60.0 (`patches/ours.diff:1308-1309`, `:2016`) | 새로움 |
| 8 | 목표에서 하는 일 | 9칸 순회와 칸마다 나선 탐색 (p. 4) | 없다. 목표는 방향 구실만 한다. 지도 출발의 97 %가 도착 전에 탐색으로 바뀐다 (`paper_report/main.tex:371-378`) | 빠짐. 나선과 묶음 순회 아이디어는 실행하지 않고 버렸다 (`review/steps/01_baseline.md:243-244`) |
| 9 | 지도를 쓰는 때 | 정보 없는 탐색 상태였을 때만 (p. 3 14행) | 장소 충실도가 없는 로봇이 확률 0.5로, 페로몬 분기보다 먼저 (`paper_report/main.tex:355`, `:380`, `patches/ours.diff:152-155`). 고정 값 `QMap` 0.5 (`prereg/params_qmap_frozen.json`) | 다름. 페로몬 분기를 건너뛰는 효과가 섞인다 (`review/steps/01_baseline.md:135`) |
| 10 | 군집 근처 대책 | 없다. 저자가 실패로 적는다 (pp. 6 ~ 7) | 줍는 곳 0.6 m 안의 자기 기록을 버린다 (`paper_report/main.tex:357`, `:361-362`, `patches/ours.diff:284-285`). 고정 값 `RHalo` 0.6 (`prereg/params_qmap_frozen.json`) | 새로움 |
| 11 | 서버 비용 | O(n²)이라고만 쓴다. 재지 않았다. 다음 연구로 남긴다 (p. 7) | 합성 입력으로 쟀다. 80 m에서 질의 중앙값 133회 연산, 같은 해상도 격자는 582,088회 (`paper_report/main.tex:56`) | 새로움. GCFA의 "다음 연구"에 답한다 |
| 12 | 평가 지표 | 16 ~ 80개를 전부 모으는 시간. 로봇 16대, 14 × 14 m (p. 4) | 12분 동안 모은 수. 256개, 다시 생김. 로봇 24대, 10 × 10 m (`review/steps/01_baseline.md:52-62`, `:82`) | 다름. 숫자를 바로 견줄 수 없다 |
| 13 | 결과 | 무작위 33 %, powerlaw 14 % 시간 단축. 군집 차이 없음 (p. 5) | 주 세트 무작위 +2.64 %, powerlaw +12.58 %, 군집 +6.43 % (구간이 0 포함) (`review/steps/01_baseline.md:229-231`) | 지표가 달라 크기 비교는 못 한다 |
| 14 | 격자 n | 값이 없다 (p. 3 ~ 4) | 비교용으로 n = 12를 가정했다 (`paper_report/main.tex:234`, `:837`) | 가정. 보고서가 가정이라고 밝힌다 |
| 15 | 정보 없는 출발의 전환 확률 | 5초마다 76 % (p. 3) | 기준 코드 값은 검사마다 0.723 (`paper_report/main.tex:369`) | 다름. 매개변수 세트가 다를 수 있다(may). 확인하지 못했다 |

읽는 법:

- 재사용한 것은 틀이다. "적고, 올리고, 서버가 덜 간 곳을 준다."
- 새로운 것은 4개다. 자료 구조, 가장 가까운 가용 칸 질의, 예약, 비용 측정.
- GCFA가 이득을 낸 부분 (9칸 순회와 나선)은 프로젝트에 없다.
- GCFA가 적은 한계 2개 (군집 실패, 비용 미측정)가 프로젝트의 출발점이다.

## G. 보고서(main.tex)의 인용과 서술 점검

### G.1 맞게 옮긴 것

| 보고서 줄 | 내용 | 원문 |
| --- | --- | --- |
| `main.tex:164-166` | CPFA. 군집에 맞춘 세트가 2배 | Hecker 2015 p. 59 |
| `main.tex:168-170` | MPFA. 둥지 4개, 66 % (64대), 34 % (4대) | MPFA arXiv pp. 1, 4, 5 |
| `main.tex:184-189` | GCFA. 20개, 25초, n × n, O(n²), 3 × 3, 반시계, 나선 | 받은 PDF pp. 3 ~ 4 |
| `main.tex:191-196` | GCFA. 16대, 14 m, 16 ~ 80개, 33 %, 14 %, 차이 없음, 1541 s 대 2165 s | 받은 PDF pp. 4 ~ 5 |
| `main.tex:244-249` | GCFA 한계와 680.7 s 대 593.5 s | 받은 PDF pp. 6 ~ 7 |
| `main.tex:199-209` | ARPC. 2초, 50개, DBSCAN, 1000 후보, Table 2 값, p. 9 대 p. 12 불일치 | ARPC PDF pp. 5, 8, 9, 10, 12 |
| `main.tex:212-216` | MDBSA. 30.4 %, 충돌 시간 최고, "major issue" | MDBSA pp. 229 ~ 231 |
| `main.tex:870-876` | arXiv 번호 3개, 저자, 연도, DOI | C절 |

### G.2 고칠 곳 (무게 순)

| # | 보고서 줄 | 보고서의 말 | 확인한 사실 | 고칠 방향 |
| --- | --- | --- | --- | --- |
| M1 | `main.tex:176-181` | "The handout names no paper." GCFA를 그 방법으로 "추정"한다 | 소유자가 받은 PDF가 `docs/`에 있다. arXiv 2605.21947v1과 바이트가 같다 (B.1절) | 추정 문장을 지우고 받은 논문이라고 쓴다. 과제가 제목을 적지 않는다는 문장은 그대로 맞다 |
| M2 | `main.tex:180`, `:874` | 두 번째 글이 "2025 workshop paper"다 | ARPC [10]은 "16th International Conference on Ambient Systems, Networks and Technologies (ANT-2025)"라고 적는다 (ARPC PDF p. 13). 워크숍이 아니다. 논문 자체는 못 찾았다 | "workshop"을 지우고 학회 이름을 적는다. "같은 방법의 다른 글"은 숫자 일치에서 온 추정이라고 밝힌다 |
| M3 | `main.tex:257-258` | "The CPFA spends about half of its time on the last 12 %" (ARPC 인용) | 같은 ARPC가 p. 2에서는 "63% and 75%"라고 쓴다. GCFA p. 1도 63 ~ 75 %다. GCFA p. 2는 "앞 88 %의 시간이 뒤 12 %의 절반"이라고 쓴다. 원 출처는 Hecker 외 IROS 2015다 (ARPC [12], GCFA [16]). 보고서 참고문헌에 없다. 그 초록에는 이 숫자가 없다 | 숫자 하나로 쓰지 않는다. "절반에서 75 % 사이로 인용된다"고 쓰고 원 논문을 참고문헌에 넣는다 |
| M4 | `main.tex:250` | "ARPC loses on powerlaw food" | 진 상대는 GPFA이고, 마지막 10 % 구간에서다 (−31.79 %, p. 10). 같은 구간에서 CPFA보다는 15 % 낫다 (p. 11). 전체 시간에서는 N = 64, 80일 때 이득이 크다 (p. 9) | "마지막 10 % 구간에서 격자 방법에 진다"로 좁힌다 |
| M5 | `main.tex:873` | GCFA를 arXiv로만 인용 | UR 2026, pp. 321 ~ 328, DOI 10.1109/UR69537.2026.11626681 (Crossref) | 학회 출판본을 적고 arXiv 번호를 함께 둔다 |
| M6 | `main.tex:875` | "Submitted to DARS" | arXiv comment는 "14 pages, 5 figures, The 18th International Symposium on Distributed Autonomous Robotic Systems"다. "submitted"라는 말은 없다. 채택 여부는 확인하지 못했다 | comment 그대로 적는다 |
| M7 | `main.tex:871` | MPFA에 단검표(†) | 7쪽을 다 읽었고 숫자가 맞다. 이 arXiv 글은 IROS 2016 논문의 후속이다 (p. 1 "our recent work [13]") | 단검표를 뗀다. 심사된 판을 원하면 IROS 2016 논문을 함께 적는다 |
| M8 | `main.tex:172` | "Dynamic depots move the nest" | 여러 depot이 움직인다. 둥지 하나가 옮겨 가는 것이 아니다 (받은 PDF p. 2의 요약) | "depots move"로 쓴다. 본문은 여전히 못 읽었다 |

### G.3 빠진 것 (틀린 것은 아니다)

| 항목 | 내용 | 출처 |
| --- | --- | --- |
| GCFA의 실행 수 불일치 | Table I은 30회, 본문은 50회 | 받은 PDF p. 4, p. 5 |
| GCFA 초록의 48 % | 마지막 구간에서 48 % 넘게 개선 | 받은 PDF p. 1, p. 6 Table III |
| GCFA가 경기장이 클수록 이득이 크다고 한 것 | 581 s (8 m)에서 1267 s (16 m) | 받은 PDF p. 5 Table II |
| ICRA 2019 | 실제 로봇에서는 CPFA가 DDSA와 같거나 낫다 | OpenAlex 초록 |

### G.4 저장소 조사 파일의 문제

| 파일 줄 | 문제 |
| --- | --- |
| `research/lu_papers_p2.md:51`, `:240` | "ANTS 2025"로 검색했다. ANTS는 다른 학회다. ARPC가 적은 이름은 ANT (Ambient Systems, Networks and Technologies)다 |
| `research/lu_papers_p2.md:106` | MPFA arXiv 글과 IROS 2016 논문을 같은 일로 추정했다. 서로 다른 두 논문이다 |
| `research/lu_papers_p2.md:30` | GCFA 발표처를 arXiv comment로만 적었다. Crossref 기록이 있다 |
| `research/informed_search_survey.md:163` | "Is it the paper he shared?"가 열려 있다. 이제 닫을 수 있다 (B절) |
| `check/access-needed.md:19` | "Obtained: None yet." GCFA는 `docs/`에 있다. 다만 목록의 3편 (depots, ICRA 2019, 박사 논문)은 여전히 없다 |

## H. Lu 연구실 밖의 관련 연구 (5개 이하)

Step 4가 넓은 문헌을 본다. 여기는 보고서나 Lu 논문이 기대는 것만 적는다.

| # | 연구 | 어디에 쓰이나 | 상태 |
| --- | --- | --- | --- |
| 1 | Fricke 외. A Distributed Deterministic Spiral Search Algorithm for Swarms. IROS 2016, pp. 4430 ~ 4436 | MDBSA의 비교 대상. GCFA [15], ARPC [8] | 부분. 세 논문의 참고문헌 줄만 봤다 |
| 2 | Ester 외. DBSCAN, KDD-96, pp. 226 ~ 231 | ARPC의 군집 방법 (ARPC [7]). 보고서 `main.tex:200`이 이름을 쓴다 | 부분. ARPC 참고문헌 줄만 |
| 3 | Yamauchi. A frontier-based approach for autonomous exploration. CIRA 1997, pp. 146 ~ 151 | GCFA가 관련 연구로 든다 (받은 PDF p. 2 [18]) | 부분. 참고문헌 줄만 |
| 4 | Wagner, Lindenbaum, Bruckstein. Distributed covering by ant-robots using evaporating traces. IEEE Trans. Robotics and Automation 15(5), 1999 | GCFA가 "반발 표시" 선례로 든다 (받은 PDF p. 2 [20]). ARPC의 반발 페로몬과 같은 생각이다 | 부분. 참고문헌 줄만 |
| 5 | 쿼드트리(quadtree). Wikipedia | 보고서의 자료 구조 인용 (`main.tex:877`). 1차 문헌이 아니다 | Step 4에서 볼 것 |

## 확인 못함 (모음)

| 항목 | 시도한 것 | 결과 |
| --- | --- | --- |
| "Grid-based complete resource foraging for robot swarms" (ANT-2025) | 웹 검색 3회 (제목 + "Procedia Computer Science ANT 2025", 제목 + 학회 전체 이름, 연구실 이름 + "ANT 2025"). Crossref 질의 3회 (제목, 제목 + Procedia + 2025년 이후, Procedia 안의 foraging robot swarms). 교수 홈 쪽 | 못 찾음 |
| 받은 파일이 교수가 준 바로 그 파일인가 | 파일 대조만 했다 | 소유자의 말에 달려 있다 |
| Dynamic depots 2018 본문 | Springer 주소 1회, OpenAlex 1회 | 로그인 벽. OpenAlex에 초록 없음 |
| ICRA 2019 본문, 박사 논문 본문 | 초록만 | 본문 못 읽음 |
| Hecker 외 IROS 2015의 "63 ~ 75 %"와 "88 % 대 12 %" | OpenAlex 초록 | 초록에 그 숫자가 없다. 본문 못 읽음 |
| ARPC가 DARS에 채택됐는가 | arXiv API | comment에 학회 이름만 있다 |
| `Collision_Free_CPFA`의 근거 논문 | GitHub 쪽, IRCE 2025 초록 | README에 인용 없음. IRCE 2025 논문과의 연결은 확인 못함 |
| CSCI 6371 담당 교수 | 교수 Teaching 쪽 | 그 과목 번호가 없다 |
| DBLP | 2회 | 봇 차단 |
| GCFA의 n 값 | Fig. 3a를 봤다 | 그림 해상도로는 칸 수를 확실히 못 센다 |
| 과제 영상 (YouTube `CoRMhYpC9gw`) | 열지 않았다 | 내용 모름 |
| `patches/ours.diff`와 F절의 일치 | 매개변수 기본값, 마디 구조, 기록 함수, 지도 우선 분기만 읽었다 | 질의와 예약 함수의 본문 (`visit_map.cpp`)은 읽지 않았다 |

## 출처

| ID | 출처 | 읽은 방식 |
| --- | --- | --- |
| P-GCFA | `docs/A Visitation Grid for Complete Coverage Foraging in Robot Swarms.pdf` = https://arxiv.org/pdf/2605.21947 | 8쪽 쪽 이미지 |
| P-ARPC | https://arxiv.org/pdf/2608.16822 | 14쪽 쪽 이미지 |
| P-MPFA | https://arxiv.org/pdf/1612.00480 | 7쪽 쪽 이미지 |
| P-MDBSA | https://par.nsf.gov/servlets/purl/10591790 | 저자 원고 8쪽 (PDF 2 ~ 9쪽). 쪽 번호는 인쇄본 225 ~ 232로 옮겨 적었다 |
| P-CPFA | https://cs.unm.edu/~joel/cs351/paper/BeyondPheromones.pdf | pp. 43, 44, 59, 60, 61 쪽 이미지 |
| R-CR1 | https://api.crossref.org/works/10.1109/ur69537.2026.11626681 | 서지 기록 |
| R-CR2 | https://api.crossref.org/works?query.author=Qi+Lu&query.bibliographic=foraging+robot+swarms&rows=30 | 서지 기록 30건. C절 3, 4, 5, 7, 8, 9번 |
| R-AX | https://export.arxiv.org/api/query?id_list=2608.16822,2605.21947,1612.00480 | 저자, 날짜, comment |
| R-OA | https://api.openalex.org/works/doi:10.1109/ICRA.2019.8794240, `…/doi:10.1109/IROS.2015.7353409`, `…/doi:10.1007/s10514-017-9693-2`, `…/doi:10.1109/irce66030.2025.11203171` | 초록과 서지 |
| R-PAR | https://par.nsf.gov/biblio/10591790 | 서지 기록 |
| R-UNM | https://digitalrepository.unm.edu/cs_etds/100 | 기록 쪽 |
| W-LU | https://sites.google.com/view/qilu/, `/students`, `/teaching` | 가져오기 요약 |
| W-GS | https://scholar.google.com/citations?user=5471pIYAAAAJ&hl=en | 가져오기 요약, 첫 20건 |
| W-GH | https://github.com/MARSLab-UTRGV/Collision_Free_CPFA | 가져오기 요약 |
| L-1 | `review/steps/01_baseline.md`, `research/lu_papers_p2.md`, `research/informed_search_survey.md`, `research/applied_vs_not.md` 1 ~ 60줄, `check/access-needed.md`, `paper_report/main.tex` 70 ~ 110, 158 ~ 384, 860 ~ 887줄, `patches/ours.diff`의 150 ~ 158, 282 ~ 300, 1305 ~ 1357줄과 2004 ~ 2207줄 일부, `prereg/params_qmap_frozen.json` | 직접 읽음 |

## 용어 부록

<a id="terms"></a>

- <a id="term-cpfa"></a>중앙 장소 채집 알고리즘(central-place foraging algorithm, CPFA): 로봇이 중앙 둥지에서 나가 자원을 찾고 둥지로 가져오는 개미 모방 알고리즘. 과제의 기준선이다.
- <a id="term-mpfa"></a>다중 장소 채집 알고리즘(multiple-place foraging algorithm, MPFA): 둥지를 여러 개 두는 방법.
- <a id="term-ddsa"></a>분산 결정적 나선 알고리즘(distributed deterministic spiral algorithm, DDSA): 로봇이 미리 짠 나선 경로를 따라 탐색하는 방법.
- <a id="term-mdbsa"></a>다중 분산 양방향 나선 알고리즘(Multiple-Distributed Bidirectional Spiral Algorithm, MDBSA): 경기장을 영역으로 나누고 영역마다 나선 경로를 주는 방법.
- <a id="term-gcfa"></a>격자 기반 완전 채집 알고리즘(Grid-Based Complete Foraging Algorithm, GCFA): 칸마다 방문 횟수를 세는 격자를 쓰는 방법. ARPC 논문은 같은 방법을 GPFA (Grid-Based CPFA)라고 부른다.
- <a id="term-arpc"></a>적응 반발 페로몬 군집(Adaptive Repulsive Pheromone Clustering, ARPC): 방문 점을 군집으로 묶고 그 밖으로 로봇을 보내는 방법.
- <a id="term-dbscan"></a>밀도 기반 군집화(density-based spatial clustering of applications with noise, DBSCAN): 가까이 모인 점을 한 군집으로 묶는 알고리즘.
- <a id="term-ga"></a>유전 알고리즘(genetic algorithm, GA): 후보 매개변수를 선택과 변이로 고쳐 가는 탐색 방법.
- <a id="term-quadtree"></a>영역 쿼드트리(region quadtree): 정사각형을 4등분하며 나누는 나무 구조. 한결같은 영역은 큰 마디 하나로 남는다.
- <a id="term-reservation"></a>예약(reservation): 서버가 한 로봇에게 준 칸을 일정 시간 다른 로봇에게 주지 않는 것.
- <a id="term-swarm"></a>로봇 군집(robot swarm): 단순한 로봇 여러 대가 함께 일하는 무리.
- <a id="term-cluster"></a>군집(cluster): 가까이 모인 점이나 자원의 묶음. 자원 분포 이름 "clustered"와 ARPC의 방문 점 묶음에 모두 쓴다.
- <a id="term-foraging"></a>채집(foraging): 흩어진 자원을 찾아 정해진 곳으로 나르는 일.
- <a id="term-site-fidelity"></a>장소 충실도(site fidelity): 로봇이 마지막으로 자원을 찾은 곳으로 다시 가는 행동.
- <a id="term-pheromone"></a>페로몬 지점(pheromone waypoint): 자원이 많은 곳을 다른 로봇에게 알리는 가상 표시.
- <a id="term-lineage"></a>계보(lineage): 한 연구가 앞 연구를 이어받은 순서.
