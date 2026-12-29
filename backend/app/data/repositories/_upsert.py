from typing import Any

from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session


def batch_upsert(
    db: Session,
    model: Any,
    rows: list[dict[str, Any]],
    conflict_cols: list[str],
    update_cols: list[str],
    batch_size: int = 2000,
) -> int:
    """
    Grupni UPSERT kompatibilan sa SQLite i PostgreSQL bazama.
    Vraća ukupan broj obrađenih redova.
    """
    if not rows:
        return 0

    dialect = db.bind.dialect.name if db.bind is not None else "sqlite"
    insert_fn = pg_insert if dialect == "postgresql" else sqlite_insert

    for i in range(0, len(rows), batch_size):
        chunk = rows[i : i + batch_size]
        stmt = insert_fn(model).values(chunk)
        update_dict = {col: stmt.excluded[col] for col in update_cols}
        stmt = stmt.on_conflict_do_update(
            index_elements=conflict_cols,
            set_=update_dict,
        )
        db.execute(stmt)

    db.commit()
    return len(rows)