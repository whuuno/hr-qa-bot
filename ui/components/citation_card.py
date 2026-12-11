import streamlit as st


def _pages(c: dict) -> str | None:
    start, end = c.get("page_start"), c.get("page_end")
    if start is None:
        return None
    return f"p. {start}" if end in (None, start) else f"pp. {start}–{end}"


def render_citations(citations: list[dict]) -> None:
    if not citations:
        return
    st.caption(f"Sources ({len(citations)})")
    for c in citations:
        with st.container(border=True):
            badges = []
            if not c.get("is_current", True):
                badges.append(":red-badge[Superseded]")
            if c.get("heading_inferred"):
                badges.append(":orange-badge[Heading inferred]")
            title = f"**{c['doc_title']} v{c['doc_version']}**"
            st.markdown(title + ("  " + " ".join(badges) if badges else ""))

            parts = ["§ " + " › ".join(c["section_path"])]
            if c.get("clause_id"):
                parts.append(f"clause {c['clause_id']}")
            pages = _pages(c)
            if pages:
                parts.append(pages)
            st.caption(" · ".join(parts))

            if not c.get("is_current", True):
                st.caption("This version is no longer current. Shown for comparison only.")
            with st.expander("Show snippet"):
                st.markdown(f"> {c['snippet']}")
                st.caption(c["source_path"])
