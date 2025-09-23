from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.security import create_access_token
from app.db.session import get_db
from app.features.auth.service import auth_service
from app.features.news.service import news_service
from app.features.category.repository import category_repository
from app.features.source.repository import source_repository
from app.features.user_alert.repository import user_alert_repository
from app.core.templating import templates
from app.models import User
from app.schemas import UserAlertCreate, UserCreate
from app.web.dependencies import get_current_user_optional

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
async def home(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    """
    Serves the homepage.
    Fetches the 5 latest articles to display in the "Trending Now" section.
    Passes the current user (if any) to the template for the navbar.
    """
    # For the carousel, we'll just fetch the 5 latest articles
    trending_articles = await news_service.list_news(db, limit=5)
    return templates.TemplateResponse(
        "pages/home.html",
        {
            "request": request,
            "current_user": current_user,
            "trending_articles": trending_articles,
        },
    )


@router.get("/news", response_class=HTMLResponse)
async def news_feed(
    request: Request,
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    category_id: int | None = Query(None),
    source_id: int | None = Query(None),
    current_user: User | None = Depends(get_current_user_optional),
):
    """
    Serves the main news feed page.
    Handles pagination and filtering by category or source.
    Fetches all categories and sources to populate the filter dropdowns.
    Calculates if a "next" page exists for the pagination controls.
    """
    page_size = 20
    skip = (page - 1) * page_size
    articles = await news_service.list_news(
        db, skip=skip, limit=page_size, category_id=category_id, source_id=source_id
    )
    all_categories = await category_repository.list_all(db)
    all_sources = await source_repository.list_all(db)

    # This is a simplified pagination check
    has_next_page = len(articles) == page_size
    return templates.TemplateResponse(
        "pages/news.html",
        {
            "request": request,
            "articles": articles,
            "all_categories": all_categories,
            "all_sources": all_sources,
            "selected_category_id": category_id,
            "selected_source_id": source_id,
            "current_page": page,
            "has_next_page": has_next_page,
            "current_user": current_user,
        },
    )


@router.get("/search", response_class=HTMLResponse)
async def search_results(
    request: Request,
    q: str,
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    current_user: User | None = Depends(get_current_user_optional),
):
    """
    Serves the search results page.
    Takes a query parameter 'q' and fetches matching articles.
    Also handles pagination for the search results.
    """
    page_size = 20
    skip = (page - 1) * page_size
    articles = await news_service.search_news(db, query=q, skip=skip, limit=page_size)
    has_next_page = len(articles) == page_size
    return templates.TemplateResponse(
        "pages/search.html",
        {
            "request": request,
            "articles": articles,
            "query": q,
            "current_page": page,
            "has_next_page": has_next_page,
            "current_user": current_user,
        },
    )


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("pages/login.html", {"request": request})


@router.post("/login")
async def handle_login(
    request: Request,
    db: AsyncSession = Depends(get_db),
    email: str = Form(...),
    password: str = Form(...),
):
    """
    Handles the form submission from the login page.
    Authenticates the user and, on success, sets an HTTP-only cookie
    with the JWT access token before redirecting to the homepage.
    """
    user = await auth_service.authenticate_user(db, email=email, password=password)
    if not user:
        return templates.TemplateResponse(
            "pages/login.html",
            {"request": request, "error": "Incorrect email or password"},
            status_code=400,
        )
    access_token = create_access_token(data={"sub": user.email})
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(key="access_token", value=access_token, httponly=True)
    return response


@router.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("pages/signup.html", {"request": request})


@router.post("/signup")
async def handle_signup(
    request: Request,
    db: AsyncSession = Depends(get_db),
    email: str = Form(...),
    password: str = Form(...),
):
    """
    Handles the form submission from the signup page.
    Creates a new user and, on success, automatically logs them in
    by calling the handle_login function.
    """
    try:
        user_in = UserCreate(email=email, password=password)
        await auth_service.register_user(db, user_in=user_in)
    except HTTPException as e:
        return templates.TemplateResponse(
            "pages/signup.html", {"request": request, "error": e.detail}, status_code=400
        )
    # Automatically log the user in after successful registration
    return await handle_login(request, db, email, password)


@router.get("/logout")
async def handle_logout():
    """Logs the user out by deleting the access token cookie."""
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(key="access_token")
    return response


@router.get("/alerts", response_class=HTMLResponse)
async def alerts_page(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Serves the "My Alerts" page for a logged-in user.
    Fetches all categories and sources to populate the "Create Alert" form.
    The user's existing alerts are accessed via the relationship on the `current_user` object.
    """
    all_categories = await category_repository.list_all(db)
    all_sources = await source_repository.list_all(db)
    return templates.TemplateResponse(
        "pages/alerts.html",
        {
            "request": request,
            "current_user": current_user,
            "all_categories": all_categories,
            "all_sources": all_sources,
        },
    )


@router.post("/alerts/create")
async def handle_create_alert(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    category_id: int | None = Form(None),
    source_id: int | None = Form(None),
):
    """Handles the creation of a new alert for the current user."""
    alert_in = UserAlertCreate(category_id=category_id, source_id=source_id)
    db_alert = UserAlert(**alert_in.dict(), user_id=current_user.id)
    db.add(db_alert)
    await db.commit()
    return RedirectResponse(url="/alerts", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/alerts/delete/{alert_id}")
async def handle_delete_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Handles the deletion of an existing alert, ensuring the user owns it."""
    alert = await user_alert_repository.get(db, id=alert_id)
    if not alert or alert.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    await user_alert_repository.remove(db, id=alert_id)
    return RedirectResponse(url="/alerts", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/about", response_class=HTMLResponse)
async def about_page(
    request: Request, current_user: User | None = Depends(get_current_user_optional)
):
    """Serves the static 'About' page."""
    return templates.TemplateResponse(
        "pages/about.html", {"request": request, "current_user": current_user}
    )
