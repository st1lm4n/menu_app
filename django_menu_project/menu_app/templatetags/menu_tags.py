from django import template
from django.urls import resolve, Resolver404
from ..models import MenuItem

register = template.Library()


@register.inclusion_tag("menu_app/menu.html", takes_context=True)
def draw_menu(context, menu_name):
    request = context["request"]
    current_url = request.path_info

    # Получаем все пункты меню за один запрос
    menu_items = MenuItem.objects.filter(menu_name=menu_name).select_related("parent")

    # Строим дерево и определяем активные пункты
    menu_tree = []
    items_dict = {}
    active_items = set()

    # Сначала создаем словарь всех элементов
    for item in menu_items:
        items_dict[item.id] = {
            "id": item.id,
            "name": item.name,
            "url": item.get_url(),
            "parent_id": item.parent_id,
            "children": [],
            "is_active": False,
            "is_expanded": False,
        }

    # Определяем активные пункты и их родителей
    for item_id, item_data in items_dict.items():
        if item_data["url"] == current_url:
            item_data["is_active"] = True
            active_items.add(item_id)

            # Добавляем всех родителей активного элемента
            parent_id = item_data["parent_id"]
            while parent_id:
                active_items.add(parent_id)
                parent_id = (
                    items_dict[parent_id]["parent_id"]
                    if parent_id in items_dict
                    else None
                )

    # Помечаем элементы для раскрытия
    for item_id in active_items:
        if item_id in items_dict:
            items_dict[item_id]["is_expanded"] = True
            # Также разворачиваем первый уровень детей активного элемента
            if items_dict[item_id]["is_active"]:
                for child in items_dict[item_id]["children"]:
                    child["is_expanded"] = True

    # Строим иерархию
    for item_id, item_data in items_dict.items():
        if item_data["parent_id"] is None:
            menu_tree.append(item_data)
        else:
            parent = items_dict.get(item_data["parent_id"])
            if parent:
                parent["children"].append(item_data)

    # Сортируем детей по порядку
    for item_data in items_dict.values():
        item_data["children"].sort(key=lambda x: (x.get("order", 0), x["name"]))

    menu_tree.sort(key=lambda x: (x.get("order", 0), x["name"]))

    return {"menu_tree": menu_tree}
