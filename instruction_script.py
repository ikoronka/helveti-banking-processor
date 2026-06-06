transactions = [
    {"id": 1, "type": "deposit", "amount": 1200, "account": "A100"},
    {"id": 2, "type": "withdrawal", "amount": 300, "account": "A100"},
    {"id": 3, "type": "transfer", "amount": 2200, "account": "A200"},
    {"id": 4, "type": "withdrawal", "amount": 50, "account": "A300"},
    {"id": 5, "type": "deposit", "amount": 5000, "account": "A200"},
    {"id": 6, "type": "transfer", "amount": 12000, "account": "A100"}
]

balances = {"A100": 1000, "A200": 2500, "A300": 400}
flagged = []
fees_collected = 0

for t in transactions:
    a = t["account"]
    amt = t["amount"]
    tp = t["type"]

    if a not in balances:
        balances[a] = 0

    if tp == "deposit":
        balances[a] = balances[a] + amt
        print("deposit done for", a)

    elif tp == "withdrawal":
        if amt > balances[a]:
            print("not enough money for", a)
            flagged.append(t["id"])
        else:
            fee = 2
            if amt > 1000:
                fee = 5
            balances[a] = balances[a] - amt - fee
            fees_collected = fees_collected + fee
            print("withdrawal done for", a)

    elif tp == "transfer":
        fee = 10
        if amt > 5000:
            fee = 25
        if balances[a] >= amt + fee:
            balances[a] = balances[a] - amt - fee
            fees_collected = fees_collected + fee
            print("transfer done for", a)
        else:
            print("transfer rejected for", a)
            flagged.append(t["id"])

    else:
        print("unknown type")
        flagged.append(t["id"])

    if amt > 10000:
        print("suspicious transaction:", t["id"])
        flagged.append(t["id"])

print("balances:")
for k in balances:
    print(k, balances[k])

print("fees:", fees_collected)
print("flagged:", flagged)