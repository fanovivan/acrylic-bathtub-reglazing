from django.shortcuts import render

from .models import AcrylicColor, BathtubSize, ReglazingPrice, Service, WorkExample


def index(request):
    services = Service.objects.filter(is_active=True)
    sizes = BathtubSize.objects.all()
    colors = AcrylicColor.objects.all()
    prices = {
        (p.size_id, p.color_id): p.price
        for p in ReglazingPrice.objects.select_related("size", "color")
    }
    examples = WorkExample.objects.filter(is_active=True).select_related(
        "size", "color"
    )

    price_matrix = []
    for size in sizes:
        row = {"size": size, "cells": []}
        for color in colors:
            price = prices.get((size.id, color.id))
            if price is None:
                price = size.base_price + color.price_modifier
            row["cells"].append({"color": color, "price": price})
        price_matrix.append(row)

    context = {
        "services": services,
        "sizes": sizes,
        "colors": colors,
        "price_matrix": price_matrix,
        "examples": examples,
    }
    return render(request, "services/index.html", context)
