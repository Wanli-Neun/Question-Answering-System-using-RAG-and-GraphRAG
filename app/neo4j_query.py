from neo4j import GraphDatabase
from app.config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from app.id_utils import normalize_law_id_point

# Kết nối Neo4j
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def get_semantic_info(law_id: str):
    """
    Trích xuất các thông tin liên quan từ Graph Database
    """
    law_id = normalize_law_id_point(law_id)

    query = """
    MATCH (l {id: $law_id})
    OPTIONAL MATCH (l)-[:TRAO_QUYEN]->(r:Right)
    OPTIONAL MATCH (l)-[:CÓ_NGHĨA_VỤ]->(o:Obligation)
    OPTIONAL MATCH (l)-[:KHI]->(c:Condition)
    OPTIONAL MATCH (l)-[:TRỪ_TRƯỜNG_HỢP]->(ex:Exception)
    OPTIONAL MATCH (l)-[:CHẾ_TÀI]->(s:Sanction)
    OPTIONAL MATCH (l)-[:QUY_ĐỊNH_HÀNH_ĐỘNG]->(a:Action)
    OPTIONAL MATCH (l)-[:ÁP_DỤNG_CHO]->(g:TargetGroup)
    OPTIONAL MATCH (l)-[:THAM_CHIẾU]->(ref)
    RETURN l.text AS text,
           l.summary AS summary,
           collect(DISTINCT r.name) AS rights,
           collect(DISTINCT o.name) AS obligations,
           collect(DISTINCT c.name) AS conditions,
           collect(DISTINCT ex.name) AS exceptions,
           collect(DISTINCT s.name) AS sanctions,
           collect(DISTINCT a.name) AS actions,
           collect(DISTINCT g.name) AS target_groups,
           collect(DISTINCT ref.id) AS references
    """

    with driver.session() as session:
        result = session.run(query, law_id=law_id)
        record = result.single()
        return dict(record) if record else {}
