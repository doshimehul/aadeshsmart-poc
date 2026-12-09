"""Donor-name matching example using the project's database configuration.

Run from the repository root with the backend dependencies installed. The app's
Settings reads DATABASE_URL from backend/.env (or uses its configured default).
PostgreSQL must have the pg_trgm extension enabled.
"""

import sys
from pathlib import Path

from sqlalchemy import text

# Make the backend package importable when this file is run from the repo root.
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import build_engine


MATCH_DONORS_SQL = """
WITH input AS (
    SELECT lower(trim(:donor_name)) AS raw_name,
           trim(regexp_replace(
               regexp_replace(lower(:donor_name), '[[:punct:]_]+', ' ', 'g'),
               '(^| )(શ્રીમતી|શ્રી)( |$)', ' ', 'g'
           )) AS normalized_name
), candidates AS (
    SELECT l.id AS ledger_id, l.ledger_name, l.contact_person, l.mobile,
           i.raw_name, i.normalized_name,
           trim(regexp_replace(
               regexp_replace(lower(l.ledger_name), '[[:punct:]_]+', ' ', 'g'),
               '(^| )(શ્રીમતી|શ્રી)( |$)', ' ', 'g'
           )) AS normalized_candidate
    FROM ledgers AS l CROSS JOIN input AS i
    WHERE lower(l.ledger_name) % i.raw_name
       OR trim(regexp_replace(
           regexp_replace(lower(l.ledger_name), '[[:punct:]_]+', ' ', 'g'),
           '(^| )(શ્રીમતી|શ્રી)( |$)', ' ', 'g'
       )) = i.normalized_name
), ranked AS (
    SELECT ledger_id, ledger_name, contact_person, mobile,
           CASE
               WHEN raw_name = lower(trim(ledger_name)) THEN 1.0
               WHEN normalized_name = normalized_candidate THEN 1.0
               ELSE similarity(normalized_name, normalized_candidate)
           END AS score,
           CASE
               WHEN raw_name = lower(trim(ledger_name)) THEN 'exact'
               WHEN normalized_name = normalized_candidate THEN 'normalized_exact'
               ELSE 'fuzzy_name'
           END AS method
    FROM candidates
)
SELECT ledger_id, ledger_name, contact_person, mobile,
       round(score::numeric, 4)::float AS score, method
FROM ranked
WHERE score >= 0.45
ORDER BY score DESC, ledger_id ASC
LIMIT :limit
"""


def main() -> None:
    donor_name = input("Enter donor name: ").strip()
    if not donor_name:
        print("Please enter a name.")
        return

    engine = build_engine()
    with engine.connect() as connection:
        result = connection.execute(
            text(MATCH_DONORS_SQL),
            {"donor_name": donor_name, "limit": 10},
        )
        matches = result.mappings().all()
    engine.dispose()

    if not matches:
        print("No likely matches found.")
        return

    for match in matches:
        print(
            f"{match['ledger_name']} | score={match['score']:.4f} "
            f"| {match['method']} | contact={match['contact_person']} "
            f"| mobile={match['mobile']}"
        )


if __name__ == "__main__":
    main()
