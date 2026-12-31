ACTIONS = {
    "join": {"name": ["Ana", "Ben", "Cy"], "size": [1, 2]},
    "cancel": {"seats": [1, 2]},
}


def setup(db):
    db.execute("create table waitlist(id integer primary key, name text unique, size int)")
    db.execute("create table seats(free int)")
    db.execute("insert into seats values (0)")
    db.execute("create table offers(name text, size int)")


def join(db, name, size):
    if db.execute("select 1 from waitlist where name=?", (name,)).fetchone():
        raise ValueError("already waiting")
    db.execute("insert into waitlist(name, size) values (?, ?)", (name, size))


def cancel(db, seats):
    db.execute("update seats set free = free + ?", (seats,))
    free = db.execute("select free from seats").fetchone()[0]
    for row, name, size in db.execute("select id, name, size from waitlist order by id").fetchall():
        if size > free:
            break  # nobody behind the first party that does not fit
        db.execute("insert into offers values (?, ?)", (name, size))
        db.execute("delete from waitlist where id=?", (row,))
        free -= size
    solo = db.execute("select id, name from waitlist where size = 1 order by id").fetchone()
    if free == 1 and solo:  # do not leave a single seat empty
        db.execute("insert into offers values (?, 1)", (solo[1],))
        db.execute("delete from waitlist where id=?", (solo[0],))
        free = 0
    db.execute("update seats set free = ?", (free,))


def observe(db):
    return {
        "free seats": db.execute("select free from seats").fetchone()[0],
        "offered a table": [f"{n} (party of {s})" for n, s in db.execute("select name, size from offers")],
        "waiting": [f"{n} (party of {s})" for n, s in db.execute("select name, size from waitlist order by id")],
    }
