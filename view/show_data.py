import streamlit as st


def show_filter(all_products):
    st.title("Chocolate Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        selected_product = st.multiselect(
            "Select Products",
            options=all_products,
            default=None,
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

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True, height=400):
            st.subheader("Mean scores")
            mean_score_type = st.selectbox(
                "Select Mean Score Type",
                ["Overall Liking Score", "Purchase Intent Score"],
            )
            mean_placeholder = st.container()

    with col2:
        with st.container(border=True, height=400):
            st.subheader("Top box %")
            top_box_placeholder = st.container()

    col3, col4 = st.columns(2)

    with col3:
        with st.container(border=True, height=400):
            st.subheader("Descriptors")
            descriptors_placeholder = st.container()

    with col4:
        with st.container(border=True, height=400):
            st.subheader("Superior?")
            superior_placeholder = st.container()

    return {
        "mean_score_type": mean_score_type,
        "mean_placeholder": mean_placeholder,
        "top_box_placeholder": top_box_placeholder,
        "descriptors_placeholder": descriptors_placeholder,
        "superior_placeholder": superior_placeholder,
    }

def show_mean_scores(placeholder, mean_scores):
    for product, score in mean_scores.items():
        placeholder.write(f"**{product}**: {score}")

def show_top_percentage(placeholder, top_per):
    for product, values in top_per.items():
        placeholder.write(f"**{product}**")

        col1, col2 = placeholder.columns(2)

        col1.write(f"Overall Liking: {values['Overall_Liking']}")
        col2.write(f"Purchase Intent: {values['Purchase_Intent']}")
        placeholder.divider()
        
def show_top_percentage(placeholder, top_per):
    for product, values in top_per.items():
        placeholder.write(f"**{product}**")

        col1, col2 = placeholder.columns(2)

        col1.write(f"Overall Liking: {values['Overall_Liking']}")
        col2.write(f"Purchase Intent: {values['Purchase_Intent']}")
        placeholder.divider()


def show_descriptors(placeholder, descriptors):
    for product, values in descriptors.items():
        placeholder.write(f"**{product}**")
        placeholder.dataframe(values.to_frame().T, hide_index=True)


def show_superior(placeholder, superior_result):
    print(superior_result)
    if isinstance(superior_result, str):
        placeholder.warning(superior_result)
    else:
        placeholder.write(
            f"**{superior_result['max_products']} is {superior_result['superior']} Product**"
        )
        for i, row in superior_result["results"].iterrows():
            p_value = row["P-value"]
            placeholder.badge(f"{row['Comparison']}: P-value = {p_value:.3g}")


def show_error_message(message, placeholder=st):
    placeholder.error(message)
