cat > app.py <<'PY'
import os, io, base64
import streamlit as st
from PIL import Image
from openai import OpenAI

st.set_page_config(page_title="Prompt → Image Generator", layout="wide")
st.title("🖼️ Prompt → Image Generator")
st.caption("Answer a few questions → build a prompt → call the API → show image.")

# Prefer env var; fall back to Streamlit secrets (works on Streamlit Cloud)
API_KEY = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY")
if not API_KEY:
    st.error("Missing OPENAI_API_KEY. Set it in .streamlit/secrets.toml (local) or App settings → Secrets (Cloud).")
    st.stop()
client = OpenAI(api_key=API_KEY)

with st.form("prompt_form"):
    st.subheader("Tell me about your image")
    col1, col2 = st.columns(2)
    with col1:
        business_name = st.text_input("Business / project name", placeholder="Acme Bakery")
        audience = st.text_input("Target audience", placeholder="college students, young professionals")
        visual_style = st.text_input("Visual style", placeholder="minimalist, cozy, warm light, soft shadows")
        campaign_goal = st.text_input("Campaign goal", placeholder="increase awareness")
        mood = st.text_input("Mood / vibe", placeholder="inviting, playful, modern")
    with col2:
        product = st.text_input("Product / service", placeholder="sourdough breads and pastries")
        colors = st.text_input("Color palette (optional)", placeholder="warm beige, soft brown, off-white")
        format_notes = st.text_input("Framing / shot type (optional)", placeholder="poster, centered subject, negative space")
        extra = st.text_area("Extra constraints (optional)", placeholder="no text overlay, high detail, 8k, photographic realism")

    colors_line = f" Color palette: {colors}." if colors.strip() else ""
    framing_line = f" Framing: {format_notes}." if format_notes.strip() else ""
    constraints = extra.strip() if extra.strip() else "clean composition, high detail."

    draft_prompt = (
        f"Create a professional, eye-catching advertisement image for a business called '{business_name}'. "
        f"The business offers {product}, targeting {audience}. The goal of the campaign is to {campaign_goal}. "
        f"The image should follow a {visual_style} visual theme, feel {mood}, and clearly communicate the product's value and appeal."
        f"{colors_line}{framing_line} Constraints: {constraints}"
    )

    final_prompt = st.text_area("Final prompt (you can edit)", value=draft_prompt, height=180)
    submit = st.form_submit_button("Generate image")

if submit:
    with st.spinner("Generating image..."):
        result = client.images.generate(
            model="gpt-image-1",
            prompt=final_prompt,
            size="1024x1024",
        )
        image_base64 = result.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)
        image = Image.open(io.BytesIO(image_bytes))

    st.success("Done!")
    st.image(image, caption="Generated image", use_column_width=True)

    buf = io.BytesIO()
    image.save(buf, format="PNG")
    st.download_button("Download PNG", data=buf.getvalue(), file_name="generated.png", mime="image/png")

    with st.expander("Show prompt"):
        st.code(final_prompt)
PY
