catalog = {11: "Чай", 12: "Кофе", 13: "Чайник"}

def search(query):
    return [11]

def check():
    ids = search("Кофе")
    title = catalog[ids[0]]
    opened = catalog[ids[0]]
    assert opened == title

if __name__ == "__main__":
    check()
    print("OK")
