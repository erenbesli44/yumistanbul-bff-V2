import asyncio

from fastapi import APIRouter, HTTPException, Query

from app.models import Place, PlaceDetail
from app.queries import get_place_by_id, get_places, get_reviews_by_place_id

router = APIRouter(prefix="/api/places", tags=["places"])


@router.get("", response_model=list[Place])
async def list_places(
    neighborhood: str | None = Query(None),
    label: str | None = Query(None),
) -> list[Place]:
    return await get_places(neighborhood=neighborhood, label=label)


@router.get("/{place_id}", response_model=PlaceDetail)
async def get_place(place_id: str) -> PlaceDetail:
    place, reviews = await asyncio.gather(
        get_place_by_id(place_id),
        get_reviews_by_place_id(place_id),
    )
    if place is None:
        raise HTTPException(status_code=404, detail="Place not found")

    return PlaceDetail(**place.model_dump(), reviews=reviews)
