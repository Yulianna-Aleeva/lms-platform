import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_API_KEY

# === СОЗДАНИЕ ПРОДУКТА В STRIPE ===
def create_stripe_product(product_name: str) -> str:
    """Создаёт продукт в Stripe и возвращает его идентификатор."""
    product = stripe.Product.create(name=product_name)
    return product.get('id')

# === СОЗДАНИЕ ЦЕНЫ В STRIPE ===
def create_stripe_price(amount, product_id: str) -> str:
    """Создаёт цену в Stripe (в копейках) и возвращает её идентификатор."""
    price = stripe.Price.create(
        currency='rub',
        unit_amount=int(amount * 100),
        product=product_id,
    )
    return price.get('id')

# === СОЗДАНИЕ СЕССИИ ОПЛАТЫ В STRIPE ===
def create_stripe_session(price_id: str) -> tuple[str, str]:
    """Создаёт сессию оплаты в Stripe и возвращает кортеж (id сессии, ссылка на оплату)."""
    base_url = settings.CORS_ALLOWED_ORIGINS[0].rstrip('/')
    session = stripe.checkout.Session.create(
        success_url=f'{base_url}/api/payments/',
        line_items=[{'price': price_id, 'quantity': 1}],
        mode='payment',
    )
    return session.get('id'), session.get('url')

# === ПОЛУЧЕНИЕ СТАТУСА СЕССИИ ОПЛАТЫ В STRIPE (ДОП. ЗАДАНИЕ *) ===
def retrieve_stripe_session(session_id: str) -> str:
    """Запрашивает данные сессии в Stripe по идентификатору и возвращает статус оплаты."""
    session = stripe.checkout.Session.retrieve(session_id)
    return session.get('payment_status', 'unpaid')
