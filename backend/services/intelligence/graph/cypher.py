"""
Centralized Cypher queries used by the Knowledge Graph module.
"""


class CypherQueries:

    # ----------------------------------------
    # Nodes
    # ----------------------------------------

    MERGE_NODE = """
    MERGE (n:Entity {id: $id})
    SET
        n.label = $label,
        n.type = $type,
        n.chunk_id = $chunk_id,
        n.confidence = $confidence
    """

    # ----------------------------------------
    # Relationships
    # ----------------------------------------

    MERGE_RELATIONSHIP = """
    MATCH (source:Entity {id: $source})
    MATCH (target:Entity {id: $target})

    MERGE (source)-[r:RELATION {
        relation: $relation
    }]->(target)

    SET
        r.confidence = $confidence,
        r.evidence = $evidence,
        r.chunk_id = $chunk_id
    """

    # ----------------------------------------
    # Graph
    # ----------------------------------------

    CLEAR_GRAPH = """
    MATCH (n)
    DETACH DELETE n
    """

    GET_GRAPH = """
    MATCH (a)-[r]->(b)

    RETURN
        a,
        r,
        b
    """

    GET_NODES = """
    MATCH (n:Entity)
    RETURN n
    """

    GET_RELATIONSHIPS = """
    MATCH ()-[r]->()
    RETURN r
    """

    # ----------------------------------------
    # Useful Queries
    # ----------------------------------------

    GET_NEIGHBORS = """
    MATCH (n:Entity {id: $id})-[r]-(m)

    RETURN
        n,
        r,
        m
    """

    GET_ENTITY = """
    MATCH (n:Entity {id: $id})

    RETURN n
    """

    DELETE_ENTITY = """
    MATCH (n:Entity {id:$id})

    DETACH DELETE n
    """