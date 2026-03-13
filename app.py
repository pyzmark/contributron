import streamlit as st
import matplotlib
matplotlib.use("Agg")  # non-interactive backend, required for web serving

# Import the core plotting function from our existing module.
# Both files must sit in the same folder.
from axes_plot import plot_axes

st.set_page_config(page_title="3-Axis Plot", layout="centered")

st.title("3-Axis Position Plot")
st.markdown("Move the sliders to position the point, then click **Generate**.")

# ── Inputs ────────────────────────────────────────────────────────────────────
vx = st.slider("Editors  ←→  Contributors",  min_value=-5.0, max_value=5.0, value=0.0, step=0.5)
vy = st.slider("Low Touch  ←→  High Touch",  min_value=-5.0, max_value=5.0, value=0.0, step=0.5)
vz = st.slider("Manual  ←→  Automated",      min_value=-5.0, max_value=5.0, value=0.0, step=0.5)

# ── Generate ──────────────────────────────────────────────────────────────────
if st.button("Generate", type="primary"):
    title = f"Editors/Contributors: {vx}  |  Touch: {vy}  |  Manual/Auto: {vz}"
    fig = plot_axes(vx, vy, vz, title=title)
    st.pyplot(fig)
    
    # Download button — lets the user save the PNG directly from the browser
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    st.download_button(
        label="Download PNG",
        data=buf.getvalue(),
        file_name="axes_plot.png",
        mime="image/png",
    )