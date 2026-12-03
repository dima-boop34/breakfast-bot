from database import get_menu_items, reset_menu_to_default

DEFAULT_MENU = [
    {"id": 1, "name": "Блинчики со сметаной", "price": 250},
    {"id": 2, "name": "Сырники", "price": 280},
    {"id": 3, "name": "Яичница с тостами", "price": 220},
    {"id": 4, "name": "Овсянка с ягодами", "price": 200},
    {"id": 5, "name": "Тосты с авокадо", "price": 320},
    {"id": 6, "name": "Каша с бананом", "price": 180},
]


def get_menu():
    items = get_menu_items()
    if not items:
        reset_menu_to_default()
        items = get_menu_items()
    return items
