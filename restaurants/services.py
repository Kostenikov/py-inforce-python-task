from django.db import transaction
from restaurants.models import Menu, MenuItem
from django.core.exceptions import ValidationError


def create_or_replace_menu(restaurant, date, items_data, created_by=None):
    if not items_data:
        raise ValidationError("Menu must contain at least one item.")

    with transaction.atomic():
        menu, created = Menu.objects.get_or_create(
            restaurant=restaurant, date=date, defaults={"created_by": created_by}
        )

        if not created:
            menu.items.all().delete()
            menu.created_by = created_by
            menu.save(update_fields=["created_by"])

        items = []
        for item in items_data:
            items.append(
                MenuItem(
                    menu=menu,
                    name=item["name"].strip(),
                    price=item["price"],
                    description=item.get("description", "").strip(),
                )
            )
        MenuItem.objects.bulk_create(items)
        return Menu.objects.prefetch_related("items").get(pk=menu.pk)
