from neo4j import GraphDatabase
import json
from app.config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from app.id_utils import parse_id, normalize_law_id_point

# Kết nối Neo4j
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def create_graph(tx, law):
    """
    Xây dựng Graph Database
    """

    law_id = law["id"]
    structure = parse_id(law_id)

    node_type = "Article"
    if structure["point"] > 0:
        node_type = "Point"
    elif structure["clause"] > 0:
        node_type = "Clause"

    props = {
        "id": law_id,
        "text": law.get("text", ""),
        "summary": law.get("summary", ""),
        "legal_type": law.get("legal_type", ""),
        "topic": law.get("topic", ""),
        "chapter": structure["chapter"],
        "section": structure["section"],
        "article": structure["article"],
        "clause": structure["clause"],
        "point": structure["point"],
        "duration": law.get("duration", "")
    }

    tx.run(f"""
        MERGE (n:{node_type} {{id: $id}})
        SET n.text = $text, n.summary = $summary,
            n.legal_type = $legal_type, n.topic = $topic,
            n.chapter = $chapter, n.section = $section,
            n.article = $article, n.clause = $clause,
            n.point = $point, n.duration = $duration
    """, **props)

    law_root_id = f"{structure['law']}_{structure['year']}"
    law_root_name = "Bộ luật Lao động"
    tx.run("""
        MERGE (l:Law {id: $id})
        ON CREATE SET l.name = $name, l.year = $year
    """, id=law_root_id, name=law_root_name, year=structure['year'])

    chapter_id = f"{structure['law']}_{structure['year']}_{structure['chapter']}_0_0_0_0"
    tx.run("""
        MERGE (ch:Chapter {id: $chapter_id})
        ON CREATE SET ch.topic = "[Tự tạo] Chương", ch.summary = "Tạo tự động để duy trì phân cấp"
    """, chapter_id=chapter_id)

    tx.run("""
        MATCH (l:Law {id: $law_id}), (ch:Chapter {id: $chapter_id})
        MERGE (l)-[:HAS_CHAPTER]->(ch)
    """, law_id=law_root_id, chapter_id=chapter_id)

    if structure['section'] > 0:
        section_id = f"{structure['law']}_{structure['year']}_{structure['chapter']}_{structure['section']}_0_0_0"
        tx.run("""
            MERGE (s:Section {id: $section_id})
            ON CREATE SET s.topic = "[Tự tạo] Mục", s.summary = "Tạo tự động để duy trì phân cấp"
        """, section_id=section_id)
        tx.run("""
            MATCH (ch:Chapter {id: $chapter_id}), (s:Section {id: $section_id})
            MERGE (ch)-[:HAS_SECTION]->(s)
        """, chapter_id=chapter_id, section_id=section_id)

    if node_type == "Article":
        if structure['section'] > 0:
            section_id = f"{structure['law']}_{structure['year']}_{structure['chapter']}_{structure['section']}_0_0_0"
            tx.run("""
                MATCH (s:Section {id: $section_id}), (a:Article {id: $law_id})
                MERGE (s)-[:HAS_ARTICLE]->(a)
            """, section_id=section_id, law_id=law_id)
        else:
            tx.run("""
                MATCH (ch:Chapter {id: $chapter_id}), (a:Article {id: $law_id})
                MERGE (ch)-[:HAS_ARTICLE]->(a)
            """, chapter_id=chapter_id, law_id=law_id)

    if node_type == "Clause":
        parent_id = f"{structure['law']}_{structure['year']}_{structure['chapter']}_{structure['section']}_{structure['article']}_0_0"
        tx.run("""
            MERGE (p:Article {id: $parent_id})
            ON CREATE SET p.topic = "[Tự tạo] Điều bị thiếu", p.summary = "Tạo tự động để duy trì phân cấp"
        """, parent_id=parent_id)
        tx.run("""
            MATCH (p:Article {id: $parent_id}), (c:Clause {id: $child_id})
            MERGE (p)-[:HAS_CLAUSE]->(c)
        """, parent_id=parent_id, child_id=law_id)

    elif node_type == "Point":
        parent_clause_id = f"{structure['law']}_{structure['year']}_{structure['chapter']}_{structure['section']}_{structure['article']}_{structure['clause']}_0"
        parent_article_id = f"{structure['law']}_{structure['year']}_{structure['chapter']}_{structure['section']}_{structure['article']}_0_0"

        tx.run("""
            MERGE (pc:Clause {id: $parent_clause_id})
            ON CREATE SET pc.topic = "[Tự tạo] Khoản bị thiếu", pc.summary = "Tạo tự động để duy trì phân cấp"
        """, parent_clause_id=parent_clause_id)

        tx.run("""
            MERGE (pa:Article {id: $parent_article_id})
            ON CREATE SET pa.topic = "[Tự tạo] Điều bị thiếu", pa.summary = "Tạo tự động để duy trì phân cấp"
        """, parent_article_id=parent_article_id)

        tx.run("""
            MATCH (pa:Article {id: $parent_article_id}), (pc:Clause {id: $parent_clause_id})
            MERGE (pa)-[:HAS_CLAUSE]->(pc)
        """, parent_article_id=parent_article_id, parent_clause_id=parent_clause_id)

        tx.run("""
            MATCH (pc:Clause {id: $parent_clause_id}), (pt:Point {id: $child_id})
            MERGE (pc)-[:HAS_POINT]->(pt)
        """, parent_clause_id=parent_clause_id, child_id=law_id)

    # Các quan hệ semantic đầy đủ
    for name in law.get("entities", []):
        tx.run(f"""
            MERGE (e:Entity {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:ĐỀ_CẬP_ĐẾN]->(e)
        """, name=name, law_id=law_id)

    for name in law.get("actions", []):
        tx.run(f"""
            MERGE (a:Action {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:QUY_ĐỊNH_HÀNH_ĐỘNG]->(a)
        """, name=name, law_id=law_id)

    for name in law.get("target_group", []):
        tx.run(f"""
            MERGE (g:TargetGroup {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:ÁP_DỤNG_CHO]->(g)
        """, name=name, law_id=law_id)

    for name in law.get("tags", []):
        tx.run(f"""
            MERGE (t:Tag {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:LIÊN_QUAN_TAG]->(t)
        """, name=name, law_id=law_id)

    for name in law.get("rights", []):
        tx.run(f"""
            MERGE (r:Right {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:TRAO_QUYEN]->(r)
        """, name=name, law_id=law_id)

    for name in law.get("obligations", []):
        # Kiểm tra nếu condition là một ID của điều luật (bắt đầu với "BLLD")
        if isinstance(name, str) and name.startswith("BLLD"):
        # Chuẩn hóa ID trước khi lưu vào graph
            name = normalize_law_id_point(name)
        tx.run(f"""
            MERGE (o:Obligation {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:CÓ_NGHĨA_VỤ]->(o)
        """, name=name, law_id=law_id)

    for name in law.get("conditions", []):
        # Kiểm tra nếu condition là một ID của điều luật (bắt đầu với "BLLD")
        if isinstance(name, str) and name.startswith("BLLD"):
        # Chuẩn hóa ID trước khi lưu vào graph
            name = normalize_law_id_point(name)
        tx.run(f"""
            MERGE (c:Condition {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:KHI]->(c)
        """, name=name, law_id=law_id)

    for name in law.get("exceptions", []):
        # Kiểm tra nếu exception là một ID của điều luật (bắt đầu với "BLLD")
        if isinstance(name, str) and name.startswith("BLLD"):
        # Chuẩn hóa ID trước khi lưu vào graph
            name = normalize_law_id_point(name)
        tx.run(f"""
            MERGE (ex:Exception {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:TRỪ_TRƯỜNG_HỢP]->(ex)
        """, name=name, law_id=law_id)

    for name in law.get("sanctions", []):
        tx.run(f"""
            MERGE (s:Sanction {{name: $name}})
            MERGE (l:{node_type} {{id: $law_id}})
            MERGE (l)-[:CHẾ_TÀI]->(s)
        """, name=name, law_id=law_id)

    for ref_id in law.get("law_reference", []):
        # Chuẩn hóa ID trước khi lưu vào graph
        ref_id = normalize_law_id_point(ref_id)
        tx.run(f"""
            MATCH (from:{node_type} {{id: $law_id}}), (to {{id: $ref_id}})
            MERGE (from)-[:THAM_CHIẾU]->(to)
        """, law_id=law_id, ref_id=ref_id)

def load_data_to_neo4j(file_path: str):
    """
    Đọc file và truyền dữ liệu vào tạo Graph
    """
    with driver.session() as session:
        # Xóa tất cả các node và mối quan hệ hiện có trong graph trước khi nạp dữ liệu mới
        session.run("MATCH (n) DETACH DELETE n")

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            for entry in data:
                session.write_transaction(create_graph, entry)
    print("Dữ liệu đã được nạp vào Neo4j thành công.")
