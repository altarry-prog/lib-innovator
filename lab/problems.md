# 문제 목록

상태: 후보 / 진행 / 막힘 / 해결 / 버림
두께 점수(각 1~3): 새로움 · 쓸모 · 답할 수 있음 · 검증 가능 · 이어짐 (합 11 이상 = 두꺼운 문제)

자료 주의(2026-12-21 첫 바퀴 확인): gov-lib-data 의 libsta·libsta_small·libsta_ref·library_facility·d4l_kdc·d4l_region·lofin·indie-bookstores·used-bookstores 는 meta.json 에 "비공개로 옮김"(culture-research Release from-public). 이 자료에서 나온 숫자는 **표로 싣지 않고 결론과 출처만**. lofin 은 "접속 안 됨". lib-collection 은 이 세션에서 clone 권한 없음.

| ID | 문제(한 줄) | 부모(어디서 나왔나) | 쓸 자료(경로) | 두께(새·쓸·답·검·이) | 상태 | 바퀴 수 | 최근 진행 |
|---|---|---|---|---|---|---|---|
| P001 | 부천 도서관 사각지대: 행정동 인구·연령 대비 도서관(공공·작은·국립 목록)이 먼 동은 어디인가 | 씨앗 1 | gov-lib-data data/sgis/emd_*.csv, data/chongram-lib/, data/nl-libraries/, data/reading-rooms/ | 2·3·3·3·3=14 | 진행 | 2 | 12-21 19시: 좌표+행정동 경계로 꿈여울=성곡동, 역곡밝은=역곡3동 찾음(미검증). 도서관이 경계 안에 없는 동 22곳. 동별 연령 자료 없음 확정 → 수집 요청 문안. 이름 규칙 숫자 C001-02·03 확인 |
| P002 | 장서와 대출의 어긋남: KDC 주제별 소장 비율 대비 대출 비율이 크게 어긋나는 주제 | 씨앗 2 | gov-lib-data data/d4l_kdc/(비공개로 옮김 → 결론만) | 2·3·2·2·2=11 | 후보 | 0 | |
| P003 | 문화 사각지대 지수: 시군구별 인구 대비 문화시설(인허가·총람) 수, 부천은 비슷한 도시 중 어디쯤인가 | 씨앗 3 | gov-lib-data data/localdata-*/list.csv(by_sigungu.csv 는 폐업 포함·시도 칸 오류 → list 로 다시 셈), data/chongram-*/list.csv, data/population/by_sigungu_202512.csv | 2·2·3·3·2=12 | 진행 | 1 | 12-21 19시: C003-03(조건부: 인구 2023 로 맞추면 4위)·C003-04 확인 → 주장 4개 모두 확인 |
| P004 | 책 생태계 지도: 독립서점·헌책방과 도서관이 겹치는/빈 시군구, 협력 자리 | 씨앗 4 | gov-lib-data data/indie-bookstores, used-bookstores(비공개로 옮김 → 결론만), data/chongram-lib | 2·2·2·2·2=10 | 후보 | 0 | |
| P005 | 부천에 없는 프로그램 유형: 전국 도서관 프로그램 유형 × 부천 인구 구조 | 씨앗 5 | gov-lib-data data/web_boards/, data/kcisa-*(확인 필요) | 2·3·1·2·2=10 | 후보 | 0 | |
| P006 | 예산 대비 성과: 비슷한 규모 도시끼리 도서관 예산과 성과 | 씨앗 6 | gov-lib-data data/openfiscal(공공누리 3유형 → 결론만), data/lofin(접속 안 됨), libsta(비공개로 옮김) | 2·3·1·2·2=10 | 후보 | 0 | |
| P007 | 공모 자동 매칭: 공모 공고 × 우리 자료 → 응모안 뼈대와 심사기준 자체 채점 | 씨앗 7 | gov-ax-lab evidence/grants/(비공개 → 결론만), gov-lib-data data/g2b_culture | 2·3·2·1·2=10 | 후보 | 0 | |
| P008 | 독서동아리 발대식·도서관 서포터즈 활용: 근거 있는 구성안과 서포터즈가 맡을 일 | 씨앗 8(사용자) | gov-lib-data data/libsta(동아리·자원봉사 항목, 비공개로 옮김), data/research, data/web_boards, gov-ax-lab evidence/ | 1·3·2·2·2=10 | 진행 | 1 | 12-21 19시: C008-02·03 확인. P023 에서 부천 시립도서관 조례 제21조에 자원봉사자 근거 있음을 찾음(미검증) |
| P009 | 도서관 SNS 자동 활성화: 자주 나오는 소식 유형과 게시 달력·자동화 단계안 | 씨앗 9(사용자) | bucheon-diorama src/sns/(비공개 → 방법만), gov-lib-data data/web_boards/, gov-ax-lab evidence/web-watch/ | 2·3·2·1·2=10 | 후보 | 0 | |
| P010 | 디오라마 확산 점수표: 시군구마다 같은 3D 지도를 만들 공개 자료가 얼마나 갖춰졌나 | 씨앗 10(사용자) | gov-lib-data catalog/coord_public.json, data/chongram-lib, data/nl-libraries, data/web_boards, catalog/coverage.md; bucheon-diorama docs/(비공개 → 방법만) | 3·2·3·3·3=14 | 진행 | 1 | 12-21 19시: C010-01~03 불일치 — 표준데이터 시도에 전남광주통합특별시 중복, 건축물대장과 짝 안 맞음. 정정 뒤 재계산. 저녁 8시 운영 C010-05 확인(GPT 보완) |
| P011 | 도서관을 하나 지으면 무엇이 바뀌나(개관 전후 비교, 비교 동네와 이중차분) | 씨앗 A | libsta 2022~2025(비공개로 옮김), data/sgis, data/population | 3·3·2·2·3=13 | 후보 | 0 | |
| P012 | 전국 공공도서관 효율 지도: 같은 조건의 잘하는 곳 대비 여지 | 씨앗 B | data/library_facility(2025, 비공개로 옮김), data/population | 3·3·2·2·3=13 | 후보 | 0 | |
| P013 | 정책 권고 실행률: 정책연구 권고가 조례·회의록에 이어졌나 | 씨앗 C | culture-research index.csv·text/(원문 금지, 집계만), gov-lib-data data/ordinance, data/council_minutes | 3·2·2·2·3=12 | 후보 | 0 | |
| P014 | 부천 분관 입지 최적화: 어디에 몇 개를 두면 가장 많은 시민이 가까워지나 | 씨앗 D, P001 | data/sgis/emd_*, 도서관 목록, (P021 연결표 먼저) | 2·3·3·3·3=14 | 후보 | 0 | |
| P015 | 신간 수요 조기 예측: 전국 대출 추세로 몇 달 뒤 인기 도서 맞히기 | 씨앗 E | lib-collection(이번 세션 접근 안 됨), data/d4l_region(비공개로 옮김) | 3·3·1·3·2=12 | 막힘 | 0 | 12-21 19시: lib-collection 접근 실패 2번(세션 저장소 범위 밖) → 사용자에게 이슈 |
| P016 | 한국 문화 인프라 패널: 시군구×연도 문화시설·예산·이용 묶음 공개 | 씨앗 F | data/unified/by_sigungu.csv, data/chongram-*, data/population | 2·3·3·3·2=13 | 후보 | 0 | |
| P017 | 정책 질문 → 근거 자동 생성기, '답할 수 없음'도 가려내는가(시험 질문 100개) | 씨앗 G, GPT 안건(12-21) | catalog/coverage.md, catalog/all_index.json, catalog/license_check.csv, data/*/meta.json | 3·3·2·3·3=14 | 진행 | 1 | 12-21 19시: 시험 질문 46개(a16·b10·c11·d9), 채점 기준, 주장 C017-01~08 중 6 확인(05·06 미검증) |
| P018 | 장애인 편의시설: 시군구별 도서관 편의시설 갖춤 정도와 빈 곳 | 새 자료(발굴, 팀장 첫 바퀴) | data/access_facility/library.csv, by_sigungu.csv | 2·2·3·3·2=12 | 후보 | 0 | |
| P019 | 학교도서관이 공공도서관 빈자리를 메우는가: 시군구별 학교도서관 장서·이용 × 공공도서관 수 | 옆 문제 엮기(P001×schoollib) | data/schoollib/, data/chongram-lib, data/population | 3·2·3·3·2=13 | 후보 | 0 | |
| P020 | 작은도서관 사라짐 신호: 2022→2024 통계에서 빠진 작은도서관과 지역 특징 | 새 자료 | data/libsta_small(비공개로 옮김 → 결론만), data/reading-rooms | 3·3·2·2·2=12 | 후보 | 0 | |
| P021 | 부천 행정동 코드 연결표: SGIS 읍면동 × 행안부 × 지도 경계, 누락·중복 세기 | GPT 안건(12-21, 씨앗 D 점검), P014 | data/sgis/emd_*, data/population, data/codes | 2·2·3·3·3=13 | 진행 | 2 | 12-21 19시: 부천 37동 SGIS↔경계 코드 연결표 csv(C021-02 미검증) |
| P022 | 개관 전후 비교 가능 지역 가려내기: 개관 연도별 전·후 기록이 모두 있는 지역 표 | GPT 안건(12-21, 씨앗 A 점검), P011 | libsta 2022~2025(비공개로 옮김 → 결론만), chongram-lib(개관연도) | 2·2·2·3·3=12 | 후보 | 0 | |
| P023 | 부천 시립도서관 조례에 없는 조항 찾기: 전국 도서관 조례 조항 유형별 비교(자원봉사·운영시간·장서 폐기 등) | 새 자료(ordinance), P008·P013 (발굴가 12-21) | gov-lib-data data/ordinance/index.csv·text/, data/collection_policy/ | 2·3·3·3·2=13 | 진행 | 1 | 12-21 19시: 공공도서관 조례 206곳. 부천에 없는 흔한 조항: 상호대차 71%·독서동아리 71%(부천은 독서문화진흥 조례에만). 주장 5개 미검증 |
| P024 | 신간 발행 구성 변화(주제·독자대상, 2020~2025)와 장서 구성의 어긋남 | 새 자료(isbn), P002·P015 (발굴가 12-21) | gov-lib-data data/isbn/by_month.csv, (비교: d4l_kdc 비공개 → 결론만) | 2·3·3·3·2=13 | 후보 | 0 | |
| P025 | 공모(길 위의 인문학 등) 프로그램 달 잡기: 경기 공연·문화유산 행사 계절성 | P007, 공모 일정 (발굴가 12-21) | gov-lib-data data/kopis/area_monthly.csv, data/heritage-events/, data/tour-festivals/; 공모 일정은 gov-ax-lab evidence/grants(비공개 → 결론만) | 2·3·2·3·2=12 | 후보 | 0 | |
| P026 | 도서관 건물의 나이: 준공 30년 넘은 공공도서관은 어디에 몰렸나(부천 포함) | P010(A8), 새 자료(building) (발굴가 12-21 19시) | data/building/library_building.csv, data/population | 2·3·2·3·3=13 | 후보 | 0 | |
| P027 | 큰 도서관 건립사업은 어떻게 짓나: 타당성조사 속 도서관 사업과 복합화 | 새 자료(limac), P011·P022 (발굴가 12-21 19시) | data/limac/projects.csv·reports.csv(보고서 원문은 읽기만) | 3·2·3·3·2=13 | 후보 | 0 | |
| P028 | 도서관법 개정안이 요구하는 것과 지방 조례의 간격(있고 없음만, 정치 평가 없음) | P023×새 자료(assembly) (발굴가 12-21 19시) | data/assembly/culture_bills.csv·summaries.csv, data/ordinance | 2·3·3·3·3=14 | 후보 | 0 | |
