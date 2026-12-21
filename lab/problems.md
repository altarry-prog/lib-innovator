# 문제 목록

상태: 후보 / 진행 / 막힘 / 해결 / 버림
두께 점수(각 1~3): 새로움 · 쓸모 · 답할 수 있음 · 검증 가능 · 이어짐 (합 11 이상 = 두꺼운 문제)

자료 주의(2026-12-21 첫 바퀴 확인): gov-lib-data 의 libsta·libsta_small·libsta_ref·library_facility·d4l_kdc·d4l_region·lofin·indie-bookstores·used-bookstores 는 meta.json 에 "비공개로 옮김"(culture-research Release from-public). 이 자료에서 나온 숫자는 **표로 싣지 않고 결론과 출처만**. lofin 은 "접속 안 됨". lib-collection 은 12-21 20시 바퀴부터 열림(Release 는 `gh api` REST 로만 받음, 정보나루 → 결론만).

| ID | 문제(한 줄) | 부모(어디서 나왔나) | 쓸 자료(경로) | 두께(새·쓸·답·검·이) | 상태 | 바퀴 수 | 최근 진행 |
|---|---|---|---|---|---|---|---|
| P001 | 부천 도서관 사각지대: 행정동 인구·연령 대비 도서관(공공·작은·국립 목록)이 먼 동은 어디인가 | 씨앗 1 | gov-lib-data data/sgis/emd_*.csv, data/chongram-lib/, data/nl-libraries/, data/reading-rooms/ | 2·3·3·3·3=14 | 진행 | 3 | 12-21 20시: 검증 C001-04·05·07 확인, C001-06 불일치(역곡3동이 역곡동 후보에 걸림 → 7곳 115,459 / 11곳 208,803 이 규칙상 맞음), C001-03 다시 미검증. P014 거리로 보면 "도서관 없는 동 22곳" 중 20곳은 1.5km 안 → 동 경계 기준 표현 고쳐야 |
| P002 | 장서와 대출의 어긋남: KDC 주제별 소장 비율 대비 대출 비율이 크게 어긋나는 주제 | 씨앗 2 | gov-lib-data data/d4l_kdc/(비공개로 옮김 → 결론만) | 2·3·2·2·2=11 | 후보 | 0 | |
| P003 | 문화 사각지대 지수: 시군구별 인구 대비 문화시설(인허가·총람) 수, 부천은 비슷한 도시 중 어디쯤인가 | 씨앗 3 | gov-lib-data data/localdata-*/list.csv(by_sigungu.csv 는 폐업 포함·시도 칸 오류 → list 로 다시 셈), data/chongram-*/list.csv, data/population/by_sigungu_202512.csv | 2·2·3·3·2=12 | 진행 | 1 | 12-21 19시: C003-03(조건부: 인구 2023 로 맞추면 4위)·C003-04 확인 → 주장 4개 모두 확인 |
| P004 | 책 생태계 지도: 독립서점·헌책방과 도서관이 겹치는/빈 시군구, 협력 자리 | 씨앗 4 | gov-lib-data data/indie-bookstores, used-bookstores(비공개로 옮김 → 결론만), data/chongram-lib | 2·2·2·2·2=10 | 후보 | 0 | |
| P005 | 부천에 없는 프로그램 유형: 전국 도서관 프로그램 유형 × 부천 인구 구조 | 씨앗 5 | gov-lib-data data/web_boards/, data/kcisa-*(확인 필요) | 2·3·1·2·2=10 | 후보 | 0 | |
| P006 | 예산 대비 성과: 비슷한 규모 도시끼리 도서관 예산과 성과 | 씨앗 6 | gov-lib-data data/openfiscal(공공누리 3유형 → 결론만), data/lofin(접속 안 됨), libsta(비공개로 옮김) | 2·3·1·2·2=10 | 후보 | 0 | |
| P007 | 공모 자동 매칭: 공모 공고 × 우리 자료 → 응모안 뼈대와 심사기준 자체 채점 | 씨앗 7 | gov-ax-lab evidence/grants/(비공개 → 결론만), gov-lib-data data/g2b_culture | 2·3·2·1·2=10 | 후보 | 0 | |
| P008 | 독서동아리 발대식·도서관 서포터즈 활용: 근거 있는 구성안과 서포터즈가 맡을 일 | 씨앗 8(사용자) | gov-lib-data data/libsta(동아리·자원봉사 항목, 비공개로 옮김), data/research, data/web_boards, gov-ax-lab evidence/ | 1·3·2·2·2=10 | 진행 | 1 | 12-21 19시: C008-02·03 확인. P023 에서 부천 시립도서관 조례 제21조에 자원봉사자 근거 있음을 찾음(미검증) |
| P009 | 도서관 SNS 자동 활성화: 자주 나오는 소식 유형과 게시 달력·자동화 단계안 | 씨앗 9(사용자) | bucheon-diorama src/sns/(비공개 → 방법만), gov-lib-data data/web_boards/, gov-ax-lab evidence/web-watch/ | 2·3·2·1·2=10 | 후보 | 0 | |
| P010 | 디오라마 확산 점수표: 시군구마다 같은 3D 지도를 만들 공개 자료가 얼마나 갖춰졌나 | 씨앗 10(사용자) | gov-lib-data catalog/coord_public.json, data/chongram-lib, data/nl-libraries, data/web_boards, catalog/coverage.md; bucheon-diorama docs/(비공개 → 방법만) | 3·2·3·3·3=14 | 진행 | 2 | 12-21 20시: 정정판 v2(시도명 정규화·중복 제거, 234곳): 7.0 이상 19곳·부천 40위·빈 항목 A7>A6>A8. 가중치 바꾸면 부천 25~66위 → 순위표보다 항목별 빈 곳으로. C010-06~10 미검증 |
| P011 | 도서관을 하나 지으면 무엇이 바뀌나(개관 전후 비교, 비교 동네와 이중차분) | 씨앗 A | libsta 2022~2025(비공개로 옮김), data/sgis, data/population | 3·3·2·2·3=13 | 후보 | 0 | |
| P012 | 전국 공공도서관 효율 지도: 같은 조건의 잘하는 곳 대비 여지 | 씨앗 B | data/library_facility(2025, 비공개로 옮김), data/population | 3·3·2·2·3=13 | 후보 | 0 | |
| P013 | 정책 권고 실행률: 정책연구 권고가 조례·회의록에 이어졌나 | 씨앗 C | culture-research index.csv·text/(원문 금지, 집계만), gov-lib-data data/ordinance, data/council_minutes | 3·2·2·2·3=12 | 후보 | 0 | |
| P014 | 부천 분관 입지 최적화: 어디에 몇 개를 두면 가장 많은 시민이 가까워지나 | 씨앗 D, P001 | data/sgis/emd_*, 도서관 목록, (P021 연결표 먼저) | 2·3·3·3·3=14 | 진행 | 1 | 12-21 20시: 공개 경계(vuski CC BY 4.0)로 동 중심→공공도서관 직선거리. 1.5km 밖 2동(상3·오정) 48,071명(6.1%), 1km 밖 8동, 2km 밖 0. 이웃 도시 포함하면 오정동만. C014-01~05 미검증 |
| P015 | 신간 1년 앞 인기 맞히기(누적 대출 두 시점, 연령 보정 신호) — 월 단위는 자료 없음 | 씨앗 E | lib-collection Release 2025-11·2026-11(REST 로만 받음, 정보나루 — 결론만) | 3·3·2·3·2=13 | 진행 | 1 | 12-21 20시: lib-collection 열림. Release 2시점뿐 → 월 단위 불가. 세종 신간 상위 50 적중 0.60(바닥선 0.40). C015-01~03 미검증 |
| P016 | 한국 문화 인프라 패널: 시군구×연도 문화시설·예산·이용 묶음 공개 | 씨앗 F | data/unified/by_sigungu.csv, data/chongram-*, data/population | 2·3·3·3·2=13 | 후보 | 0 | |
| P017 | 정책 질문 → 근거 자동 생성기, '답할 수 없음'도 가려내는가(시험 질문 100개) | 씨앗 G, GPT 안건(12-21) | catalog/coverage.md, catalog/all_index.json, catalog/license_check.csv, data/*/meta.json | 3·3·2·3·3=14 | 진행 | 1 | 12-21 20시: C017-05·06 확인 → 주장 8개 모두 확인. 다음: 시험 2단계(에이전트 답·채점) |
| P018 | 장애인 편의시설: 시군구별 도서관 편의시설 갖춤 정도와 빈 곳 | 새 자료(발굴, 팀장 첫 바퀴) | data/access_facility/library.csv, by_sigungu.csv | 2·2·3·3·2=12 | 후보 | 0 | |
| P019 | 학교도서관이 공공도서관 빈자리를 메우는가: 시군구별 학교도서관 장서·이용 × 공공도서관 수 | 옆 문제 엮기(P001×schoollib) | data/schoollib/, data/chongram-lib, data/population | 3·2·3·3·2=13 | 후보 | 0 | |
| P020 | 작은도서관 사라짐 신호: 2022→2024 통계에서 빠진 작은도서관과 지역 특징 | 새 자료 | data/libsta_small(비공개로 옮김 → 결론만), data/reading-rooms | 3·3·2·2·2=12 | 후보 | 0 | |
| P021 | 부천 행정동 코드 연결표: SGIS 읍면동 × 행안부 × 지도 경계, 누락·중복 세기 | GPT 안건(12-21, 씨앗 D 점검), P014 | data/sgis/emd_*, data/population, data/codes | 2·2·3·3·3=13 | 진행 | 2 | 12-21 20시: C021-02 확인(공개 경계 vuski adm_cd 8자리 = SGIS 37/37). 행안부 코드 대응은 아직 → 끝나면 P014 에 흡수 |
| P022 | 개관 전후 비교 가능 지역 가려내기: 개관 연도별 전·후 기록이 모두 있는 지역 표 | GPT 안건(12-21, 씨앗 A 점검), P011 | libsta 2022~2025(비공개로 옮김 → 결론만), chongram-lib(개관연도) | 2·2·2·3·3=12 | 후보 | 0 | |
| P023 | 부천 시립도서관 조례에 없는 조항 찾기: 전국 도서관 조례 조항 유형별 비교(자원봉사·운영시간·장서 폐기 등) | 새 자료(ordinance), P008·P013 (발굴가 12-21) | gov-lib-data data/ordinance/index.csv·text/, data/collection_policy/ | 2·3·3·3·2=13 | 진행 | 2 | 12-21 20시: 검증 C023-01 확인(206), 02~05 정의 차이로 불일치. 엄격판(조 제목·정확 낱말)을 기본: 자원봉사 93/206(45%), "독서동아리" 낱말 32/206(16%) — "71%"는 행사 나열 속 "독서회" 때문에 부풀음. 어린이 공간·상호대차는 부천에 어느 정의로도 없음 |
| P024 | 신간 발행 구성 변화(주제·독자대상, 2020~2025)와 장서 구성의 어긋남 | 새 자료(isbn), P002·P015 (발굴가 12-21) | gov-lib-data data/isbn/by_month.csv, (비교: d4l_kdc 비공개 → 결론만) | 2·3·3·3·2=13 | 후보 | 0 | |
| P025 | 공모(길 위의 인문학 등) 프로그램 달 잡기: 경기 공연·문화유산 행사 계절성 | P007, 공모 일정 (발굴가 12-21) | gov-lib-data data/kopis/area_monthly.csv, data/heritage-events/, data/tour-festivals/; 공모 일정은 gov-ax-lab evidence/grants(비공개 → 결론만) | 2·3·2·3·2=12 | 후보 | 0 | |
| P026 | 도서관 건물의 나이: 준공 30년 넘은 공공도서관은 어디에 몰렸나(부천 포함) | P010(A8), 새 자료(building) (발굴가 12-21 19시) | data/building/library_building.csv, data/population | 2·3·2·3·3=13 | 후보 | 0 | |
| P027 | 큰 도서관 건립사업은 어떻게 짓나: 타당성조사 속 도서관 사업과 복합화 | 새 자료(limac), P011·P022 (발굴가 12-21 19시) | data/limac/projects.csv·reports.csv(보고서 원문은 읽기만) | 3·2·3·3·2=13 | 후보 | 0 | |
| P028 | 도서관법 개정안이 요구하는 것과 지방 조례의 간격(있고 없음만, 정치 평가 없음) | P023×새 자료(assembly) (발굴가 12-21 19시) | data/assembly/culture_bills.csv·summaries.csv, data/ordinance | 2·3·3·3·3=14 | 후보 | 0 | |
| P029 | 어린이 장서 비중 대 어린이 인구 비중: 어긋나는 시군구와 부천의 자리 | P012·P002, P015 저장소 재개 (발굴가 12-21 20시) | lib-collection data/stats.csv·libraries.csv(비공개 → 결론만), data/population | 2·3·3·3·2=13 | 후보 | 0 | |
| P030 | 영국 NAO·DCMS 평가 문서의 도서관 사업 평가 방법 → 우리 성과지표 후보 | 바깥 사례, P007·P011 (발굴가 12-21 20시) | gov-lib-data data/intl/eval/*.csv (OGL v3) | 3·2·2·2·2=11 | 후보 | 0 | |
| P031 | 조례에 조항이 있으면 실적도 높은가: 자원봉사·상호대차 조항 유무 × 도서관 실적(엄격판 판정 기준) | P023 결과에서 다음 질문, P008 (발굴가 12-21 20시) | lab/board/P023/ 판정표, libsta(비공개 → 결론만, 칸 있는지 먼저 확인), data/population | 3·3·2·3·2=13 | 후보 | 0 | |
