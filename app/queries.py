import asyncpg

from app.db import get_pool
from app.models import Place, Review


async def get_places(
    neighborhood: str | None = None,
    label: str | None = None,
) -> list[Place]:
    conditions: list[str] = []
    params: list[str] = []
    param_index = 1

    if neighborhood:
        conditions.append(f"p.neighborhood = ${param_index}")
        params.append(neighborhood)
        param_index += 1

    if label:
        conditions.append(
            f"(pl.code_base_label ? ${param_index}"
            f" OR pl.llm_base_label ? ${param_index})"
        )
        params.append(label)
        param_index += 1

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    query = f"""
        SELECT
            p.place_id,
            p.name,
            p.rating,
            p.reviews_count,
            p.address,
            p.phone,
            p.website,
            p.operating_hours,
            p.price_range,
            p.types,
            p.latitude,
            p.longitude,
            p.description,
            p.service_options,
            p.thumbnail_url,
            p.neighborhood,
            COALESCE(
                (
                    SELECT array_agg(DISTINCT label)
                    FROM (
                        SELECT jsonb_array_elements_text(
                            COALESCE(pl.code_base_label, '[]'::jsonb)
                        ) AS label
                        UNION
                        SELECT jsonb_array_elements_text(
                            COALESCE(pl.llm_base_label, '[]'::jsonb)
                        ) AS label
                    ) sub
                    WHERE label IS NOT NULL
                ),
                '{{}}'
            ) AS labels
        FROM places p
        LEFT JOIN place_labels pl ON pl.place_id = p.place_id
        {where_clause}
        ORDER BY p.rating DESC NULLS LAST, p.reviews_count DESC NULLS LAST
    """

    pool = get_pool()
    rows = await pool.fetch(query, *params)
    return [_map_row_to_place(row) for row in rows]


async def get_place_by_id(place_id: str) -> Place | None:
    query = """
        SELECT
            p.place_id,
            p.name,
            p.rating,
            p.reviews_count,
            p.address,
            p.phone,
            p.website,
            p.operating_hours,
            p.price_range,
            p.types,
            p.latitude,
            p.longitude,
            p.description,
            p.service_options,
            p.thumbnail_url,
            p.neighborhood,
            COALESCE(
                (
                    SELECT array_agg(DISTINCT label)
                    FROM (
                        SELECT jsonb_array_elements_text(
                            COALESCE(pl.code_base_label, '[]'::jsonb)
                        ) AS label
                        UNION
                        SELECT jsonb_array_elements_text(
                            COALESCE(pl.llm_base_label, '[]'::jsonb)
                        ) AS label
                    ) sub
                    WHERE label IS NOT NULL
                ),
                '{}'
            ) AS labels
        FROM places p
        LEFT JOIN place_labels pl ON pl.place_id = p.place_id
        WHERE p.place_id = $1
    """

    pool = get_pool()
    row = await pool.fetchrow(query, place_id)
    if row is None:
        return None
    return _map_row_to_place(row)


async def get_reviews_by_place_id(place_id: str) -> list[Review]:
    query = """
        SELECT
            review_id,
            rating,
            date_text,
            snippet,
            user_name,
            user_is_local_guide,
            likes,
            response_snippet
        FROM reviews
        WHERE place_id = $1
        ORDER BY likes DESC NULLS LAST, rating DESC NULLS LAST
    """

    pool = get_pool()
    rows = await pool.fetch(query, place_id)
    return [
        Review(
            review_id=row["review_id"],
            rating=float(row["rating"]) if row["rating"] is not None else None,
            date_text=row["date_text"],
            snippet=row["snippet"],
            user_name=row["user_name"],
            is_local_guide=row["user_is_local_guide"] or False,
            likes=row["likes"] or 0,
            response_snippet=row["response_snippet"],
        )
        for row in rows
    ]


def _map_row_to_place(row: asyncpg.Record) -> Place:
    return Place(
        place_id=row["place_id"],
        name=row["name"],
        rating=float(row["rating"]) if row["rating"] is not None else None,
        reviews_count=(
            int(row["reviews_count"]) if row["reviews_count"] is not None else None
        ),
        address=row["address"],
        phone=row["phone"],
        website=row["website"],
        operating_hours=row["operating_hours"],
        price_range=row["price_range"],
        types=row["types"] or [],
        latitude=float(row["latitude"]) if row["latitude"] is not None else None,
        longitude=float(row["longitude"]) if row["longitude"] is not None else None,
        description=row["description"],
        service_options=row["service_options"],
        thumbnail_url=row["thumbnail_url"],
        neighborhood=row["neighborhood"],
        labels=row["labels"] or [],
    )
