# 데이터 모델 (SCHEMA)

이 팩을 **사용·수정**하려는 사람을 위한 구조 설명. 모든 파일은 JSONL(한 줄 = valid JSON 1개) 또는 JSON.

## 그래프 (`graph/`)

타입드 그래프. 노드는 `id`가 반드시 있어야 하고, 엣지는 `from`/`to`로 노드를 잇는다.

### 노드 — `graph/nodes.jsonl`

```json
{"id": "<고유키>", "type": "<노드타입>", "space": "concept", "properties": { ... }}
```

| 필드 | 의미 |
|---|---|
| `id` | **필수·고유.** 결정적 키(예: `dust_emission_report__caca`, `law_00e4ab7cec`). |
| `type` | `LegalRequirement` · `Law` · `FacilityClass` 중 하나. |
| `space` | 그래프 공간. 이 팩은 모두 `concept`(타입층). |
| `properties` | 타입별 메타. |

노드 타입 3종:

- **`LegalRequirement`** (159) — 법정요건. `properties`에 `dimension`(작업조건·문서제출·선행요건·인적배치·설계적절성·도급책임·유지관리), `regime`(근거 조항), `applies_to_facility_class`(전체/건축물/토목시설), `topic` 등.
- **`Law`** (39) — 소관 법. `id`는 **안정 식별자 `law:<약칭>`** (예: `law:시설물안전법`, `law:건진법`, `law:KS_F_4009`). 법명→약칭 매핑이 단일 출처라 같은 법은 항상 같은 id로 수렴한다(어느 pack에서 참조하든 흩어지지 않음). 같은 복합 regime은 atomic 법마다 1노드.
- **`FacilityClass`** (2) — 적용 시설 게이트. id `facility_class:건축물`·`facility_class:토목시설`.

### 엣지 — `graph/edges.jsonl`

```json
{"from": "<노드id>", "to": "<노드id>", "relation": "<관계>", "from_type": "...", "to_type": "..."}
```

| 관계 | from → to | 의미 |
|---|---|---|
| `governed_by` | LegalRequirement → Law | 요건이 받는 근거 법. |
| `gated_by` | LegalRequirement → FacilityClass | 요건이 적용되는 시설 클래스. `전체`면 양쪽 모두. |

`from`/`to`가 존재하지 않는 노드를 가리키면 ingester가 그 엣지를 skip할 수 있다(끊긴 엣지 허용).

## RAG 레이어 (`cloud/`)

검색·접지용. 그래프 판정과 별개로, 요건의 *읽을 수 있는 진술*을 검색 대상으로 둔다.

### 문서 — `cloud/documents.jsonl`
```json
{"id": "<요건id>", "title": "...", "text": "제목\n규정: ...\n기준: ...\n검증출처: ...\n감사의의: ...",
 "source_type": "...", "regime": "...", "dimension": "..."}
```
- `text`는 빈 문자열 불가.
- `source_type` = 규범 강도: `법령` > `고시·지침` > `설계기준(KDS)` / `표준시방(KCS)` · `KS` > `권고(가이드)`.

### 청크 — `cloud/chunks.jsonl`
```json
{"id": "<문서id>#<n>", "document_id": "<문서id>", "text": "..."}
```
`document_id`는 `documents.jsonl`의 `id`를 가리킨다.

## manifest.json
```json
{"format": "opencrab-cloud-pack-v1", "id": "...", "title": "...", "version": "...", "counts": {...}}
```
`format`이 있으면 OpenCRAB이 Cloud Pack으로 인식한다.

---

## 수정·확장 방법

요건 1개를 추가하려면 **세 군데를 함께** 손본다(원자적):

1. **`graph/nodes.jsonl`** — `LegalRequirement` 노드 1줄 추가. `id`는 고유·결정적(`<주제>__<법약칭>`). 근거 법이 새것이면 `Law` 노드도.
2. **`graph/edges.jsonl`** — 그 요건의 `governed_by`(→Law) 1개 + `gated_by`(→FacilityClass) 1개 이상.
3. **`cloud/documents.jsonl`** + **`cloud/chunks.jsonl`** — 같은 `id`로 읽을 수 있는 진술 1개.

지켜야 할 규율:

- **근거 추적 필수** — 모든 요건은 `regime`(§) + `governed_by`로 법에 추적돼야 한다. 출처 없는 요건 금지.
- **검증된 수치만** — 임계값·빈도는 표준/법령 원문에서 확인된 것만. 미확인이면 넣지 말 것(추측 금지).
- **`id` 유일·결정적** — 같은 입력은 같은 id. 중복 금지.
- **`source_type` 명시** — 규범 강도(위 표) 라벨.
- **결정적인 것만** — 측정값↔기준 합부처럼 계산으로 결정되는 요건. 해석·충돌 해소가 필요한 것은 이 팩이 아니라 사람 판단/별도 레이어.

수정 후 반드시 검증:
```
python validate.py
```
(스펙 위반 — id 누락·잘못된 JSONL·끊긴 청크 등 —을 시끄럽게 잡는다. ingest 전 필수.)
