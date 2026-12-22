def student_price(price):
    if price is None:
        return 0
    if price <= 0:
        return 0
    discount = price * 0.15
    final = price - discount
    return round(final, 2)


def senior_price(price):
    if price is None:
        return 0
    if price <= 0:
        return 0
    discount = price * 0.20
    final = price - discount
    return round(final, 2)


def member_price(price):
    if price is None:
        return 0
    if price < 0:
        return price
    discount = price * 0.10
    final = price - discount
    return int(final * 100) / 100


def cart_total(prices, kind):
    total = 0
    if kind == "student":
        for p in prices:
            total = total + student_price(p)
    elif kind == "senior":
        for p in prices:
            total = total + senior_price(p)
    elif kind == "member":
        for p in prices:
            total = total + member_price(p)
    else:
        for p in prices:
            total = total + p
    return total
