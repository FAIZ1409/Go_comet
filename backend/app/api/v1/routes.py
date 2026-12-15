from fastapi import APIRouter, HTTPException, Query, status

from app.services.neo4j_service import Neo4jRouteService

router = APIRouter(prefix="/routes", tags=["Graph Routes (Neo4j)"])


@router.post("/seed", status_code=status.HTTP_201_CREATED)
def seed_shipping_network():
    service = Neo4jRouteService()
    try:
        return service.seed_network()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    finally:
        service.close()


@router.get("/network")
def get_shipping_network():
    service = Neo4jRouteService()
    try:
        return service.get_network()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    finally:
        service.close()


@router.get("/shortest")
def get_shortest_route(
    origin: str = Query(..., min_length=3, max_length=10, examples=["INNSA"]),
    destination: str = Query(..., min_length=3, max_length=10, examples=["DEHAM"]),
):
    service = Neo4jRouteService()
    try:
        result = service.find_shortest_route(origin, destination)
        if not result["ports"]:
            raise HTTPException(status_code=404, detail="No route found between specified ports")
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    finally:
        service.close()
