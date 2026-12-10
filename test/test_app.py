from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "app.py"

EXPECTED_PRODUCTS = [
    "Current",
    "Competitor product 1",
    "Prototype 1",
]

ALL_RANGE_LIKING = (1, 9)
ALL_RANGE_INTENT = (1, 5)

EMPTY_MESSAGE = "No results match your current filters."
FEW_PRODUCTS_MESSAGE = "Fewer than 3 products remain after filtering"


@pytest.fixture
def app():
    """Launch a fresh application for each test."""
    return AppTest.from_file(APP_PATH, default_timeout=30).run()


def page_text(app) -> str:
    """Collect text from selected Streamlit elements."""
    groups = (
        app.markdown,
        app.info,
        app.warning,
        app.error,
        app.success,
        app.caption,
        app.text,
        app.subheader,
        app.header,
    )

    return "\n".join(str(el.value) for group in groups for el in group)


# app startup
def test_app_startup(app):
    assert not app.exception
    assert not app.error
    assert EMPTY_MESSAGE not in page_text(app)
    assert FEW_PRODUCTS_MESSAGE not in page_text(app)


def test_dashboard_title(app):
    assert app.title[0].value == "Chocolate Dashboard 🍫"


# default filter
def test_default_filters(app):
    assert set(app.multiselect[0].value) == set(EXPECTED_PRODUCTS)
    assert app.slider[0].value == ALL_RANGE_LIKING
    assert app.slider[1].value == ALL_RANGE_INTENT


# each filter
@pytest.mark.parametrize(
    "products",
    [
        ["Current"],
        ["Competitor product 1"],
        ["Prototype 1"],
        ["Current", "Competitor product 1"],
        EXPECTED_PRODUCTS,
    ],
)
def test_product_filter(app, products):
    app.multiselect[0].set_value(products).run()

    assert not app.exception
    assert not app.error
    assert set(app.multiselect[0].value) == set(products)


@pytest.mark.parametrize(
    "liking_range",
    [
        (1, 3),
        (4, 6),
        (7, 9),
        (5, 5),
        ALL_RANGE_LIKING,
    ],
)
def test_liking_filter(app, liking_range):
    app.slider[0].set_value(liking_range).run()
    assert not app.exception
    assert not app.error
    assert app.slider[0].value == liking_range


@pytest.mark.parametrize(
    "intent_range",
    [
        (1, 2),
        (3, 3),
        (4, 5),
        ALL_RANGE_INTENT,
    ],
)
def test_intent_filter(app, intent_range):
    app.slider[1].set_value(intent_range).run()

    assert not app.exception
    assert not app.error
    assert app.slider[1].value == intent_range


# combined filter
def test_combined_filters(app):
    products = ["Current", "Competitor product 1"]
    liking_range = (7, 9)
    intent_range = (4, 5)

    app.multiselect[0].set_value(products)
    app.slider[0].set_value(liking_range)
    app.slider[1].set_value(intent_range)
    app.run()

    assert not app.exception
    assert not app.error

    assert set(app.multiselect[0].value) == set(products)
    assert app.slider[0].value == liking_range
    assert app.slider[1].value == intent_range


# mean score selection
@pytest.mark.parametrize(
    "score_type",
    [
        "Overall_Liking",
        "Purchase_Intent",
    ],
)
def test_mean_score_selection(app, score_type):
    app.selectbox[0].set_value(score_type).run()
    assert not app.exception
    assert not app.error
    assert app.selectbox[0].value == score_type


def test_switching_mean_score_type(app):
    for score_type in (
        "Overall_Liking",
        "Purchase_Intent",
        "Overall_Liking",
    ):
        app.selectbox[0].set_value(score_type).run()
        assert app.selectbox[0].value == score_type
        assert not app.exception
        assert not app.error
        assert EMPTY_MESSAGE not in page_text(app)


# superior
@pytest.mark.parametrize(
    "products",
    [
        ["Current"],
        ["Current", "Competitor product 1"],
    ],
)
def test_insufficient_products_show_superior_warning(app, products):
    app.multiselect[0].set_value(products).run()
    assert not app.exception
    assert not app.error
    assert FEW_PRODUCTS_MESSAGE in page_text(app)


# empty result
def test_no_product_selected(app):
    app.multiselect[0].set_value([]).run()

    assert not app.exception
    assert not app.error
    assert len(app.multiselect[0].value) == 0

    assert EMPTY_MESSAGE in page_text(app)

    occurrences = sum(str(el.value).count(EMPTY_MESSAGE) for el in app.info)

    assert occurrences >= 4


def test_filters_matching_nothing_show_empty_message(app):
    app.slider[0].set_value((1, 1))
    app.slider[1].set_value((5, 5))
    app.run()

    assert not app.exception
    assert not app.error
    assert EMPTY_MESSAGE in page_text(app)


# filter restoration
def test_reset_filters(app):
    # Apply restrictive filters
    app.multiselect[0].set_value(["Current"])
    app.slider[0].set_value((7, 9))
    app.slider[1].set_value((4, 5))
    app.run()

    assert not app.exception
    assert not app.error

    app.multiselect[0].set_value(EXPECTED_PRODUCTS)
    app.slider[0].set_value(ALL_RANGE_LIKING)
    app.slider[1].set_value(ALL_RANGE_INTENT)
    app.run()

    assert not app.exception
    assert not app.error

    assert set(app.multiselect[0].value) == set(EXPECTED_PRODUCTS)
    assert app.slider[0].value == ALL_RANGE_LIKING
    assert app.slider[1].value == ALL_RANGE_INTENT

    assert EMPTY_MESSAGE not in page_text(app)


def test_empty_message_clears_after_restoring_filters(app):
    app.multiselect[0].set_value([]).run()

    assert not app.exception
    assert EMPTY_MESSAGE in page_text(app)

    app.multiselect[0].set_value(EXPECTED_PRODUCTS).run()

    assert EMPTY_MESSAGE not in page_text(app)
    assert not app.exception
    assert not app.error
