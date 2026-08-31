import streamlit as st
from groq import Groq

# PAGE CONFIGURATION

st.set_page_config(
    page_title="ChefAI - Custom Recipe Generator", page_icon="🍳", layout="wide"
)

# CUSTOM CSS

st.markdown(
    """
<style>

    .main-title {
        text-align: center;
        font-size: 48px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        font-size: 18px;
        color: #777;
        margin-bottom: 35px;
    }

    .recipe-box {
        padding: 25px;
        border-radius: 15px;
        background-color: #f7f7f7;
        margin-top: 20px;
    }

    .stButton > button {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
    }

</style>
""",
    unsafe_allow_html=True,
)

# HEADER
st.markdown('<div class="main-title">🍳 ChefAI</div>', unsafe_allow_html=True)

st.markdown(
    '<div class="subtitle">Your AI-powered personalized recipe assistant</div>',
    unsafe_allow_html=True,
)

# API CONNECTION
try:
    api_key = st.secrets["GROQ_API_KEY"]
    client = Groq(api_key=api_key)

except Exception:
    st.error("Groq API key not found. Please check your Streamlit Cloud Secrets.")
    st.stop()

# INPUT SECTION
st.header("🥕 Create Your Recipe")

col1, col2 = st.columns(2)

with col1:

    ingredients = st.text_area(
        "Available Ingredients",
        placeholder="Example: potato, onion, tomato, garlic, rice",
        height=120,
    )

    cuisine = st.selectbox(
        "🌍 Cuisine", ["Indian", "Italian", "Chinese", "Mexican", "American", "Any"]
    )

    diet = st.selectbox(
        "🥗 Dietary Preference", ["Vegetarian", "Non-Vegetarian", "Vegan"]
    )

with col2:

    cooking_time = st.slider("⏱️ Maximum Cooking Time (minutes)", 10, 120, 30)

    servings = st.number_input(
        "🍽️ Number of Servings", min_value=1, max_value=10, value=2
    )

    preference = st.text_input(
        "✨ Additional Preference", placeholder="Example: spicy, healthy, high protein"
    )

# GENERATE RECIPE
if st.button("✨ Generate Recipe", type="primary"):

    if not ingredients.strip():

        st.warning("Please enter at least one ingredient.")

    else:

        prompt = f"""
        You are ChefAI, an expert chef and personalized recipe assistant.
        Create ONE practical recipe using the following requirements.
        
        Available ingredients:
        {ingredients}

        Cuisine:
        {cuisine}

        Dietary preference:
        {diet}

        Maximum cooking time:
        {cooking_time} minutes

        Servings:   
        {servings}

        Additional preference:
        {preference}

        Instructions:

        1. Primarily use the ingredients provided.
        2. Respect the dietary preference.
        3. Keep the recipe within the requested cooking time.
        4. Give realistic ingredient quantities.
        5. Make instructions beginner-friendly.
        6. Avoid unnecessary ingredients.

        Format the response exactly as:

        # 🍽️ Recipe Name

        ## 📝 Description

        ## 🥕 Ingredients

        ## 👨‍🍳 Instructions

        ## ⏱️ Cooking Time

        ## 🔄 Ingredient Substitutions

        Give 2-3 useful substitutions.

        ## 💡 Chef's Tip

        Give one useful cooking tip.
        """

        with st.spinner("👨‍🍳 ChefAI is creating your recipe..."):

            try:

                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert chef and "
                            "personalized recipe assistant.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=1500,
                )

                recipe = response.choices[0].message.content

                # Store recipe for modification
                st.session_state["recipe"] = recipe

                st.success("🎉 Your personalized recipe is ready!")

            except Exception as e:

                st.error(f"Something went wrong: {e}")

# DISPLAY RECIPE
if "recipe" in st.session_state:

    st.markdown("---")

    st.header("🍽️ Your Recipe")

    st.markdown('<div class="recipe-box">', unsafe_allow_html=True)

    st.markdown(st.session_state["recipe"])

    st.markdown("</div>", unsafe_allow_html=True)

    # MODIFY RECIPE
    st.markdown("---")

    st.header("✨ Modify Your Recipe")

    st.write("Ask ChefAI to modify the recipe according to " "your preference.")

    modification = st.text_input(
        "What would you like to change?",
        placeholder=("Example: Make it healthier / " "Make it spicier / Replace onion"),
    )

    if st.button("🔄 Modify Recipe"):

        if not modification.strip():

            st.warning("Please describe what you want to change.")

        else:

            modification_prompt = f"""
            You are modifying an existing recipe.

            CURRENT RECIPE:
            {st.session_state["recipe"]}

            USER REQUEST:
            {modification}

            Modify the recipe according to the user's request.

            Rules:

            - Keep the recipe practical.
            - Preserve the main ingredients where possible.
            - Clearly mention any important changes.
            - Provide the complete updated recipe.
            """

            with st.spinner("👨‍🍳 Updating your recipe..."):

                try:

                    response = client.chat.completions.create(
                        model="openai/gpt-oss-20b",
                        messages=[
                            {
                                "role": "system",
                                "content": "You are an expert chef who "
                                "customizes recipes based on "
                                "user preferences.",
                            },
                            {"role": "user", "content": modification_prompt},
                        ],
                        temperature=0.7,
                        max_tokens=1500,
                    )

                    updated_recipe = response.choices[0].message.content

                    st.session_state["recipe"] = updated_recipe

                    st.success("✨ Recipe updated successfully!")

                    st.rerun()

                except Exception as e:

                    st.error(f"Something went wrong: {e}")

# FOOTER
st.markdown("---")

st.caption("🍳 ChefAI | MINAL DUGGAL")
