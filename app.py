ACTIONS = {
    "join": {"name": ["Ana", "Ben", "Cy"], "size": [1, 2]},
    "cancel": {"seats": [1, 2]},
}


def setup(db):
    db.execute("create table waitlist(id integer primary key, name text unique, size int)")
    db.execute("create table seats(free int)")
    db.execute("insert into seats values (0)")


def join(db, name, size):
    if db.execute("select 1 from waitlist where name=?", (name,)).fetchone():
        raise ValueError("already waiting")
    db.execute("insert into waitlist(name, size) values (?, ?)", (name, size))


def cancel(db, seats):
    db.execute("update seats set free = free + ?", (seats,))


def observe(db):
    return {
        "free seats": db.execute("select free from seats").fetchone()[0],
        "waiting": [f"{n} (party of {s})" for n, s in db.execute("select name, size from waitlist order by id")],
    }
