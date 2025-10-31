from typing import Optional, List
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select, func, asc, desc, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.media_content import MediaContent, MediaCategory
from app.schemas.media_content import BaseMediaContent, CreateMediaContent, UpdateMediaContent

router = APIRouter(
    prefix="/media",
    tags=["Media Content"]
)


@router.post(
    "/create",
    response_model=BaseMediaContent,
    summary="Create media content",
    response_description="The newly created media content",
)
async def create_media_content(media_content: CreateMediaContent, db: AsyncSession = Depends(get_db)):
    """Create a new media content record, enforcing a unique content URL."""
    content_url_str = str(media_content.content_url)
    stmt = select(MediaContent).where(MediaContent.content_url == content_url_str)
    result = await db.execute(stmt)
    db_content = result.scalar_one_or_none()

    if db_content:
        raise HTTPException(status_code=400, detail="content already registered")

    db_content = MediaContent(
        title=media_content.title,
        description=media_content.description,
        category=media_content.category,
        thumbnail_url=str(media_content.thumbnail_url),
        content_url=str(media_content.content_url)
    )
    db.add(db_content)
    await db.commit()
    await db.refresh(db_content)
    return db_content


@router.get(
    "",
    response_model=List[BaseMediaContent],
    summary="List media content",
    response_description="Paginated media content items that match the filters",
)
async def list_media_content(
    response: Response,
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search in title or description"),
    category: Optional[MediaCategory] = Query(None, description="Filter by category"),
    sort_by: str = Query("created_at", description="Sort field: created_at | title | category"),
    sort_order: str = Query("desc", description="Sort order: asc | desc"),
):
    """Retrieve media content items with filtering, sorting, and pagination options."""
    # Build base query with optional filters
    stmt = select(MediaContent)

    if search:
        like = f"%{search}%"
        stmt = stmt.where(
            or_(MediaContent.title.ilike(like), MediaContent.description.ilike(like))
        )

    if category is not None:
        stmt = stmt.where(MediaContent.category == category)

    # Total count without pagination
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    # Sorting
    sortable_fields = {
        "created_at": MediaContent.created_at,
        "title": MediaContent.title,
        "category": MediaContent.category,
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
    "/{item_id}",
    response_model=BaseMediaContent,
    summary="Get media content",
    response_description="Media content details for the supplied identifier",
)
async def get_media_content_by_id(item_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Fetch a single media content item by its identifier."""
    stmt = select(MediaContent).where(MediaContent.id == item_id)
    result = await db.execute(stmt)
    content = result.scalar_one_or_none()
    if not content:
        raise HTTPException(status_code=404, detail="Media content not found")
    return content


@router.patch(
    "/{item_id}",
    response_model=BaseMediaContent,
    summary="Update media content",
    response_description="The updated media content item",
)
async def update_media_content(
    item_id: uuid.UUID,
    payload: UpdateMediaContent,
    db: AsyncSession = Depends(get_db),
):
    """Apply partial updates to an existing media content item."""
    # Fetch existing item
    stmt = select(MediaContent).where(MediaContent.id == item_id)
    result = await db.execute(stmt)
    content = result.scalar_one_or_none()
    if not content:
        raise HTTPException(status_code=404, detail="Media content not found")

    # If no fields provided, return current content
    if (
        payload.title is None
        and payload.description is None
        and payload.category is None
        and payload.thumbnail_url is None
        and payload.content_url is None
    ):
        return content

    # Enforce unique content_url if changing
    if payload.content_url is not None:
        new_url = str(payload.content_url)
        dupe_stmt = select(MediaContent).where(
            MediaContent.content_url == new_url,
            MediaContent.id != item_id,
        )
        dupe_res = await db.execute(dupe_stmt)
        if dupe_res.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="content_url already in use")
        content.content_url = new_url

    # Apply other provided fields
    if payload.title is not None:
        content.title = payload.title
    if payload.description is not None:
        content.description = payload.description
    if payload.category is not None:
        content.category = payload.category
    if payload.thumbnail_url is not None:
        content.thumbnail_url = str(payload.thumbnail_url)

    db.add(content)
    await db.commit()
    await db.refresh(content)
    return content


@router.delete(
    "/{item_id}",
    status_code=204,
    summary="Delete media content",
    response_description="Media content successfully deleted",
)
async def delete_media_content(item_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Delete a media content item permanently."""
    stmt = select(MediaContent).where(MediaContent.id == item_id)
    result = await db.execute(stmt)
    content = result.scalar_one_or_none()
    if not content:
        raise HTTPException(status_code=404, detail="Media content not found")

    await db.delete(content)
    await db.commit()
    return {"detail": "Media content deleted successfully"}
