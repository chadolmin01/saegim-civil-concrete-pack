# 토목·콘크리트 시공 책임추적 온톨로지

콘크리트·토목 시공의 **법정 기준(KCS·KS·KDS·법령)을 typed graph로 구조화**한 OpenCRAB 온톨로지 팩.
"비슷한 조문 검색"이 아니라, 측정값과 기준값을 대조해 **결정적으로 합/부를 판정**하고 그 근거(§)를
추적할 수 있도록 설계되었다.

## 무엇을 담나

- **법정요건 159** — 측정값↔기준 합부판정의 결정적 룰. 각 요건은 소관 법령·표준에 추적된다.
- **법 39 / 시설클래스 2** — 요건이 받는 근거 법(`governed_by`)과 적용 시설 게이트(`gated_by`).
- 차원: 작업조건(113)·문서제출(22)·선행요건(8)·인적배치(11)·설계적절성·도급책임·유지관리.

각 요건에 다음이 라벨된다:
- `regime` — 근거 조항(예: `KS F 4009`, `KCS 14 20`, `시설물안전법`)
- `source_type` — 규범 강도(법령 > 고시·지침 > KDS/KCS·KS > 권고)
- 검증출처 — 원문 대조 기록

## 포맷

`opencrab-cloud-pack-v1`

```
manifest.json            format=opencrab-cloud-pack-v1
graph/nodes.jsonl        200 노드 (요건 159 · 법 39 · 시설클래스 2). node.id 필수
graph/edges.jsonl        466 엣지 (governed_by · gated_by). from/to + relation
cloud/documents.jsonl    159 — 요건별 검증 진술 (RAG 검색 대상)
cloud/chunks.jsonl       159 — 문서 청크
```

## 적재

- **ZIP 업로드**: 이 repo를 zip으로 묶어 OpenCRAB Data ZIP ingest에 업로드(`manifest.json`이 있으면 Cloud Pack으로 인식).
- **GitHub ingest**: 이 repo를 OpenCRAB에 직접 연결.

## 사용 형태

이 팩은 typed knowledge graph(요건·법·시설클래스 + `governed_by`/`gated_by`)와 검색 가능한
요건 진술(`cloud/`)로 구성된다.

- OpenCRAB에 적재되면 **그래프 증강 검색(GraphRAG)** 의 기반이 된다 — 그래프 구조로 요건·근거
  법·시설 게이트를 탐색하고, 요건 진술을 검색한다.
- 동시에 측정값↔기준 **결정적 합부판정의 typed 기준층**으로 쓰인다(판정 계산은 별도 엔진 레이어).
- 일반 GraphRAG와 달리, 노드/엣지는 프로즈에서 자동 추출한 것이 아니라 **법정 기준을 조항(§)에
  추적해 검증**한 것이다. 따라서 검색 결과를 출처까지 변호할 수 있다.

## 수정·확장

- **[SCHEMA.md](SCHEMA.md)** — 노드/엣지/문서 필드 의미 + 요건 추가 방법 + 지켜야 할 규율(근거 추적·검증된 수치·id 유일).
- 수정 후 반드시 `python validate.py` — 스펙 위반(id 누락·잘못된 JSONL·끊긴 청크 등)을 ingest 전에 잡는다.

## 사건 그래프 예시 (incident demo)

[`incidents/jeongja_collapse/`](incidents/jeongja_collapse/) — 분당 정자교 보행로 붕괴(2023, 공개 사고조사위·판결 기록)를
이 온톨로지로 추적한 **인스턴스 그래프**. 점검 C등급 권고 → 보수 미이행 + 점검책임기술자 *시점 공백* →
관리주체 직접귀속(`responsible_for`). 기준층 룰 노드(`repair_after_inspection`·`facility_inspection_engineer`)를 참조한다.
별도 Cloud Pack(자체 `manifest.json`)이라 그 폴더만 zip으로 묶어 업로드하면 책임추적 체인을 그래프로 볼 수 있다.

## 설계 원칙

- **결정적 판정만 온톨로지로** — 임계값·게이트·시점 유효성처럼 계산으로 결정되는 것. 해석 여지가 있는
  충돌의 *해소*는 인간 판단에 남기고, 엔진은 불일치를 감사가능한 사건으로 *기록*한다.
- **근거 추적 강제** — 모든 요건이 §에 추적되며, 검증되지 않은 수치는 넣지 않는다.
- 측정·기록을 넘어, **"측정값이 기준을 만족했나"의 판정 근거를 그래프에 명시**하는 것이 단순 점검부와의 차이.

## 범위

콘크리트 시공(배합·재료·양생·혼화제·특수콘크리트·숏크리트 등) 중심의 시공·검측 단계 법정 기준.
설계 구조계산(크리프·수축 등 외부 해석 영역)은 입력 인터페이스까지만 다룬다.

## 라이선스

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — 출처를 표시하면 상업적 사용·변형을
포함해 자유롭게 사용할 수 있다. 전문은 [LICENSE](LICENSE) 참조.

---

*Maintained by the saegim project.*
