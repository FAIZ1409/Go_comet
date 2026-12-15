from typing import Any
from neo4j import GraphDatabase

from app.core.config import settings


class Neo4jRouteService:
    """Graph data modeling service for ports, hubs, and shipping lanes."""

    def __init__(self) -> None:
        self._driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
        )

    def close(self) -> None:
        self._driver.close()

    def seed_network(self) -> dict[str, int]:
        """Seed sample global shipping ports and sea/air lanes."""
        query = """
        MERGE (innsa:Port {code: 'INNSA', name: 'Nhava Sheva (Mumbai)', country: 'India'})
        MERGE (aejea:Port {code: 'AEJEA', name: 'Jebel Ali', country: 'UAE'})
        MERGE (sgsin:Port {code: 'SGSIN', name: 'Singapore', country: 'Singapore'})
        MERGE (nlrtm:Port {code: 'NLRTM', name: 'Rotterdam', country: 'Netherlands'})
        MERGE (deham:Port {code: 'DEHAM', name: 'Hamburg', country: 'Germany'})
        MERGE (uslax:Port {code: 'USLAX', name: 'Los Angeles', country: 'USA'})

        MERGE (innsa)-[:LANE {transit_days: 4, distance_nm: 1100}]->(aejea)
        MERGE (aejea)-[:LANE {transit_days: 12, distance_nm: 4200}]->(nlrtm)
        MERGE (innsa)-[:LANE {transit_days: 6, distance_nm: 2400}]->(sgsin)
        MERGE (sgsin)-[:LANE {transit_days: 18, distance_nm: 8200}]->(nlrtm)
        MERGE (nlrtm)-[:LANE {transit_days: 2, distance_nm: 300}]->(deham)
        MERGE (sgsin)-[:LANE {transit_days: 14, distance_nm: 7600}]->(uslax)
        RETURN count(*) AS lanes_created
        """
        with self._driver.session() as session:
            result = session.run(query)
            record = result.single()
            return {"lanes_seeded": record["lanes_created"] if record else 0}

    def get_network(self) -> dict[str, list[dict[str, Any]]]:
        """Return all ports and shipping lanes."""
        nodes_q = "MATCH (p:Port) RETURN p.code AS code, p.name AS name, p.country AS country"
        edges_q = (
            "MATCH (a:Port)-[r:LANE]->(b:Port) "
            "RETURN a.code AS source, b.code AS target, r.transit_days AS transit_days, r.distance_nm AS distance_nm"
        )
        with self._driver.session() as session:
            nodes = [dict(r) for r in session.run(nodes_q)]
            edges = [dict(r) for r in session.run(edges_q)]
        return {"nodes": nodes, "edges": edges}

    def find_shortest_route(self, origin: str, destination: str) -> dict[str, Any]:
        """Find shortest path between two ports by hop count and total transit days."""
        with self._driver.session() as session:
            count_rec = session.run("MATCH (p:Port) RETURN count(p) AS cnt").single()
            if not count_rec or count_rec["cnt"] == 0:
                self.seed_network()

        query = """
        MATCH path = shortestPath((a:Port {code: $origin})-[:LANE*..6]-(b:Port {code: $destination}))
        RETURN [n IN nodes(path) | n.code] AS ports,
               reduce(days = 0, r IN relationships(path) | days + r.transit_days) AS total_transit_days
        """
        with self._driver.session() as session:
            record = session.run(query, origin=origin.upper(), destination=destination.upper()).single()
            if not record:
                return {"ports": [], "total_transit_days": None}
            return {
                "ports": record["ports"],
                "total_transit_days": record["total_transit_days"],
            }
