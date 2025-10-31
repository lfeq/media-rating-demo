import uuid
from typing import List

from fastapi import APIRouter, Depends, Response, Query, HTTPException
from sqlalchemy import select, func, asc, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps.auth import get_current_user
from app.db.database import get_db
from app.db.media_content import MediaContent
from app.db.rating import Rating
from app.db.users import User
from app.schemas.rating import CreateRating, BaseRating, UpdateRating, RatingResponse

router = APIRouter(
    prefix="/rating",
    tags=["Ratings"]
)


async def _recalculate_average_rating(db: AsyncSession, media_content_id: uuid.UUID) -> None:
    avg_stmt = select(func.avg(Rating.score)).where(
        Rating.media_content_id == media_content_id
    )
    avg_result = await db.execute(avg_stmt)
    avg_score = avg_result.scalar()

    media = await db.get(MediaContent, media_content_id)
    if media:
        media.average_rating = float(avg_score) if avg_score is not None else None
        db.add(media)


@router.post(
    "/create",
    response_model=BaseRating,
    summary="Create a rating",
    response_description="Details of the rating that was created",
)
async def create_rating(
        rating: CreateRating,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user),
):
    """Create a new rating for a piece of media content."""
    # Ensure media content exists before creating a rating
    media_stmt = select(MediaContent.id).where(MediaContent.id == rating.media_content_id)
    media_result = await db.execute(media_stmt)
    media_exists = media_result.scalar_one_or_none()
    if not media_exists:
        raise HTTPException(status_code=404, detail="Media content not found")

    # Create rating
    new_rating = Rating(
        user_id=current_user.id,
        media_content_id=rating.media_content_id,
        score=rating.score,
        title=rating.title,
        description=rating.description
    )
    db.add(new_rating)
    await db.flush()

    await _recalculate_average_rating(db, rating.media_content_id)

    await db.commit()
    await db.refresh(new_rating)
    return new_rating


@router.get(
    "",
    response_model=List[BaseRating],
    summary="List my ratings",
    response_description="Paginated list of ratings created by the current user",
)
async def list_ratings(
        response: Response,
        db: AsyncSession = Depends(get_db),
        page: int = Query(1, ge=1, description="Page number (1-based)"),
        page_size: int = Query(10, ge=1, le=100, description="Items per page"),
        sort_by: str = Query("created_at", description="Sort field: created_at | title"),
        sort_order: str = Query("desc", description="Sort order: asc | desc"),
        current_user: User = Depends(get_current_user)
):
    """Retrieve the authenticated user's ratings with pagination and sorting."""
    stmt = select(Rating).where(Rating.user_id == current_user.id)

    # Total count without pagination
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    # Sorting
    sortable_fields = {
        "created_at": Rating.created_at,
        "title": Rating.title,
    }
    if sort_by not in sortable_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort_by: {sort_by}")

    sort_column = sortable_fields[sort_by]
    order_func = asc if sort_order.lower() == "asc" else desc
    stmt = stmt.order_by(order_func(sort_column))

    # Pagination
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    result = await db.execute(stmt)
    items = result.scalars().all()

    # Set pagination headers
    response.headers["X-Total-Count"] = str(total)
    response.headers["X-Page"] = str(page)
    response.headers["X-Page-Size"] = str(page_size)

    return items


@router.get(
    "/content/{media_content_id}",
    response_model=List[BaseRating],
    summary="List ratings for media content",
    response_description="Paginated ratings for the given media content",
)
async def list_ratings_for_media_content(
        media_content_id: uuid.UUID,
        response: Response,
        db: AsyncSession = Depends(get_db),
        page: int = Query(1, ge=1, description="Page number (1-based)"),
        page_size: int = Query(10, ge=1, le=100, description="Items per page"),
        sort_by: str = Query("created_at", description="Sort field: created_at | title"),
        sort_order: str = Query("desc", description="Sort order: asc | desc"),
):
    """Retrieve ratings for a specific media content item."""
    stmt = select(Rating).where(Rating.media_content_id == media_content_id)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    sortable_fields = {
        "created_at": Rating.created_at,
        "title": Rating.title,
    }
    if sort_by not in sortable_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort_by: {sort_by}")

    sort_column = sortable_fields[sort_by]
    order_func = asc if sort_order.lower() == "asc" else desc
    stmt = stmt.order_by(order_func(sort_column))

    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    result = await db.execute(stmt)
    items = result.scalars().all()

    response.headers["X-Total-Count"] = str(total)
    response.headers["X-Page"] = str(page)
    response.headers["X-Page-Size"] = str(page_size)

    return items


@router.get(
    "/ratings/{rating_id}",
    response_model=RatingResponse,
    summary="Get rating details",
    response_description="Rating details including author and media content",
)
async def get_rating_by_id(rating_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Return a rating with its related media and user details."""

    query = (
        select(Rating)
        .where(Rating.id == rating_id)
        .options(selectinload(Rating.user))
        .options(selectinload(Rating.media_content))
    )

    result = await db.execute(query)
    rating = result.scalar_one_or_none()  # Gets the first result

    if not rating:
        raise HTTPException(status_code=404, detail="Rating not found")

    return rating


@router.patch(
    "/{item_id}",
    response_model=BaseRating,
    summary="Update a rating",
    response_description="The updated rating",
)
async def update_rating(
        item_id: uuid.UUID,
        payload: UpdateRating,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Modify the properties of an existing rating."""
    stmt = select(Rating).where(Rating.id == item_id)
    result = await db.execute(stmt)
    rating = result.scalar_one_or_none()
    if not rating:
        raise HTTPException(status_code=404, detail="Rating not found")

    if not rating or rating.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if (
            payload.title is None
            and payload.description is None
            and payload.score is None
    ):
        return rating

    # Apply other provided fields
    if payload.title is not None:
        rating.title = payload.title
    if payload.description is not None:
        rating.description = payload.description
    if payload.score is not None:
        rating.score = payload.score

    db.add(rating)
    await db.flush()

    await _recalculate_average_rating(db, rating.media_content_id)

    await db.commit()
    await db.refresh(rating)
    return rating


@router.delete(
    "/{item_id}",
    status_code=204,
    summary="Delete a rating",
    response_description="Rating successfully removed",
)
async def delete_rating(
        item_id: uuid.UUID,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user),
):
    """Remove an existing rating."""

    stmt = select(Rating).where(Rating.id == item_id)
    result = await db.execute(stmt)
    rating = result.scalar_one_or_none()
    if not rating:
        raise HTTPException(status_code=404, detail="Rating not found")
    if not rating or rating.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    media_content_id = rating.media_content_id
    await db.delete(rating)
    await db.flush()

    await _recalculate_average_rating(db, media_content_id)

    await db.commit()
    return {"detail": "Rating deleted successfully"}
