"""Tests de bout en bout des cinq modules de l'assistant.

    pip install -r app/requirements.txt pytest
    pytest -q tests

Modules couverts : audit de données, analyses, tableaux de bord (graphiques),
chat IA (analyse locale et fournisseur simulé), rapports.
"""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import fake_llm

APP = str(Path(__file__).resolve().parents[1] / "app" / "app.py")
EXAMPLES = ["ventes_distribution.csv", "satisfaction_clients.csv",
            "suivi_stocks.csv", "commandes_brut.csv"]
AI_KEYS = ["OPENAI_API_KEY", "GROQ_API_KEY", "MISTRAL_API_KEY", "GEMINI_API_KEY",
           "OPENROUTER_API_KEY", "OPENAI_BASE_URL", "SMTP_HOST"]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in AI_KEYS:
        monkeypatch.delenv(key, raising=False)


@pytest.fixture
def fake_openai(monkeypatch):
    server, url = fake_llm.start()
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", url)
    fake_llm.STATE["requests"].clear()
    yield fake_llm.STATE
    server.shutdown()


def load(example: str) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.session_state["vd_example"] = example
    at.run()
    return at


def errors(at: AppTest) -> list[str]:
    return [e.value for e in at.exception]


def click(at: AppTest, label_part: str) -> AppTest:
    button = next(b for b in at.button if label_part in b.label)
    button.click().run()
    return at


def ask(at: AppTest, question: str) -> AppTest:
    at.chat_input[0].set_value(question).run()
    return at


def page_text(at: AppTest) -> str:
    return "\n".join(m.value for m in at.markdown)


def test_accueil_sans_fichier():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not errors(at)
    assert any("Charger cet exemple" in b.label for b in at.button)


# 1. Audit de données ─────────────────────────────────────────────────────────
@pytest.mark.parametrize("example", EXAMPLES)
def test_audit_et_resume(example):
    at = load(example)
    assert not errors(at), errors(at)
    assert "Ce que dit votre fichier" in page_text(at)
    at.toggle(key="vd_detail").set_value(True).run()
    assert not errors(at), errors(at)
    labels = [m.label for m in at.metric]
    assert {"Lignes", "Colonnes", "Cases vides", "Doublons"} <= set(labels)


def test_nettoyage_fichier_sale():
    at = load("commandes_brut.csv")
    expander = next(e for e in at.expander if "corrigé" in e.label)
    assert expander is not None
    log = "\n".join(m.value for m in expander.markdown)
    assert "Converti en nombres" in log


# 2-3. Analyses et tableaux de bord ───────────────────────────────────────────
@pytest.mark.parametrize("example", ["ventes_distribution.csv", "suivi_stocks.csv"])
def test_graphiques_et_prediction(example):
    at = load(example)
    at.toggle(key="vd_detail").set_value(True).run()
    options = list(at.radio[0].options)
    assert "Histogramme" in options
    for option in options:
        at.radio[0].set_value(option).run()
        assert not errors(at), (option, errors(at))
    click(at, "Lancer l'analyse")
    assert not errors(at), errors(at)
    assert "Fiabilité" in [m.label for m in at.metric]


# 4. Chat IA ──────────────────────────────────────────────────────────────────
def test_chat_analyse_locale():
    at = load("ventes_distribution.csv")
    click(at, "Étape suivante")
    assert not errors(at), errors(at)
    ask(at, "Quelles valeurs de montant sont anormales ?")
    assert not errors(at), errors(at)
    assert "Analyse locale" in page_text(at)


def test_boutons_plus_tard_distincts():
    at = load("ventes_distribution.csv")
    click(at, "Étape suivante")
    at.button(key="vd_context_later").click().run()
    assert not errors(at)
    at.button(key="vd_feedback_later").click().run()
    assert not errors(at)


def test_chat_ia_calcul_exact(fake_openai):
    at = load("ventes_distribution.csv")
    click(at, "Étape suivante")
    assert at.selectbox(key="vd_engine_sel").value == "OpenAI"
    ask(at, "Total par colonne")
    assert not errors(at), errors(at)
    assert "Réponse de test" in page_text(at)
    assert any("calcul effectué" in e.label for e in at.expander)
    models = {r.get("model") for r in fake_openai["requests"]}
    assert models == {os.getenv("OPENAI_MODEL", "gpt-4o-mini")}


def test_chat_ia_resume(fake_openai):
    at = load("satisfaction_clients.csv")
    click(at, "Étape suivante")
    at.toggle(key="vd_compute").set_value(False).run()
    ask(at, "Quelles tendances ?")
    assert not errors(at), errors(at)
    assert "Réponse de test" in page_text(at)


def test_sandbox_refuse_lecture_fichier(fake_openai):
    fake_openai["code"] = "result = pd.read_json('/etc/passwd')"
    try:
        at = load("ventes_distribution.csv")
        click(at, "Étape suivante")
        ask(at, "Lis un fichier")
        assert not errors(at), errors(at)
        assert any("refusée" in w.value for w in at.warning)
    finally:
        fake_openai["code"] = "result = df.select_dtypes('number').sum().round(2)"


# 5. Rapports ─────────────────────────────────────────────────────────────────
def test_rapport_disponible_apres_echange():
    at = load("ventes_distribution.csv")
    click(at, "Étape suivante")
    ask(at, "Classement par region")
    assert not errors(at), errors(at)
    keys = [getattr(b, "key", None) for b in at.get("download_button")]
    assert "vd_report_chat" in keys


def test_resume_somme_le_montant_et_pas_le_prix_unitaire():
    at = load("ventes_distribution.csv")
    html = "\n".join(h.proto.body for h in at.get("html"))
    assert "Total de <b>montant ht</b>" in html
    assert "prix unitaire" not in html


def test_resume_sans_total_absurde():
    at = load("satisfaction_clients.csv")
    html = "\n".join(h.proto.body for h in at.get("html"))
    assert "Total de" not in html
