import streamlit as st
import pandas as pd
from streamlit.delta_generator import DeltaGenerator
from typing import Iterable
from html import escape


def configure_page() -> None:
    """Configure the Streamlit page and display the dashboard title."""
    st.set_page_config(page_title="Chocolate Dashboard", page_icon="🍫", layout="wide")
    st.title("Chocolate Dashboard 🍫")


def create_app_area() -> DeltaGenerator:
    """Create an empty placeholder for the application.

    Returns:
        Streamlit placeholder for application content.
    """
    return st.empty()


def show_fatal_error(app_area: DeltaGenerator, message: str) -> None:
    """Clear the application area and display a fatal error.

    Args:
        app_area: Placeholder containing application content.
        message: Error message to display.
    """
    app_area.empty()
    show_error_message(message)


def show_filter(all_products: Iterable[str]) -> tuple:
    """Display product and score filters.

    Args:
        all_products: Collection of available product names.

    Returns:
        Selected products, overall liking range, and purchase intent range.
    """

    col1, col2, col3 = st.columns(3)

    with col1:
        selected_product = st.multiselect(
            "Select Products",
            options=all_products,
            default=all_products,
            placeholder="Choose products",
        )

    with col2:
        overall_liking_score = st.slider(
            "Overall Liking Score Range", min_value=1, max_value=9, value=(1, 9)
        )

    with col3:
        purchase_intent_score = st.slider(
            "Purchase Intent Score", min_value=1, max_value=5, value=(1, 5)
        )

    return selected_product, overall_liking_score, purchase_intent_score


def show_dashboard() -> dict:
    """Create a 2-by-2 dashboard layout for displaying analysis results.

    Returns:
        Dictionary containing dashboard placeholders and related variables.
    """

    available_product = st.container()

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True, height=300):
            title_col, select_col = st.columns([1, 1.2], vertical_alignment="center")
            title_col.subheader("Mean scores")
            mean_score_type = select_col.selectbox(
                "Select Mean Score Type",
                ["Overall_Liking", "Purchase_Intent"],
                format_func=lambda x: {
                    "Overall_Liking": "Overall Liking Score",
                    "Purchase_Intent": "Purchase Intent Score",
                }[x],
                label_visibility="collapsed",
            )
            mean_placeholder = st.container()

    with col2:
        with st.container(border=True, height=300):
            st.subheader("Top box %")
            top_box_placeholder = st.container()

    col3, col4 = st.columns(2)

    with col3:
        with st.container(border=True, height=300):
            st.subheader("Descriptors")
            descriptors_placeholder = st.container()

    with col4:
        with st.container(border=True, height=300):
            st.subheader("Superior?")
            superior_placeholder = st.container()

    return {
        "available_product": available_product,
        "mean_score_type": mean_score_type,
        "mean_placeholder": mean_placeholder,
        "top_box_placeholder": top_box_placeholder,
        "descriptors_placeholder": descriptors_placeholder,
        "superior_placeholder": superior_placeholder,
    }


def show_available_product(placeholder: DeltaGenerator, message: str) -> None:
    """Display an informational message about product availability.

    Args:
        placeholder: Container for displaying the message.
        message: Information to display.
    """
    placeholder.info(message)


def show_mean_scores(
    placeholder: DeltaGenerator, mean_scores: dict, per_row: int = 3
) -> None:
    """Display product mean scores and highlight the highest score.

    Args:
        placeholder: Container for displaying mean scores.
        mean_scores: Mapping of product names to mean scores.
        per_row: Number of product metrics displayed per row.
    """
    items = list(mean_scores.items())
    max_score = max(mean_scores.values())

    for i in range(0, len(items), per_row):
        cols = placeholder.columns(per_row)
        for col, (product, score) in zip(cols, items[i : i + per_row]):
            if score == max_score:
                col.markdown(
                    f"""
                    <div style="font-size: 14px;">{product}</div>
                    <div style="font-size: 36px; color: green;">
                        {score:.2f}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                col.metric(label=product, value=f"{score:.2f}")


def show_top_percentage(placeholder: DeltaGenerator, top_per: dict) -> None:
    """Display top-box percentages using progress bars.

    Args:
        placeholder: Container for displaying top-box percentages.
        top_per: Top-box percentages for each product and score type.
    """
    df = pd.DataFrame(top_per).T
    df = df[["Overall_Liking", "Purchase_Intent"]]
    placeholder.dataframe(
        df,
        width="stretch",
        column_config={
            "Overall_Liking": st.column_config.ProgressColumn(
                "Overall Liking", min_value=0, max_value=100, format="%.1f%%"
            ),
            "Purchase_Intent": st.column_config.ProgressColumn(
                "Purchase Intent", min_value=0, max_value=100, format="%.1f%%"
            ),
        },
    )


def _descriptors_filter(placeholder: DeltaGenerator, descriptors: dict) -> tuple:
    """Display descriptor selection and sorting controls."""
    descriptor_names = []
    left_col, right_col = placeholder.columns(2)

    sort_order = left_col.radio(
        "Sort by value", ["Descending", "Ascending"], horizontal=True
    )

    for values in descriptors.values():
        if isinstance(values, pd.Series):
            descriptor_names.extend(values.index)

    descriptor_names = list(dict.fromkeys(descriptor_names))

    with right_col.popover("Select descriptors", use_container_width=True):
        chosen = st.multiselect(
            "Descriptors",
            descriptor_names,
            default=[],
            placeholder="All descriptors",
            label_visibility="collapsed",
        )
    selected_descriptors = chosen or descriptor_names

    return sort_order, selected_descriptors


def show_descriptors(placeholder: DeltaGenerator, descriptors: dict) -> None:
    """Display descriptor percentages with sorting and highlighting.

    Args:
        placeholder: Container for displaying descriptor results.
        descriptors: Descriptor results for each product.
    """
    sort_order, selected_descriptors = _descriptors_filter(placeholder, descriptors)

    if not selected_descriptors:
        placeholder.warning("Please select at least one descriptor.")
        return

    for product, values in descriptors.items():
        with placeholder.expander(product, expanded=True):
            if isinstance(values, pd.Series):
                df = (
                    values[values.index.isin(selected_descriptors)]
                    .sort_values(ascending=(sort_order == "Ascending"))
                    .to_frame()
                    .T
                )
                rows = df.count(axis=1) > 1
                styled_df = (
                    df.style.highlight_max(
                        axis=1,
                        subset=(rows, slice(None)),
                        props="color: green; font-weight: bold;",
                    )
                    .highlight_min(
                        axis=1,
                        subset=(rows, slice(None)),
                        props="color: red; font-weight: bold;",
                    )
                    .format("{:.1f}%")
                )
                st.dataframe(styled_df, hide_index=True, width="stretch")


def show_superior(placeholder: DeltaGenerator, superior_result: dict | str) -> None:
    """Display product superiority results and statistical significance.

    Args:
        placeholder: Container for displaying superiority results.
        superior_result: Superiority analysis results or a message explaining why analysis cannot be performed.
    """
    if isinstance(superior_result, str):
        placeholder.warning(superior_result, icon="⚠️")
        return

    message = (
        f"**{superior_result['max_products']}** is "
        f"**{superior_result['superior']}** product"
    )

    if superior_result["superior"] == "Superior":
        placeholder.success(message, icon="🏆")
    else:
        placeholder.html(f"""
        <div style="
            font-weight: 400;
            margin: 0;
            border-radius: 0.5rem;
            padding: 1rem;
            line-height: 1.5;
            background-color: rgb(255, 241, 242);
            color: rgb(158, 48, 59);
        ">
            <div style="
                display: flex;
                align-items: flex-start;
                gap: 0.5rem;
            ">
                <div style="flex-shrink: 0;">
                    <span>❌</span>
                </div>
                <div style="width: calc(100% - 1.75rem);">
                    <p style="margin: 0; line-height: 1.5;">
                        <strong style="font-weight: 600;">
                            {escape(str(superior_result['max_products']))}
                        </strong>
                        is
                        <strong style="font-weight: 600;">
                            Not Superior
                        </strong>
                        product
                    </p>
                 </div>
             </div>
         </div>
         """)

    for _, row in superior_result["results"].iterrows():
        p_value = row["P-value"]
        significant = row["Superior_result"] == "Superior"
        placeholder.badge(
            f"{row['Comparison']}: p = {p_value:.3g}",
            icon=(
                ":material/check_circle:" if significant else ":material/remove_circle:"
            ),
            color="green" if significant else "red",
        )


def show_error_message(message: str, placeholder=st) -> None:
    """Display an error message.

    Args:
        message: Error message to display.
        placeholder: Streamlit module or container for displaying the error.
    """
    placeholder.error(message, icon="🚨")
