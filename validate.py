"""Cloud Pack(opencrab-cloud-pack-v1) 자체 검증 — 수정 후 ingest 전에 돌릴 것.

  python validate.py

스펙 위반을 시끄럽게 잡는다(조용한 실패 방지). 표준 라이브러리만 사용 — 의존성 없음.
HARD(exit 1): manifest format, 필수 파일, JSONL 파싱, node.id, edge from/to, 빈 텍스트, 5MB, 500엔트리.
WARN(통과하되 경고): 끊긴 엣지(skip 가능), 청크의 document_id 미존재.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REQUIRED = ["manifest.json", "graph/nodes.jsonl", "graph/edges.jsonl",
            "cloud/documents.jsonl", "cloud/chunks.jsonl"]
errors, warns = [], []


def err(m): errors.append(m)
def warn(m): warns.append(m)


def load_jsonl(rel):
    rows = []
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                err(f"{rel}:{i} JSON 파싱 실패 — {e}")
    return rows


def main():
    # 1) 필수 파일 + manifest format
    for rel in REQUIRED:
        if not os.path.exists(os.path.join(ROOT, rel)):
            err(f"필수 파일 없음: {rel}")
    if errors:
        return report()
    manifest = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
    if manifest.get("format") != "opencrab-cloud-pack-v1":
        err(f"manifest.format != opencrab-cloud-pack-v1 (현재: {manifest.get('format')!r})")

    # 2) 파일 크기 / 엔트리 수 (숨김경로는 ingest가 제외 — 동일 적용)
    HIDDEN = ("__MACOSX/", ".git/", ".DS_Store", ".ipynb_checkpoints/")
    entries = 0
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in (".git", "__MACOSX", ".ipynb_checkpoints")]
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), ROOT).replace("\\", "/")
            if any(h.rstrip("/") in rel.split("/") or rel.endswith(h) for h in HIDDEN):
                continue
            entries += 1
            if os.path.getsize(os.path.join(dp, fn)) >= 5 * 1024 * 1024:
                err(f"{rel} ≥ 5MB")
    if entries > 500:
        err(f"엔트리 {entries} > 500")

    # 3) 노드 — id 필수·고유
    nodes = load_jsonl("graph/nodes.jsonl")
    ids = set()
    for n in nodes:
        nid = n.get("id")
        if not nid:
            err(f"node.id 누락: {json.dumps(n, ensure_ascii=False)[:80]}")
        elif nid in ids:
            err(f"node.id 중복: {nid}")
        else:
            ids.add(nid)

    # 4) 엣지 — from/to(또는 source/target) + relation, 끊긴 엣지 경고
    edges = load_jsonl("graph/edges.jsonl")
    for e in edges:
        f = e.get("from") or e.get("source")
        t = e.get("to") or e.get("target")
        if not f or not t:
            err(f"edge from/to 누락: {json.dumps(e, ensure_ascii=False)[:80]}")
            continue
        if not e.get("relation"):
            warn(f"edge relation 없음: {f}->{t}")
        if f not in ids or t not in ids:
            warn(f"끊긴 엣지(노드 미존재, ingest 시 skip 가능): {f} -[{e.get('relation')}]-> {t}")

    # 5) 문서 — 빈 텍스트 금지, ≥1
    docs = load_jsonl("cloud/documents.jsonl")
    doc_ids = set()
    for d in docs:
        if not (d.get("text") or "").strip():
            err(f"문서 빈 텍스트: {d.get('id')}")
        if d.get("id"):
            doc_ids.add(d["id"])
    if not docs:
        err("readable document 0 — 최소 1개 필요")

    # 6) 청크 — document_id 연결
    chunks = load_jsonl("cloud/chunks.jsonl")
    for c in chunks:
        if not (c.get("text") or "").strip():
            err(f"청크 빈 텍스트: {c.get('id')}")
        did = c.get("document_id")
        if did and did not in doc_ids:
            warn(f"청크의 document_id 미존재: {c.get('id')} → {did}")

    print(f"노드 {len(nodes)} / 엣지 {len(edges)} / 문서 {len(docs)} / 청크 {len(chunks)} / 엔트리 {entries}")
    return report()


def report():
    for w in warns:
        print(f"  ⚠ {w}")
    if errors:
        for e in errors:
            print(f"  ✗ {e}")
        print(f"=== 검증 실패 — {len(errors)}건 (경고 {len(warns)}) ===")
        return 1
    print(f"=== ✓ 검증 통과 (경고 {len(warns)}) — opencrab-cloud-pack-v1 적합 ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
