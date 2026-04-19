from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles

import models
from database import engine, SessionLocal
from auth import get_current_user

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="secret")
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- SEED ----------
def seed_data(db):
    if db.query(models.Product).count() == 0:
        db.add_all([
            models.Product(name="Cyberpunk 2077", price=999, genre="RPG", rating=8.5, description="Открытый мир", image="cyber.jpg"),
            models.Product(name="GTA V", price=500, genre="Action", rating=9.5, description="Криминал", image="gta.jpg"),
            models.Product(name="The Witcher 3", price=700, genre="RPG", rating=9.8, description="Сюжетная RPG", image="witcher.jpg"),
            models.Product(name="FIFA 24", price=1200, genre="Sport", rating=8.3, description="Футбол", image="fifa.jpg"),
            models.Product(name="Call of Duty", price=800, genre="Shooter", rating=8.7, description="Шутер", image="cod.jpg"),
        ])

    if db.query(models.User).count() == 0:
        db.add(models.User(username="admin", password="123"))

    db.commit()

with SessionLocal() as db:
    seed_data(db)

# ---------- REGISTER ----------
@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
def register(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter_by(username=username).first()

    if user:
        return RedirectResponse("/register", status_code=302)

    new_user = models.User(username=username, password=password)
    db.add(new_user)
    db.commit()

    return RedirectResponse("/login", status_code=302)

# ---------- AUTH ----------
@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter_by(username=username, password=password).first()
    if user:
        request.session["user_id"] = user.id
        return RedirectResponse("/", status_code=302)
    return RedirectResponse("/login", status_code=302)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=302)

# ---------- PRODUCTS ----------
@app.get("/")
def products(request: Request, search: str = "", genre: str = "", db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    if not user_id:
        return RedirectResponse("/login", status_code=302)

    query = db.query(models.Product)

    if search:
        query = query.filter(models.Product.name.contains(search))

    if genre:
        query = query.filter(models.Product.genre == genre)

    products = query.all()
    genres = db.query(models.Product.genre).distinct()

    return templates.TemplateResponse("products.html", {
        "request": request,
        "products": products,
        "search": search,
        "genres": genres
    })

# ---------- ADD ----------
@app.post("/add-to-cart/{product_id}")
def add_to_cart(product_id: int, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)

    item = db.query(models.CartItem).filter_by(user_id=user_id, product_id=product_id).first()

    if item:
        item.quantity += 1
    else:
        db.add(models.CartItem(user_id=user_id, product_id=product_id, quantity=1))

    db.commit()
    return {"status": "ok"}

# ---------- CART ----------
@app.get("/cart")
def cart(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)
    items = db.query(models.CartItem).filter_by(user_id=user_id).all()

    return templates.TemplateResponse("cart.html", {
        "request": request,
        "items": items
    })

@app.post("/remove-from-cart/{item_id}")
def remove_from_cart(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.CartItem).get(item_id)
    if item:
        db.delete(item)
        db.commit()
    return RedirectResponse("/cart", status_code=302)
# ---------- CHECKOUT ----------
@app.post("/checkout")
def checkout(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)

    if not user_id:
        return RedirectResponse("/login", status_code=302)

    items = db.query(models.CartItem).filter_by(user_id=user_id).all()

    if not items:
        return RedirectResponse("/cart", status_code=302)

    total = 0

    for item in items:
        product = db.query(models.Product).get(item.product_id)
        if product:
            total += product.price * item.quantity

    # создаем заказ
    order = models.Order(user_id=user_id, total=total)
    db.add(order)

    # очищаем корзину
    for item in items:
        db.delete(item)

    db.commit()

    return RedirectResponse("/orders", status_code=302)

# ---------- ORDERS ----------
@app.get("/orders")
def orders(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user(request)

    if not user_id:
        return RedirectResponse("/login", status_code=302)

    orders = db.query(models.Order).filter_by(user_id=user_id).all()

    return templates.TemplateResponse("orders.html", {
        "request": request,
        "orders": orders
    })