"""Vérifie que chaque rubrique s'enregistre : python3 -m pytest tests (ou python3 tests/test_enregistrement.py).

Avec TEST_DATABASE_URL=postgresql://... le test tourne aussi sur PostgreSQL, comme sur Neon.
"""

import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import audit_core as core  # noqa: E402
from rubriques import RUBRIQUES  # noqa: E402


def test_codes_tiennent_dans_la_base():
    limite = core.audit_reponses.c.point_code.type.length
    for code, rub in RUBRIQUES.items():
        for p in rub["points"]:
            assert len(p[0]) <= limite, f"{code} : code '{p[0]}' trop long ({len(p[0])} > {limite})"
            assert len(p[1]) <= core.audit_reponses.c.aspect.type.length
            assert len(p[2]) <= core.audit_reponses.c.zone.type.length
    assert max(len(c) for c in RUBRIQUES) <= core.audits.c.rubrique.type.length


def test_toutes_les_rubriques_s_enregistrent(tmp_path=None):
    url = os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{tmp_path or '/tmp'}/test_audits.db"
    engine = core.moteur(url)
    for code, rub in RUBRIQUES.items():
        ev = {p[0]: "NC" if p[4] else "C" for p in rub["points"]}
        details = {p[0]: {"observations": "obs", "action_corrective": "action", "responsable": "Chef d'équipe",
                          "delai": datetime.date.today()} for p in rub["points"] if p[4]}
        audit_id, erreurs = core.enregistrer_fiche(
            engine, code, {"magasin": "Magasin test", "auditeur": "Test", "date_audit": datetime.date.today()},
            ev, details)
        assert not erreurs and audit_id, (code, erreurs)
        a, reps = core.lire_fiche(engine, audit_id)
        assert len(reps) == len(rub["points"])


if __name__ == "__main__":
    test_codes_tiennent_dans_la_base()
    test_toutes_les_rubriques_s_enregistrent()
    print("OK")
