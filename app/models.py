from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class Place(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    place_id: str
    name: str
    rating: float | None = None
    reviews_count: int | None = None
    address: str | None = None
    phone: str | None = None
    website: str | None = None
    operating_hours: dict[str, str] | None = None
    price_range: str | None = None
    types: list[str] = []
    latitude: float | None = None
    longitude: float | None = None
    description: str | None = None
    service_options: dict[str, bool] | None = None
    thumbnail_url: str | None = None
    neighborhood: str
    labels: list[str] = []


class Review(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    review_id: str
    rating: float | None = None
    date_text: str | None = None
    snippet: str | None = None
    user_name: str | None = None
    is_local_guide: bool = False
    likes: int = 0
    response_snippet: str | None = None


class PlaceDetail(Place):
    reviews: list[Review] = []
