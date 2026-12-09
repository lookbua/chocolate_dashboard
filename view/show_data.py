import streamlit as st
import pandas as pd


def configure_page():
    st.set_page_config(page_title="Chocolate Dashboard", page_icon="🍫", layout="wide")
    st.title("Chocolate Dashboard 🍫")


def create_app_area():
    return st.empty()


def show_fatal_error(app_area, message):
    app_area.empty()
    show_error_message(message)


def show_filter(all_products):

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


def show_dashboard():
    # 2 x 2 grid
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


def show_available_product(placeholder, message):
    placeholder.info(message)


def show_mean_scores(placeholder, mean_scores, per_row=3):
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


def show_top_percentage(placeholder, top_per):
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


def descriptors_filter(placeholder, descriptors):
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


def show_descriptors(placeholder, descriptors):
    sort_order, selected_descriptors = descriptors_filter(placeholder, descriptors)

    if not selected_descriptors:
        placeholder.warning("Please select at least one descriptor.")
        return

    for product, values in descriptors.items():
        with placeholder.expander(product, expanded=True):
            if isinstance(values, str):
                st.caption(values)
            else:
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


def show_superior(placeholder, superior_result):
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
        placeholder.error(message, icon="❌")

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


def show_error_message(message, placeholder=st):
    placeholder.error(message, icon="🚨")
