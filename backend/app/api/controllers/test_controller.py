from fastapi import APIRouter

router = APIRouter(prefix="/test", tags=["test"])


@router.get("/hotels", summary="Return sample hotel data")
def get_test_hotels() -> dict[str, list[dict[str, str | float]]]:
    return {"data": [
        {
            "image_url": "https://images.example.com/hotels/lotus-palace.jpg",
            "hotel_id": "hotel-001",
            "hotel_name": "Lotus Palace",
            "short_description": "A peaceful stay with garden views and local cuisine.",
            "rating": 4.7,
        },
        {
            "image_url": "https://images.example.com/hotels/riverstone-retreat.jpg",
            "hotel_id": "hotel-002",
            "hotel_name": "Riverstone Retreat",
            "short_description": "A riverside retreat with comfortable rooms and warm service.",
            "rating": 4.5,
        },
        {
            "image_url": "https://images.example.com/hotels/city-view-inn.jpg",
            "hotel_id": "hotel-003",
            "hotel_name": "City View Inn",
            "short_description": "A convenient city hotel close to shopping and dining.",
            "rating": 4.2,
        },
    ]}
